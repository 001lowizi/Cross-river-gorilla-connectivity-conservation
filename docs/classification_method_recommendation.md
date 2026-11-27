# Classification method recommendation (Stage 3, Task E) and readiness verdict

**Project:** Recent Forest-Cover Dynamics and Forest Structural Connectivity across the Nigerian Cross River Gorilla Landscape, 2020–2024
**Date:** 27 November 2026
**Evidence inputs:** `classification_readiness_report.md` (Tasks A–C and F), `reference_data_assessment.md` (Task D), `methodology.md`, `research_decision_log.md` (D11–D15), `outputs/pilot/*`, `outputs/compositing/*`, and the QC figures.
**Status:** recommendation only. **No classifier, land-cover map or map-accuracy estimate has been produced.**

---

## 1. Recommended class scheme

**Primary endpoint: woody cover** (binary), with context classes retained for masking and reporting.

| Class | Definition used | Why |
|---|---|---|
| **1. Woody cover** | tree or woody-shrub canopy, natural or planted, above the canopy threshold to be pre-registered | a candidate endpoint that does not require distinguishing natural forest from woody agriculture; it still needs independent labels |
| **2. Non-woody vegetation** (cropland, grass, herbaceous wetland) | vegetation without woody canopy | spectral and seasonal differences are hypotheses to test with labels |
| **3. Bare / built-up** | exposed soil, settlements, infrastructure | candidate grouping; verify mixed pixels and sparsely vegetated surfaces |
| **4. Water** | open water | water indices and SCL 6 can support screening; verify with reference observations |
| **(mask) cloud, shadow, nodata, no-observation** | never a land-cover class | methodology §4.2 |

**The natural-forest version of class 1 is *not* adopted**, because:
- no independent, date-matched labels exist to train or validate the natural-vs-planted distinction;
- the strongest available discriminator (JRC commodity subtypes 81–86) has unverified pixel access, non-fully-Landsat provenance and no 2020/2024 sample-date match;
- cocoa/banana farming occurs *inside* Afi, so protection status cannot substitute for a label.

**Rule that flips this:** if independently interpreted, date-matched high-resolution or field labels capable of separating natural forest from tree crop/agroforestry are acquired, the hierarchy of methodology §4.2 (natural/closed forest; disturbed/secondary open forest; tree crop; cropland/shrub/grass; built/bare; water) may be attempted — with its own validation. Until then, **every product, figure, title and claim says "woody cover", never "natural forest", "primary forest" or "gorilla habitat".**

This directly answers the task's instruction to choose a more defensible endpoint if needed, and the scientific consequences are carried in §6.

---

## 2. Annual maps vs endpoint comparison

**Measured data availability:** the catalogue records dry-season acquisitions in all five years (71–73 catalogue dates per calendar year, counting all seasons). The reflectance test covered sampled periods in 2020, 2021, 2023 and 2024; it did not test 2022 or establish comparable usable coverage across the full envelope. Five annual maps remain a possibility to test (D7, D11 and D15).

**Recommended decision (changed by Task D evidence):**

1. **First deliverable: a 2020 vs 2024 endpoint comparison** of woody-cover condition and change.
   - Start by comparing identically defined Jan–Feb 2020 and Jan–Feb 2024 windows. Both stay within the study period. Treat the contiguous Dec–Feb season comparison separately and label it by season, since a December for the 2020 endpoint would otherwise fall in 2019.
   - Each endpoint can receive its own probability validation sample; five annual maps with the same zero-label starting point would multiply unvalidated claims.
2. **Consider annual 2020–2024 maps** once each year has a reference sample and per-pixel seasonal-QC coverage using the final cloud-screening approach. Treat ≥3 observations as a proposed screen (D12), with an assessment of the affected area and residual cloud.
3. **Retain endpoint-only scope** if the two endpoints pass these gates but intervening years do not.

Independent labels are the immediate scientific constraint. Annual and full-envelope pixel support also need to be measured.

---

## 3. Recommended classification approach

- **Model:** Random Forest as the primary model (Belgiu & Drăguţ, 2016 — a suitable baseline, not automatically superior), compared against **one** simpler benchmark (regularised logistic regression for the binary woody-cover endpoint) on identical spatial folds. No deep learning, no extra satellite missions (D3, task §11).
- **Multi-year design:** one harmonised model with pooled, balanced training across years; year- and tile-held-out diagnostics; **spatially blocked, nested** cross-validation for hyperparameters. Five independent yearly models are avoided so that model differences are not mistaken for forest change.
- **Outputs:** class probabilities, checked for calibration on held-out spatial blocks, plus an `uncertain` category. Report the fraction flagged by observation support or uncertain probabilities, and estimate per-class and area uncertainty on the probability sample (methodology §7.2).
- **Post-processing:** minimum mapping unit applied *after* prediction with unfiltered/filtered sensitivity reported; no arbitrary majority filter before validation; temporal consistency flags for implausible one-year reversals, never silent erasure of real disturbance.
- **Implementation environment:** `scikit-learn 1.7.2` is already installed in the workspace `.venv` — no new dependency (Task E's "achievable with the current Python environment" requirement is met).

---

## 4. Training and validation design (summary of Task D's recommendation)

1. **Sampling frame:** the adopted 1,302.0 km² envelope; WorldCover/Hansen used **only for allocation/stratification**, never as labels.
2. **Two separated datasets:** model-tuning samples (spatially grouped, 2–5 km blocks as a planning value pending an estimated autocorrelation range) and an untouched, probability-based final validation panel selected *before* model/feature decisions.
3. **Labels:** independently interpreted, date-matched imagery of a different sensor than Sentinel-2 (or field data), with a frozen labelling snapshot (source, date, interpreter, class rules, edge-case protocol) and blinded adjudication.
4. **Size:** derived from a precision target for the actual estimator and class proportions; the independent-binomial `n≈385` for ±5 pp is planning arithmetic only, not a guarantee.
5. **Reporting:** weighted confusion matrix, overall accuracy with CI, per-class producer's/user's accuracy, area-adjusted class areas (Olofsson et al., 2014), and nonresponse/unknown handling with weights. **Change is validated separately** (persistent woody, persistent non-woody, loss, gain).
6. **Prohibitions:** no random pixel splits across neighbouring cells, no derived product used as both training source and "independent" validation, no accuracy figure before validation, no replacement of cloudy samples with convenient neighbours.

**Current status:** design ✅ (this document + `reference_data_assessment.md` §3–4), acquired labelled dataset ❌ (zero samples).

---

## 5. Minimum useful feature set

Retain only features justified by the class problem and available QA:

1. Start with per-band medians for **B02, B03, B04, B08** (10 m) and **B11, B12** (20 m nearest-replicated to the common 10 m grid), with BOA offsets applied.
2. Evaluate NDVI and NDMI as vegetation and moisture predictors. Add an index or seasonal statistic only if it improves transfer on spatial and year-held-out data.
3. Use per-pixel **valid-observation count** for quality screening and sensitivity reporting. Check whether low counts are clustered by terrain, year or tile before considering them as model features.
4. Use terrain elevation, slope and illumination to diagnose terrain-shadow artefacts (methodology §5.3).
5. Explicitly **not** in the first model: Sentinel-1 (only if the cloud pilot proves it necessary), red-edge bands (only if separability testing shows they earn their variance), resistance surfaces, deep features.

Redundancy removed by permutation importance/stability on the spatial folds, with the **same predictor definition across all years**.

---

## 6. Scientific consequences of the recommended endpoint (must be stated in outputs)

- Results describe **woody-cover condition and change**, not natural-forest loss and not habitat quality.
- Structural connectivity metrics describe **patch arrangement of woody cover**; potential functional connectivity remains optional; **confirmed ecological connectivity and gorilla movement/occupancy are never claimed** (D3).
- "Woody-cover loss" ≠ deforestation of primary forest; policy messaging must not blur this.
- Because no accuracy exists yet, no area, rate or fragmentation statistic may be published as a result — only as a provisional, clearly unvalidated pilot quantity.

---

## 7. Readiness verdict

### 7.1 The eight questions

1. **Can we produce usable Sentinel-2 composites across the study area?** The three saved previews had means of **8.42–10.92 usable observations per pixel** and finite values in all six bands inside the tested windows. The Afi footprint table records same-date completion on 40 dates. Full-envelope usable coverage and seam continuity still need verification.
2. **Which seasonal window, and why?** **December–February is the leading candidate**: median per-date clear fraction in retained base metadata was **0.947** versus **0.759** for Nov–Feb. Nov–Feb retained more observations at Okwangwo in the two seasonal comparisons. Choose and pre-register after checking residual cloud and pixel coverage, before inspecting any change result.
3. **Can we distinguish natural forest from other woody vegetation?** **Not with current evidence** — zero independent labels; the discriminating sources are unverified. Endpoint = **woody cover**.
4. **What independent reference data can we actually use?** **None yet.** Hansen GFC v1.12 and JRC TMF core trajectories are independent-*sensor* (Landsat) comparisons for corroboration/stratification only; WorldCover and Dynamic World are Sentinel-derived and cannot validate a Sentinel-2 map; high-resolution imagery is a *potential* route with unconfirmed dates/terms; Nigerian partner field data: none confirmed. Labelled sample count: **0**.
5. **Is annual mapping 2020–2024 defensible?** **Not yet.** Catalogue availability is established; comparable full-envelope reflectance coverage and labels are not. Prioritize matched 2020 and 2024 endpoints once prerequisites are met.
6. **Classification and validation strategy?** Random Forest + one logistic benchmark, harmonised multi-year model, spatially blocked nested CV, probability outputs, minimum features (§5), and a probability-based spatially separated validation panel with area-adjusted reporting (§4).
7. **Remaining scientific risks:** zero independent reference labels, untested natural-versus-planted separability, residual haze/cloud/terrain shadow, cross-tile or processing-baseline effects, purposive spatial sampling, incomplete historical provenance and provisional WDPCA boundaries.
8. **What should the next stage be?** **Acquire independent reference evidence and complete reproducible QC** (see §7.2). Then run one small labelled woody-cover pilot before a production decision.

### 7.2 Recommended next stage (in order)

1. Obtain the original catalogue and manifests or create a separately dated, bounded run with frozen inputs and intact provenance. The reconstructed helpers already pass the offline tests; retained checks and remaining replay gaps are listed in `classification_readiness_report.md` §5.
2. Obtain date-matched independent imagery or field observations, verify permitted use, and freeze the interpretation protocol and probability-sample design. Use JRC/Hansen reads separately for comparison and stratification.
3. Assess cloud-probability and shadow masking, target the Afi north–south seam in QC, and compare per-pixel support under each candidate window. Fix the operational class definition, canopy threshold and matched endpoint dates before interpreting change results.
4. Run a **small labelled woody-cover pilot** on 2–3 windows for the 2024 endpoint. Report its held-out confusion matrix and uncertain area, then decide whether to expand to a validated endpoint comparison or annual mapping.

### 7.3 Final recommendation

The saved pilot demonstrates usable reflectance in selected windows. There are **zero independent, date-matched labels**, and full-envelope, year-by-year coverage has yet to be checked. Before production, complete the reproducible QC run, acquire defensible reference labels, pre-register the woody-cover definition and dates, and assess the small labelled pilot.

**DO NOT PROCEED YET.**
