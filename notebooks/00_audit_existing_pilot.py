"""Refresh the small CDSE metadata catalogue and compare it with the saved Stage-2 dates.

The CSV is a new catalogue snapshot. The archived dates remain the only record
of the original daily inventory; this script does not acquire imagery.
"""

from __future__ import annotations

import argparse
import csv
import datetime as dt
import hashlib
import json
import math
import re
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from urllib.parse import urlsplit
from uuid import UUID

import requests
import yaml
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry


PROJECT = Path(__file__).resolve().parents[1]
CATALOGUE = "https://catalogue.dataspace.copernicus.eu/odata/v1/Products"
ARCHIVE_DATE = "20261125"
TILES = {"T32NMM", "T32NNM", "T32NMN", "T32NNN"}
NAME = re.compile(r"S2[A-Z]_MSIL2A_\d{8}T\d{6}_N(\d{4})_R\d{3}_(T\d{2}[A-Z]{3})_\d{8}T\d{6}\.SAFE")


def fetch_quarter(start: dt.date, end: dt.date, polygon: str) -> tuple[list[dict], dict]:
    condition = (
        "Collection/Name eq 'SENTINEL-2' and "
        "Attributes/OData.CSC.StringAttribute/any(att:att/Name eq 'productType' "
        "and att/OData.CSC.StringAttribute/Value eq 'S2MSI2A') and "
        f"ContentDate/Start ge {start}T00:00:00.000Z and ContentDate/Start lt {end}T00:00:00.000Z and "
        f"OData.CSC.Intersects(area=geography'SRID=4326;{polygon}')"
    )
    params = {"$filter": condition, "$expand": "Attributes", "$top": 125, "$orderby": "ContentDate/Start asc"}
    url, pages, seen, rows, other_tiles = CATALOGUE, [], set(), [], Counter()
    with requests.Session() as session:
        retries = Retry(total=2, backoff_factor=1, status_forcelist=(429, 502, 503, 504), allowed_methods={"GET"})
        session.mount("https://", HTTPAdapter(max_retries=retries))
        while url:
            p = urlsplit(url)
            if p.scheme != "https" or p.netloc != urlsplit(CATALOGUE).netloc or p.path != "/odata/v1/Products":
                raise ValueError("Unexpected catalogue pagination endpoint")
            if url in seen or len(pages) >= 6:
                raise ValueError(f"Incomplete or looping pagination for {start}–{end}")
            seen.add(url)
            response = session.get(url, params=params, timeout=(15, 55))
            response.raise_for_status()
            doc = response.json()
            products = doc["value"]
            pages.append({"products": len(products), "sha256": hashlib.sha256(response.content).hexdigest()})
            for item in products:
                match = NAME.fullmatch(item["Name"])
                if match is None:
                    raise ValueError("Unexpected Sentinel-2 L2A product name")
                baseline, tile = match.groups()
                if tile not in TILES:
                    other_tiles[tile] += 1
                    continue
                sensing = dt.datetime.fromisoformat(item["ContentDate"]["Start"].replace("Z", "+00:00"))
                date = sensing.date()
                cloud = float(next(a["Value"] for a in item["Attributes"] if a["Name"] == "cloudCover"))
                if not start <= date < end or sensing.utcoffset() != dt.timedelta(0) or not 0 <= cloud <= 100:
                    raise ValueError("Invalid Sentinel-2 product date or cloud cover")
                rows.append({"date": date.isoformat(), "tile": tile, "cloud_cover_pct": cloud,
                             "name": item["Name"], "year": date.year, "sensing_datetime": sensing.isoformat(),
                             "processing_baseline": baseline, "cdse_product_id": str(UUID(item["Id"]))})
            url, params = doc.get("@odata.nextLink"), None
    if not rows:
        raise ValueError(f"Empty catalogue quarter {start}–{end}")
    return rows, {"start": start.isoformat(), "end_exclusive": end.isoformat(), "pages": pages,
                  "excluded_other_tiles": dict(other_tiles)}


def main(run_date: str) -> None:
    config = yaml.safe_load((PROJECT / "config/project_config.yaml").read_text(encoding="utf-8"))
    catalogue = PROJECT / config["stage3_readiness"]["catalogue_path"]
    pilot = PROJECT / "outputs/pilot"
    audit = pilot / f"stage3_catalogue_audit_{run_date}.json"
    if catalogue.exists() or audit.exists():
        raise FileExistsError("Keep the existing catalogue snapshot and audit; use a fresh path for a new query")

    legacy_summary = json.loads((pilot / f"s2_pilot_summary_{ARCHIVE_DATE}.json").read_text(encoding="utf-8"))
    with (pilot / f"s2_pilot_seam_days_{ARCHIVE_DATE}.csv").open(encoding="utf-8", newline="") as f:
        legacy_dates = {row["day"] for row in csv.DictReader(f)}
    left, bottom, right, top = legacy_summary["bbox"]
    polygon = f"POLYGON(({left} {bottom},{right} {bottom},{right} {top},{left} {top},{left} {bottom}))"
    period = config["study_period"]
    quarters = [dt.date(year, month, 1) for year in range(period["start_year"], period["end_year"] + 1)
                for month in (1, 4, 7, 10)] + [dt.date(period["end_year"] + 1, 1, 1)]
    accessed = dt.datetime.now(dt.timezone.utc).isoformat()
    rows, query_records = [], []
    with ThreadPoolExecutor(max_workers=2) as pool:
        jobs = [pool.submit(fetch_quarter, start, end, polygon) for start, end in zip(quarters, quarters[1:])]
        for job in jobs:
            part, query = job.result()
            rows.extend(part)
            query_records.append(query)
            print(f"{query['start']}: {len(part)} product records", flush=True)

    rows.sort(key=lambda row: (row["date"], row["tile"], row["name"], row["cdse_product_id"]))
    if len({row["cdse_product_id"] for row in rows}) != len(rows):
        raise ValueError("Duplicate CDSE product IDs: the refresh is incomplete")
    if not all(math.isfinite(row["cloud_cover_pct"]) for row in rows):
        raise ValueError("Cloud-cover metadata are not finite")
    dates = {row["date"] for row in rows}
    tile_dates = {(row["tile"], row["date"]) for row in rows}
    catalogue.parent.mkdir(parents=True, exist_ok=True)
    with catalogue.open("x", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    record = {
        "date": run_date, "accessed_utc": accessed, "endpoint": CATALOGUE, "bbox_wgs84": legacy_summary["bbox"],
        "catalogue": catalogue.relative_to(PROJECT).as_posix(), "catalogue_sha256": hashlib.sha256(catalogue.read_bytes()).hexdigest(),
        "catalogue_rows": len(rows), "unique_dates": len(dates), "distinct_tile_date_pairs": len(tile_dates),
        "extra_product_records": len(rows) - len(tile_dates), "dates_by_year": dict(sorted(Counter(d[:4] for d in dates).items())),
        "baselines": dict(sorted(Counter(row["processing_baseline"] for row in rows).items())),
        "dates_with_all_four_tile_ids": sum(all((tile, date) in tile_dates for tile in TILES) for date in dates),
        "archived_stage2_dates": len(legacy_dates), "dates_added_relative_to_archive": sorted(dates - legacy_dates),
        "archived_dates_missing_from_refresh": sorted(legacy_dates - dates), "query_quarters": query_records,
        "scope": "New CDSE catalogue metadata snapshot; no raster coverage or classification inference.",
    }
    with audit.open("x", encoding="utf-8") as f:
        json.dump(record, f, indent=2)
        f.write("\n")
    print(f"{len(rows)} records / {len(dates)} dates -> {catalogue.relative_to(PROJECT)}; audit -> {audit.relative_to(PROJECT)}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--date", default=dt.date.today().strftime("%Y%m%d"), help="Label for the new audit (YYYYMMDD)")
    args = parser.parse_args()
    if not re.fullmatch(r"[0-9]{8}", args.date):
        parser.error("--date must be YYYYMMDD")
    main(args.date)
