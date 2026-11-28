# Classification readiness report (Stage 3, Tasks A–C)

**Project:** Recent Forest-Cover Dynamics and Forest Structural Connectivity across the Nigerian Cross River Gorilla Landscape, 2020–2024
**Date:** 27 November 2026
**Stage:** Stage 3 — classification readiness and reference-data assessment. **This is a readiness assessment. No classification has been run, no class map exists, and no accuracy figure is claimed anywhere in this project.**
**Companion documents:** `reference_data_assessment.md` (Task D), `classification_method_recommendation.md` (Task E), `sentinel2_pilot_report.md` (Stage 2), `methodology.md`, `research_decision_log.md` (D11–D19), and the [Stage-4 imagery audit](high_resolution_reference_imagery_audit.md).
**Evidence base:** `outputs/pilot/*` (Stage-2 SCL pilot), `outputs/compositing/*` and `data/interim/stage3_reflectance/*` (Stage-3 reflectance experiment), `outputs/figures/fig3|fig6|fig8*`, the restored repository baseline at commit `cf5d583`, and the environment record in `environment_setup_report.md`.

### Reading rules used throughout

- **Measured** = produced by a script in this repository from real pixels/metadata that are on disk now.
- **Documented** = stated by a data provider or an earlier project report, not re-measured here.
- **Assumed / untested** = carried forward as a hypothesis with its test still pending.

---

## 1. Task A — Audit of the existing Sentinel-2 pilot

The Stage-2 pilot (`notebooks/02_sentinel2_readiness_pilot.py`, `outputs/pilot/s2_pilot_summary_20261125.json`) read **120 SCL windows: 20 dates × 6 sample points**, zero read failures.

### 1.1 What the pilot *has* demonstrated (measured)

| # | Finding | Evidence |
|---|---|---|
| A1 | Dry-season L2A observations exist for every year 2020–2024 over the envelope | 359 catalogue dates, 71–73 per year, all four MGRS tiles present on every date (`s2_pilot_summary.seam_check`) |
| A2 | The twenty-date SCL sample has substantial support at the purposively chosen points | worked example: mean **19.99 valid observations of 20** dates at `matrix_east` (167/169 px valid on all 20 dates) |
| A3 | The primary SCL mask behaves as designed | mean valid fraction 0.92–1.00 across six points; the strict sensitivity mask gives 0.71–0.94 (SCL 2/7 rejection) |
| A4 | The catalogue's minimum-tile-cloud filter found no Apr–Oct dates in either endpoint year | **0 catalogue dates** met the ≤20% screen in Apr–Oct 2020 or 2024; two met it in 2021. Actual wet-season pixel usability was not measured. |
| A5 | Endpoint years have similar yields on the catalogue screen | 19 qualifying dates in 2020 versus 21 in 2024; both peak in January. Equivalent usable pixel support remains unverified. |
| A6 | Each of the 359 catalogue dates includes all four expected tile IDs | This establishes catalogue availability. Raster footprints, usable coverage and radiometric continuity need separate checks. |

### 1.2 What the pilot *has not* demonstrated (equally important)

| # | Not demonstrated | Why it matters |
|---|---|---|
| N1 | Reflectance compositing quality | the pilot read **SCL only**, in 256 m windows; it never touched surface reflectance |
| N2 | Full-envelope clear coverage | six purposive points are not a probability sample of the 1,302.0 km² envelope |
| N3 | Tile-seam radiometric continuity | four tiles present ≠ radiometrically consistent; baselines differ (739 N0510 / 575 N0500 / 148 N0511 / 4 N0400 records) |
| N4 | Any classification separability | no labels, no classes, no classifier |
| N5 | Per-pixel cloud-probability accuracy | The ≤20% catalogue screen uses tile metadata. The SCL/window figures use per-pixel masks without independent cloud truth. |
| N6 | Representativeness of the 19.99-observation figure | D11 correction: that stack combines four dates per year **across all five years** at purposive points; it is **not** an annual support estimate |

### 1.3 Corrections the Stage-2 record already carries (decision D11 — retained, not re-litigated)

1. `days_all4_clear` = four tile IDs present **and** minimum tile cloud ≤ 20 %, not "every tile clear".
2. The 19/21 endpoint totals include March. The separate Jan–Feb plus Nov–Dec subsets total 18/19 dates within the endpoint calendar years; these subsets are **not contiguous seasons** (D11).
3. The two southern rasters stop at **700,020 m N**, below the northern envelope extent — the footprint gap later repaired by same-date T32NMN supplementation (D12).
4. Tile IDs present does **not** establish continuous clear reflectance or seam-free mosaics.

### 1.4 Assumptions still requiring a test

- **T1** — processing-baseline differences (N0400→N0511) do not create offsets visible after the documented BOA-quantification/offset handling.
- **T2** — SCL alone misses low cloud/fog enough to matter (test with the cloud-probability ensemble; D5/D10 open item).
- **T3** — the ≥3-observation QC screen separates usable from unusable windows (D12 calls it a *proposed* screen, not accuracy evidence).

### 1.5 Can the pilot code be reused?

**Yes, with declared limits.** `notebooks/02_sentinel2_readiness_pilot.py` (restored and hash-verified against the project repository) is reusable for catalogue/seam/metadata work and for reproducing the SCL point reads.

**Original audit:** the D11 script and `outputs/pilot/stage3_existing_pilot_audit_20261125.json` are absent from the old repository. The D11 corrections remain in the decision log. The new `notebooks/00_audit_existing_pilot.py` refreshes the Copernicus catalogue and checks it against the archived dates (§5.1); it documents a new retrieval.

**Verdict on Task A:** the pilot legitimately establishes *availability and mask behaviour at points*, nothing about full-area composite quality. Sample-point results must never be presented as representative of the study area.

---

## 2. Task B — Reflectance-compositing experiment

### 2.1 Design actually executed (per D12)

- **Windows:** seven purposive 5.12 km windows — `afi_complex`, `afi_river`, `mbe`, `okwangwo`, `matrix_east`, `matrix_west`, `tile_seam` — each intersected with the Nigerian analytical envelope for statistics.
- **Dates:** at most four chronologically evenly spaced catalogue dates per month, **no scene-cloud filtering**. Reapplying the selection to `outputs/pilot/s2_pilot_seam_days_20261125.csv` reproduces all 40 dates in the saved Afi completion table. The seam table has daily dates, not the original per-product catalogue.
- **Periods:** contiguous `2020-11-01→2021-02-28` and `2023-11-01→2024-02-29`, their Dec–Feb subsets, plus Jan–Feb 2020/2024 assessed separately. No 2019/2025 observations.
- **Preprocessing:** product XML BOA quantification and per-band offsets applied; 10 m target grid; 20 m SCL/SWIR nearest replication; all-band nodata/QA before mosaicking; one observation per date; strict-SCL and 60 m halo (`clear_buffered`) sensitivities computed alongside.
- **Masks:** primary rejects SCL {0,1,3,8,9,10}; strict keeps {4,5,6,11} among primary-accepted pixels. The reconstructed buffered mask excludes cells within 60 m of SCL cloud/shadow classes {3,8,9,10}, using an aligned read halo before trimming to the window.

### 2.2 Measured results

**Retained base metadata (24 source records, 12 distinct dates × 2 tiles):** each source record carries item ID, sensing datetime, platform, processing baseline, quantification, per-band BOA offsets, the product-metadata URL and its SHA-256, unsigned asset URLs, access timestamp, read status and licence. These 12 base metadata files record no failures; only four still have paired arrays. The complete per-item table is missing from this copy.

**In-window clear fraction (median over 12 dates per window, base cache):**

| Window | primary | strict | 60 m buffered | notes |
|---|---|---|---|---|
| `matrix_east` | 0.886 | 0.761 | 0.766 | best-behaved window |
| `matrix_west` | 0.839 | 0.693 | 0.727 | |
| `afi_river` | 0.834 | 0.664 | 0.699 | |
| `okwangwo` | 0.787 | 0.670 | 0.637 | |
| `mbe` | 0.755 | 0.610 | 0.611 | |
| `tile_seam` | 0.713 | 0.575 | 0.551 | seam control window |
| `afi_complex` | 0.219 | 0.132 | 0.125 | **depressed by the missing northern footprint** (see 2.3) |

**Monthly subsets in the retained base metadata (pooled windows and years, including Jan–Feb 2020):**

| Window rule | distinct dates | median in-window clear (primary) | median clear (strict) | median scene cloud |
|---|---|---|---|---|
| Nov–Feb | 12 | 0.759 | 0.600 | 28.7 % |
| **Dec–Feb** | 8 | **0.947** | 0.722 | 19.4 % |
| Jan–Feb | 7 | 0.984 | 0.724 | 17.9 % |

Per-month medians: Jan 0.810, Feb 0.991, Dec 0.815, **Nov 0.559** (median scene cloud 50.9 %). November is the weakest month in both scene-level and pixel-level terms.

These are per-date fractions from a subset, before Afi completion. In the separate saved [Okwangwo seasonal figure](../outputs/figures/fig3_seasonal_composite_comparison.png), Nov–Feb retains more observations than Dec–Feb: **9.9 vs 7.1** usable observations/pixel in 2020/21, and **10.9 vs 9.8** in 2023/24. Dec–Feb is the preferred candidate for per-date yield; check the seasonal trade-off in per-pixel support and cloud/shadow QA before fixing the window.

**Scene cloud ≠ clear pixels over the study area (the experiment's key caution):** e.g. `afi_complex` on 2020-01-20 had **2.1 % scene cloud but only 0.523 in-window primary-clear**, because 124,928 of 262,144 cells were class-0 nodata from the out-of-footprint area; and on 2023-11-05 a 66.7 %-cloud scene gave 0.014 primary-clear. The relationship is not monotonic and must never be substituted for a per-pixel measure (`outputs/figures/fig6_scene_cloud_vs_clear_fraction.png`).

**Composited bands (late dry season `2023-11-01→2024-02-29`, saved crops, measured):**

| Window | shape | mean obs/pixel | min–max obs | band validity inside mask |
|---|---|---|---|---|
| `afi_complex` | 512×512 | **8.42** | 5–12 | 100 % for B02/B03/B04/B08/B11/B12 |
| `okwangwo` | 512×512 | **10.92** | 9–13 | 100 % |
| `matrix_east` | 512×512 | **10.90** | 9–13 | 100 % |

Sample surface-reflectance ranges include `afi_complex` B08 0.038–0.789, B11 0.052–0.744, and `okwangwo` B08 0.130–0.580. The Afi RGB preview shows a brightness step near the former northern edge of the southern rasters (700,020 m N). Its radiometric and cloud/shadow causes have not been resolved. The existing east–west seam diagnostic compares paired usable pixels in a different overlap, so it does not resolve the Afi step or demonstrate continuity throughout the envelope.

**Footprint repair (D12), 40 records, all `status=ok`:** the saved table reports **3,123,937 usable pixel-date observations** added by same-date **T32NMN** supplementation for `afi_complex`: 3,035,932 outside the base raster footprint and 88,005 inside it. All 15 surviving northern arrays match their recorded SHA-256 values; the three dates with both base and northern arrays reproduce the recorded addition counts. The archived active read-failure table has zero rows.

**Visual quality / artefacts:** `outputs/figures/fig3_seasonal_composite_comparison.png` (seasonal comparison), `fig8_tile_seam_check.png|pdf` (seam inspection), `outputs/compositing/preview_afi_complex_late_dry_season_20261125.tif` (4.4 MB preview, EPSG/CRS carried in the file), `composite_crops_20261125.npz` (crops + `n_obs` + inside-mask arrays for three windows).

### 2.3 What Task B does *not* establish

1. **Not a full-envelope assessment.** Seven purposive windows, 5.12 km each, inside a 1,302.0 km² envelope.
2. **Not a probability sample.** No inference to the envelope is licensed.
3. **Not a cloud-accuracy test.** No per-pixel cloud truth exists; SCL is treated as the primary mask only (D5).
4. **`afi_complex` base-cache statistics are footprint-limited.** The missing raster area north of 700,020 m N affects per-date fractions. Use the completion table and the saved final preview to assess the supplemented window.
5. **The 3-observation QC screen is proposed, not validated** (D12).
6. **Historical replay is incomplete.** The reconstructed modules passed tests and checks of available artifacts. Full provenance, complete temporal support and the original reference-data run cannot be verified from this copy (§5).

---

## 3. Task C — Is the forest-classification problem distinguishable?

### 3.1 The five candidate classes (task list) vs available evidence

| Task class | Sentinel-2 separability | Available independent evidence | Assessment |
|---|---|---|---|
| 1. Natural / semi-natural forest | Red-edge and SWIR are candidate predictors; red-edge was not read in the six-band pilot | **None locally** (zero independent labels) | **Not demonstrated** |
| 2. Other woody vegetation (plantations, shaded crops, agroforestry) | Spectral overlap with natural woody vegetation is a concern at 10–20 m | JRC commodity subtypes 81–86 are neither exhaustive nor locally date-matched | **Unproven and the highest-risk distinction** |
| 3. Non-woody vegetation / agriculture | Seasonal vegetation indices may help | WorldCover (derived, 2020/2021 only) for context | Plausible; needs labels |
| 4. Bare / built-up | Spectral responses may differ from vegetation; mixed pixels remain possible | OSM/context only | Plausible; needs labels |
| 5. Water | SCL 6 and water indices may help with open water | No independent local labels | Plausible; verify small and shaded water bodies |

### 3.2 The decisive question: natural forest vs other woody vegetation

Evidence pointing to **"not reliably, with what we have"**:

1. **No independent local labels exist** — `reference_data_assessment.md` §5: the independently labelled sample count is **zero**. Nothing in the repository can train or test the class-2/class-1 distinction.
2. **Contextual evidence actively warns against assuming it.** WCS pages document cocoa/banana farming *inside Afi* and farming/logging around Mbe — protection status is not a land-cover label.
3. **The promising discriminator (JRC commodity subtypes 81–86) is not yet usable:** decoded raster access unconfirmed, input provenance partly non-Landsat, no 2020/2024 sample-date match (§1.4 of the reference assessment).
4. **Reflectance-only evidence cannot separate structure.** The measured crops show plausible vegetation ranges but nothing that identifies *naturalness*; natural forest, tree crop and secondary regrowth can share red-edge/SWIR space in this region.
5. **Methodology §4.2 already anticipates this outcome** and requires collapsing to a binary woody/tree-cover endpoint if tree crops cannot be separated — with every claim, title and conclusion changed accordingly.

**Conclusion for Task C (recommendation, not a measured result):** with the current evidence, the defensible primary endpoint is **woody cover** (woody vs non-woody, plus water/bare-built context classes), *not* "natural forest". A natural-forest endpoint becomes supportable **only if** independently interpreted, date-matched labels capable of separating natural forest from plantations/agroforestry are acquired. This is an unmet evidence gate, **not** a proof that the distinction is impossible in principle.

Scientific consequences of choosing woody cover (must be carried into every downstream claim):
- fragmentation/connectivity results describe **woody-cover** patches, not natural forest and not gorilla habitat;
- "forest loss" becomes "woody-cover loss", which is a broader and less dramatic quantity;
- the study's policy relevance shifts from primary-forest protection to **woody-cover maintenance**, which must be stated, not hidden;
- no result may be described as demonstrating gorilla presence, movement or occupancy.

---

## 4. Readiness scorecard

| Gate | Status | Basis |
|---|---|---|
| Boundaries & envelope (D1/D1b/D2) | ✅ Adopted | four WDPCA polygons, concave-hull envelope 1,302.0 km² |
| Catalogue availability 2020–2024 | ✅ Demonstrated | 1,466 records / 359 dates / 4 tiles |
| Per-pixel valid observations in window | ✅ Demonstrated at points | 19.99/20 worked example; composites 8.4–10.9 obs/px |
| Reflectance compositing on real study windows | ✅ Demonstrated (bounded) | 7 windows, 0 failures, 40/40 footprint repairs ok |
| Seasonal window choice | 🟡 Favourable, **not pre-registered** | Dec–Feb > Nov–Feb on clear fraction; D6 pending |
| Tile/baseline radiometric harmonisation | 🟡 Bounded QA | BOA offsets applied and paired overlap differences recorded (`fig8`); no envelope-wide demonstration |
| Cloud ensemble beyond SCL | ❌ Not done | D5/D10 open: no cloud-probability layer yet |
| Class separability (natural vs other woody) | ❌ Unproven — no labels | §3 |
| Independent reference dataset | ❌ **Zero labels** | `reference_data_assessment.md` §5 |
| Validation design (protocol) | ✅ Specified | spatially balanced, blocked, probability-based (§4 of that document) |
| Re-executable pilot pipeline | 🟡 Code tests pass; historical replay blocked | missing catalogue, manifests and cache pairs (§5) |
| Annual 2020–2024 mapping | 🟡 Catalogue availability only | full-area support by year and independent labels remain unverified; 2022 was outside the reflectance tests |

---

## 5. Technical integrity findings from this workspace copy

Recorded because readiness includes reproducibility:

1. **Environment rebuilt on a new machine.** Python 3.10.11 installed; a fresh workspace-root `.venv` created with a curated `requirements.txt` and a pinned `requirements-lock.txt`; import/CRS/raster smoke tests pass; `pip check` clean. No Windows security setting was changed. This supersedes the "keep the root venv" note (D9) *for this machine* — see `environment_setup_report.md` §8.
2. **37 repository files were missing from the workspace copy** and have been restored from the project repository pinned to commit `cf5d583`, every file verified against its Git blob SHA-1 and scanned (no executable headers, no obfuscation, no encoded/script payloads).
3. **Reconstructed code:** `preprocessing.py`, `pilot_completion.py` and the required `visualization.py` functions in `src/cross_river_gorilla/`, plus the bounded pilot settings in `config/project_config.yaml`. Their contracts were recovered from source callers, tests, the decision log and surviving cache formats. The 3.12 completion bytecode was inspected as data for names and cache contracts; it was not executed. These are reconstructed sources, not recovered originals.
4. **Verification:** all **30 available source tests passed** under Python 3.10.11. The retained-evidence validator checked three NPZ windows, found a pixel-for-pixel match with the surviving Afi GeoTIFF, and reconciled all 40 footprint rows. Further offline checks matched 28 base window/date QC rows to paired masks and reproduced three real same-date merge counts. The Okwangwo and eastern-matrix GeoTIFFs are absent; both windows are preserved in the NPZ.
5. **Historical replay:** the original per-product audit, run manifests and most paired crops are still missing. The old GitHub repository was checked across its only commit, branches, tags, releases and Actions artifacts. Full validation of the original run requires its original inputs and source versions. The fresh checks below have their own hashes and dates.

To repeat the offline checks from the workspace root:

```powershell
$project = 'flood cross river/habitat conservation/cross-river-gorilla-forest-connectivity'
.\.venv\Scripts\python.exe -B -m pytest "$project/tests"
.\.venv\Scripts\python.exe -B "$project/notebooks/05_validate_readiness_outputs.py" --date 20261125 --retained-evidence
```

### 5.1 New evidence generated after checking the previous repository

- **Catalogue:** [the 20261127 CDSE audit](../outputs/pilot/stage3_catalogue_audit_20261127.json) records **1,465 products across the same 359 dates and 1,436 tile/date pairs** as the archived date inventory. The archived report lists 1,466 products. All 40 original pilot dates are reproduced by the four-per-month selection rule on the fresh catalogue. The new CSV is at `data/interim/s2_l2a_catalogue_2020_2024.csv`; the audit records the query partitions and CSV checksum.
- **Reference products:** [window counts](../outputs/reference/reference_window_stats_retained_20261127.csv) and [source checksums](../outputs/reference/reference_summary_retained_20261127.json) record actual WorldCover 2020/2021 and Hansen v1.12 reads for Afi Complex, Okwangwo and Matrix East. These checks use the retained reflectance preview and have their own provenance. The independent label count is zero.
- **Fresh reflectance repeat:** after grouped recovery, the separately dated ten-date sample finished with **70 of 70 readable window/date records**, **10 of 10 northern Afi windows** and zero active read failures. The [offline report](../outputs/reports/stage3_output_validation_20261127.json) covers 42 period/window composites and three recomputed preview medians. The original 20261125 run remains documented separately (D18–D19).
- **Software and file checks:** all **34 source tests** passed after the recovery improvements. Microsoft Defender scanned the refreshed catalogue, reference outputs and recovery/northern-window caches.

## 6. Visual evidence (Task F)

| Figure | Evidence |
|---|---|
| 1. Study area | [Four conservation areas and the analytical envelope](../outputs/maps/working_boundaries_and_envelope.png) |
| 2. Reflectance preview | [Six-band pilot composite, displayed as true colour in three windows](../outputs/figures/fig2_example_reflectance_composite_20261127.png) |
| 3. Seasonal comparison | [Okwangwo Nov–Feb and Dec–Feb composites](../outputs/figures/fig3_seasonal_composite_comparison.png) |
| 4. Usable observations | [Per-pixel counts in three windows](../outputs/figures/fig4_valid_observation_coverage_20261127.png) |
| 5. Reference comparison | [Okwangwo: archived Sentinel-2 reflectance with newly read WorldCover 2021 and Hansen year-2000 canopy](../outputs/figures/stage3_retained_20261127/fig5_reference_data_comparison.png). See the [reference-data assessment](reference_data_assessment.md#2-measured-window-statistics-this-stage) for the different data dates and supports. |

---

## 7. Task A–C findings for the owner

1. **Usable composites across the study area?** Demonstrated in bounded windows. The three retained previews have means of 8.42–10.92 usable observations/pixel and finite values in all six bands inside the envelope. Full-envelope coverage remains untested.
2. **Which seasonal window?** **Dec–Feb** is the candidate based on the retained base metadata (0.947 vs 0.759 median clear fraction); Nov–Feb retains more observations in the Okwangwo comparison. Assess this trade-off before pre-registration and before inspecting any change result.
3. **Natural forest vs other woody vegetation?** **Not distinguishable with current evidence** — no independent labels; recommend a **woody-cover** endpoint (method recommendation §1).

The remaining verdict, including Tasks D–F and the final **PROCEED / DO NOT PROCEED YET** decision, is issued in `classification_method_recommendation.md` §7 and summarised for the owner with the next stage.
