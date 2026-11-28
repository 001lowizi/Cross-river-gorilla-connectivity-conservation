# Reference and validation data assessment (Stage 3, Task D)

**Project:** Recent Forest-Cover Dynamics and Forest Structural Connectivity across the Nigerian Cross River Gorilla Landscape, 2020–2024
**Date:** 25 November 2026
**Companion outputs:** the original Task D run was unavailable. The reconstructed `notebooks/04_reference_data_check.py` produced new [window statistics](../outputs/reference/reference_window_stats_retained_20261127.csv), [source provenance](../outputs/reference/reference_summary_retained_20261127.json) and [Figure 5](../outputs/figures/stage3_retained_20261127/fig5_reference_data_comparison.png) on 27 November 2026 using the checked archived reflectance preview.
**Governing decisions:** D8 (derived vs independent reference), D10.5 (reference access still open).

---

## 0. Rules this assessment follows

1. **No derived product in this document is treated as ground truth.** ESA WorldCover and Dynamic World are Sentinel-derived; Hansen and the core 30 m JRC TMF trajectories are Landsat-derived model products. JRC commodity subtypes contain ancillary/visually delineated inputs, and its 10 m hybrid uses Sentinel-2. Agreement between products or with our maps is **not** accuracy.
2. **Dynamic World is derived from Sentinel-2** and can never independently validate a Sentinel-2-based map.
3. **Hansen is a useful independent-sensor comparison** (Landsat) but maps generic canopy cover and stand-replacement loss, not "natural forest" land use.
4. **A reference product's published accuracy (e.g., WorldCover's global 74.4 %/76.7 %) is its own accuracy on its own class scheme**, not ours, and not transferable to our classes or region.
5. Distinguish documentation/page access, raster-header access, actual cropped raster reads, displayed source imagery and independently interpreted reference labels. Success in one category does not establish the next. Source checks do not create labels.

---

## 1. Source-by-source assessment

### 1.1 ESA WorldCover 2020 (v100) and 2021 (v200)

| Field | Record |
|---|---|
| URL / spatial coverage | [ESA WorldCover data access](https://esa-worldcover.org/en/data-access), COGs in `v100/2020/map/` and `v200/2021/map/`. Both `N06E006` and `N06E009` are required across longitude 9° E; these are **3° × 3° tiles**. |
| Coverage / dates | Global, map years 2020 and 2021 only — **no 2022–2024 maps** |
| Classes | 11 classes (10 Tree cover, 20 Shrubland, 30 Grassland, 40 Cropland, 50 Built-up, 60 Bare/sparse, 70 Snow/ice, 80 Permanent water, 90 Herbaceous wetland, 95 Mangroves, 100 Moss/lichen). **One "Tree cover" class: no natural-forest vs plantation/agroforestry distinction, no age/structure information** |
| Resolution / CRS | Nominal 10 m; check the native geographic grid at read time and record the display grid separately. |
| Independent of Sentinel-2? | **No.** Produced from Sentinel-1/2 (and other) inputs |
| Access status | Bounded raster reads succeeded for both tiles in both releases. The source record lists which pilot windows intersect each tile. No-data code 0 was excluded from class counts. |
| Limitations | Two map years use different algorithms — ESA states v100→v200 differences combine method change and real change, so **2020-vs-2021 differences must not be read as land-cover change**; global (not local) accuracy; class definitions differ from any forest definition we may adopt |
| Usable for | **Sampling stratification and visual comparison only** (D8). Not training truth for our scheme, not validation truth, not change truth |

### 1.2 Google Dynamic World V1

| Field | Record |
|---|---|
| What / coverage / dates / classes | Global 10 m per-scene product from Sentinel-2 L1C, June 2015 onward (including the study period); water, trees, grass, flooded vegetation, crops, shrub/scrub, built, bare, snow/ice probabilities and top label. |
| Independent of Sentinel-2? | **No — it is a Sentinel-2 product.** It cannot validate any Sentinel-2-derived map, at any confidence level |
| Access status | The Stage-2 catalogue URL's 404 was an endpoint failure, not absence of the dataset. The [official dataset documentation](https://developers.google.com/earth-engine/datasets/catalog/GOOGLE_DYNAMICWORLD_V1) is readable. No project pixels were acquired and no GEE account/export is assumed. |
| Limitations / usable role | Same-sensor dependence, scene filtering and crop/tree ambiguity; could support candidate stratification/probability context. It adds no independent validation evidence, so no extra Dynamic World acquisition is needed here. |

### 1.3 Hansen Global Forest Change v1.12 (UMD)

| Field | Record |
|---|---|
| URLs / spatial coverage | Provider COGs `Hansen_GFC-2024-v1.12_{lossyear,treecover2000,datamask}_10N_000E.tif`, spanning 0–10° E and 0–10° N. The previously tested **`10N_010E` tile lies east of the project**, so its HTTP success was not in-area data access. |
| Coverage / dates | Landsat-derived; tree cover baseline 2000, annual gross loss to **2024** — covers the whole study period |
| Classes / info | Downloadable `lossyear`: **0 = no recorded loss**, 1–24 = detected stand-replacement loss in 2001–2024; `treecover2000`: 0–100% canopy closure for vegetation taller than 5 m **in 2000**; `datamask`: 0 missing, 1 land, 2 permanent water. Preserve valid zeros. |
| Resolution / CRS | Native 0.00025° in EPSG:4326 (nominal 27.83 m). The canopy, loss-year and datamask grids matched for all three checked windows (§2). |
| Independent of Sentinel-2? | **Independent sensor (Landsat)** for this product, but still a model product. There is no justified blanket built-in 30% canopy threshold for the `treecover2000` percentage band. |
| Limitations | Generic canopy and stand-replacement loss, not natural-forest land use or all degradation; tree crops are not separately identified. `treecover2000` is not 2020/2024 forest truth; gain ends in 2012. Geographic native spacing and ~27.83 m nominal resolution must not be mistaken for new 10 m observations after display resampling. Freeze v1.12 for this study-end comparison although v1.13 now exists. |
| Usable for | **Independent-sensor corroboration and stratification** (e.g., "where did canopy-loss pixels fall?"). Not ground truth for natural forest, not our change truth (D8) |

### 1.4 JRC Tropical Moist Forest (TMF) products

| Field | Record |
|---|---|
| What / coverage | Pan-tropical moist-forest trajectories: 30 m Landsat-derived degradation, deforestation, regrowth and annual cover. Current files cover monitoring through 2025; the `N10_E0` 10° tile intersects the project. |
| Direct access | The [JRC data page](https://forobs.jrc.ec.europa.eu/TMF/data) documents public 10° GeoTIFF downloads. Stage 3 established header access only. The [Stage-4 audit](high_resolution_reference_imagery_audit.md#jrc-tropical-moist-forest-tmf) later decoded bounded windows from both the 2020 and 2024 AnnualChanges COGs for tile `N10_E0` through the public Epoch mirror. |
| Potential relevant classes | Annual cover/change trajectories plus **commodity conversion subtypes 81–86**. JRC documents plantation delineation in Nigeria using external planted-tree/oil-palm maps and high-resolution visual interpretation. Some non-commodity timber plantations were reclassified to other-cover/afforestation classes 91–93; 81–86 are **not an exhaustive inventory of all woody agriculture/plantations**. Do not claim the product has no plantation information. |
| Independence | Core 30 m trajectories use Landsat, an independent sensor. Commodity/mangrove/other subtype inputs are not wholly Landsat-only and require provenance assessment; some external products use Sentinel information. The separate **10 m hybrid explicitly uses Sentinel-2** and cannot be an independent Sentinel-2 validation source. |
| Temporal/version limits | Filename release must be frozen. Current 1982–2025 trajectories use observations beyond the project's 2024 end and can retrospectively revise recent events; they are retrospective comparisons, not contemporaneous 2024 labels. The official update notes explicitly mention **2024–2025 high-resolution interpretation** for new plantations. Some supporting metadata still describe v2024 rather than v2025. JRC states that “undisturbed” is not proof of never-cut/primary forest. Commodity presence/absence is not a complete, date-matched local land-use inventory. |
| Usable for / terms | Conditional comparison and sampling/adjudication candidates once pixels and release metadata are obtained. **Not independent reference observations or accuracy truth.** JRC provides the data free of charge without restriction of use, with acknowledgement/article citation and map attribution `Source: EC JRC`; confirm the terms for any ancillary content separately. |

### 1.5 JRC Global Forest Cover 2020 (GFC2020)

Sentinel-derived (excluded from independent validation by the same rule as WorldCover); V4 technical report was still pending at the Stage-2 audit, so no frozen version was selected. **Usable for:** definition-sensitivity comparison only, if a frozen version is deliberately chosen later. Not needed for the next stage.

### 1.6 High-resolution imagery (visual interpretation)

| Source | Status | Notes |
|---|---|---|
| **Esri World Imagery and Wayback** | The [capture-date check](#16a-endpoint-imagery-access-check-27-november-2026) returned images acquired in **2006–2016** at the checked pilot points. | None of the returned captures matches Jan–Feb 2020 or Jan–Feb 2024. Map publication dates indicate the version of the mosaic. |
| Esri context export | A bounded 800×800 UTM export was planned. No export evidence survives in this copy. Record returned CRS, extent, dimensions and checksum if repeated; keep the imagery local under the provider's terms. | Over 5.12 km, display spacing is about **6.4 m**, not the quoted 0.5 m native source detail. Public endpoint access does not grant open-image redistribution or establish permitted label-dataset publication. |
| Google Earth historical imagery | Potential manual option; **2020/2024 in-area historical imagery has not been verified or interpreted**. | Record underlying sensor/provider, actual capture date, location-specific coverage and permission for interpretation/derived-label release. The [Earth-specific terms](https://www.google.com/help/terms_maps-earth/) inspected here were last modified **4 June 2025** and restrict copying, redistribution and bulk downloading; they do not automatically establish permission to publish a derived reference dataset. No bulk scraping is proposed. |
| Maxar Open Data | A prior endpoint returned **HTTP 403**. | This does **not** prove that an account is the cause or that appropriate historical imagery exists. No admissible project imagery was obtained; access/date/licence remain unresolved. |
| PlanetScope or a licensed equivalent | [Planet Education and Research](https://www.planet.com/industries/education-and-research/) offers a free Basic programme for eligible university-affiliated users with a university email and approval. The former free NICFI programme ended; its successor, the [Tropical Forest Observatory](https://www.planet.com/pulse/tropical-forest-observatory-for-reducing-and-reversing-tropical-deforestation/), is subscription-based. | Confirm usable capture dates and licensed interpretation/label use before sampling. The Tropical Forest Observatory's natural-land restrictions require a separate check of coverage and permitted use in the woody/non-woody sampling frame. |

Different-sensor, date-matched high-resolution interpretation is a **potential route**, alongside suitably dated field/forest observations. It is not independent merely because a web basemap is called “high resolution”: identify its underlying sensor and inputs. Interpretation remains an observer judgement; record the source, acquisition date, support/registration, protocol and confidence, and protect training/validation separation. **No such independent project labels have been created.**

#### 1.6a Endpoint imagery access check (27 November 2026)

The [Wayback probe table](../outputs/reference/esri_wayback_capture_date_probe_20261127.csv) records metadata queries for the six fixed pilot points in `pilot_sample_points_20261125.geojson`. The [official Wayback configuration](https://s3-us-west-2.amazonaws.com/config.maptiles.arcgis.com/waybackconfig.json) identifies the release metadata services. Point-intersection queries in EPSG:4326 requested `SRC_DATE2`, `SRC_DESC`, `NICE_DESC`, `SAMP_RES`, and `SRC_ACC` with geometry excluded from the response.

- **Zoom 17, metadata layer 6:** all 18 queries across the 2020-03-23, 2024-03-28 and 2026-11-18 releases returned dated records (QuickBird-2, GeoEye-1 and WorldView-2). Reported native spacing was **0.46–0.60 m**. Captures ranged from **2006-11-26 to 2016-12-16**, including at all six points in the latest release.
- **Zoom 19, metadata layer 4:** 11 of 30 queries returned no feature and 19 encountered connection errors. These provide no source dates. Neither probe inspected imagery panels or established full-envelope coverage.
- **Decision:** zero verified capture matches for **Jan–Feb 2020** or **Jan–Feb 2024** at the queried points. An approved Planet account or dated local field observations would allow a separate coverage and licence check for the required dates.

### 1.7 Nigerian conservation and forest-management data

- **WDPCA/Protected Planet polygons**: adopted provisional working spatial strata, not proof of current land cover or legal-survey precision. Retrieved 25 Nov 2026; geometry kept out of Git under the documented non-redistribution terms. Neither “inside a protected area” nor “outside in the matrix” is a natural-forest/plantation label.
- [WCS Afi](https://nigeria.wcs.org/Wild-Places/Afi-Mountain-Wildlife-Sanctuary.aspx), [Mbe](https://nigeria.wcs.org/Wild-Places/Mbe-Mountains.aspx) and [Okwangwo](https://nigeria.wcs.org/Wild-Places/Cross-River-NP-Okwangwo.aspx) pages document management/patrol activity, agricultural pressures and institutional context. These narrative pages are **not dated georeferenced cover observations**. No reference dataset was acquired from them.
- Their descriptions include cocoa/banana farming **inside Afi** and farming/logging in lowlands around Mbe. This contextual evidence reinforces why protection/matrix location cannot supply a natural-forest/plantation label; it is not a measured 2020/2024 class inventory or a label for any pilot pixel.
- **No eligible endpoint field labels have been confirmed.** Nigeria's [2020–2023 national report](https://gorilla.cms.int/sites/default/files/document/Nigeria%20National%20Report%20-%20MOP4.pdf) cites an Afi/Mbe/Okwangwo land-cover analysis updated in 2018. That analysis and the reported patrol activity do not establish a dated 2020/2024 land-cover reference sample. WCS Nigeria, CAMM and the Cross River State Forestry Commission remain possible sources of dated, shareable observations (D8, D10.5).

### 1.8 Other sources checked (context only)

| Source | Status | Role |
|---|---|---|
| OpenStreetMap | HTTP 200 (Stage 2) | Roads/settlements context (ODbL); rural completeness unknown |
| Copernicus DEM GLO-30 | Available | Terrain context only; DSM (vegetation/buildings included), largely 2011–2015 acquisition |
| GLCF (UMD) host | Connection refused (Stage 2) | Unusable at check time |
| Google Earth Engine console | Page reachable in Stage 2 | Possible future authenticated export route; no account or export is assumed. It is a platform, not an independent reference source. |

---

## 2. Measured window statistics (this Stage)

On 27 November 2026, `04_reference_data_check.py --date 20261127 --retained-preview` acquired new WorldCover 2020/2021 and Hansen v1.12 source windows for **Afi Complex, Okwangwo and Matrix East**. It tied the comparison to the hashed 20261125 preview and analytical-envelope input. The 23 statistics rows reconcile with their valid-support denominators.

| Window | Valid WorldCover native cells (each release) | Valid Hansen native land cells (each layer) | Valid 10 m display cells (each product) |
|---|---:|---:|---:|
| Afi Complex | 308,025 | 34,225 | 262,144 |
| Okwangwo | 307,739 | 34,189 | 261,802 |
| Matrix East | 110,118 | 12,217 | 93,856 |

The check counts source-cell centres on the native grids within the AOI/envelope intersection and counts nearest-neighbour display support separately in EPSG:32632. It preserves valid zero canopy/loss values using the Hansen `datamask` and does not aggregate loss events. The windows are purposive and should not be added up as unique landscape cells.

Figure 5 compares the late-2023/early-2024 Sentinel-2 reflectance, the **2021** WorldCover classification and the Hansen **year-2000** canopy layer. Their dates, definitions and spatial supports differ. The new run did not acquire JRC or Esri pixels or create independent labels.

**What the check can establish:** practical readability and support for product context/stratification, source dates and access limits. Even a successful check cannot establish that natural forest can be distinguished from other woody vegetation.

---

## 3. What a credible validation dataset requires

For any accuracy claim attached to this project's maps, the following are **all** required:

1. **Labels independent of Sentinel-2** — interpreted from high-resolution imagery of a *different* sensor (or field data), with the imagery date recorded per sample and not used to train the classifier.
2. **Labels for our class scheme**, not a global product's scheme. If the endpoint is woody cover, labels must distinguish woody vs non-woody; if natural forest is ever claimed, labels must distinguish natural forest from plantations/agroforestry — which requires either field knowledge or very-high-resolution imagery with a documented interpretation protocol.
3. **Probability-based sampling** from the target area (stratified random with known inclusion probabilities), so that area estimates and accuracies are design-based, not convenience-based.
4. **Spatial separation of training and validation samples** (§4) to prevent autocorrelation leakage.
5. **Sample size tied to the actual estimator and precision target**, including rare change, clustering, reference nonresponse and weighting. The worst-case independent-binomial `n≈385` for ±5 percentage points is planning arithmetic, not a universal per-class requirement or a guarantee for this design.
6. **An explicit confusion-matrix reporting protocol**: overall accuracy with confidence interval, producer's and user's accuracy per class, and area-adjusted estimates (e.g., Olofsson-style); no single number alone.
7. **A frozen, dated labelling snapshot** (image source, date, interpreter, class definitions, edge-case rules) so the validation set never drifts between runs.

The design/protocol recommendations now exist in this document and the method recommendation; an **acquired independently labelled dataset and validation execution do not**. No accuracy estimate exists.

---

## 4. Sampling strategy that respects spatial autocorrelation

Satellite pixels near each other are not independent observations; random pixel splits put near-duplicates in training and validation and inflate accuracy. The recommended design for this project:

1. **Define the target sampling frame** as the adopted envelope (1,302.0 km²). Use WorldCover/Hansen and spatial zones only for allocation; no derived product or protected-area location supplies a label.
2. **Separate spatial model tuning from final probability validation.** Groups must keep neighbouring pixels and repeated dates from one interpreted site together. A 2–5 km block is an initial planning size, not a measured autocorrelation range; estimate dependence and choose exclusion buffers accordingly.
3. **Keep all target-domain cells eligible.** A spatially balanced, randomized two-stage design can select validation blocks throughout the envelope, then mapping units within strata with recorded conditional inclusion probabilities. Keep training outside those blocks and their buffers. Weight by the complete selection probability; permanently hand-picked holdout regions cannot estimate full-envelope accuracy.
4. **Acquire independent, dated interpretations/field evidence** with a frozen support/protocol and blinded adjudication. Capture dates must support the target condition; before/after evidence is needed for change.
5. **Protect the final sample.** Reserve an untouched panel, including rare covers/transitions, before model/feature decisions. Determine allocation from precision and feasibility, report nonresponse/unknown with weights, and use a variance estimator appropriate for clustering/strata. Do not replace unreadable/cloudy/mixed samples with convenient neighbours.

This design is compatible with the current Python environment (rasterio + numpy + scikit-learn are installed) and needs no new dependencies.

---

## 5. What is missing — stated plainly

1. **There is currently no independently interpreted reference dataset for this study area and period.** No field plots, no interpreter-labelled high-resolution sample set, nothing.
2. **Natural forest versus plantation/agroforestry remains unsupported by independent local labels.** JRC commodity subtypes do contain relevant information, correcting the earlier blanket absence claim, but local completeness, independent input provenance and 2020/2024 sample dates have not been established. That is not evidence that separation is universally impossible; it is an unmet project evidence gate.
3. **JRC AnnualChanges pixels are accessible** in both years (Stage-4 audit); they provide product context. Local commodity-subtype coverage and supporting independent imagery are still unverified.
4. **No high-resolution endpoint pair was verified.** The [Stage-4 audit](high_resolution_reference_imagery_audit.md) documents the Planet access requirement, the limits of the Google Earth inspection, and the unresolved right to publish any resulting labels under the intended licence.
5. Nigerian partner field/management data: **none confirmed.**

**Realistic alternatives:** obtain licensed historical imagery/partner observations; simplify to a woody-cover endpoint; focus on two supportable endpoints rather than five annual maps; or explicitly restrict inference to a reference-covered domain with owner agreement. If none is achievable, pause or redesign as a descriptive **comparison of existing products**, with no new-classifier accuracy, natural-forest-loss or connectivity claims. “No accuracy claim” is not an automatic authorization to proceed with unvalidated research maps. Inventing labels is not an option.

---

## 6. Verdict per intended use

| Source | Training | Validation | Comparison | Context |
|---|---|---|---|---|
| Independently dated imagery/field interpretations (not acquired) | Conditional on protocol | Conditional on untouched probability sample | — | — |
| ESA WorldCover 2020/2021 | ❌ (stratification only) | ❌ (not independent, not our scheme) | ✅ with caveats | ✅ |
| Hansen GFC v1.12 | ❌ | ❌ (model product, generic canopy) | ✅ independent sensor | ✅ |
| JRC core 30 m TMF / subtypes | No truth labels assumed | No project validation truth | Conditional on pixels, release and input provenance | Documentation available |
| Dynamic World | No independent labels | No (Sentinel-derived) | Optional derived comparison, not acquired | Optional |
| Esri / Google imagery | Conditional on capture dates, sensor and permitted use | Same conditions plus independent sample design | — | Esri dated context only so far |
| WDPCA polygons | — | — | — | ✅ stratification |
| OSM / DEM | — | — | — | ✅ |

**Bottom line:** documentation and product-access checks are not reference observations. The independently labelled sample count is **zero**. Acquire admissible dated evidence and the independent sampling/interpretation design before classification or any project accuracy claim.
