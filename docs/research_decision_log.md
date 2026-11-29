# Research decision log

**Project:** Recent Forest-Cover Dynamics and Forest Structural Connectivity across the Nigerian Cross River Gorilla Landscape, 2020–2024
**Purpose:** Record each substantive project decision, the evidence behind it, and its status. Updated as decisions are confirmed or revised. Dates are decision dates.

---

## D1 — Working boundaries: adopt the four WDPCA polygons

- **Date:** 25 November 2026
- **Decision:** Use the four existing WDPCA/Protected Planet polygons — Afi Mountain Wildlife Sanctuary (site 354003), Afi River Forest Reserve (36919), Mbe Mountains (354002) and Cross River National Park (20299) — as the **primary working analytical boundaries**. Obtaining newer official survey/legal files is explicitly *not* a prerequisite for continuing.
- **Why:** The Stage-1 boundary audit found usable, valid provisional geometry but no single definitive legal source; waiting for gazettes/survey plans would stall the project indefinitely. The polygons are the best documented publicly available option and trace to recorded WDPCA submissions.
- **Conditions attached:** source/ID/version/retrieval/licence recorded in `boundary_source_register.csv`; original downloaded geometries preserved unmodified in `data/external/boundaries/` (git-ignored, WDPCA non-redistribution licence); validity/CRS/overlap/topology checks run and recorded; discrepancies vs published figures documented and *not* silently corrected; always labelled "working analytical boundaries, not necessarily the latest legally surveyed boundaries".
- **Status:** **Adopted.** Supersedes the Stage-1 "boundary gate" as a blocker (it remains a limitation, not a gate).
- **Consequence for reporting:** every zonal result carries the boundary-version caveat; if official files arrive later, they become a sensitivity comparison (D1b), not a restart.

## D1b — CRNP split: Okwangwo only

- **Date:** 25 November 2026
- **Decision:** The CRNP multipolygon is split by centroid latitude; the northern component (**Okwangwo Division, 606.9 km²**) enters the working set and envelope. The southern **Oban component (2,687.5 km²) is excluded** from the envelope.
- **Why:** The study landscape is the Nigerian Cross River *gorilla* landscape around Afi–Afi River–Mbe–Okwangwo; Oban lies far south and would dominate the envelope area while being irrelevant to the Afi–Mbe network. The split is a documented analytical operation on the source multipolygon, not an edit to any original file.
- **Status:** **Adopted.** Caveat: published Okwangwo areas differ (608 km² WDPCA-GIS vs 640 km² action plans vs ~1,000 km² NPS profile); discrepancy recorded, no area forced to match.

## D2 — Study extent: analytical landscape envelope (concave hull)

- **Date:** 25 November 2026
- **Decision:** The study extent is a reproducible **analytical landscape envelope** = `shapely.concave_hull(union of the 4 working polygons, ratio=0.10, allow_holes=False)`, safety-unioned with the input if it does not fully cover it, enclosed gaps filled, then intersected with Nigeria (geoBoundaries ADM0). **Concave hull chosen over convex hull.**
- **Why (evidence):** union = 1,106.7 km²; convex hull = 1,678.5 km²; concave hull = 1,302.0 km². The convex hull adds **376.5 km² (+29%)** of land outside the concave alternative, mostly farmland/other land in the deep bays between the elongated west–east chain of localities. The pre-stated rule in `01_build_working_boundaries.py` chooses convex only if convex ≤ 1.25 × concave; the observed ratio is 1.289, so concave wins.
- **Why (method note):** `concave_hull(ratio=0.10)` did not fully cover the input union (chord edges cut across bulging boundaries), so a safety `union(hull, input)` is applied — this left 2 enclosed gaps (29 + 37 km²) between localities, which are filled because an envelope must not contain holes; both facts are recorded in the stats JSON.
- **Conditions:** clipped to Nigeria; includes all intervening landscape; **never** called an official or confirmed gorilla corridor; no assumption that forest inside it is gorilla-occupied. The convex alternative is kept as `analytical_envelope_convex_ALT_*` for comparison/sensitivity.
- **Status:** **Adopted.** Alternative comparison completed as required (one reasonable alternative, no unnecessary complexity).

## D3 — Research design: three measurable things only

- **Date:** 25 November 2026
- **Decision:** Central question fixed as: *What changes in forest cover and forest structural connectivity can be observed across the Nigerian Cross River gorilla landscape between 2020 and 2024?* Three measurable objectives: (1) forest/woody-cover condition and change 2020–2024; (2) fragmentation and patch configuration; (3) structural connections between patches and conservation localities.
- **Why:** Approved direction after Stage-1 review; avoids scope creep into habitat-suitability, population or movement studies that the data cannot support.
- **Boundaries of claims:** structural connectivity is measurable from mapped patch arrangement; *potential* functional connectivity is optional and must not delay the main study; **actual gorilla movement is never claimed** from satellite imagery.
- **Status:** **Adopted.** Explicitly rules out: deep learning, multi-mission fusion, agent-based pressure models, habitat-suitability modelling, redundant metric collections, unjustified resistance models.

## D4 — Sentinel-2 data source: Planetary Computer for pixels, CDSE for catalogue

- **Date:** 25 November 2026
- **Decision:** The existing CDSE OData catalogue audit (1,466 L2A records, 2020–2024, four tiles) is **reused, not re-searched**. Pixel access for the pilot and (unless credentials appear) the main study uses **Planetary Computer STAC + SAS-signed COG window reads**.
- **Why:** No CDSE credentials exist in this environment (root `.env` holds only WEKEO/CDS/EWDS keys; project `.env` absent), while PC requires no credentials. The task forbids re-searching the catalogue unless a specific problem was found; none was.
- **Also:** `pystac-client`/`planetary-computer` packages are not installed, so scripts use plain `requests` — the shared root venv is not modified.
- **Status:** **Adopted (pragmatic).** To revisit only if CDSE credentials are supplied or PC access is withdrawn.

## D5 — Cloud masking: SCL primary mask, strict variant as sensitivity

- **Date:** 25 November 2026
- **Decision:** Pilot mask rejects SCL classes **0, 1, 3, 8, 9, 10** (nodata, saturated/defective, cloud shadow, cloud medium, cloud high, thin cirrus); classes 4/5/6/7/11 retained. A **strict** variant that additionally rejects ambiguous class 2 (dark area) and 7 (unclassified) is computed alongside for sensitivity. Final full-study mask will add a documented cloud-probability layer and shadow buffers (per methodology §5.3) — SCL alone is known to miss low cloud/fog.
- **Why:** SCL is the only per-pixel QA shipped with L2A at 20 m, so it is the defensible starting point; ESA documents its failure modes, hence the strict sensitivity and the planned ensemble.
- **Status:** **Adopted for pilot; provisional for full study** (ensemble mask to be finalized at the cloud/forest-definition gates).

## D6 — Seasonal window: dry season, Nov–Feb primary candidate

- **Date:** 25 November 2026 (candidate), to be confirmed after pilot review
- **Decision (candidate):** Use a **dry-season window** for annual composites; primary candidate **November–February**, with December–February as the narrower alternative. Final pre-registration happens after the pilot results are reviewed, before any change results are inspected.
- **Why (evidence so far):** catalogue seasonality — Nov–Feb median tile cloud 7–42% vs 85–96% Mar–Oct; zero clear (≤20% tile-cloud) days in April–October in both 2020 and 2024; best months Dec/Jan/Feb. Pilot per-pixel reads confirm usable observations in the window (see `sentinel2_pilot_report.md`).
- **Status:** **Candidate — pending pilot review.** Not yet pre-registered; must not be chosen after looking at change results.

## D7 — Annual maps vs endpoint comparison

- **Date:** 25 November 2026 (recommendation issued, see below)
- **Decision:** **Recommend five annual maps (2020–2024)** built from dry-season composites, with a 2020-vs-2024 endpoint comparison as the headline change statement. Endpoint-only design remains the documented fallback if the pilot review finds a year with inadequate per-pixel valid counts.
- **Why:** every year 2020–2024 has clear dry-season opportunities (19–21 days in 2020/2024 with all four tiles present and min tile cloud ≤20%; the intervening years show the same pattern) and pilot per-pixel valid-observation counts at representative points are high in the window (~20/20 at the worked-example point). Five annual maps support objective 1 directly and avoid over-interpreting two dates; the endpoint comparison keeps the headline claim robust.
- **Status:** **Recommended — requires pilot review sign-off before full processing** (task §8: no full five-year classification until then).

## D8 — Validation strategy: independent vs derived, and the "woody cover" endpoint

- **Date:** 25 November 2026
- **Decision:**
  - **Derived from Sentinel-2 (NOT independent):** ESA WorldCover (S1/S2-based), Dynamic World (S2-based), JRC GFC2020. Use for **sampling stratification and visual comparison only** — never as both training labels and "independent" truth.
  - **Landsat-derived (independent sensor, still a model product):** Hansen GFC v1.12 (direct tile downloads verified reachable), JRC TMF. Use for corroboration/stratification, not perfect ground truth.
  - **Independent reference:** date-matched high-resolution imagery interpretation (provider/date recorded; Esri World Imagery reachable, Maxar open data requires an account, Google Earth usable manually) and any WCS/CAMM/CRSFC/NPS field data — **none confirmed yet**.
  - **Endpoint term:** if reference data cannot reliably separate natural forest from tree crops/agroforestry, the endpoint is reported as **woody cover**, not natural forest or gorilla habitat.
- **Why:** the task requires distinguishing independent reference from Sentinel/Landsat-derived products and forbids promising accuracy figures before validation; the literature review identified independent reference as the main risk.
- **Status:** **Adopted.** No accuracy figure is promised anywhere in the project at this stage.

## D9 — Python environment: keep the root venv

- **Date:** 25 November 2026
- **Decision:** Continue using the shared root venv; do not rebuild, do not bypass Windows security, do not add packages for the pilot (plain `requests` instead of `pystac-client`).
- **Why:** the App Control DLL block no longer reproduces; all import/CRS/raster smoke tests pass (see `environment_setup_report.md`).
- **Status:** **Adopted.** Recurrence guidance documented in the environment report.

## D10 — What is explicitly NOT decided yet

Recorded so these are not silently assumed:

1. **Forest definition / canopy threshold** (FAO-style vs >60% like Fitz vs >10% JRC) — forest-definition gate, before labelling or viewing change totals.
2. **Final seasonal window** (Nov–Feb vs Dec–Feb vs annual medoid) — after pilot review, before change results.
3. **Final cloud ensemble** (SCL + cloud probability + shadow buffers) — before full compositing.
4. **Sample design and sample size** — from class-specific precision targets, not a cosmetic total.
5. **Reference-data access** (field/high-res) — still open; drives woody-cover vs natural-forest endpoint.
6. **Whether optional functional-connectivity/resistance analysis is attempted at all** — must not delay the main study.

---

*This log is append-only in spirit: decisions are revised by adding a new dated entry with the reason, not by deleting history.*

## D11 — Stage-2 audit: metadata, sampling and footprint claims corrected

- **Date:** 25 November 2026.
- **Evidence:** `notebooks/00_audit_existing_pilot.py`, `outputs/pilot/stage3_existing_pilot_audit_20261125.json` and the new monthly/per-tile audit tables. Original Stage-2 scripts and numerical outputs are preserved; the pilot report explicitly records the revised interpretation.
- **Findings:** 1,466 records, 359 dates, **1,436 distinct tile/date pairs and 30 extra records**. Legacy per-tile “days” sum records. `days_all4_clear` means four tile IDs present **and minimum tile cloud ≤20%**, not every tile clear. The 19/21 endpoint-year totals include March; Jan–Feb plus Nov–Dec subsets have 18/19 dates and are not contiguous seasons. April–October has zero qualifying endpoint dates but two in 2021; this says nothing about absence of clear pixels. The stringent every-catalogued-product rule yields 8/3/6/6/11 dates in 2020–2024.
- **Pixel-stack correction:** the 19.99-observation example combines **four selected dates per year across all five years**. It is not an annual/seasonal support estimate, and the purposive points are not landscape-representative.
- **Footprint correction:** the two southern rasters end at **700,020 m N**, below the northern envelope extent; northern tiles are needed. The east–west overlap is **9,780 m** and the west-first raster edge is **509,760 m E**. Tile IDs being present do not establish continuous clear-reflectance coverage or seam absence.
- **Decision/status:** **Adopted correction.** The stronger historical D6/D7 rationale is superseded; five-map approval cannot be inferred from those counts. Failed header/sign requests remain access failures, not absent archive data.

## D12 — Bounded, contiguous real-reflectance pilot and same-date footprint completion

- **Date:** 25 November 2026.
- **Decision:** Use seven purposive 5.12 km windows, including an actual raster-switch window, with statistics restricted to each window's intersection with the Nigerian envelope. Select at most four chronologically evenly spaced catalogue dates per month without scene-cloud filtering.
- **Time support:** compare contiguous **2020-11-01–2021-02-28** and **2023-11-01–2024-02-29** periods and their Dec–Feb subsets; assess **Jan–Feb 2020/2024** separately. Seasonal examples are not automatically calendar-year endpoint maps; do not add 2019/2025 observations without approval.
- **Preprocessing:** actual product XML BOA quantification/per-band offsets, aligned 10 m grid, 20 m SCL/SWIR nearest replication, all-band nodata/QA before mosaicking, coherent tile vectors and one observation per date. Strict-SCL and 60 m buffered sensitivities restrict the primary-selected source; the buffer reads a 60 m halo.
- **Footprint repair:** preserve valid v4 southern-tile caches, supplement only Afi with **T32NMN on the same selected dates** in a separate ignored cache, and fill only primary-missing vectors. Separate observations added outside the original raster footprint from supplementation within it. Neither gap type is automatically “cloud”.
- **Status:** adopted pilot/QC rules; actual run outcomes are recorded in the final compositing summary and completion table. **Not** a full-envelope assessment, probability sample, cloud-accuracy test or classification authorization. Three observations is a proposed QC screen, not accuracy evidence.

## D13 — Stage-3 readiness assessment: endpoint, window and the go/no-go decision

- **Date:** 27 November 2026.
- **Evidence:** `docs/classification_readiness_report.md` (Tasks A–C), `docs/reference_data_assessment.md` (Task D), `docs/classification_method_recommendation.md` (Task E + verdict), `outputs/compositing/*` (40/40 footprint records `ok`, zero read failures, 24 source records with item ID/SHA-256/offsets/licence), `data/interim/stage3_reflectance/*` (84 per-date window statistics, 7 windows × 12 dates, 0 failures), `outputs/figures/fig3|fig6|fig8`.
- **Decisions:**
  1. **Endpoint = woody cover**, not natural forest. Zero independent labels exist; JRC commodity subtypes are unverified locally; farming occurs inside Afi. The natural-forest hierarchy of methodology §4.2 is only re-openable if dated independent labels capable of separating natural from planted woody cover are acquired.
  2. **Seasonal window candidate revised from Nov–Feb to Dec–Feb** on measured in-window clear fraction (Dec–Feb median 0.947 vs Nov–Feb 0.759; November median 0.559, scene cloud 50.9 %). **Still a candidate**: pre-registration happens after this review and before any change result is inspected (D6/D10 unchanged in procedure, changed in preference).
  3. **Annual 2020–2024 mapping: technically feasible, not yet defensible as five validated maps.** Recommend a validated 2020-vs-2024 endpoint first; annual maps conditional on labels plus per-year QC with the final cloud ensemble. D7's five-map recommendation is retained as *conditional*, not withdrawn.
  4. **Reference sources judged usable:** Hansen GFC v1.12 and JRC TMF core 30 m trajectories = independent-sensor corroboration/stratification only; WorldCover and Dynamic World = derived, comparison/context only, never validation; high-resolution imagery = potential label source, dates/terms unconfirmed; Nigerian partner field data = none confirmed. **Independent label count remains 0.**
  5. **Go/no-go:** **DO NOT PROCEED YET** with the full classification. Flips to PROCEED when the pipeline re-runs green, an independent probability-sampled label set exists for the woody-cover scheme, and window + canopy threshold are pre-registered (see recommendation §7.3).
- **Consequence for reporting:** no area, rate, fragmentation or connectivity statistic may be published as a result at this stage; all outputs are labelled pilot/unvalidated.
- **Status:** **Adopted.** Supersedes the optimistic reading of D6/D7 as authorisation to begin production; those entries remain as history.

## D14 — Environment: workspace-root venv rebuilt on the current machine

- **Date:** 27 November 2026.
- **Decision:** On this machine the shared root venv was rebuilt at the workspace root (`.venv`, Python 3.10.11 installed via winget) with a curated `requirements.txt` (25 declared dependencies) and a pinned `requirements-lock.txt` (76 frozen packages), because the original venv path documented in `environment_setup_report.md` (`C:\Users\lowizi\Desktop\flood project\.venv`, Python 3.12.10) does not exist here.
- **Why:** D9's "keep the root venv" assumed the existing environment; it cannot be kept where it does not exist. The location follows the report's own instruction (`.venv` at workspace root, run from the workspace root).
- **Verification:** import/CRS/vector/raster smoke tests pass (rasterio 1.4.4 + GDAL 3.10.3, pyproj 3.7.1, geopandas 1.1.4, rioxarray 0.19.0); `pip check` clean; no Windows security control was changed, weakened or bypassed (environment report §6 respected).
- **Known incompatibility:** cached `.pyc` files in the repository are `cpython-312` and are ignored by this interpreter; they are not treated as source.
- **Status:** **Adopted.** Details in `environment_setup_report.md` §8; the package additions the environment report deferred (none beyond `requirements.txt`) are recorded there.

## D15 — Stage-3 code reconstruction and verification of retained evidence

- **Date:** 27 November 2026.
- **Evidence:** reconstructed preprocessing, same-date completion, figure helpers and pilot settings pass all 30 available source tests on Python 3.10.11. The retained Stage-2 date table reproduces all 40 selected dates. The retained-evidence check passed for three NPZ windows, the Afi GeoTIFF, and the arithmetic in all 40 footprint rows. Of the crops still present, 15 northern files match the delivery hashes and three same-date merges reproduce the recorded additions exactly.
- **Replay status:** the original per-product catalogue, run and reference manifests, and most paired crops are absent from this copy. Use those original files or a separately dated bounded experiment to complete provenance validation. Reconstructed files have their own source hashes.
- **Scientific interpretation:** Dec–Feb remains the preferred candidate by per-date yield; Nov–Feb retained more observations in the saved Okwangwo comparisons. The Afi footprint repair adds usable observations; the brightness step near the former raster edge still warrants cloud and radiometric checks. Catalogue availability across five years supports testing annual feasibility; annual usable coverage and independent validation remain open.
- **Status:** retain the provisional **woody-cover** endpoint and **DO NOT PROCEED YET** decision in D13. Acquire date-matched independent labels and complete reproducible QC before a small labelled pilot.

## D16 — Refresh missing evidence from original data providers

- **Date:** 27 November 2026.
- **Previous repository:** the old GitHub repository still has one Stage-2 commit and no other branches, tags, releases or workflow artifacts containing the missing Stage-3 evidence.
- **Catalogue:** a fresh Copernicus CDSE query returned **1,465 product records, 359 dates and 1,436 tile/date pairs**. The dates match the archived inventory exactly, and the original selection rule yields the same 40 dates. One fewer duplicate product record remains in the fresh query, so the refreshed catalogue has its own checksum and retrieval record.
- **Reference evidence:** new WorldCover 2020/2021 and Hansen v1.12 windows for Afi Complex, Okwangwo and Matrix East provide documented product context. The separate source manifest, 23 statistics rows and Figure 5 record native versus display support and are tied to the retained reflectance preview. Hansen supplies an independent-sensor comparison; the project still has **zero independent date-matched labels**.
- **Scope:** the new ten-date Sentinel-2 repeat is separately dated and uses one observation date per month; the archived 40-date run and its missing manifests remain historical. The source suite passes 32 tests. The classification decision remains **DO NOT PROCEED YET**.

## D17 — Retry the missing Sentinel-2 windows and check independent endpoint imagery

- **Date:** 27 November 2026.
- **Sentinel-2:** the prior repeat assembled 48 of 70 window/date records; the three remaining late-season base dates and all ten northern Afi reads require recovery. Subsequent public catalogue lookups confirmed the missing tiles and dates. Retry the same sampled acquisitions with bounded metadata retries and preserve the successful base crop files. Keep any unresolved read failures in the run records.
- **Reference:** 18 dated Wayback metadata records (six pilot points across three releases at zoom 17) have actual captures in 2006–2016; none matches either Jan–Feb endpoint. A further 30 zoom-19 requests yielded 11 empty results and 19 connection failures. See `docs/reference_data_assessment.md` §1.6a and `outputs/reference/esri_wayback_capture_date_probe_20261127.csv`.
- **Decision:** check historical coverage and usage terms through approved Planet research access or obtain dated, shareable partner observations. There are still zero independent endpoint labels in the project. Keep classification paused.

## D18 — Rebuild the partial repeat from recovered crops

- **Evidence:** the timed-out retry saved 12 new recovery crops. Their array checksums matched. Reassembling the pilot from its caches yielded **57 of 70 readable window/date records**, compared with 48 before recovery. Offline checks reproduced the 57 records, 38 period/window composites, and all three preview medians. Microsoft Defender recorded no detections for the recovery cache.
- **Acquisition change:** group recovery windows from the same acquisition date so they share the product metadata and open rasters. A failed shared source request can be retried in a later pass, rather than once per window in the same pass. Preserve successful crops and retain failure histories. All 34 source tests passed.
- **Status:** a bounded grouped retry was started for the remaining reads. The locally verified 57-record build is partial; it is not the completed ten-date pilot or evidence of independent reference validation.

## D19 — Ten-date reflectance repeat complete

- **Date:** 27 November 2026.
- **Outcome:** grouped retry recovered all 38 failed-base crop attempts and the 10 northern Afi windows. The separately dated repeat finished with **70/70 readable window/date records** and **zero active read failures**. WorldCover and Hansen reference-product windows were also regenerated against the completed preview.
- **Verification:** `outputs/reports/stage3_output_validation_20261127.json` records the offline checks of 70 window/date records, 42 period/window composites and three preview medians. Microsoft Defender scanned the recovery and northern-window caches. The original 40-date run has a separate provenance record.
- **Decision:** the ten-date repeat passes the software and acquisition consistency checks. Independent, date-matched reference labels are still unavailable. The [Stage-4 imagery audit](high_resolution_reference_imagery_audit.md) evaluates access to sources for a labelling pilot.

## D20 — Adopt JRC TMF for the immediate landscape assessment

- **Date:** 28 November 2026.
- **Decision:** follow the approved change in scope: use the official JRC TMF Annual Change Collection **v1.2025** to assess mapped forest condition, disturbance and structural continuity, retaining the adopted Nigerian envelope and conservation objective. Use 2020 and 2024 as structural endpoints; use the three intervening annual layers to distinguish trajectories that an endpoint comparison would miss. D13 remains the decision on training a new woody-cover classifier.
- **Verification:** independently reproduced the preliminary unweighted percentages from the official endpoint downloads and matched them pixel for pixel with the Epoch mirror inside the envelope. Found **1,466,112** cell centres and **1,466,111** common valid cells after excluding one undefined value. Ellipsoidal area-weighting retained the rounded headlines: **86.60% → 83.78%** undisturbed and **7.75% → 9.92%** degraded. All six annual classes and the excluded code are documented.
- **Boundaries:** retained D1/D1b/D2 and intersected each working polygon with the Nigerian envelope; Okwangwo reports the clipped northern park component, and the matrix is outside the union of the four sites. The original WDPCA geometry remains local.
- **Method:** report fixed-support annual condition and explicitly defined annual transitions. Measure connected forest patches under strict, broad and regrowth-inclusive definitions, two grains, side-only and diagonal adjacency, and three minimum patch sizes. Use the broad native 30 m/four-neighbour/0.5 ha setting for the main structural comparison.
- **Review and status:** **Proceed with the product-specific descriptive assessment.** Edge density increased and the largest patch’s share of valid area declined across tested settings, although all six site pairs still have mapped continuity in both endpoints. Local accuracy and ecological connectivity remain unmeasured. See the [methods and results report](jrc_landscape_analysis_report.md) and [run manifest](../outputs/tmf_v1_2025/run_manifest.json). Manuscript work was not started in this stage.

## D21 — Test the width of mapped connections

- **Date:** 28 November 2026.
- **Decision:** Hold the native grid, common support, adopted envelope and four-neighbour rule fixed. Compare widths of connected mapped forest for classes 1 and 1+2. Use eight preselected square-width thresholds and locate representative limiting sections at each pair’s last supported width. Test the width effect of observed forest outside the envelope without allowing paths to leave it.
- **Outcome:** All six pairs reproduce the one-cell baseline. The last supported width fell in five strict pairs and all six broad pairs from 2020 to 2024. Afi Mountain’s links to Mbe and Okwangwo are the narrowest and share a candidate section in the Afi River working polygon in 2024. The halo did not restore any tested connection. See the [bottleneck report](forest_connectivity_bottleneck_report.md) for implications and limitations.

## D22 — Targeted Sentinel-2 visual cross-check of the Afi candidate

- **Date:** 28 November 2026.
- **Decision:** Treat the D21 Afi River candidate as a hypothesis about mapped forest, not about ground truth. Inspect one fixed 3.2 × 3.2 km window (UTM 32632, bounds `(501400, 688040, 504600, 691240)`, 600 m core) with open Sentinel-2 L2A only. Screen a bounded Earth Search `sentinel-2-c1-l2a` catalogue for dry-season availability **before** downloading any reflectance, then read four matched January–February dates per endpoint year, build matched medians, and overlay the unchanged JRC classes and markers. No classifier, no reference labels, no accuracy estimate, no confusion matrix and no gorilla-movement inference.
- **Data source:** Collection 1 public COGs on `e84-earth-search-sentinel-data.s3.us-west-2.amazonaws.com`, decoded as `DN × 0.0001 − 0.1`; chosen because [older Earth Search item encodings can disagree with the stored DN scale/offset](https://github.com/Element84/earth-search/issues/9). The COG tags were checked against STAC for all 32 band reads, and a 400 m overlap spot check matched the retained Planetary Computer pilot (B04 medians 0.09475 vs 0.09470). QA reads used a second path-style URL for the same public object after parallel TIFF block transfers stalled on the first attempt; per-band windows are cached so a failed run resumes instead of restarting.
- **Screening result:** **Adequate.** 12 acquisitions per year on `T32NMM`; 10 (2020) and 9 (2024) passed the 90% window / 95% core screen; selected 2020 dates 01-05, 01-20, 02-04, 02-19 and 2024 dates 01-04, 01-19, 02-03, 02-18, all ≥99.35% buffered window and 100% core. The only cloud the SCL screen found in the selection was 0.168% on 2020-02-19.
- **Outcome:** Common support covered 100% of the window and core in both years (2020: 101,734 four-date and 666 three-date pixels; 2024: all four-date), and stayed at 100% under the strict SCL sensitivity. The composites show a real pale linear opening near both markers that largely coincides with JRC deforested/degraded cells, with several degraded cells still looking vegetated at 10 m. Both marker centres and all 49 cells of the broader square are unchanged between the 2020 and 2024 JRC rasters, so the images do not show the same physical connection narrowing between years, and they cannot confirm a break as narrow as one 30 m cell. Thin haze on 2020-02-19 and low contrast on 2024-02-03 survive the SCL screen; omitting the last matched pair leaves the main features unchanged. Deterministic offline replay reproduced `availability.csv` and both figures byte for byte. See the [cross-check report](afi_bottleneck_sentinel2_report.md) and [run manifest](../outputs/afi_bottleneck_sentinel2/run_manifest.json).

## D23 — Cartographic refinement of the manuscript figures and the outline

- **Date:** 29 November 2026.
- **Decision:** Refine figure presentation only — no analysis, number, boundary or scope change. (a) Enlarge and double-stroke the candidate markers in the Sentinel-2 panels and separate the overlay's two legends (candidate markers vs JRC classes) so observation and classification are visually distinct; state in the overlay caption that Sentinel-2 is 10 m, JRC TMF is nominal 30 m and the overlay is a visual comparison, **not an independent accuracy assessment**; acknowledge the residual 2020 haze and low contrast on 2024-02-03 in the composite caption. (b) Add a locator inset (Nigeria outline + Afi River FR + Sentinel-2 window) to the composite figure, built only from the adopted local boundary files (`analytical_envelope_concave_20261125`, `wdpca_working_boundaries_20261128`, `nigeria_adm0_gbopen_20261125`); the inset is skipped gracefully when those files are absent, and the run manifest records whether it was drawn. (c) Harmonise the landscape figures: unified title/panel font sizes, 300 dpi export, and a CRS line (`Grid: EPSG:4326 (native JRC TMF)`) added to the shared attribution.
- **Why:** the figures are the manuscript's primary evidence; marker visibility, legend separation, CRS/source lines and one honest caption sentence prevent the overlay from being read as validation while keeping every claim identical to the stage reports.
- **Verification:** all figures regenerated offline from the cached inputs (`notebooks/10_afi_bottleneck_sentinel2.py composite --offline`, `08_jrc_landscape_analysis.py --verify-mirror/--intermediate-mirror`, `09_forest_connectivity_bottlenecks.py`); preliminary comparison still reproduces; 62 tests pass, including new figure-convention tests (`tests/test_manuscript_figures.py`) that pin shared class hues, the marker/legend match, the attribution CRS line and the locator's graceful degradation.
- **Companion deliverable:** [`manuscript_outline.md`](manuscript_outline.md) — working title, five research questions, contribution statement, discussion framing for Bergl et al. (2012), Imong et al. (2014) and Fitz et al. (2022), the completed findings with their safeguards, a figure table with draft captions, and only literature-review-verified citations. Outline only; no manuscript prose, no first-study claim.

## D24 — Figure verification pass and repository-root reproduction instructions

- **Date:** 29 November 2026.
- **Decision:** (a) Verify the D23 locator inset against the committed composite PNG before changing anything. The inset **was** rendered: the committed blob is byte-identical to the regenerated file (`locator_inset.drawn: true`, all three boundary files present), and the Nigeria + Afi River FR panels are visible in the top-right header. Because the original placement was small and easy to miss at reduced size, the inset was enlarged and strengthened (larger axes, bold panel titles, thicker window rectangle and frame, larger envelope marker) and the composite regenerated offline; the caption now describes the header locator pair explicitly. Graceful degradation is unchanged: without the three local boundary files the figure is produced without the inset and no substitute boundaries are drawn.
- **(b)** Rewrote the README reproduction sections to run from the **repository root** (no `$project` path variable), with an explicit public-vs-local table: Nigeria ADM0 and the boundary audit JSON ship with the repository; the WDPCA polygons and derived envelope (WDPCA no-redistribution licence), JRC tiles and Sentinel-2 window caches are git-ignored and regenerated with notebooks 01, 07 and 10 respectively, with the Defender scan step retained.
- **(c)** Audited every manuscript figure caption in `manuscript_outline.md` against the committed PNGs: Figure 1's caption corrected to its actual content (EPSG:32632 axes, Nigeria locator inset, convex alternative hull, 200 dpi with centred title), Figure 5 renamed to the figure's real title, the blanket "all figures 300 dpi, left-aligned titles" claim narrowed to Figures 2–7, and the hypothetical width-persistence row removed because no such image exists. No analysis result or dataset changed.
