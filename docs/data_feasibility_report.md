# Data feasibility report

**Assessment date:** 22 November 2026
**Revision:** 25 November 2026 — Sentinel-2 readiness pilot run, validation-source access checks completed, environment resolved.

## 1. Finding in brief

Sentinel-2 Level-2A is **available for every year from 2020 through 2024 and is feasible as the primary dataset**:

- the study area sits in four MGRS tiles, all present on every one of the 359 catalogue dates;
- catalogue cloud percentages are very high for most of the year, with useful observations concentrated in November–February;
- **the pilot confirmed real per-pixel availability:** 120 SCL window reads at six representative points gave mean valid fractions of 0.92–1.00 per date and a per-pixel stack of **19.99 valid observations out of 20** at the worked-example point (see [`sentinel2_pilot_report.md`](sentinel2_pilot_report.md));
- **zero clear (≤20% cloud) days fell in April–October in either 2020 or 2024** — the wet season contributes nothing; all usable observations are November–February;
- independent reference data is still the main open item: high-res imagery is reachable but no date-matched, interpretable reference set is confirmed (§5); and
- boundaries are resolved (WDPCA adopted, D1) and the Python environment works (D9).

The evidence supports **five annual maps (2020–2024) with a 2020-vs-2024 endpoint headline**, pending pilot-review sign-off (D7). Endpoint-only remains the documented fallback.

## 2. Sentinel-2 Level-2A product suitability

Level-2A provides atmospherically corrected surface reflectance in 110 × 110 km UTM tiles. Native 10 m bands are B2, B3, B4 and B8; red-edge, B8A and SWIR bands are natively 20 m; the Scene Classification Layer (SCL) is produced at 20 m. Resampling 20 m information to 10 m changes grid spacing but cannot create 10 m spatial detail ([ESA S2 Products](https://sentiwiki.copernicus.eu/web/s2-products); [ESA S2 Processing](https://sentiwiki.copernicus.eu/web/s2-processing)).

Level-2A is appropriate because it supplies surface reflectance, aerosol/water-vapour products and scene classification, and is CEOS analysis-ready at threshold level. It is not analysis-complete: ESA documents residual problems including omitted low cloud/fog, dark-area/cloud-shadow confusion, tile-overlap differences and terrain over-correction in shaded areas ([ESA S2 Products—L2A limitations](https://sentiwiki.copernicus.eu/web/s2-products#S2-Products-L2A-Products-Features)). These issues are directly relevant in humid, rugged Afi/Mbe/Okwangwo terrain.

## 3. Catalogue metadata audit

### 3.1 Query design

The Copernicus Data Space OData `Products` endpoint was queried for:

- collection `SENTINEL-2`;
- names containing `L2A`;
- sensing dates from `2020-01-01` inclusive through `2025-01-01` exclusive; and
- intersection with provisional WGS 84 bbox `[8.5, 5.9, 9.6, 6.8]`.

`Attributes` were expanded to retrieve `cloudCover`, tile, platform, orbit and processing metadata. Pagination retrieved all matching records. The OData query syntax and attribute model are documented by CDSE ([OData documentation](https://documentation.dataspace.copernicus.eu/APIs/OData.html)). The bbox is deliberately broader than the unresolved final study envelope; counts must be rerun after boundary approval.

### 3.2 Spatial coverage

Four tiles intersected the provisional extent in every year:

- `T32NMM`
- `T32NMN`
- `T32NNM`
- `T32NNN`

All are in UTM zone 32N. Every distinct acquisition date in the audit had catalogue products for all four tiles after date/tile deduplication. This establishes spatial catalogue coverage, not cloud-free wall-to-wall coverage.

### 3.3 Annual availability and cloud metadata

| Year | L2A product records | Distinct acquisition dates | Median tile cloud | Product records ≤20% cloud | Dates with all four tiles ≤20% cloud | Processing baselines observed |
|---:|---:|---:|---:|---:|---:|---|
| 2020 | 284 | 71 | 75.68% | 48 (16.9%) | 8 | N05.00 |
| 2021 | 291 | 72 | 78.18% | 34 (11.7%) | 3 | N05.00 |
| 2022 | 296 | 73 | 86.44% | 41 (13.9%) | 6 | N05.10 for 292 records; four N04.00 records on one very cloudy date |
| 2023 | 291 | 72 | 77.34% | 40 (13.7%) | 6 | N05.10 (287); N05.11 (4) |
| 2024 | 304 | 71 | 77.51% | 73 (24.0%) | 11 | N05.10 (160); N05.11 (144); includes 20 later-processed S2C records |

“All four tiles ≤20%” is deliberately stringent but still does not guarantee every study pixel is clear. Conversely, a cloudy 110 km tile can contain clear pixels over the much smaller study area. Product cloud percentage is therefore a screening statistic only.

The collection has roughly 71–73 acquisition dates per year, consistent with the nominal five-day two-satellite revisit described by Copernicus ([CDSE Sentinel-2 collection description](https://documentation.dataspace.copernicus.eu/Data/SentinelMissions/Sentinel2.html)).

### 3.4 Seasonality

Fitz et al. describe the regional dry season as approximately November–March and rainy season as March–November ([Fitz et al., 2022](https://doi.org/10.1016/j.ecolind.2022.108943)). Catalogue metadata show a strong dry-season advantage.

| Year | Nov–Feb median product cloud | Nov–Feb product records ≤20% | Mar–Oct median product cloud | Mar–Oct product records ≤20% |
|---:|---:|---:|---:|---:|
| 2020 | 15.2% | 51.1% | 87.9% | 0.5% |
| 2021 | 41.9% | 28.1% | 88.5% | 2.6% |
| 2022 | 30.2% | 40.6% | 95.8% | 1.0% |
| 2023 | 32.6% | 38.0% | 85.0% | 2.6% |
| 2024 | 7.1% | 67.0% | 93.0% | 1.0% |

Across all five years, December (median 17.1% cloud), January (18.0%) and February (23.6%) were best. April–October had almost no product records at or below 20% tile cloud. January–February alone was weak in 2021–2023 (especially 2022), so a fixed two-month window cannot be assumed sufficient.

### 3.5 Processing-baseline consistency

The queried 2020–2021 archive is reprocessed Collection-1 N05.00, 2022–2023 is predominantly N05.10 and 2024 is N05.10/N05.11. ESA states that Collection-1 was generated to provide consistent historical time series, with harmonized radiometry, updated geometry/DEM and improved L2A processing ([ESA processing baseline table](https://sentiwiki.copernicus.eu/web/s2-processing#S2-Processing-Processing-Baseline)). This substantially reduces—but does not eliminate—baseline inconsistency.

The four N04.00 products are all from 11 September 2022 and have approximately 95–99% tile cloud. They should be excluded from a Collection-1-only primary workflow unless an equivalent reprocessed product is located. Reflectance must always be decoded using metadata quantification and `BOA_ADD_OFFSET`; hard-coded division by 10,000 without offset checks is unsafe across baseline changes ([ESA S2 Products](https://sentiwiki.copernicus.eu/web/s2-products)).

### 3.6 Feasibility interpretation — pilot result (25 November 2026)

The pilot described in [`sentinel2_pilot_report.md`](sentinel2_pilot_report.md) has now been run and answers the questions this section raised:

- **Valid clear observations per pixel:** 20 representative dates × 6 points = 120 SCL window reads; per-pixel valid-observation stack at the worked-example point = **19.99/20** (min 19). Mean per-date valid fraction 0.92–1.00 across all points.
- **Observation dates and seasonality:** 2020 and 2024 each have 19–21 clear all-four-tile days, **all in November–February** (Apr–Oct = 0). Every year of the period shows the same pattern in the catalogue.
- **Persistent gaps/topographic shadow:** not observed at the sample points; two individual cloudy dates (2021-02-28, 2022-02-08) depressed one point temporarily but did not create persistent gaps.
- **Tile balance:** all four tiles present on all 359 catalogue dates; the two tiles containing the sample points (T32NMM, T32NNM) are read successfully on every pilot date.

No year was found with materially poorer coverage, so no window-widening, Sentinel-1 support or endpoint-only reduction is required on availability grounds. The design decision (five annual maps vs endpoints) is D7: **five annual maps, endpoint headline, fallback documented**, pending pilot review. A supporting window extending into late 2019 is not needed and would still require approval because the guide fixes the main period at 2020–2024.

## 4. Recommended acquisition/compositing strategy (after approval only)

1. Query by the approved geometry, not the audit bbox.
2. Use only Collection-1 L2A products at PB ≥05.00 in the primary stack.
3. Do not download every SAFE product. Request only required assets/bands for selected dates via a documented STAC/OData/cloud workflow.
4. Evaluate fixed calendar dry-season and per-pixel percentile/medoid composites; select one rule before inspecting change results.
5. Store clear-observation count, first/last valid date and cloud-gap layers with every annual composite.
6. Use SCL plus an independently documented cloud-probability method and spatial buffers; visually audit fog/cloud edges and terrain shadows.
7. Keep 20 m red-edge/SWIR/SCL provenance and resampling method explicit.
8. Exclude or sensitivity-test S2C late-2024 records so 2024 does not gain an undocumented sensor/observation advantage.

## 5. Reference and validation feasibility

### 5.1 Useful supporting products (access verified 25 Nov 2026)

Access checks were run against each candidate source. Verified working (HTTP 200 on the exact tile/URL needed):

- **ESA WorldCover:** correct S3 layout is `https://esa-worldcover.s3.amazonaws.com/v200/2021/map/ESA_WorldCover_10m_2021_v200_N06E009_Map.tif` (137 MB) and `v100/2020/map/..._2020_v100_N06E009_Map.tif` (149 MB) — **both reachable**. 10 m maps for 2020 and 2021, independently validated globally at 74.4% and 76.7%. The two maps use different algorithms, so ESA explicitly warns that map differences combine method and real change ([WorldCover data page](https://esa-worldcover.org/en/data-access)). Use for sampling/visual comparison, not 2020–2021 change truth. *Sentinel-derived — not independent (D8).*
- **Dynamic World V1:** 10 m per-scene probabilities from 2015 onward, but derived from Sentinel-2 itself (the GEE STAC catalog URL 404s at check time; dynamicworld.app reachable). It cannot be independent validation of a Sentinel model ([Dynamic World documentation](https://developers.google.com/earth-engine/datasets/catalog/GOOGLE_DYNAMICWORLD_V1); [Brown et al., 2022](https://doi.org/10.1038/s41597-022-01307-4)). *Sentinel-derived — not independent.*
- **Hansen GFC v1.12:** annual Landsat gross loss through 2024 at 27.83 m. Direct tile download verified: `https://storage.googleapis.com/earthenginepartners-hansen/GFC-2024-v1.12/Hansen_GFC-2024-v1.12_lossyear_10N_010E.tif` (84.6 MB, HTTP 200) is the correct 10° tile for our AOI. Useful for corroboration/stratification; it maps stand-replacement loss and a generic >5 m canopy baseline, not natural forest land use ([dataset](https://developers.google.com/earth-engine/datasets/catalog/UMD_hansen_global_forest_change_2024_v1_12)). *Landsat-derived — independent sensor, still a model product (D8).*
- **JRC Tropical Moist Forest:** 30 m annual degradation, deforestation and regrowth through 2025; JRC TMF pages reachable. Useful independent Landsat-derived temporal evidence ([JRC TMF](https://forobs.jrc.ec.europa.eu/TMF/)). *Landsat-derived.*
- **JRC Global Forest Cover 2020:** 10 m forest/non-forest with agricultural-tree exclusions, useful for definition comparison; V4's technical report was still pending at the audit date, so a validated/frozen version should be selected deliberately ([JRC GFC2020 V4](https://developers.google.com/earth-engine/datasets/catalog/JRC_GFC2020_V4)). *Sentinel-derived.*
- **Other checks:** Google Earth Engine console reachable (200); OpenStreetMap reachable (200); Esri World Imagery service reachable (200); Maxar open data returns **403** (account required); UMD GLCF host **unreachable** (connection refused).

None of the derived products is local ground truth. Using any of them for training and then for “independent” validation would inflate apparent performance.

### 5.2 Independent reference options

The preferred validation hierarchy is:

1. contemporaneous high-resolution imagery with recorded provider/acquisition date and two-person interpretation;
2. date-matched field/forest data from WCS/CAMM/CRSFC/NPS under data-sharing and sensitivity rules;
3. stable, unambiguous samples corroborated by multiple independent products; and
4. uncertain samples retained as `unknown` rather than forced into a class.

**Status (D8):** Esri World Imagery and Google Earth are technically reachable for manual interpretation (dates/resolutions must be recorded per sample); Maxar open data needs an account; PlanetScope/NICFI access/licence not confirmed; **no field data has been confirmed from any partner**. Independent reference therefore remains the **main open gate** — until it is secured, the endpoint stays **woody cover** (§5.3) and no accuracy figure is promised anywhere.

### 5.3 Forest-definition feasibility

Sentinel-2 can map spectral/structural cover, but distinguishing natural forest from cocoa/oil-palm/agroforestry may be difficult. Before classification, the project must choose one of two honest endpoints:

- **natural-forest/other land cover**, only if reference data support agricultural-tree separation; or
- **woody/tree cover**, explicitly labelled as such if they do not.

The project must not call a generic “trees” class gorilla habitat.

## 6. Supporting terrain and pressure data

- Copernicus DEM GLO-30 is globally available and suitable for slope, illumination and terrain-shadow context, but is a DSM containing vegetation/buildings and largely dates from 2011–2015 ([Copernicus DEM](https://dataspace.copernicus.eu/explore-data/data-collections/copernicus-contributing-missions/collections-description/COP-DEM)).
- OpenStreetMap can supply roads/tracks/settlements under ODbL, but rural completeness and construction dates are unknown ([OSM licence](https://www.openstreetmap.org/copyright)).
- WDPCA supplies usable provisional polygons but has old source provenance and non-redistribution terms; official survey/gazette files remain preferable ([boundary report](study_area_and_boundary_report.md)).
- Sentinel-1 GRD is a possible cloud-independent sensitivity input, not a direct forest truth; rugged-terrain layover/shadow and speckle add complexity.

## 7. Local Python environment audit — RESOLVED

**Update 25 November 2026:** the Windows Application Control DLL block reported on 22 November **no longer reproduces**. The root venv now passes all import, CRS-transform and raster read/write smoke tests; both Stage-2 notebooks run end-to-end. No security setting was changed, no packages were reinstalled, no new environment was created. Root cause was transient Mark-of-the-Web on unsigned `.pyd` files under enforced Smart App Control, not a package incompatibility.

| Component | Installed metadata | Import test on 25 Nov 2026 |
|---|---|---|
| `numpy`, `pandas`, `shapely`, `xarray`, `scikit-learn`, `scipy`, `folium` | Present | Successful |
| `pyproj 3.8.0` | Present | **OK** (CRS transform verified) |
| `rasterio 1.5.2` | Present | **OK** (GeoTIFF round-trip verified; GDAL 3.12.2) |
| `rioxarray 0.23.0` | Present | **OK** |
| `geopandas 1.2.0` | Present | **OK** (`to_crs` area check verified) |
| `pystac-client`, `planetary_computer`, `fiona`, `scikit-image`, `networkx`, `pylandstats` | Not installed | Not needed for the current stage — the pilot uses plain `requests` against Planetary Computer (D4); add/pin deliberately only when a method requires them |

Full diagnostics, smoke-test results and recurrence guidance: [`environment_setup_report.md`](environment_setup_report.md).

## 8. Risks and mitigations

| Risk | Consequence | Required mitigation |
|---|---|---|
| Persistent cloud/fog | Unequal annual observations and false change | Per-pixel observation audit; fixed seasonal rule; cloud-probability + SCL; gap/uncertainty maps; endpoint fallback. |
| Rugged terrain/shadows | Forest/non-forest confusion and reflectance artefacts | DEM/illumination predictors; shadow audit; optional topographic-correction sensitivity; exclude irrecoverable pixels. |
| Tree crops vs forest | Inflated natural-forest/connectivity estimates | Explicit land-use forest definition; high-resolution/field reference; otherwise rename endpoint “woody cover”. |
| Same-source reference products | Optimistic validation | Use WorldCover/Dynamic World only for stratification; independently interpret validation samples. |
| Small annual change vs classification error | Spurious annual trends and fragmentation | Area-adjusted uncertainty; change validation; temporal confirmation; suppress unsupported annual estimates. |
| Four-tile seams | Edge artefacts and unequal atmosphere/cloud classification | One target grid; overlap handling; seam QC; common compositing and no-data rules. Pilot found all four tiles present on all 359 dates — residual risk is radiometric, not coverage. |
| Boundary disagreement | Non-comparable zonal results | WDPCA adopted as working boundaries with recorded provenance and QC (D1); official files, if obtained, become a sensitivity comparison; retain source versions. |
| Venv DLL blocking (recurrence) | Processing cannot run reproducibly | Resolved 25 Nov (D9); if it recurs, follow `environment_setup_report.md` §6 — do not weaken Windows security. |
| Processing-baseline drift (N0400→N0500→N0510/N0511) | Radiometric discontinuity across years | Collection-1 only (PB ≥05.00); metadata `QUANTIFICATION_VALUE` + `BOA_ADD_OFFSET`; exclude 4× N0400 records; sensitivity-test S2C late-2024 records. |

## 9. Feasibility conclusion

**Sentinel-2 L2A is suitable for 2020–2024 and the readiness pilot has passed.** Catalogue coverage is complete, the dry-season window yields ~20 valid observations per pixel at representative points, and no year has materially poorer availability. Boundaries and environment are resolved.

Remaining conditions before full processing:

1. **pilot-review sign-off** on five annual maps vs endpoint-only (D7) and pre-registration of the seasonal window (D6);
2. **forest-definition gate** — approve class definitions/canopy threshold before labelling (D10);
3. **independent reference access** — confirm date-matched high-res interpretation or field data (D8); until then the endpoint is *woody cover* and no accuracy figure is promised; and
4. **final cloud ensemble** — SCL + cloud-probability + shadow buffers before full compositing (D5).

Recommended order after sign-off: forest definition → cloud ensemble → acquisition manifest → annual compositing → classification → validation.
