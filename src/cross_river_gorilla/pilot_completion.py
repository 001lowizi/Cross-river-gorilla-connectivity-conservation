"""Reconstructed same-date footprint completion for the bounded Sentinel-2 pilot."""

from __future__ import annotations

import datetime as dt
import hashlib
import io
import json
import math
from contextlib import ExitStack
from pathlib import Path
from tempfile import TemporaryDirectory
from urllib.parse import parse_qs, urlsplit, urlunsplit

import numpy as np
import rasterio
import requests
from rasterio.errors import RasterioIOError

from .preprocessing import MASK_MODES, decode_reflectance, nearest_upsample, parse_radiometry, select_clear_tiles


SUPPLEMENT_VERSION = "aligned-halo-northern-supplement-v1"


def base_crop_cache_id(settings: dict, project: Path, envelope: Path, points: Path, catalogue: Path) -> str:
    """Keep the dated base crops tied to the preprocessing code and exact inputs."""
    separate = {"reference_sources", "reference_checks", "footprint_completion"}
    base_settings = {key: value for key, value in settings.items() if key not in separate}
    digest = hashlib.sha256(json.dumps(base_settings, sort_keys=True).encode())
    for path in (project / "src/cross_river_gorilla/preprocessing.py", envelope, points, catalogue):
        digest.update(path.read_bytes())
    digest.update(b"aligned-halo-range-crops-v4")
    return digest.hexdigest()[:16]


def supplement_cache_directory(project: Path, settings: dict, base_id: str) -> Path:
    """Choose a separate cache for the particular base run and completion plan."""
    config = json.dumps(settings["footprint_completion"], sort_keys=True)
    digest = hashlib.sha256((base_id + config + SUPPLEMENT_VERSION).encode()).hexdigest()[:16]
    return project / settings["cache_path"] / f"north_{digest}"


class ContainerSigner:
    """Reuse service-issued container read permissions until shortly before expiry."""

    def __init__(self, authorize, now=None):
        self.authorize = authorize
        self.now = now if now is not None else lambda: dt.datetime.now(dt.timezone.utc)
        self.tokens = {}

    def __call__(self, href: str, fresh: bool = False) -> str:
        asset = urlsplit(href)
        container, _, blob = asset.path.lstrip("/").partition("/")
        if asset.scheme != "https" or not container or not blob or asset.query or asset.fragment:
            return self.authorize(href)

        key = (asset.netloc, container)
        cutoff = self.now() + dt.timedelta(seconds=60)
        cached = self.tokens.get(key)
        if not fresh and cached is not None and cached[0] > cutoff:
            return urlunsplit((asset.scheme, asset.netloc, asset.path, cached[1], ""))
        self.tokens.pop(key, None)

        href_signed = self.authorize(href)
        signed = urlsplit(href_signed)
        params = parse_qs(signed.query)
        if signed._replace(query="", fragment="") != asset or params.get("sr") != ["c"]:
            return href_signed
        permissions = params.get("sp", [""])[0]
        if "r" not in permissions or set(permissions) - {"r", "l"} or not params.get("sig"):
            return href_signed
        try:
            expiry = dt.datetime.fromisoformat(params["se"][0].replace("Z", "+00:00"))
        except (KeyError, ValueError):
            return href_signed
        if expiry.tzinfo is not None and expiry > cutoff:
            self.tokens[key] = (expiry, signed.query)
        return href_signed


def _check_record(record: dict, bands: list[str]) -> None:
    masks = record["masks"]
    primary = masks["primary"]
    inside = record["inside"]
    if primary.ndim != 2 or inside.shape != primary.shape or inside.dtype != np.bool_:
        raise ValueError("Record bands, masks and envelope must share one grid")
    for mode in MASK_MODES:
        accepted = masks[mode]
        if accepted.dtype != np.bool_ or accepted.shape != primary.shape or (accepted & ~primary).any():
            raise ValueError(f"{mode} is not a same-grid boolean subset of primary QA")
    if (primary & ~inside).any():
        raise ValueError("Record accepts pixels outside the analytical envelope")
    for band in bands:
        data = record["bands"][band]
        if data.shape != primary.shape or not np.isfinite(data[primary]).all():
            raise ValueError("Accepted observation grid or spectral vector is incomplete")


def merge_primary_fallback(base: dict | None, extra: dict, bands: list[str]) -> tuple[dict, int]:
    """Fill primary-QA holes using a single supplemental spectral vector per pixel."""
    _check_record(extra, bands)
    if base is None:
        result = {"bands": {band: extra["bands"][band].copy() for band in bands},
                  "masks": {mode: extra["masks"][mode].copy() for mode in MASK_MODES},
                  "inside": extra["inside"], "cross_tile_diff": extra.get("cross_tile_diff", {})}
        return result, int(extra["masks"]["primary"].sum())

    _check_record(base, bands)
    if not np.array_equal(base["inside"], extra["inside"]):
        raise ValueError("Supplement does not share the fixed pilot grid and envelope mask")
    take = ~base["masks"]["primary"] & extra["masks"]["primary"]
    return {"bands": {band: np.where(take, extra["bands"][band], base["bands"][band]) for band in bands},
            "masks": {mode: np.where(take, extra["masks"][mode], base["masks"][mode]) for mode in MASK_MODES},
            "inside": base["inside"], "cross_tile_diff": base.get("cross_tile_diff", {})}, int(take.sum())


def _unsigned_url(href: str) -> str:
    return urlsplit(href)._replace(query="", fragment="").geturl()


def read_product_metadata(href: str, signer, fresh: bool = False) -> requests.Response:
    """Read signed XML with one bounded retry after a connection interruption."""
    try:
        response = requests.get(signer(href, fresh=fresh), timeout=(12, 45))
    except (requests.ConnectionError, requests.Timeout):
        response = requests.get(signer(href, fresh=True), timeout=(12, 45))
    response.raise_for_status()
    return response


class RecoveryTileReads:
    """Share product metadata and open rasters across recovery windows on one date."""

    def __init__(self, signer, env_options: dict):
        self.signer = signer
        self.env_options = env_options
        self.stack = ExitStack()
        self.items = {}
        self.xml = {}
        self.rasters = {}

    def __enter__(self):
        self.stack.enter_context(rasterio.Env(**self.env_options))
        return self

    def __exit__(self, *exc):
        self.stack.__exit__(*exc)

    @staticmethod
    def _once(cache: dict, key, acquire):
        if key not in cache:
            try:
                cache[key] = acquire()
            except (requests.RequestException, RasterioIOError) as exc:
                # Another window cannot fix a failed shared source open. A later
                # recovery pass starts a new session and can retry the source.
                cache[key] = exc.with_traceback(None)
        value = cache[key]
        if isinstance(value, Exception):
            raise value.with_traceback(None)
        return value

    def item(self, resolve_item, date: str, tile: str):
        return self._once(self.items, (date, tile), lambda: resolve_item(date, tile))

    def metadata(self, href: str, fresh: bool):
        return self._once(self.xml, href, lambda: read_product_metadata(href, self.signer, fresh=fresh))

    def raster(self, href: str):
        return self._once(self.rasters, href,
                          lambda: self.stack.enter_context(rasterio.open(self.signer(href))))


def _read_cached_supplement(array_path: Path, meta: dict, bands: list[str], inside: np.ndarray) -> dict:
    payload = array_path.read_bytes()
    if hashlib.sha256(payload).hexdigest() != meta["array_sha256"]:
        raise ValueError("Supplement array checksum does not match its acquisition record")
    with np.load(io.BytesIO(payload), allow_pickle=False) as saved:
        record = {"bands": {band: saved[band] for band in bands},
                  "masks": {mode: saved[f"mask_{mode}"] for mode in MASK_MODES},
                  "inside": inside, "cross_tile_diff": {}}
    _check_record(record, bands)
    return record


def supplemental_record(date: str, tile: str, aoi: str, bounds, inside: np.ndarray, settings: dict,
                        cache_dir: Path, resolve_item, signer, read_crop, env_options: dict,
                        retry_failed: bool = False, tile_reads: RecoveryTileReads | None = None):
    """Read one aligned, QA-masked window or resume its independent crop cache."""
    cache_dir.mkdir(parents=True, exist_ok=True)
    stem = cache_dir / f"{date}_{aoi}_{tile}"
    array_path = stem.with_suffix(".npz")
    meta_path = stem.with_suffix(".json")
    lock_path = stem.with_suffix(".lock")
    bands20 = settings["bands"]["reflectance_20m"]
    bands = settings["bands"]["reflectance_10m"] + bands20
    identity = {"version": SUPPLEMENT_VERSION, "date": date, "tile": tile, "aoi": aoi, "bounds": list(bounds)}

    # Publish the metadata last; a concurrent writer for this crop stops at the lock.
    with lock_path.open("x", encoding="utf-8"):
        pass
    try:
        history = []
        if meta_path.exists():
            previous = json.loads(meta_path.read_text(encoding="utf-8"))
            if any(previous.get(key) != value for key, value in identity.items()):
                raise ValueError(f"Supplement cache grid or version does not match: {meta_path.name}")
            if previous["status"] == "ok":
                return _read_cached_supplement(array_path, previous, bands, inside), previous, True
            if not retry_failed:
                return None, previous, True
            history = previous.get("attempt_history") or [
                {key: previous.get(key) for key in ("status", "accessed_utc", "error_type", "error_stage")}
            ]

        accessed = dt.datetime.now(dt.timezone.utc).isoformat()
        meta = {**identity, "accessed_utc": accessed}
        record = None
        stage = "stac_lookup"
        try:
            item = tile_reads.item(resolve_item, date, tile) if tile_reads is not None else resolve_item(date, tile)
            if item is None:
                raise ValueError("No matching Planetary Computer item was resolved")
            props, assets = item["properties"], item["assets"]
            stage = "product_metadata"
            xml_href = assets["product-metadata"]["href"]
            response = (tile_reads.metadata(xml_href, fresh=bool(history)) if tile_reads is not None
                        else read_product_metadata(xml_href, signer, fresh=bool(history)))
            radiometry = parse_radiometry(response.text, bands, props["s2:processing_baseline"])

            res = settings["grid_resolution_m"]
            masking = settings["masking"]
            halo_m = math.ceil(masking["cloud_shadow_buffer_m"] / (2 * res)) * 2 * res
            halo_px = int(halo_m / res)
            trim = (slice(halo_px, -halo_px or None),) * 2
            left, bottom, right, top = bounds
            read_bounds = (left - halo_m, bottom - halo_m, right + halo_m, top + halo_m)
            expected_shape = tuple(n + 2 * halo_px for n in inside.shape)
            crs = settings.get("analysis_crs", "EPSG:32632")
            vectors, headers, hrefs = {}, {}, {}
            for asset in ["SCL"] + bands:
                stage = f"raster_{asset}"
                coarse = asset == "SCL" or asset in bands20
                native_res = res * (2 if coarse else 1)
                href = assets[asset]["href"]
                hrefs[asset] = _unsigned_url(href)
                with ExitStack() as resources:
                    if tile_reads is None:
                        resources.enter_context(rasterio.Env(**env_options))
                        src = resources.enter_context(rasterio.open(signer(href)))
                    else:
                        src = tile_reads.raster(href)
                    if str(src.crs) != crs or src.res != (native_res, native_res) or src.nodata not in (None, 0):
                        raise ValueError("Supplement asset has unexpected CRS, resolution or nodata")
                    headers[asset] = {"bounds": list(src.bounds), "transform": list(src.transform),
                                      "crs": str(src.crs), "nodata": src.nodata, "native_spacing_m": list(src.res)}
                    dn = read_crop(src, read_bounds)
                if asset != "SCL":
                    dn = decode_reflectance(dn, radiometry["quantification"], radiometry["offsets"][asset])
                vectors[asset] = nearest_upsample(dn) if coarse else dn
                if vectors[asset].shape != expected_shape:
                    raise ValueError("Supplement resampling does not share the exact halo grid")

            stage = "qa"
            scl = vectors.pop("SCL")
            selected = select_clear_tiles([{"scl": scl, "bands": vectors}], bands, masking["scl_reject_primary"],
                                          masking["strict_keep"], masking["cloud_shadow_buffer_m"], res)
            selected_record = {"bands": {band: np.where(inside, selected["bands"][band][trim], np.nan) for band in bands},
                               "masks": {mode: selected["masks"][mode][trim] & inside for mode in MASK_MODES},
                               "inside": inside, "cross_tile_diff": {}}
            _check_record(selected_record, bands)
            source = {"date": date, "sensing_datetime": props.get("datetime"), "tile": tile, "aoi_read_scope": aoi,
                      "item_id": item["id"], "platform": props.get("platform"),
                      "processing_baseline": props["s2:processing_baseline"], "scene_cloud_pct": props.get("eo:cloud_cover"),
                      "quantification": radiometry["quantification"],
                      "boa_band_offsets": json.dumps(radiometry["offsets"], sort_keys=True),
                      "reflectance_conversion_factor_not_reapplied": props.get("s2:reflectance_conversion_factor"),
                      "product_metadata_url": _unsigned_url(xml_href),
                      "product_metadata_sha256": hashlib.sha256(response.content).hexdigest(),
                      "asset_urls_unsigned": json.dumps(hrefs), "accessed_utc": accessed,
                      "read_status": "ok", "licence": "Copernicus Sentinel data terms",
                      "purpose": settings["footprint_completion"].get("purpose", "same-date northern Afi footprint completion")}
            classes, counts = np.unique(scl[trim][inside], return_counts=True)
            meta.update(status="ok", source=source, asset_headers=headers, read_halo_m=halo_m,
                        scl_class_counts_inside={str(int(c)): int(n) for c, n in zip(classes, counts)})
            record = selected_record
        except Exception as exc:
            meta.update(status="read_failed", error_type=type(exc).__name__, error_stage=stage)

        attempt = {key: meta[key] for key in ("accessed_utc", "status", "error_type", "error_stage") if key in meta}
        meta["attempt_history"] = [*history, attempt]
        with TemporaryDirectory(dir=cache_dir) as temp:
            pending_meta = Path(temp) / "record.json"
            if record is not None:
                pending_array = Path(temp) / "crop.npz"
                masks = {f"mask_{mode}": record["masks"][mode] for mode in MASK_MODES}
                np.savez_compressed(pending_array, **record["bands"], **masks)
                meta["array_sha256"] = hashlib.sha256(pending_array.read_bytes()).hexdigest()
                pending_array.replace(array_path)
            pending_meta.write_text(json.dumps(meta, indent=2), encoding="utf-8")
            pending_meta.replace(meta_path)
        return record, meta, False
    finally:
        lock_path.unlink()


def complete_same_date_records(data: dict, stats_rows: list[dict], dates: list[str], settings: dict,
                               bounds: dict, inside_masks: dict, base_footprints: dict, cache_dir: Path,
                               resolve_item, signer, read_crop, env_options: dict, retry_failed: bool = False,
                               tile_reads: RecoveryTileReads | None = None) -> dict:
    """Fill same-date holes, update the QC rows, and account for geometric gaps."""
    bands = settings["bands"]["reflectance_10m"] + settings["bands"]["reflectance_20m"]
    plan = settings["footprint_completion"]
    rows = {(row["aoi"], row["date"]): row for row in stats_rows}
    if len(rows) != len(stats_rows) or len(set(dates)) != len(dates):
        raise ValueError("Expected unique dates and one QC row per window/date")
    if tile_reads is not None and len(dates) != 1:
        raise ValueError("Shared recovery inputs are scoped to one acquisition date")

    output = {"sources": [], "failures": [], "records": [], "tile_bounds": {}}
    for aoi, tiles in plan["aoi_extra_tiles"].items():
        if aoi not in bounds or len(set(tiles)) != len(tiles):
            raise ValueError(f"Invalid supplemental tiles for fixed pilot window {aoi}")
        inside = inside_masks[aoi]
        omitted = inside & ~base_footprints[aoi]
        for date in dates:
            row = rows.get((aoi, date), {"aoi": aoi, "date": date})
            base = data[aoi].get(date)
            record = base
            base_clear = row.get("clear_primary")
            read_tiles = row.get("tiles", "").split(",") if row.get("tiles") else []
            counts_by_tile = json.loads(row.get("scl_class_counts_by_tile", "{}"))
            cloud = row.get("scene_cloud_pct")
            supplement_tiles = []
            total_added = outside_added = within_added = 0
            for tile in tiles:
                extra, meta, resumed = supplemental_record(date, tile, aoi, bounds[aoi], inside, settings, cache_dir,
                                                            resolve_item, signer, read_crop, env_options,
                                                            retry_failed=retry_failed, tile_reads=tile_reads)
                qc = {"aoi": aoi, "date": date, "tile": tile, "status": meta["status"], "resumed_cache": resumed,
                      "attempts_recorded": len(meta.get("attempt_history", [])) or 1,
                      "base_omitted_footprint_cells_inside": int(omitted.sum()),
                      "primary_observations_added": 0, "added_outside_base_raster_footprint": 0,
                      "added_within_base_raster_footprint": 0}
                output["records"].append(qc)
                if extra is None:
                    output["failures"].append({"date": date, "tile": tile,
                                               "error_type": meta.get("error_type", "SupplementReadFailed"),
                                               "scope": plan.get("failure_scope", f"{aoi}_northern_supplement")})
                    continue

                before = record["masks"]["primary"] if record is not None else np.zeros_like(inside)
                record, added = merge_primary_fallback(record, extra, bands)
                inserted = record["masks"]["primary"] & ~before
                outside = int((inserted & omitted).sum())
                within = int((inserted & inside & ~omitted).sum())
                if outside + within != added:
                    raise ValueError("Supplement footprint accounting does not sum to added observations")
                source = meta["source"]
                qc.update(primary_observations_added=added, added_outside_base_raster_footprint=outside,
                          added_within_base_raster_footprint=within, source_item_id=source["item_id"],
                          supplement_array_sha256=meta.get("array_sha256"))
                output["sources"].append(source)
                new_bounds = meta["asset_headers"]["SCL"]["bounds"]
                if output["tile_bounds"].setdefault(tile, new_bounds) != new_bounds:
                    raise ValueError(f"Supplement footprint changes across sampled dates for {tile}")
                supplement_tiles.append(tile)
                if tile not in read_tiles:
                    read_tiles.append(tile)
                counts_by_tile[tile] = meta["scl_class_counts_inside"]
                cloud_values = [v for v in (cloud, source.get("scene_cloud_pct")) if v is not None]
                cloud = max(cloud_values, default=None)
                total_added += added
                outside_added += outside
                within_added += within

            row.update(year=int(date[:4]), month=int(date[5:7]), tiles=",".join(read_tiles), scene_cloud_pct=cloud,
                       pixels_inside_envelope=int(inside.sum()), scl_class_counts_by_tile=json.dumps(counts_by_tile, sort_keys=True),
                       base_clear_primary=base_clear, supplement_read_tiles=",".join(supplement_tiles),
                       primary_observations_added=total_added, added_outside_base_raster_footprint=outside_added,
                       added_within_base_raster_footprint=within_added)
            row["status"] = "no_readable_tile" if record is None else "ok"
            if record is not None:
                for mode in MASK_MODES:
                    row[f"clear_{mode}"] = round(float(record["masks"][mode][inside].mean()), 6)
                data[aoi][date] = record
            if (aoi, date) not in rows:
                stats_rows.append(row)
    output["completed_and_recomputed"] = bool(output["records"]) and not output["failures"]
    return output


def temporal_support(dates: list[str], records: list[dict], inside: np.ndarray, minimum: int = 3) -> dict:
    """Summarize the sampled dates and months actually usable at each pilot pixel."""
    if not dates or len(dates) != len(records) or minimum < 1:
        raise ValueError("Expected matching nonempty records/dates and a positive observation screen")
    if dates != sorted(set(dates)):
        raise ValueError("Temporal-support dates must be unique and chronological")
    inside = np.asarray(inside, dtype=bool)
    first = np.full(inside.shape, np.iinfo(np.int32).max, dtype=np.int32)
    last = np.zeros(inside.shape, dtype=np.int32)
    counts = np.zeros(inside.shape, dtype=np.int32)
    by_month, usable_dates = {}, []
    for date, record in zip(dates, records):
        accepted = record["masks"]["primary"]
        if accepted.shape != inside.shape or (accepted & ~inside).any():
            raise ValueError("Temporal-support masks differ from the envelope grid")
        ordinal = dt.date.fromisoformat(date).toordinal()
        if accepted.any():
            usable_dates.append(date)
        first[accepted] = np.minimum(first[accepted], ordinal)
        last[accepted] = ordinal
        counts += accepted
        months = by_month.setdefault(date[:7], np.zeros_like(inside))
        months |= accepted

    observed_months = np.sum(list(by_month.values()), axis=0)[inside]
    screened = inside & (counts >= minimum)
    spans = last[screened] - first[screened]
    return {
        "sampled_dates_with_any_usable_in_envelope_pixel": len(usable_dates),
        "first_usable_acquisition_date": usable_dates[0] if usable_dates else None,
        "last_usable_acquisition_date": usable_dates[-1] if usable_dates else None,
        "pct_inside_with_two_or_more_observed_months": round(100 * float((observed_months >= 2).mean()), 2) if observed_months.size else None,
        "pct_inside_with_three_or_more_observed_months": round(100 * float((observed_months >= 3).mean()), 2) if observed_months.size else None,
        "pixels_ge_minimum_observations": int(screened.sum()),
        "minimum_observation_screen": minimum,
        "median_usable_date_span_days_for_screened_pixels": float(np.median(spans)) if spans.size else None,
        "p10_usable_date_span_days_for_screened_pixels": float(np.percentile(spans, 10)) if spans.size else None,
        "note": "A date span or count is QC support, not class/change accuracy or continuous temporal coverage.",
    }
