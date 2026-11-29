# Manuscript outline

**Project:** Recent Forest-Cover Dynamics and Forest Structural Connectivity across the Nigerian Cross River Gorilla Landscape, 2020–2024
**Purpose:** Structured outline only — no manuscript text, no results beyond the completed analyses, and no citations beyond those already verified in the [literature review](literature_review.md). Prepared alongside the cartographic refinement of the project figures.

---

## 1. Working title

> **Recent forest-condition change and forest structural connectivity across the Nigerian Cross River gorilla landscape, 2020–2024**

The title follows the framing already adopted in the literature review (Section 6): "forest structural connectivity", never "gorilla corridor" or "habitat connectivity", and no first-study claim. An alternative shorter form for a shorter-format journal:

> **Mapped forest condition and structural connections in the Afi–Mbe–Okwangwo landscape, 2020–2024**

## 2. Main contribution statement

The paper's contribution is a **reproducible, same-release 2020–2024 comparison of mapped forest condition and forest structural connectivity** covering a fixed, documented Nigerian envelope that includes all four working conservation areas *and* the intervening landscape, with explicit sensitivity testing of forest definition, raster grain, neighbourhood and minimum patch area, plus a direct width test of the mapped connections between localities.

This contribution is incremental and transparent by design. It builds on earlier forest and connectivity studies of the same landscape; it does **not** depend on a first-use or novelty claim (consistent with the project gap assessment and the JRC report's contribution statement).

## 3. Research questions

1. **Forest condition.** How did mapped forest condition (undisturbed, degraded, deforested, regrowth) change across the Nigerian analytical envelope and within each working conservation area between 2020 and 2024?
2. **Disturbance distribution.** Where and in which years did mapped degradation and deforestation transitions concentrate, and how did the intervening matrix compare with the protected localities?
3. **Patch configuration.** How did fragmentation indicators (edge density, largest-patch share, effective mesh size, patch counts) change between the endpoints, and are the directions robust to grain, neighbourhood and minimum-patch sensitivity settings?
4. **Structural connections.** Do the mapped forest connections between all six pairs of Afi Mountain, Afi River, Mbe Mountains and Okwangwo persist under increasingly demanding width tests in 2020 and 2024, with and without degraded forest?
5. **Targeted cross-check.** What does a matched, quality-screened Sentinel-2 comparison of the most vulnerable mapped connection show about the visual plausibility of the mapped bottleneck — without treating imagery as ground truth?

Each question maps to a completed, reproducible notebook stage (Sections 6–7 below). None asks about gorilla movement, occupancy or habitat suitability.

## 4. Study area and boundaries (section outline)

- The Nigerian Cross River gorilla landscape: Afi Mountain Wildlife Sanctuary, Afi River Forest Reserve, Mbe Mountains, Okwangwo Division of Cross River National Park, and the intervening matrix inside a reproducible concave-hull envelope clipped to Nigeria (~1,302 km², EPSG:32632).
- Working analytical boundaries from WDPCA/Protected Planet polygons; always labelled provisional, not legally surveyed (D1/D1b/D2).
- Why the intervening landscape, not protected-area centroids, is the analytical subject (action-plan framing, Oates et al. 2007; Dunn et al. 2014).

## 5. Data (section outline)

- **Primary:** EC JRC Tropical Moist Forest Annual Change Collection v1.2025 (Landsat-based), tile AFR ID53 N10 E0; annual classes 2020–2024; native nominal 30 m; one retrospective release whose observation history runs through 2025 even for earlier display years (Vancutsem et al., 2021).
- **Cross-check:** Sentinel-2 Level-2A surface reflectance, Collection 1 COGs via Earth Search; four matched January–February dates per endpoint in a 3.2 km window; ≥3 observations at every 10 m pixel.
- **Boundaries:** WDPCA working polygons (28 Nov 2026 recovery), retained concave envelope (25 Nov 2026), geoBoundaries Nigeria ADM0.
- **What is deliberately absent:** no accuracy assessment of the JRC product at this site; no local classification of our own; no reference labels.

## 6. Methods (section outline)

1. **Condition accounting.** Annual class assignment on a common valid-support grid (1,466,111 valid cells); endpoint and annual transition matrices; shares by reporting area.
2. **Disturbance concentration.** First annual transition per cell; area share of degradation/deforestation per 0.05° cell with ≥25% valid coverage.
3. **Patch configuration.** Connected components under fixed four-neighbour adjacency; edge density, effective mesh size, largest-patch indices; 36-setting sensitivity per endpoint (3 forest definitions × 30/90 m grain × 4/8 neighbours × 0/0.5/5 ha minimums).
4. **Structural connections.** Four-connected labelling of centres of chessboard-distance squares (1–35 cells) for forest definitions "undisturbed" and "undisturbed + degraded"; pair persistence by width; last supported odd width per pair; limiting-section tracing; envelope-edge halo check.
5. **Targeted Sentinel-2 cross-check.** Local SCL gate, median-of-4 composites with fixed stretches, display-only JRC overlay at fixed 2024 candidate markers — explicitly a visual cross-check, not validation (D22).

## 7. Results (section outline — completed findings only)

- **Condition (full envelope):** undisturbed share **86.60% → 83.78%**, degraded **7.75% → 9.92%** (2020 → 2024); **~3,831 ha (2.94%)** of valid area carries at least one mapped degradation or deforestation transition.
- **Distribution:** the **intervening matrix has the highest affected share (5.94%)**, ahead of Afi River (5.00%) and Afi Mountain (2.98%); Okwangwo is lowest (0.85%).
- **Patch configuration:** **edge density increased and the largest patch's share declined in every tested setting** (broad definition: +0.83–4.03 m/valid ha; −0.40–0.69 percentage points); patch-count direction is not invariant.
- **Structural connections:** **all six pairs still pass the one-cell test** at both endpoints under both forest definitions. Maximum supported width **declined for 5 of 6 pairs (undisturbed-only) and 6 of 6 pairs (including degraded)**. At ~507 m one of six pairs survives on undisturbed forest alone in 2024 versus four of six including degraded. **Afi Mountain–Mbe and Afi Mountain–Okwangwo are the most vulnerable**: they drop to one cell (undisturbed) in 2024 and share a limiting section in the working Afi River Forest Reserve (~9.0271° E, 6.2392° N); the same pairs supported **15 cells (~447 m) in 2020 versus 7 cells (~209 m) in 2024 when degraded forest is included**.
- **Sentinel-2 cross-check:** adequate matched coverage (100% of the window and central 600 m in both years); both years show a real linear opening near the candidate, but **no broad narrowing of the connection is visible 2020 → 2024**, and the imagery cannot confirm a break as narrow as one JRC cell.

## 8. Discussion (section outline)

### 8.1 Relation to Bergl et al. (2012)

Bergl et al. mapped habitat and least-cost corridors across the Nigeria–Cameroon landscape from a single 2003 Landsat scene, reported ≥90% class accuracy against 449 GPS control points, and identified the Afi–Mbe link as especially fragile (~750 m wide in places) before testing predictions with field surveys. Our work does not repeat corridor modelling; it asks whether the *recent structure* of the mapped Nigerian network changed over 2020–2024 and finds the Afi-centred links again the most fragile part of the picture — consistent in direction, but from a different product, period and method, and not a direct comparison of numbers.

### 8.2 Relation to Imong et al. (2014)

Imong et al. established the crucial distinction between **structural connectivity** (from land cover) and **potential functional connectivity** (land cover plus modelled human pressure), across the full range through 2010, with reported accuracies of 80–92% and an explicit caveat that permeability was assumption-dependent. Our study measures structural connectivity only; any functional-connectivity statement remains scenario territory and is out of scope here. This is the closest conceptual predecessor, and the manuscript must cite it when defining terms.

### 8.3 Relation to Fitz et al. (2022)

Fitz et al. quantified fragmentation in Cross River National Park through 2020 (patch number up, mean patch size down, total edge up in Okwangwo, with mixed-sensor 2020 imagery and no error propagation). Our patch-configuration results extend a comparable metric logic to the *whole Nigerian landscape including the matrix*, on a single-product, common-support basis with explicit grain/neighbourhood/minimum sensitivity, and pair it with a connection-width test that patch metrics alone cannot provide. Fragmentation analysis itself is not new; the integrated extent and the width test are the additions.

### 8.4 Interpretation boundaries (woven through, not a separate claim)

- Forest condition change ≠ habitat change for any species.
- Structural connectivity (mapped forest arrangement) ≠ ecological connectivity; potential functional connectivity was not modelled and confirmed ecological connectivity was **not measured**.
- Mapped connection ≠ gorilla movement; supported raster width ≠ field corridor width; a candidate limiting section is not a confirmed bottleneck.
- Undisturbed ≠ pristine; degraded ≠ undisturbed (though degraded forest demonstrably contributes mapped width).
- Sentinel-2 visual agreement ≠ ground truth; no local classification accuracy estimate exists for this study.

## 9. Limitations (section outline)

- Provisional working boundaries (D1) and a concave analytical envelope that is an analytical construct, not an official corridor (D2).
- JRC v1.2025 is one retrospective Landsat release: no local accuracy estimate, no independent change validation, display years inherit observations through 2025.
- Width tests describe topology of a classified raster at ~30 m; results are sensitive to forest definition, grid orientation and boundary version; metre values are approximate square sides, not surveyed strip widths.
- The Sentinel-2 cross-check covers one 3.2 km window, four dates per year, January–February only; residual haze noted in the 2020 composite; it is not a ground survey.
- No field, telemetry or genetic evidence enters the analysis; published genetic work speaks to *past* gene flow only.

## 10. Figure plan (with captions)

| # | Figure | Source | Caption (draft) |
|---|---|---|---|
| 1 | Working conservation-area boundaries and analytical landscape envelope | `outputs/maps/working_boundaries_and_envelope.png` | The four WDPCA working polygons (Afi Mountain WS, Afi River FR, Mbe Mountains, northern Okwangwo component of CRNP) and the concave analytical envelope (~1,302.0 km², clipped to Nigeria) in UTM zone 32N (EPSG:32632), with the alternative convex hull shown for comparison, a Nigeria locator inset, scale bar and north arrow; boundaries are provisional working analytical boundaries, not legally surveyed, and the envelope is an analytical extent, not an official or confirmed gorilla corridor; sources recorded in `boundary_source_register.csv`. |
| 2 | Sentinel-2 composite panels with locator inset | `outputs/afi_bottleneck_sentinel2/sentinel2_composite_panels.png` | True-colour and colour-infrared median-of-4 composites for matched Jan–Feb 2020 and 2024 dates over the 3.2 km window (10 m, EPSG:32632); identical stretches, ≥3 observations per pixel per year; thin haze remains in part of the 2020 composite (19 Feb acquisition) and 3 Feb 2024 is low contrast; header locator pair shows Nigeria (geoBoundaries ADM0) with the envelope position and the Afi River FR with the red Sentinel-2 window box; candidate markers are fixed 2024 JRC-derived positions; contains modified Copernicus Sentinel-2 data. |
| 3 | JRC–Sentinel-2 overlay | `outputs/afi_bottleneck_sentinel2/jrc_tmf_overlay.png` | Display-only overlay of JRC TMF annual classes (nominal 30 m) on Sentinel-2 colour infrared (10 m), both years, fixed 2024 markers; **visual comparison only, not an independent accuracy assessment**; class hues match the landscape maps (tones lightened for transparency); source EC JRC TMF v1.2025 (Vancutsem et al., 2021); working site outlines UNEP-WCMC/IUCN. |
| 4 | Forest condition 2020 and 2024 | `outputs/tmf_v1_2025/forest_condition_2020_2024.png` | Native nominal 30 m annual classes on common valid support; undisturbed/degraded/deforested/regrowth/water/other; grid EPSG:4326; source EC JRC TMF v1.2025. |
| 5 | Mapped changes in forest condition 2020–2024 (disturbance and regrowth) | `outputs/tmf_v1_2025/disturbance_and_regrowth.png` | First annual transition to each mapped condition (A degradation, B deforestation, C regrowth; legend years 2021–2024) and concentration of degradation or deforestation in 0.05° cells with ≥25% valid coverage (D). |
| 6 | Continuous mapped forest patches | `outputs/tmf_v1_2025/continuous_forest_patches.png` | Largest retained patch vs other patches at nominal 30 m, four side neighbours, 0.5 ha minimum, both forest definitions, both endpoints. |
| 7 | Bottleneck width map | `outputs/tmf_bottlenecks/forest_width_bottlenecks.png` | Representative routes for pairs failing the 35-cell test (or narrowest pairs), with potential-bottleneck points and limiting site contacts; raster measurements only; a segment may be shared by several pairs; points are not demonstrated unique cuts nor corridor claims. |

Figures 2–7 are exported at 300 dpi PNG with scale bar, grid north arrow, CRS and source lines in-figure and left-aligned bold titles; class hues are shared across the JRC figures. Figure 1 is a 200 dpi PNG (also retained as PDF) with a centred title. The locator inset in Figure 2 draws only when the three local boundary files listed in the [README](../README.md#public-files-vs-locally-required-inputs) are present; the committed PNG was generated with them present.

## 11. References and reproducibility

**Citations used in this outline** (all verified in [`literature_review.md`](literature_review.md), Section 7):

- Bergl, R. A., Warren, Y., Nicholas, A., Dunn, A., Imong, I., Sunderland-Groves, J. L., & Oates, J. F. (2012). *Oryx, 46*(2), 278–289. https://doi.org/10.1017/S0030605310001857
- Imong, I., Robbins, M. M., Mundry, R., Bergl, R. A., & Kühl, H. S. (2014). *American Journal of Primatology, 76*(10), 978–988. https://doi.org/10.1002/ajp.22287
- Fitz, J., Adenle, A. A., & Ifejika Speranza, C. (2022). *Ecological Indicators, 139*, 108943. https://doi.org/10.1016/j.ecolind.2022.108943
- Vancutsem, C., et al. (2021). *Science Advances*. https://doi.org/10.1126/sciadv.abe1603 — cited for the JRC TMF product only, as already used in the README and reports.
- Oates et al. (2007) and Dunn et al. (2014) action plans — cited for landscape framing (Section 4), as already used in the literature review.

`manuscript/references.bib` stays empty until each entry is added from these verified records (verified-entries-only rule).

**Reproducibility records to cite or link:** `outputs/tmf_v1_2025/run_manifest.json`, `outputs/tmf_bottlenecks/run_manifest.json`, `outputs/afi_bottleneck_sentinel2/run_manifest.json`, `outputs/figures/figure_manifest_20261127.json`, the three stage reports, and the reproduce sections of the README.

---

**Status:** outline only. No manuscript prose has been drafted; every number above is copied from the completed stage reports and their tables.
