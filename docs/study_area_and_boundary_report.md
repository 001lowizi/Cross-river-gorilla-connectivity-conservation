# Study-area and boundary report

**Audit date:** 22 November 2026
**Revision:** 25 November 2026 — working boundaries adopted, analytical envelope built, map produced.
**Status:** The four WDPCA polygons are adopted as the **working analytical boundaries** (decision D1); the analytical landscape envelope is built and mapped. They remain provisional published geometry, not verified cadastral truth.

## 0. Decision: adopt the WDPCA polygons as working boundaries

Per the approved project direction (25 November 2026, decision D1), obtaining the latest official survey/legal boundary files is **no longer a prerequisite** for continuing. The four WDPCA/Protected Planet polygons — Afi Mountain WS (site 354003), Afi River FR (36919), Mbe Mountains (354002) and CRNP (20299) — are the primary working boundaries for all analysis.

Conditions attached to the adoption:

- source, ID, version, retrieval date and licence recorded in [`boundary_source_register.csv`](boundary_source_register.csv);
- original downloaded geometries preserved unmodified in `data/external/boundaries/` (git-ignored; WDPCA licence prohibits redistribution);
- validity, CRS, overlap and topology checks run and recorded (§3, and `boundary_audit_20261125.json`);
- discrepancies against published figures documented (§4) and **never** silently corrected;
- every result labelled "working analytical boundaries, not necessarily the latest legally surveyed boundaries".

The CRNP multipolygon is split: the northern **Okwangwo component (606.9 km²)** enters the working set; the southern **Oban component (2,687.5 km²)** is excluded (decision D1b). The split is a documented analytical operation, not an edit to the source file.

If official files arrive later they become a **sensitivity comparison**, not a restart. The area-specific "required authoritative file" notes in §4 remain as *limitations*, not gates.

## 1. Boundary question

The project needs four different spatial concepts, which must not be conflated:

1. **Legal/designated boundaries** of Afi Mountain, Mbe, Okwangwo/CRNP and Afi River Forest Reserve.
2. **Published historical conservation areas/linkages**, which may be expert-drawn or approximate.
3. **Forest patches measured from imagery**, which are analytical objects rather than legal units.
4. A reproducible **study envelope** that contains the three localities and intervening landscape but is not labelled an official corridor.

The audit found usable provisional polygons, but not a single source that can yet be treated as definitive legal geometry for all four areas.

## 2. Source hierarchy

The following hierarchy remains the reference standard. Per decision D1, **tier 3 (WDPCA) is adopted as the working boundary now**, while tiers 1–2 remain the targets for a future sensitivity comparison:

1. **Gazette/statutory schedules and registered survey plans** supplied by Nigeria National Park Service (NPS), Cross River State Government/Forestry Commission (CRSFC), CAMM and WCS.
2. Government or managing-authority GIS explicitly tied to those instruments.
3. Current WDPCA/Protected Planet polygons, with source date and limitations retained.
4. Published research/action-plan maps for historical comparison.
5. OpenStreetMap or newly digitised maps only as clearly labelled approximate/context layers.

WDPCA describes itself as the joint UNEP/IUCN global database assembled with governments and other providers, but its terms provide no warranty of completeness/accuracy and restrict redistribution ([WDPCA layer description](https://data-gis.unep-wcmc.org/server/rest/services/ProtectedSites/The_World_Database_of_Protected_Areas/MapServer/1?f=pjson); [Protected Planet legal terms](https://www.protectedplanet.net/en/legal)). It is authoritative as an international aggregator, not automatically a legal cadastral source.

## 3. WDPCA spatial audit

The current public WDPCA feature service was queried by site ID. Geometry was inspected in WGS 84 and checked with Shapely. All four returned polygon geometries were non-empty and valid. The retrieved originals are stored **unmodified** in `data/external/boundaries/` (git-ignored, because WDPCA's licence restricts redistribution); users may also retrieve the current version directly under Protected Planet's terms. Full provenance is in `docs/boundary_source_register.csv`.

| Area | Current WDPCA record | Designation/governance in WDPCA | WDPCA GIS area | Geometry audit | Source recorded by WDPCA | Assessment |
|---|---|---|---:|---|---|---|
| Afi Mountain Wildlife Sanctuary | [Site 354003](https://www.protectedplanet.net/354003) | Wildlife Sanctuary; national designation; sub-national ministry/agency; state ownership; status year not reported | 103.956 km² | Valid polygon; bbox 8.91241–9.02650°E, 6.26008–6.40169°N | “Protected Areas of the Cross River region”, updated 2006; responsible party not reported | Best readily accessible provisional polygon, but old/incomplete provenance; requires CRSFC gazette/survey confirmation. |
| Afi River Forest Reserve | [Site 36919](https://www.protectedplanet.net/36919) | Forest Reserve; national designation; sub-national ministry/agency; status year/ownership/manager not reported | 310.177 km² | Valid polygon; bbox 8.84809–9.08201°E, 6.12454–6.41629°N | Same unnamed 2006 Cross River-region source | Provisional only. Its GIS area differs from the 380 km² cited in the 2007 action plan, probably reflecting whether AMWS is included/carved out; legal geometry must resolve this. |
| Mbe Mountains | [Site 354002](https://www.protectedplanet.net/354002) | Community Forest; national designation; local-community governance; communal ownership; status year not reported | 86.049 km² | Valid polygon; bbox 9.03428–9.11732°E, 6.18549–6.36579°N | Same unnamed 2006 Cross River-region source | Geometry broadly matches the 85–86 km² literature value, but may predate the recently lodged survey plan and does not settle legal status. |
| Cross River National Park | [Site 20299](https://www.protectedplanet.net/20299) | National Park; IUCN II; federal/national governance; designated 1991; state ownership | 3,296.871 km² (whole park) | Valid two-part multipolygon. Northern/Okwangwo component is approximately 608 km²; bbox 9.07108–9.35425°E, 6.08622–6.46688°N | “Protected areas of Nigeria”, Nigerian Conservation Foundation, updated 1990 | The source predates park establishment and the reported WDPCA area is 8,000 km², inconsistent with its geometry and the NPS description. Use only after NPS/legal reconciliation. |

WDPCA attributes can be verified through this [metadata query for Afi/Mbe/Afi River](https://data-gis.unep-wcmc.org/server/rest/services/ProtectedSites/The_World_Database_of_Protected_Areas/MapServer/1/query?where=site_id%20IN%20%28354003%2C354002%2C36919%29&outFields=%2A&returnGeometry=false&f=json) and [Cross River query](https://data-gis.unep-wcmc.org/server/rest/services/ProtectedSites/The_World_Database_of_Protected_Areas/MapServer/1/query?where=UPPER%28name%29%20LIKE%20%27%25CROSS%20RIVER%25%27&outFields=%2A&returnGeometry=false&f=json).

### 3.1 Topology is not ecological continuity

In the current WDPCA geometry, Afi Mountain touches Afi River, Afi River touches Mbe, and Mbe touches the northern CRNP polygon (zero polygon-edge distance). This likely reflects cartographic/legal topology. It **does not** mean forest is continuous at those boundaries. Forest continuity must be measured from the classified raster, and roads/rivers/farms must be evaluated independently.

## 4. Area-specific findings

### 4.1 Afi Mountain Wildlife Sanctuary

The 2007 action plan says AMWS was created in 2000 from about 100 km² in the north-western part of Afi River Forest Reserve ([Oates et al., 2007, pp. 16–17](https://dspace.stir.ac.uk/bitstream/1893/2809/1/Cross_River_Gorilla_Action_Plan_2007.pdf)). The 2014 plan similarly reports 100 km² and management by CRSFC ([Dunn et al., 2014, p. 11](https://portals.iucn.org/library/sites/library/files/documents/IUCN-2014-013.pdf)). WDPCA's 103.956 km² polygon is consistent in size, but its source is an unnamed 2006 dataset and its status year is blank.

**Required authoritative file:** sanctuary gazette/order and survey plan from CRSFC/Cross River State Government. Until obtained, label WDPCA as `provisional_published_boundary`, not `official_verified_boundary`.

### 4.2 Mbe Mountains Conservation Area/community forest

Legal status is particularly nuanced:

- the 2007 plan called Mbe a proposed community wildlife sanctuary (about 85 km²);
- the 2014 plan said it lacked formal conservation status and was traditionally owned/managed by nine communities with CAMM/WCS support ([Dunn et al., 2014, pp. 11–12](https://portals.iucn.org/library/sites/library/files/documents/IUCN-2014-013.pdf));
- WDPCA currently labels it a designated national “Community Forest”; but
- the 2023 CMS report says a boundary survey and demarcation were completed, the survey map was lodged with Cross River State Government, and a Certificate of Lodgment was obtained, while a Certificate of Occupancy remained a further action. It also states that a community forest/wildlife sanctuary does not provide full legal protection ([CMS/Nigeria, 2023, pp. 23–24](https://www.cms.int/dugong/sites/default/files/document/Nigeria%20National%20Report%20-%20MOP4.pdf)).

**Required authoritative file:** the lodged survey map and certificate from CAMM/WCS/CRSFC, plus documentation of current legal designation. The 2006 WDPCA polygon must be compared to the lodged survey before use.

### 4.3 Okwangwo Division of Cross River National Park

The Nigeria National Park Service confirms that CRNP has non-contiguous Oban and Okwangwo divisions and describes Okwangwo as approximately 1,000 km² ([NPS CRNP profile](https://nigeriaparkservice.gov.ng/blog/2014/08/12/cross-river-national-park/)). Both regional action plans instead report 640 km² ([Oates et al., 2007, pp. 17–18](https://dspace.stir.ac.uk/bitstream/1893/2809/1/Cross_River_Gorilla_Action_Plan_2007.pdf); [Dunn et al., 2014, p. 12](https://portals.iucn.org/library/sites/library/files/documents/IUCN-2014-013.pdf)). The current WDPCA northern component is approximately 608 km²; the whole-park GIS area is 3,296.9 km², while its “reported area” field says 8,000 km².

These are material discrepancies, not rounding differences. The 2007 action plan also noted that CRNP followed former reserve boundaries and recommended external-boundary review/re-demarcation. Fitz et al. used a WDPCA 2020 shape rather than resolving the legal geometry ([Fitz et al., 2022](https://doi.org/10.1016/j.ecolind.2022.108943)).

**Required authoritative file:** the statutory schedule/gazette and current NPS Okwangwo GIS/survey boundary, including enclave polygons. The northern component may be extracted from the CRNP multipolygon only as a provisional analytical operation, documented by latitude/centroid and checked against NPS data.

### 4.4 Afi River Forest Reserve

Afi River is not merely background. The action plans describe it as part of the Afi Complex and the historic Afi–Mbe linkage. The CMS report identifies continuing farm encroachment and illegal logging and calls for stronger CRSFC protection ([CMS/Nigeria, 2023, pp. 8–9](https://www.cms.int/dugong/sites/default/files/document/Nigeria%20National%20Report%20-%20MOP4.pdf)).

The 2007 plan describes a 380 km² reserve containing the approximately 100 km² sanctuary, whereas current WDPCA stores separate, touching Afi River (310.2 km²) and Afi Mountain (104.0 km²) polygons. It is unknown whether this represents a later legal carve-out, a cartographic interpretation or source inconsistency.

**Required authoritative file:** the forest-reserve gazette/survey from CRSFC and documentation of its relationship to AMWS.

## 5. Other boundary sources and their status

### 5.1 Published maps

- Bergl et al. (2012) used existing GIS data, manually collected GPS points, digitised roads/rivers and 1:200,000 paper maps. These are scientifically valuable historical layers, not cadastral proof ([Bergl et al., 2012](https://doi.org/10.1017/S0030605310001857)).
- The 2007/2014 action-plan maps document historical localities and conservation priorities. Where digitisation is necessary, the source page, control points, transformation, residual error and expected positional uncertainty must be reported.
- The 2026 Alliance webpage names an eight-zone corridor strategy but supplies no downloadable Nigerian corridor geometry. The underlying geodata must be requested before spatial comparison ([CRG Alliance, 2026](https://crossrivergorilla.org/conservation/a-new-strategy-to-reconnect-the-worlds-rarest-gorilla-from-kagwene-to-ebo/)).

### 5.2 OpenStreetMap

OpenStreetMap is useful for roads/settlements, not as the legal-boundary authority:

- AMWS is OSM way `1256809169` (version 2, updated 20 September 2026) with `boundary=protected_area`, but no source tag ([OSM API record](https://api.openstreetmap.org/api/0.6/way/1256809169.json)).
- Okwangwo is relation `3510450` (version 9, updated 20 September 2026) with `boundary=national_park`, but no source tag ([OSM API record](https://api.openstreetmap.org/api/0.6/relation/3510450.json)).
- named Mbe and Afi River polygons were not returned by the Nominatim checks conducted in this audit.

OSM is community-maintained and licensed ODbL ([OSM copyright/licence](https://www.openstreetmap.org/copyright)). Any OSM geometry must be labelled `crowdsourced/approximate` unless its source is independently verified.

## 6. Analytical study boundary — as adopted

The envelope has been built by `notebooks/01_build_working_boundaries.py` (decision D2). No ecological corridor polygon is drawn; the design remains two-domain:

### Domain A — landscape analysis envelope (built)

1. Union of the four working polygons (Okwangwo component only): **1,106.7 km²** (EPSG:32632).
2. **Concave hull primary:** `shapely.concave_hull(union, ratio=0.10, allow_holes=False)`, safety-unioned with the input where it does not fully cover it, enclosed gaps filled (2 holes, 29 + 37 km²), then intersected with Nigeria (geoBoundaries ADM0, CC BY 4.0) → **1,302.0 km²**.
3. **Convex hull kept as the pre-stated alternative:** 1,678.5 km² — it adds **376.5 km² (+29%)** over the concave hull. The pre-stated rule selects convex only if convex ≤ 1.25 × concave; the observed ratio is **1.289**, so concave wins. The convex version is saved as `analytical_envelope_convex_ALT_*` for sensitivity.
4. Every land-cover type inside the envelope is included; it is not trimmed to current forest and no lines are drawn between centroids.
5. Labelled `analytical landscape envelope` — **not** `gorilla corridor`, official or confirmed. No assumption that forest inside it is gorilla-occupied.

This reproducibly includes the intervening matrix (envelope minus the four polygons = 151.7 km²) without presupposing where a corridor is.

### Domain B — contextual pressure zone (not yet built)

Planned outward 2, 5 and 10 km sensitivity buffers around Domain A, clipped to Nigeria, reported as analytical buffers. Deferred — it must not delay the main analysis and the primary result will not depend on one arbitrary buffer.

### Reporting strata

Report each year separately for:

- AMWS;
- Afi River Forest Reserve;
- Mbe;
- Okwangwo;
- intervening matrix outside those polygons; and
- full analytical envelope.

This prevents a large protected unit from dominating a single landscape total and distinguishes inside/outside protected status.

## 7. Coordinate reference systems and geometry quality control

- Preserve source exchange data in WGS 84 (`EPSG:4326`) with source/version metadata.
- Use WGS 84 / UTM zone 32N (`EPSG:32632`) for area/distance and the 10 m analytical grid; the entire proposed Nigerian extent lies within UTM 32N.
- Before analysis: check CRS definition, empties, self-intersection, duplicate vertices, multipart/enclave structure, overlaps/gaps, area against source, and raster-grid alignment.
- Never “repair” an official geometry silently. Save original and repaired copies and log the operation.

**QC results (25 November 2026, run by `01_build_working_boundaries.py`):**

- All four polygons: **valid**, non-empty, EPSG:4326; calculated vs. WDPCA-reported area agrees to <0.1%.
- Pairwise topology (EPSG:32632): only **Afi River ∩ Mbe = 38.94 m²** (a negligible sliver, recorded, not edited); all other pairs either touch at zero area or do not intersect; minimum non-zero separation 5.5 km.
- Okwangwo source geometry contains **2 interior rings** (genuine holes in the WDPCA polygon) — preserved as-is and visible as matrix on the map.
- CRNP split by centroid latitude: north 606.9 km², south 2,687.5 km² (recorded in audit JSON).
- Envelope validity: both concave and convex outputs valid, single-part, no holes after filling.
- Full record: `data/external/boundaries/boundary_audit_20261125.json`.

## 8. Study-area map

A map **has been produced**: [`outputs/maps/working_boundaries_and_envelope.png`](../outputs/maps/working_boundaries_and_envelope.png) (also `.pdf`), regenerated by `notebooks/01_build_working_boundaries.py`.

It shows the four working boundaries (colour-coded, labelled with WDPCA site IDs), the intervening matrix inside the envelope, the primary concave envelope and the convex alternative (dashed), the Nigeria outline, a locator inset, scale bar, north arrow and the six pilot sample points. Footnote states source, licence, retrieval date, envelope method and that the envelope is not an official/confirmed corridor.

Deliberately **not** shown: legal/verified vs. provisional symbology (no verified geometry exists yet), historical priority links, and sensitive gorilla-occurrence locations. Roads/settlements/rivers are omitted at this stage because no sourced, dated layer has been assembled for them — adding unsourced context would weaken the map.

## 9. Boundary limitations (superseded gate)

The Stage-1 "boundary decision gate" — which made Stage-2 analysis conditional on CAMM/WCS, CRSFC and NPS legal files — is **withdrawn** (decision D1). It was replaced by the adoption decision in §0.

Remaining boundary limitations, carried into all results:

1. WDPCA geometry is a published **provisional** boundary (2006-era source data for three of four sites; 1990 for CRNP), not verified cadastral truth.
2. Published Okwangwo areas differ materially (608 km² WDPCA-GIS vs 640 km² action plans vs ~1,000 km² NPS profile); the discrepancy is recorded, no area is forced to match.
3. Afi River (310.2 km²) vs. the 380 km² 2007 action-plan figure (which may include AMWS) is unresolved.
4. Mbe's lodged survey map has not been compared to the WDPCA polygon.
5. If official files arrive, they enter as a **sensitivity comparison** against the working set.
