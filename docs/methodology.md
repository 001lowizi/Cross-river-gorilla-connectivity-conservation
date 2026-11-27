# Recommended methodology

**Status:** Stage-1 methodology, revised 25 November 2026 after the boundary decision, environment resolution and Sentinel-2 pilot (decisions D1–D10 in [`research_decision_log.md`](research_decision_log.md)).
**Current gate:** do not begin the full five-year classification until the pilot results are reviewed and the seasonal window / forest definition are pre-registered.

## 1. Research design (simplified)

### 1.1 Central question

> **What changes in forest cover and forest structural connectivity can be observed across the Nigerian Cross River gorilla landscape between 2020 and 2024?**

The study area is the three principal conservation localities (Afi Mountain, Afi River, Mbe, Okwangwo) **and the intervening landscape** inside the analytical envelope.

This is intentionally narrower than “gorilla habitat connectivity”. Sentinel-2 can measure land-cover structure; it cannot establish gorilla occupancy, movement, gene flow or population change. Scale-dependent habitat selection and human pressure mean tree cover alone is not species habitat ([Sawyer & Brashares, 2013](https://doi.org/10.1111/ddi.12046); [Imong et al., 2014](https://doi.org/10.1002/ajp.22287)).

### 1.2 Three measurable things (the whole project)

1. **Forest/woody-cover condition and change 2020–2024** — what was mapped, where, and how it changed.
2. **Forest fragmentation and patch configuration** — how the remaining forest is arranged.
3. **Structural connections between forest patches and conservation localities** — whether patches are close enough to form a connected arrangement.

Everything else in this document serves these three. Two distinctions are binding:

- **Structural connectivity** is measurable from the mapped arrangement of forest patches — this is what the project reports.
- **Potential functional connectivity** (resistance/least-cost) is *optional* and must not delay the main study; **actual gorilla movement** is never claimed from satellite imagery — it requires field observations, telemetry or genetics.

The project does **not** expand into habitat-suitability modelling, population estimation or a gorilla ecology study.

### 1.3 Supporting analyses (not additional aims)

- Sensitivity of metrics to grain/MMU/threshold — quality control for aim 2, reported as sensitivity, not a research question.
- Spatial association of change with roads/settlements/protection — descriptive context for aims 1–2, reported as *association*, never causation.

### 1.4 Hypothesis operationalisation

| Hypothesis | Testable measurement | Interpretation limit |
|---|---|---|
| H1: forest extent changed | Area-adjusted forest estimates and 95% confidence intervals by year/stratum; validated endpoint transition estimates | Do not say “significant” unless the stated interval/test supports it. |
| H2: fragmentation increased in some areas | Pre-selected fragmentation metrics with bootstrap/map-error and grain/MMU sensitivity | A metric change caused by classification speckle is not ecological fragmentation. |
| H3: edges/loss are associated with human pressure | Spatially blocked/matched comparison or model using distance to roads/settlements/agriculture, protection and slope | Association is not attribution; OSM is incomplete and roads may post-date change. |
| H4: intervening patches have structural importance | Patch-graph node-removal/bridge analysis across multiple distance thresholds | “Structural stepping-stone candidate”, not occupied or functional gorilla corridor. |

## 2. Pre-analysis decision gates (status, 25 November 2026)

1. **Boundary gate — RESOLVED (D1).** The four WDPCA polygons are adopted as working boundaries; provenance in `boundary_source_register.csv`, QC in `boundary_audit_20261125.json`, map in `outputs/maps/working_boundaries_and_envelope.png`. Official files, if they arrive, become a sensitivity comparison.
2. **2018-report gate — OPEN (low priority).** Formally request the Okeke (2013) report, 2018 update and maps; record response/access conditions. Does not block the main study.
3. **Reference-data gate — PARTIALLY RESOLVED (D8).** Access checks done: WorldCover/Hansen/JRC/GEE/OSM/Esri reachable, Maxar needs an account, no field data confirmed. Independent reference (date-matched high-res interpretation) still unconfirmed — until it is, the endpoint is **woody cover**, not natural forest.
4. **Cloud/pilot gate — PILOT COMPLETE, PENDING REVIEW.** The pilot ran (`sentinel2_pilot_report.md`): 120 real SCL reads, per-pixel counts ~20/20 in the dry-season window, zero clear Apr–Oct days in 2020 and 2024. **Recommendation: five annual maps with 2020-vs-2024 endpoint headline** (fallback: endpoint-only). Sign-off on this recommendation + pre-registration of the seasonal window is required before full processing.
5. **Environment gate — RESOLVED.** Root venv imports/CRS/raster smoke tests pass; no rebuild, no security changes (`environment_setup_report.md`).
6. **Forest-definition gate — OPEN.** Approve class definitions and canopy threshold before labelling or viewing change totals. This is the next gate after pilot sign-off.

## 3. Study area and stratification

Follow [`study_area_and_boundary_report.md`](study_area_and_boundary_report.md) — **already implemented** by `notebooks/01_build_working_boundaries.py`:

- original WDPCA geometries preserved unmodified with provenance (`data/external/boundaries/`, git-ignored);
- **analytical landscape envelope built** (concave hull primary, 1,302.0 km², Nigeria-clipped) enclosing AMWS, Afi River, Mbe and the Okwangwo polygon plus the intervening landscape; convex alternative (1,678.5 km²) kept for sensitivity; never called an official/confirmed corridor;
- report AMWS, Afi River, Mbe, Okwangwo, intervening matrix and full landscape separately; and
- use 2/5/10 km external context buffers only as sensitivity zones (not yet built; optional).

Store/exchange vectors in WGS 84 (`EPSG:4326`). Use WGS 84 / UTM zone 32N (`EPSG:32632`) for all area, distance, patch and raster-grid calculations. Define one 10 m snap grid and align every annual raster to identical origin, extent, dimensions, CRS, nodata and pixel interpretation.

## 4. Forest definition and class hierarchy

### 4.1 Conceptual definition

Adopt an explicit land-cover/land-use definition informed by FAO-style criteria: minimum 0.5 ha, potential tree height >5 m and an approved canopy threshold, excluding land predominantly under agriculture or urban use. The canopy threshold must be selected and justified before labelling; Fitz et al. used >60%, while JRC's EUDR-oriented map uses >10% with land-use exclusions ([Fitz et al., 2022](https://doi.org/10.1016/j.ecolind.2022.108943); [JRC GFC2020](https://developers.google.com/earth-engine/datasets/catalog/JRC_GFC2020_V4)). These definitions answer different questions.

### 4.2 Operational classes

Attempt the following hierarchy only if reference data support it:

1. natural/closed forest;
2. disturbed/secondary open forest;
3. tree crop/agroforestry/plantation;
4. cropland/shrub/grass;
5. built/bare;
6. water; and
7. cloud/shadow/no-observation (mask, never a land-cover class).

For the primary connectivity analysis, combine only approved natural-forest classes. If tree crops cannot be separated reliably, collapse to a binary **woody/tree-cover** endpoint and change all claims/titles accordingly. Do not silently call it natural forest or gorilla habitat.

## 5. Sentinel-2 metadata, acquisition and preprocessing

### 5.1 Acquisition manifest

The pilot (and, unless credentials appear, the main study) reads pixels via **Planetary Computer STAC + SAS-signed COG range reads** (decision D4 — no CDSE credentials exist in this environment); the CDSE OData catalogue audit (1,466 records) is reused, not re-searched. Write an immutable manifest containing product ID, platform, sensing/processing date, tile, orbit, processing baseline, cloud metadata, asset URLs, checksums and licence/citation. Use Collection-1 Level-2A at processing baseline ≥05.00; exclude the isolated N04.00 acquisition unless no harmonized equivalent exists ([ESA Collection-1](https://sentiwiki.copernicus.eu/web/s2-processing#S2-Processing-Processing-Baseline)).

Do not download all scenes. Read/download only required bands and QA assets for pre-screened dates using OData/STAC/cloud-optimized access. Keep raw assets immutable and outside Git.

### 5.2 Reflectance handling

- Apply `QUANTIFICATION_VALUE` and band-specific `BOA_ADD_OFFSET` from product metadata; never assume all products are simple DN/10,000.
- Use B2, B3, B4 and B8 at native 10 m.
- Use B5, B6, B7, B8A, B11 and B12 at native 20 m and resample once to the 10 m target grid with a documented continuous-data method (e.g. bilinear). State explicitly that this adds no spatial information.
- Resample categorical SCL/QA with nearest-neighbour only.
- Mask nodata, defective and saturated pixels before multispectral calculations.

### 5.3 Cloud, shadow, fog and terrain QA

Use an ensemble mask rather than SCL alone:

1. SCL cloud/cirrus/cloud-shadow classes;
2. a documented cloud-probability layer (e.g. s2cloudless) and threshold chosen from visual QA, not copied blindly;
3. projected cloud-shadow candidates and morphological buffers at physically stated distances; and
4. terrain illumination/shadow diagnostics from the DEM.

ESA warns that SCL can omit low cloud/fog and misclassify dark areas and that terrain correction can over-correct shaded slopes ([ESA L2A features](https://sentiwiki.copernicus.eu/web/s2-products#S2-Products-L2A-Products-Features)). Visually audit stratified samples across tiles, elevations, seasons and land covers. Save masks and valid-observation counts as outputs.

### 5.4 Seasonal composite selection

Evaluate—without examining change results—fixed candidate windows based on valid observations:

- calendar-year dry-season observations (principally Nov–Feb within each calendar year);
- a narrower December–February rule; and
- an annual per-pixel medoid/robust percentile approach with phenology diagnostics.

Select and pre-register one primary rule based on coverage balance and ecological comparability. Use median/medoid and selected percentiles rather than “best single scene”. Save per-pixel count, median absolute deviation, date range and missingness. If a rolling dry season would require 2019 support for the 2020 condition, request explicit approval and keep the study outcomes labelled 2020–2024.

### 5.5 Candidate predictors

- surface reflectance bands;
- NDVI and EVI as descriptive predictors, not deforestation evidence;
- NBR/NDMI and red-edge/SWIR indices for canopy moisture/disturbance;
- multi-date percentiles/range to distinguish stable forest from seasonal crops;
- elevation, slope and illumination; and
- optional Sentinel-1 features only if the cloud pilot requires them and terrain artefacts can be controlled.

Remove redundant predictors or constrain them based on permutation importance/stability, not visual preference. Preserve the same predictor definition across years.

## 6. Reference sampling and interpretation

### 6.1 Separate three datasets

Maintain non-overlapping:

- **training** samples;
- **model-selection/spatial cross-validation** blocks; and
- **final independent validation** samples.

WorldCover and Dynamic World may stratify candidate sampling but must not supply both training labels and independent truth because they are Sentinel-derived. Avoid random pixel splitting, which leaks spatial autocorrelation and inflates accuracy; use spatially separated groups/blocks ([Roberts et al., 2017](https://doi.org/10.1111/ecog.02881)).

### 6.2 Reference interpretation protocol

For each sample record:

- reference image provider, date, nominal resolution and licence;
- interpreter label and confidence;
- evidence from at least two dates where change is claimed;
- distance from class boundary and mixed-pixel flag;
- whether field evidence exists; and
- disagreement resolution by a second interpreter.

Retain `uncertain` rather than forcing ambiguous cocoa/agroforest/cloud pixels. Mask precise gorilla locations and comply with partner data agreements.

### 6.3 Sample design

Use stratified probability sampling across expected forest/nonforest and rare change strata, spatial zones and years. Determine sample size from desired class-specific standard errors and expected rare-change prevalence rather than a cosmetic fixed total. Oversample rare loss/gain for accuracy, then apply inclusion weights in area estimation.

## 7. Classification design

### 7.1 Primary model

Random Forest is a suitable baseline for non-linear multispectral classification and works with mixed predictors, but it is not automatically superior ([Belgiu & Drăguţ, 2016](https://doi.org/10.1016/j.isprsjprs.2016.01.011)). Compare it with one simpler benchmark (e.g. regularized logistic/gradient model for binary forest) using the same spatial folds.

Use one harmonized multi-year model where possible:

- pooled, balanced training across all years;
- year/tile held-out diagnostics to test temporal/geographic transfer;
- nested spatial cross-validation for hyperparameters; and
- class probabilities plus an `uncertain` threshold.

Training five unrelated yearly models risks making model differences look like forest change. If year-specific calibration is needed, document it and validate every year independently.

### 7.2 Post-processing

- Do not use an arbitrary majority filter before validation.
- Apply the pre-registered minimum mapping unit only after pixel prediction and report unfiltered/filtered sensitivity.
- Use temporal evidence to flag implausible one-year reversals, but do not erase genuine short disturbances without reference review.
- Preserve probability and uncertainty layers, not only hard classes.

## 8. Accuracy, area and uncertainty

For each year report:

- weighted confusion matrix;
- overall accuracy;
- class producer's and user's accuracy;
- precision, recall and F1 where useful;
- sample counts and 95% confidence intervals; and
- spatial/block variation.

Map pixel counts are biased when classification errors are unequal. Estimate class areas and confidence intervals using the probability sample/error matrix following good-practice area-estimation principles ([Olofsson et al., 2014](https://doi.org/10.1016/j.rse.2014.02.015)).

Validate **change separately** with strata for persistent forest, persistent nonforest, loss and gain. Report omission/commission of loss and gain and area-adjusted transition estimates. If a rare-change class cannot be validated, do not publish a precise annual rate.

Propagate uncertainty to fragmentation/connectivity using at least one of:

- bootstrap resampling of the validation/error matrix and stochastic map realizations;
- probability-threshold ensembles; and
- high/central/low forest scenarios consistent with class uncertainty.

Report distributions/intervals of metrics rather than treating one hard map as error-free.

## 9. Change analysis

### 9.1 Primary outputs

- annual area-adjusted forest/woody-cover condition (if supported);
- robust 2020–2024 persistent forest, persistent nonforest, loss and gain;
- annual transition maps only where validated;
- transition matrix with confidence intervals; and
- gross loss, gross gain and net change kept separate.

### 9.2 Temporal confirmation

A loss/gain candidate should be supported by multiple clear observations before and after the transition, not a single annual composite pixel. Record confirmation count and first/last clear dates. The 2024 endpoint should be confirmed with multiple 2024 observations; do not extend the main period or use 2025 outcomes without approval.

Never infer deforestation solely from NDVI decline. NDVI/EVI may support interpretation, but forest change requires the validated class/change protocol.

## 10. Fragmentation analysis

### 10.1 Pre-selected metrics

Use a small, non-redundant set tied to the questions:

1. forest proportion/total area;
2. patch count and density;
3. patch-area distribution (median, quantiles and mean—not mean alone);
4. Largest Patch Index;
5. total edge/edge density;
6. core forest area under multiple edge depths; and
7. Euclidean nearest-neighbour edge distance.

Do not interpret Landscape Division Index alone as species isolation; Fitz et al.'s result demonstrates how one metric may stay stable while patch/edge structure changes ([Fitz et al., 2022](https://doi.org/10.1016/j.ecolind.2022.108943)).

### 10.2 Required sensitivity grid

Calculate the metric set for:

- raster grain: 10, 20 and 30 m;
- minimum patch: 0.5, 1 and 5 ha;
- patch neighbourhood: 8-neighbour primary, 4-neighbour sensitivity; and
- core edge depth: 100, 250 and 500 m (analytical scenarios, not asserted gorilla thresholds).

Report which findings are invariant. Edge density is especially grain-sensitive; a metric that changes direction under reasonable settings is not a robust conservation conclusion.

Validate custom calculations on synthetic rasters with known patch area/perimeter/core and compare a subset with a recognized implementation (e.g. FRAGSTATS/pylandstats) before landscape use.

## 11. Structural connectivity analysis

### 11.1 Patch graph

Build a graph for each validated year/scenario:

- nodes = forest patches above the selected MMU;
- node attributes = area, core area, protection/intervening stratum and uncertainty;
- edges = edge-to-edge gaps below transparent threshold scenarios (0.5, 1, 2 and 5 km); and
- core localities = sets of intersecting forest patches inside verified AMWS/Mbe/Okwangwo polygons—not straight centroid points.

Report:

- number/area of connected components;
- whether core-locality patch sets share a component;
- degree and betweenness (with caution for threshold dependence);
- component forest/core area;
- shortest structural gap chains; and
- node-removal change in component area/connectivity to identify robust bridge/stepping-stone candidates.

Probability of Connectivity or Integral Index of Connectivity may be added as **scenario metrics** only if the dispersal-distance function is stated and varied; otherwise they create false biological precision. Connectivity metrics are numerous and context dependent ([Rayfield et al., 2011](https://doi.org/10.1111/j.1523-1739.2010.01449.x); [Saura & Pascual-Hortal, 2007](https://doi.org/10.1007/s10980-006-0013-z)).

### 11.2 Forest-continuity morphology

Complement the graph with binary forest continuity/core/edge/bridge morphology. This describes map structure and can identify narrow forest connectors, but labels such as `bridge` are morphological—not evidence of animal use.

### 11.3 Optional resistance scenarios

Least-cost or circuit analysis is **not the primary novelty**. If included:

- derive resistance ranks from relevant Cross River gorilla/human-pressure literature, including Bergl et al. and Imong et al.;
- present at least three plausible resistance sets;
- separate land-cover resistance from human-pressure scenarios;
- use broad cost corridors/current-density surfaces rather than only one-pixel paths;
- test road, settlement and river assumptions; and
- label outputs `modelled potential permeability under assumptions`.

Resistance assignment is often expert-dependent and must be sensitivity-tested ([Zeller et al., 2012](https://doi.org/10.1016/j.landurbplan.2012.09.008)). No scenario may be called a confirmed gorilla corridor.

## 12. Roads, settlements and agricultural edges

Create timestamped OSM/context layers and audit completeness against available imagery. Analyse association using distance bands and/or a spatial model with:

- response: validated loss/change candidate or edge exposure;
- predictors: pre-change road/settlement/agriculture distance, slope/elevation, baseline edge distance and protection stratum;
- spatial blocks or clustered uncertainty; and
- matched/permutation sensitivity where feasible.

Use only infrastructure known to exist by the relevant time where temporal attribution is discussed. Report “spatial association”, not “driver” or “caused by”, unless independent temporal/social evidence supports causation.

## 13. Comparison with prior work

Create explicit comparison tables, not direct subtraction of incompatible estimates:

- Bergl 2003 and Imong 1987/2000/2010: compare qualitative link status and historical location, recognizing different extents/resolutions/classes.
- Okeke 2013/2018: compare only after obtaining methods/maps; otherwise quote secondary rates as non-comparable.
- Fitz 2000/2015/2020: reproduce Okwangwo strata/metrics at 30 m and 0.5 ha as a sensitivity bridge before comparing direction.
- Yager/Adendem: acknowledge overlap but do not calibrate against internally inconsistent totals.

## 14. Reproducibility and quality control

- Centralize all approved parameters in `config/project_config.yaml`.
- Record query manifests, source URLs, product IDs, checksums, licences and processing baseline.
- Separate immutable raw, interim and final data.
- Use reusable modules under `src/cross_river_gorilla/`; notebooks orchestrate and explain rather than duplicate code.
- Set deterministic seeds and record library versions/environment lock.
- Unit-test geometry, raster alignment, class-area, transition, patch/core/edge and graph calculations on small fixtures.
- Save machine-readable metadata beside every output: inputs, code commit, parameters, CRS, resolution, nodata and timestamp.
- Do not commit raw imagery, sensitive occurrence data or redistributable WDPCA geometry to Git.
- Release code and synthetic/test fixtures; publish third-party data acquisition instructions and source identifiers rather than relicensing data.

## 15. Decision rules for honest reporting

| Condition | Required response |
|---|---|
| Natural forest cannot be separated from tree crops | Rename primary endpoint to woody/tree cover; remove gorilla-habitat claims. |
| A year has insufficient clear observations | Mark gaps; do not interpolate a categorical annual map; move to endpoint/longer-window design with approval. |
| Change is smaller than uncertainty | Report “not distinguishable from mapping uncertainty”; do not assert a trend. |
| Metric direction depends on grain/MMU/threshold | Report sensitivity and no robust directional conclusion. |
| Official boundary unavailable | Use versioned provisional WDPCA boundary plus boundary sensitivity and explicit limitation. |
| Resistance results vary strongly | Present scenarios; do not select the most visually compelling corridor. |
| Reference validation cannot be independent | Reconsider publication claims or acquire new reference evidence before proceeding. |

## 16. Minimum viable and enhanced designs

### Primary design (recommended after pilot review, D7)

- adopted Nigerian working landscape (4 WDPCA polygons + concave envelope);
- **five annual 2020–2024 dry-season composites**, with the 2020-vs-2024 endpoint comparison as the headline change statement;
- binary validated forest/woody cover with area-adjusted uncertainty;
- validated 2020–2024 persistence/loss/gain transition;
- fragmentation sensitivity (grain/MMU/edge depth); and
- threshold-based structural patch graph.

### Fallback (only if pilot review finds a year inadequate)

- endpoint-only: consistent 2020 and 2024 composites plus annual condition diagnostics.

### Enhanced additions (only if data support it — must not delay the study)

- natural forest separated from tree crops;
- field/high-resolution validation across all years;
- optional Sentinel-1 predictors;
- resistance/current-flow sensitivity linked to documented ecological assumptions; and
- spatial association analysis of pressure variables.

The enhanced design must not be pursued merely to make the project look complex. Scientific defensibility takes priority.
