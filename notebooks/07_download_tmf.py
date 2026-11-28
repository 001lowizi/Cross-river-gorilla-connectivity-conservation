"""Stage 5 input acquisition: fetch JRC Annual Change GeoTIFFs without opening them."""

import argparse
import hashlib
import json
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from functools import partial
from pathlib import Path
from tempfile import TemporaryDirectory

import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry


PROJECT = Path(__file__).resolve().parents[1]
CACHE = PROJECT / "data/raw/jrc_tmf/v1_2025"
JRC_DOWNLOAD = "https://ies-ows.jrc.ec.europa.eu/iforce/tmf_v1/download.py"
EPOCH_ROOT = "https://data.source.coop/epoch/jrc-tmf"
YEARS = (2020, 2021, 2022, 2023, 2024)


def download(year, cache, mirror):
    if mirror:
        filename = f"AnnualChange_{year}.tif"
        url = f"{EPOCH_ROOT}/v1_2025/N10_E0/{filename}"
        params = None
    else:
        filename = f"JRC_TMF_AnnualChange_v1_{year}_AFR_ID53_N10_E0.tif"
        url = JRC_DOWNLOAD
        params = {"type": "tile", "lat": "N10", "lon": "E0", "dataset": f"AnnualChange_{year}"}
    target = cache / filename
    manifest = target.with_suffix(".json")
    legacy = cache / "download_manifest.json"
    recorded = manifest.is_file() or (mirror and legacy.is_file() and str(year) in json.loads(legacy.read_bytes()))
    if target.is_file() and recorded:
        print(f"{year}: cached (checked against recorded SHA-256 during analysis)", flush=True)
        return

    digest = hashlib.sha256()
    with TemporaryDirectory(dir=cache, prefix=f"{year}_") as folder, requests.Session() as session:
        session.mount("https://", HTTPAdapter(max_retries=Retry(
            total=2, backoff_factor=1, status_forcelist=(429, 500, 502, 503, 504),
        )))
        expected_size = None
        if mirror:
            stac = f"{EPOCH_ROOT}/annual-change/N10_E0_{year}/N10_E0_{year}.json"
            metadata = session.get(stac, timeout=(20, 45))
            metadata.raise_for_status()
            asset = metadata.json()["assets"]["data"]
            if asset["href"] != url:
                raise ValueError(f"Epoch catalogue does not point to the expected release for {year}")
            expected_size = asset["file:size"]

        staged = Path(folder) / filename
        with session.get(url, params=params, stream=True, timeout=(20, 90)) as response:
            response.raise_for_status()
            if not mirror and f'filename="{filename}"' not in response.headers.get("Content-Disposition", ""):
                raise ValueError(f"Unexpected response for {year}: {response.url}")
            with staged.open("wb") as stream:
                for chunk in response.iter_content(chunk_size=1024 * 1024):
                    stream.write(chunk)
                    digest.update(chunk)
            size = staged.stat().st_size
            if not size or size != int(response.headers.get("Content-Length", size)) or (
                expected_size is not None and size != expected_size
            ):
                raise ValueError(f"Incomplete JRC download for {year}")
            document = {
                "year": year,
                "filename": filename,
                "url": response.url,
                "download_finished_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
                "bytes": size,
                "sha256": digest.hexdigest(),
                "last_modified": response.headers.get("Last-Modified"),
            }
            if mirror:
                document["stac"] = stac
        staged_manifest = staged.with_suffix(".json")
        staged_manifest.write_text(json.dumps(document, indent=2) + "\n", encoding="utf-8")
        staged.replace(target)
        staged_manifest.replace(manifest)
    print(f"{year}: {size:,} bytes; {digest.hexdigest()}", flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("years", nargs="*", type=int, help="Default: 2020 2021 2022 2023 2024")
    parser.add_argument("--mirror", action="store_true", help="Fetch the same JRC release from the Epoch COG mirror")
    args = parser.parse_args()
    years = tuple(dict.fromkeys(args.years)) or YEARS
    if not set(years) <= set(YEARS):
        parser.error("choose map years from 2020 through 2024")
    cache = CACHE / ("N10_E0" if args.mirror else "official")
    cache.mkdir(parents=True, exist_ok=True)
    with ThreadPoolExecutor(max_workers=3) as pool:
        list(pool.map(partial(download, cache=cache, mirror=args.mirror), years))
