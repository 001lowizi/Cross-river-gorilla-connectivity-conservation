"""Stage 2 prep, step 1: adopt working boundaries and build the analytical landscape envelope.

Run from the workspace root:

    .\\.venv\\Scripts\\python.exe "habitat conservation/cross-river-gorilla-forest-connectivity/notebooks/01_build_working_boundaries.py"

What it does
------------
1. Re-downloads the four WDPCA/Protected Planet working polygons (Afi Mountain,
   Afi River, Mbe Mountains, Cross River NP) and saves the *unmodified* geometry
   to data/external/boundaries/ (git-ignored; WDPCA licence restricts redistribution).
2. Downloads the Nigeria national outline (geoBoundaries gbOpen NGA ADM0, CC BY 4.0)
   for clipping only.
3. Runs geometry/topology checks (validity, CRS, pairwise overlap, gaps, areas).
4. Builds a reproducible analytical landscape envelope from the four polygons:
   - minimum convex hull, and
   - a concave-hull alternative (GEOS concave_hull),
   both clipped to Nigeria. Compares them to judge whether the convex hull
   includes excessive irrelevant land.
5. Writes boundary_source_register.csv and the working-boundary map.

These are working analytical boundaries, not legally surveyed boundaries.
No polygon is edited to force its area to match published figures.
"""

from __future__ import annotations

import datetime as dt
import json
import sys
from pathlib import Path

import geopandas as gpd
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd
import requests
import shapely
from shapely.geometry import mapping
from shapely.ops import unary_union

# ---------------------------------------------------------------- paths
PROJECT = Path(__file__).resolve().parents[1]
BOUNDARY_DIR = PROJECT / "data" / "external" / "boundaries"
MAP_DIR = PROJECT / "outputs" / "maps"
DOCS_DIR = PROJECT / "docs"
BOUNDARY_DIR.mkdir(parents=True, exist_ok=True)
MAP_DIR.mkdir(parents=True, exist_ok=True)

RETRIEVAL_DATE = dt.date.today().isoformat()

WDPCA_URL = (
    "https://data-gis.unep-wcmc.org/server/rest/services/ProtectedSites/"
    "The_World_Database_of_Protected_Areas/MapServer/1/query"
)
WDPCA_SITE_IDS = [354003, 36919, 354002, 20299]  # Afi Mtn, Afi River, Mbe, Cross River NP
GEOBOUNDARIES_API = "https://www.geoboundaries.org/api/current/gbOpen/NGA/ADM0/"

WORKING_NAMES = {
    354003: "Afi Mountain Wildlife Sanctuary",
    36919: "Afi River Forest Reserve",
    354002: "Mbe Mountains",
    20299: "Cross River National Park (whole)",
}
ANALYSIS_NAMES = {354003: "Afi Mountain", 36919: "Afi River", 354002: "Mbe", 20299: "Okwangwo"}


def _get(url: str, **kwargs) -> requests.Response:
    r = requests.get(url, timeout=180, headers={"User-Agent": "cross-river-gorilla-research/1.0"}, **kwargs)
    r.raise_for_status()
    return r


# ---------------------------------------------------------------- 1. fetch sources
def fetch_wdpca() -> gpd.GeoDataFrame:
    params = {
        "where": "site_id IN (" + ",".join(str(i) for i in WDPCA_SITE_IDS) + ")",
        "outFields": "*",
        "returnGeometry": "true",
        "outSR": "4326",
        "f": "geojson",
    }
    r = _get(WDPCA_URL, params=params)
    data = r.json()
    out = BOUNDARY_DIR / f"wdpca_working_boundaries_{RETRIEVAL_DATE.replace('-', '')}.geojson"
    out.write_text(json.dumps(data), encoding="utf-8")  # original geometry preserved, unmodified
    gdf = gpd.GeoDataFrame.from_features(data["features"], crs="EPSG:4326")
    print(f"WDPCA: saved original -> {out.relative_to(PROJECT)}")
    return gdf


def fetch_nigeria() -> gpd.GeoDataFrame:
    meta = _get(GEOBOUNDARIES_API).json()
    gj_url = meta.get("simplifiedGeometryGeoJSON") or meta.get("gjDownloadURL")
    r = _get(gj_url)
    out = BOUNDARY_DIR / f"nigeria_adm0_gbopen_{RETRIEVAL_DATE.replace('-', '')}.geojson"
    out.write_text(r.text, encoding="utf-8")
    gdf = gpd.read_file(out)
    if gdf.crs is None:
        gdf = gdf.set_crs("EPSG:4326")
    print(f"Nigeria ADM0 (geoBoundaries {meta.get('boundaryType')}): saved -> {out.relative_to(PROJECT)}")
    return gdf.to_crs("EPSG:4326")


# ---------------------------------------------------------------- 2. checks
def audit_polygons(gdf: gpd.GeoDataFrame) -> pd.DataFrame:
    proj = gdf.to_crs("EPSG:32632")
    rows = []
    for i, row in gdf.iterrows():
        geom = row.geometry
        attrs = {k: row[k] for k in gdf.columns if k != "geometry"}
        rows.append(
            {
                "site_id": int(row["site_id"]),
                "name": row.get("name"),
                "designation": row.get("desig"),
                "iucn_category": row.get("iucn_cat"),
                "status_year": row.get("status_yr"),
                "gov_type": row.get("gov_type"),
                "own_type": row.get("own_type"),
                "mang_auth": row.get("mang_auth"),
                "wdpca_rep_area_km2": row.get("rep_area"),
                "wdpca_gis_area_km2": row.get("gis_area"),
                "geom_type": geom.geom_type,
                "valid": bool(geom.is_valid),
                "empty": bool(geom.is_empty),
                "n_parts": len(geom.geoms) if geom.geom_type == "MultiPolygon" else 1,
                "calculated_area_km2": round(proj.geometry.iloc[i].area / 1e6, 3),
                "bbox_wgs84": tuple(round(x, 5) for x in geom.bounds),
                "crs": str(gdf.crs),
            }
        )
        # keep full attribute dump for the register/report
        print(f"  {int(row['site_id'])} {row.get('name')}: valid={geom.is_valid} "
              f"area_calc={rows[-1]['calculated_area_km2']} gis_area={row.get('gis_area')}")
    df = pd.DataFrame(rows)

    print("\nPairwise topology (projected EPSG:32632):")
    pairs = []
    ids = list(gdf.index)
    for a in range(len(ids)):
        for b in range(a + 1, len(ids)):
            ga = proj.geometry.iloc[ids[a]]
            gb = proj.geometry.iloc[ids[b]]
            inter = ga.intersection(gb)
            pairs.append(
                {
                    "a": int(gdf.site_id.iloc[ids[a]]),
                    "b": int(gdf.site_id.iloc[ids[b]]),
                    "intersection_area_m2": round(inter.area, 3),
                    "distance_m": round(ga.distance(gb), 3),
                    "intersects": ga.intersects(gb),
                }
            )
    pdf = pd.DataFrame(pairs)
    print(pdf.to_string(index=False))
    df.attrs["pairs"] = pdf
    return df


# ---------------------------------------------------------------- 3. envelope
def _fill_holes(geom):
    """Fill interior rings. An analytical envelope must not contain enclosed gaps:
    the safety union(hull, polygons) step can leave holes where localities nearly
    touch; those gaps are intervening landscape and belong inside the envelope."""
    parts = list(geom.geoms) if geom.geom_type == "MultiPolygon" else [geom]
    filled = [shapely.Polygon(p.exterior) for p in parts]
    out = unary_union(filled)
    return out if out.is_valid else out.buffer(0)


def build_envelopes(wdpca: gpd.GeoDataFrame, nigeria: gpd.GeoDataFrame):
    union = unary_union(list(wdpca.geometry))
    if not union.is_valid:
        union = union.buffer(0)
    ng = unary_union(list(nigeria.geometry))

    convex_raw = union.convex_hull
    concave_raw = shapely.concave_hull(union, ratio=0.10, allow_holes=False)
    if not shapely.covers(concave_raw, union):  # safety: never lose input area
        concave_raw = unary_union([concave_raw, union])
    holes_before = sum(
        len(p.interiors) for p in ([concave_raw] if concave_raw.geom_type == "Polygon" else concave_raw.geoms)
    )
    concave_raw = _fill_holes(concave_raw)  # fill enclosed gaps (documented in stats)

    convex = convex_raw.intersection(ng)
    concave = concave_raw.intersection(ng)

    area = lambda g: gpd.GeoSeries([g], crs="EPSG:4326").to_crs("EPSG:32632").area.iloc[0] / 1e6
    stats = {
        "union_area_km2": round(area(union), 1),
        "convex_area_km2": round(area(convex), 1),
        "concave_area_km2": round(area(concave), 1),
        "convex_over_concave": round(area(convex) / area(concave), 3),
        "convex_extra_km2": round(area(convex) - area(concave), 1),
        "convex_valid": bool(convex.is_valid),
        "concave_valid": bool(concave.is_valid),
        "convex_parts": len(convex.geoms) if convex.geom_type == "MultiPolygon" else 1,
        "concave_parts": len(concave.geoms) if concave.geom_type == "MultiPolygon" else 1,
        "concave_holes_filled": holes_before,
        "concave_hull_covers_union_before_safety": bool(
            shapely.covers(shapely.concave_hull(union, ratio=0.10, allow_holes=False), union)
        ),
        "method": "convex_hull(union of 4 WDPCA polygons).intersection(Nigeria ADM0)",
        "method_alt": "shapely.concave_hull(union, ratio=0.10, allow_holes=False); "
                      "safety-union with input if it does not cover; enclosed gaps filled; "
                      "intersection with Nigeria ADM0",
    }
    print("\nEnvelope statistics:", json.dumps(stats, indent=2))
    return union, convex, concave, stats


def envelope_decision(stats: dict) -> tuple[str, str]:
    """Choose primary envelope; state why. Keep the rule simple and pre-stated."""
    if stats["convex_over_concave"] > 1.25:
        return (
            "concave",
            f"Convex hull adds {stats['convex_extra_km2']} km2 "
            f"({stats['convex_over_concave']-1:.0%}) over the concave hull, judged excessive "
            "for this elongated west-east chain of localities.",
        )
    return (
        "convex",
        "Convex hull adds little extra land over the concave alternative "
        f"({stats['convex_over_concave']-1:.0%}); prefer it for maximal simplicity and reproducibility.",
    )


# ---------------------------------------------------------------- 4. register + map
def write_register(wdpca: gpd.GeoDataFrame, audit: pd.DataFrame, nigeria_meta: dict,
                   envelope_stats: dict, decision: tuple[str, str]) -> None:
    licence = ("WDPCA/Protected Planet: non-commercial use, attribution required, "
               "redistribution restricted (https://www.protectedplanet.net/en/legal)")
    rows = []
    for _, a in audit.iterrows():
        sid = int(a["site_id"])
        rows.append(
            {
                "name": WORKING_NAMES[sid],
                "role": "working analytical boundary (primary)",
                "source_provider": "UNEP-WCMC / IUCN (WDPCA) via Protected Planet feature service",
                "identifier": f"WDPCA site_id={sid}",
                "source_description_recorded": "see WDPCA attributes; Afi/Mbe/Afi River trace to an unnamed "
                "'Protected Areas of the Cross River region' submission updated 2006; "
                "Cross River NP traces to 'Protected areas of Nigeria' (Nigerian Conservation Foundation) updated 1990",
                "version_or_date": f"current WDPCA release retrieved {RETRIEVAL_DATE}; "
                "embedded source update date as above",
                "retrieval_date": RETRIEVAL_DATE,
                "licence": licence,
                "crs": "EPSG:4326 (as served)",
                "geometry_saved_unmodified": f"data/external/boundaries/wdpca_working_boundaries_{RETRIEVAL_DATE.replace('-', '')}.geojson",
                "geometry_type": a["geom_type"],
                "valid": a["valid"],
                "calculated_area_km2_utm32n": a["calculated_area_km2"],
                "wdpca_gis_area_km2": a["wdpca_gis_area_km2"],
                "published_area_note": "",
                "discrepancies": "",
                "notes": "Working boundary only; not the latest legally surveyed boundary. "
                "Not modified to match published figures.",
            }
        )
    # discrepancies recorded from the Stage-1 boundary audit
    disc = {
        "Afi Mountain Wildlife Sanctuary": "Action plans ~100 km2 vs WDPCA 103.956 km2; source data from 2006.",
        "Afi River Forest Reserve": "2007 action plan describes 380 km2 including AMWS vs WDPCA separate "
        "touching polygon of 310.177 km2; inclusion/carve-out of AMWS unresolved.",
        "Mbe Mountains": "Action plans ~85 km2; WDPCA 86.049 km2; WDPCA source (2006) may predate the "
        "survey map lodged with Cross River State Government (CMS 2023).",
        "Cross River National Park (whole)": "WDPCA reported_area field 8,000 km2 vs GIS area 3,296.871 km2 "
        "(NOS 8,000); northern/Okwangwo component ~608 km2 vs 640 km2 (both action plans) vs ~1,000 km2 "
        "(Nigeria National Park Service profile); WDPCA source updated 1990, before 1991 designation.",
    }
    for r in rows:
        r["discrepancies"] = disc.get(r["name"], "")

    rows.append(
        {
            "name": "Nigeria national outline (ADM0)",
            "role": "context / clipping mask only",
            "source_provider": "William & Mary geoLab (geoBoundaries gbOpen)",
            "identifier": "NGA ADM0",
            "source_description_recorded": nigeria_meta.get("boundaryID", ""),
            "version_or_date": nigeria_meta.get("boundaryYear", ""),
            "retrieval_date": RETRIEVAL_DATE,
            "licence": "CC BY 4.0 (geoBoundaries)",
            "crs": "EPSG:4326",
            "geometry_saved_unmodified": f"data/external/boundaries/nigeria_adm0_gbopen_{RETRIEVAL_DATE.replace('-', '')}.geojson",
            "geometry_type": "MultiPolygon/Polygon",
            "valid": True,
            "calculated_area_km2_utm32n": "",
            "wdpca_gis_area_km2": "",
            "published_area_note": "",
            "discrepancies": "",
            "notes": "Used only to clip the envelope to the Nigerian side; not a conservation boundary.",
        }
    )
    rows.append(
        {
            "name": "Analytical landscape envelope",
            "role": "derived study extent (NOT an official or confirmed corridor)",
            "source_provider": "derived in this project",
            "identifier": f"envelope_{decision[0]}_{RETRIEVAL_DATE.replace('-', '')}",
            "source_description_recorded": envelope_stats["method"] if decision[0] == "convex"
            else envelope_stats["method_alt"],
            "version_or_date": RETRIEVAL_DATE,
            "retrieval_date": RETRIEVAL_DATE,
            "licence": "derived from WDPCA (licence as above) + geoBoundaries CC BY 4.0; not redistributed in repo",
            "crs": "EPSG:4326 / analysis EPSG:32632",
            "geometry_saved_unmodified": f"data/external/boundaries/analytical_envelope_{decision[0]}_{RETRIEVAL_DATE.replace('-', '')}.geojson",
            "geometry_type": "Polygon",
            "valid": envelope_stats[f"{decision[0]}_valid"],
            "calculated_area_km2_utm32n": envelope_stats[f"{decision[0]}_area_km2"],
            "wdpca_gis_area_km2": "",
            "published_area_note": "",
            "discrepancies": "",
            "notes": decision[1],
        }
    )

    df = pd.DataFrame(rows)
    out = DOCS_DIR / "boundary_source_register.csv"
    df.to_csv(out, index=False, encoding="utf-8")
    print(f"Register written -> {out.relative_to(PROJECT)} ({len(df)} rows)")


def make_map(wdpca: gpd.GeoDataFrame, nigeria: gpd.GeoDataFrame, union, convex, concave,
             primary: str, stats: dict, points: gpd.GeoDataFrame | None = None) -> None:
    envelope = convex if primary == "convex" else concave
    gdf = wdpca.to_crs("EPSG:32632")
    ng = nigeria.to_crs("EPSG:32632")
    env = gpd.GeoSeries([envelope], crs="EPSG:4326").to_crs("EPSG:32632").iloc[0]
    hull_conc = gpd.GeoSeries([concave], crs="EPSG:4326").to_crs("EPSG:32632").iloc[0]
    hull_conv = gpd.GeoSeries([convex], crs="EPSG:4326").to_crs("EPSG:32632").iloc[0]
    un = gpd.GeoSeries([union], crs="EPSG:4326").to_crs("EPSG:32632").iloc[0]

    fig = plt.figure(figsize=(12, 9))
    # main axes: zoomed to the envelope + padding, not the whole country
    ax = fig.add_axes([0.06, 0.16, 0.62, 0.76])
    ng.boundary.plot(ax=ax, color="0.4", linewidth=1.2, zorder=0)

    # intervening matrix = envelope minus the four polygons
    matrix = env.difference(un)
    gpd.GeoSeries([matrix], crs="EPSG:32632").plot(
        ax=ax, color="#d9f2d0", edgecolor="none", zorder=1
    )

    colors = {"Afi Mountain": "#1b7837", "Afi River": "#7fbf7b", "Mbe": "#e08214", "Okwangwo": "#2166ac"}
    for _, row in gdf.iterrows():
        sid = int(row["site_id"])
        name = ANALYSIS_NAMES[sid]
        # NB: row.geometry is already EPSG:32632 (gdf was projected above) — do NOT reproject
        gpd.GeoSeries([row.geometry], crs="EPSG:32632").plot(
            ax=ax, color=colors[name], edgecolor="black", linewidth=0.8, alpha=0.75, zorder=3
        )
        c = row.geometry.representative_point()
        ax.annotate(name, (c.x, c.y), fontsize=9, fontweight="bold", ha="center",
                    va="bottom", xytext=(0, 8), textcoords="offset points", zorder=5,
                    bbox=dict(boxstyle="round,pad=0.2", fc="white", ec="0.5", alpha=0.8))

    # envelope (primary solid, alternative dashed for comparison)
    if primary == "convex":
        gpd.GeoSeries([hull_conv], crs="EPSG:32632").boundary.plot(
            ax=ax, color="#b2182b", linewidth=2.0, zorder=4)
        gpd.GeoSeries([hull_conc], crs="EPSG:32632").boundary.plot(
            ax=ax, color="#b2182b", linewidth=1.0, linestyle="--", zorder=4)
    else:
        gpd.GeoSeries([hull_conc], crs="EPSG:32632").boundary.plot(
            ax=ax, color="#b2182b", linewidth=2.0, zorder=4)
        gpd.GeoSeries([hull_conv], crs="EPSG:32632").boundary.plot(
            ax=ax, color="#b2182b", linewidth=1.0, linestyle="--", zorder=4)

    if points is not None and len(points):
        pts = points.to_crs("EPSG:32632")
        ax.scatter(pts.geometry.x, pts.geometry.y, marker="^", s=70, c="black",
                   edgecolor="white", linewidth=0.6, zorder=6)

    # legend (outside the map axes so it cannot obscure features)
    from matplotlib.patches import Patch
    handles = [
        Patch(fc=colors["Afi Mountain"], ec="black", label="Afi Mountain WS (WDPCA 354003)"),
        Patch(fc=colors["Afi River"], ec="black", label="Afi River FR (WDPCA 36919)"),
        Patch(fc=colors["Mbe"], ec="black", label="Mbe Mountains (WDPCA 354002)"),
        Patch(fc=colors["Okwangwo"], ec="black", label="Okwangwo Div. CRNP (WDPCA 20299, N part)"),
        Patch(fc="#d9f2d0", ec="none", label="Intervening matrix inside envelope"),
        Patch(fc="none", ec="#b2182b", lw=2, label=f"Analytical envelope ({primary})"),
        Patch(fc="none", ec="#b2182b", lw=1, ls="--", label="Alternative hull (comparison)"),
        Patch(fc="none", ec="0.4", lw=1.2, label="Nigeria outline (ADM0)"),
    ]
    if points is not None and len(points):
        handles.append(plt.Line2D([], [], marker="^", ls="", c="black", label="Pilot sample points"))
    fig.legend(handles=handles, loc="center left", bbox_to_anchor=(0.70, 0.55),
               fontsize=8.5, frameon=True, framealpha=0.95, borderpad=0.8)

    # extent: envelope bounds + 12% padding
    minx, miny, maxx, maxy = env.bounds
    dx, dy = (maxx - minx) * 0.12, (maxy - miny) * 0.12
    ax.set_xlim(minx - dx, maxx + dx)
    ax.set_ylim(miny - dy, maxy + dy)

    # inset locator: whole Nigeria with the envelope marked
    ax_in = fig.add_axes([0.71, 0.72, 0.17, 0.20])
    ng.boundary.plot(ax=ax_in, color="0.3", linewidth=0.6)
    gpd.GeoSeries([env], crs="EPSG:32632").boundary.plot(
        ax=ax_in, color="#b2182b", linewidth=1.4)
    ax_in.set_xlim(ng.total_bounds[0] - 0.5, ng.total_bounds[2] + 0.5)
    ax_in.set_ylim(ng.total_bounds[1] - 0.5, ng.total_bounds[3] + 0.5)
    ax_in.set_xticks([])
    ax_in.set_yticks([])
    for s in ax_in.spines.values():
        s.set_edgecolor("0.4")
    ax_in.set_title("Nigeria (locator)", fontsize=7.5, pad=2)

    # scale bar (approx., UTM 32N metres)
    x0, x1 = ax.get_xlim()
    y0, y1 = ax.get_ylim()
    bar_len_m = 50_000  # 50 km
    bx, by = x0 + (x1 - x0) * 0.04, y0 + (y1 - y0) * 0.06
    ax.plot([bx, bx + bar_len_m], [by, by], color="black", lw=3, solid_capstyle="butt", zorder=7)
    ax.text(bx + bar_len_m / 2, by + (y1 - y0) * 0.015, "50 km", ha="center", fontsize=8, zorder=7)

    # north arrow
    ax.annotate("", xy=(bx + (x1 - x0) * 0.03, by + (y1 - y0) * 0.11),
                xytext=(bx + (x1 - x0) * 0.03, by + (y1 - y0) * 0.04),
                arrowprops=dict(arrowstyle="-|>", color="black", lw=1.6), zorder=7)
    ax.text(bx + (x1 - x0) * 0.03, by + (y1 - y0) * 0.12, "N", ha="center", fontsize=9,
            fontweight="bold", zorder=7)

    ax.set_title(
        "Working conservation-area boundaries and analytical landscape envelope\n"
        "Nigerian Cross River gorilla landscape, 2020-2024 (WDPCA provisional boundaries)",
        fontsize=12,
    )
    ax.set_xlabel("Easting (EPSG:32632, m)")
    ax.set_ylabel("Northing (EPSG:32632, m)")

    # footnote as figure text, below the axes so it cannot overlap axis labels
    fig.text(
        0.06, 0.075,
        "Boundaries: WDPCA/Protected Planet provisional polygons (retrieved "
        f"{RETRIEVAL_DATE}; non-commercial licence, attribution required). "
        "Nigeria outline: geoBoundaries gbOpen NGA ADM0 (CC BY 4.0).\n"
        f"Envelope: {stats['method'] if primary == 'convex' else stats['method_alt']} "
        "— analytical extent only, not an official or confirmed gorilla corridor.\n"
        f"Primary envelope: {primary} hull, {stats[f'{primary}_area_km2']} km² "
        f"(alternative: {stats['convex_area_km2' if primary == 'concave' else 'concave_area_km2']} km²). "
        "CRNP split: northern Okwangwo component used; Oban component excluded from the envelope.",
        fontsize=7.5, va="top", ha="left", wrap=True,
    )
    ax.set_aspect("equal")
    # NB: no tight_layout — axes are placed manually so the legend/footnote stay put
    for ext in (".png", ".pdf"):
        out = MAP_DIR / f"working_boundaries_and_envelope{ext}"
        fig.savefig(out, dpi=200, bbox_inches="tight")
    plt.close(fig)
    print(f"Map written -> {(MAP_DIR / 'working_boundaries_and_envelope.png').relative_to(PROJECT)}")


# ---------------------------------------------------------------- main
def main() -> int:
    print(f"Retrieval date: {RETRIEVAL_DATE}")
    wdpca = fetch_wdpca()
    nigeria_gdf = fetch_nigeria()
    nigeria_meta = _get(GEOBOUNDARIES_API).json()

    print("\nAttribute/geometry audit:")
    audit = audit_polygons(wdpca)

    # Okwangwo = northern component of the CRNP multipolygon (documented split)
    # Identify by latitude: the northern part is the Okwangwo Division.
    crnp_idx = wdpca.index[wdpca.site_id == 20299][0]
    crnp = wdpca.geometry.loc[crnp_idx]
    parts = list(crnp.geoms) if crnp.geom_type == "MultiPolygon" else [crnp]
    north = max(parts, key=lambda p: p.centroid.y)
    south = min(parts, key=lambda p: p.centroid.y)
    north_area = gpd.GeoSeries([north], crs="EPSG:4326").to_crs("EPSG:32632").area.iloc[0] / 1e6
    south_area = gpd.GeoSeries([south], crs="EPSG:4326").to_crs("EPSG:32632").area.iloc[0] / 1e6
    print(f"\nCRNP split: north(Okwangwo candidate)={north_area:.1f} km2, south(Oban)={south_area:.1f} km2")

    # working set for the envelope: Afi, Afi River, Mbe + northern CRNP part only
    working = gpd.GeoDataFrame(
        {
            "site_id": [354003, 36919, 354002, 20299],
            "name": ["Afi Mountain Wildlife Sanctuary", "Afi River Forest Reserve",
                     "Mbe Mountains", "Cross River National Park - Okwangwo Division (N part)"],
            "geometry": [
                wdpca.geometry.loc[wdpca.index[wdpca.site_id == 354003][0]],
                wdpca.geometry.loc[wdpca.index[wdpca.site_id == 36919][0]],
                wdpca.geometry.loc[wdpca.index[wdpca.site_id == 354002][0]],
                north,
            ],
        },
        crs="EPSG:4326",
    )
    out_working = BOUNDARY_DIR / f"working_set_four_localities_{RETRIEVAL_DATE.replace('-', '')}.geojson"
    working.to_file(out_working, driver="GeoJSON")
    print(f"Working set (4 localities, CRNP north part) -> {out_working.relative_to(PROJECT)}")

    union, convex, concave, stats = build_envelopes(working, nigeria_gdf)
    primary, reason = envelope_decision(stats)
    print(f"\nPrimary envelope: {primary} — {reason}")

    env_geom = convex if primary == "convex" else concave
    env_gdf = gpd.GeoDataFrame(
        {"name": ["Analytical landscape envelope"], "method": [stats['method'] if primary == 'convex' else stats['method_alt']],
         "retrieval_date": [RETRIEVAL_DATE]},
        geometry=[env_geom], crs="EPSG:4326",
    )
    env_path = BOUNDARY_DIR / f"analytical_envelope_{primary}_{RETRIEVAL_DATE.replace('-', '')}.geojson"
    env_gdf.to_file(env_path, driver="GeoJSON")
    alt = concave if primary == "convex" else convex
    alt_path = BOUNDARY_DIR / f"analytical_envelope_{'concave' if primary == 'convex' else 'convex'}_ALT_{RETRIEVAL_DATE.replace('-', '')}.geojson"
    gpd.GeoDataFrame({"name": ["alternative hull (comparison only)"]}, geometry=[alt], crs="EPSG:4326").to_file(
        alt_path, driver="GeoJSON"
    )
    print(f"Envelopes -> {env_path.relative_to(PROJECT)} , {alt_path.relative_to(PROJECT)}")

    # representative sample points (used by the Sentinel-2 pilot and shown on the map)
    def interior_point(site_id: int):
        geom = working.geometry.loc[working.index[working.site_id == site_id][0]]
        return geom.representative_point()

    mid_west = unary_union([interior_point(36919), interior_point(354002)]).centroid
    mid_east = unary_union([interior_point(354002), interior_point(20299)]).centroid
    pts = gpd.GeoDataFrame(
        {
            "point_id": ["afi_mountain", "afi_river", "mbe", "okwangwo", "matrix_west", "matrix_east"],
            "label": ["Afi Mountain WS", "Afi River FR", "Mbe Mountains", "Okwangwo Div.",
                      "Intervening matrix (Afi River-Mbe)", "Intervening matrix (Mbe-Okwangwo)"],
            "geometry": [interior_point(354003), interior_point(36919), interior_point(354002),
                         interior_point(20299), mid_west, mid_east],
        },
        crs="EPSG:4326",
    )
    pts_path = BOUNDARY_DIR / f"pilot_sample_points_{RETRIEVAL_DATE.replace('-', '')}.geojson"
    pts.to_file(pts_path, driver="GeoJSON")
    print(f"Pilot points -> {pts_path.relative_to(PROJECT)}")

    write_register(wdpca, audit, nigeria_meta, stats, (primary, reason))
    make_map(working, nigeria_gdf, union, convex, concave, primary, stats, points=pts)

    # machine-readable stats for the decision log / pilot report
    stats_out = {
        "retrieval_date": RETRIEVAL_DATE,
        "primary_envelope": primary,
        "reason": reason,
        "envelope_stats": stats,
        "crnp_split_km2": {"north_okwangwo": round(north_area, 1), "south_oban": round(south_area, 1)},
        "audit": audit.drop(columns=[]).to_dict(orient="records"),
        "pairs": audit.attrs["pairs"].to_dict(orient="records"),
    }
    out_json = BOUNDARY_DIR / f"boundary_audit_{RETRIEVAL_DATE.replace('-', '')}.json"
    out_json.write_text(json.dumps(stats_out, indent=2, default=str), encoding="utf-8")
    print(f"Audit JSON -> {out_json.relative_to(PROJECT)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
