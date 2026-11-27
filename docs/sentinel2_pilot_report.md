# Sentinel-2 readiness pilot report

**Run date:** 25 November 2026
**Script:** `notebooks/02_sentinel2_readiness_pilot.py`
**Scope:** Readiness test only — no classification, no full-scene downloads, no change results inspected.

---

## 1. What was tested

Per `next task.md` §5, the pilot answers five questions:

1. Are usable L2A observations available for 2020–2024?
2. Does the cloud/shadow mask (SCL) work on real pixels?
3. How many valid observations does each pixel actually get at representative locations?
4. Do the four MGRS tiles combine without a seam problem?
5. Is a 2020-vs-2024 seasonal comparison feasible, and should we build five annual maps or only endpoints?

## 2. Method (short)

- **Catalogue:** the existing CDSE OData audit was reused, not re-searched (1,466 L2A records, 359 distinct dates, 2020-01-01 → 2024-12-31, four tiles).
- **Sample points:** the six pilot points from the boundary pipeline (`pilot_sample_points_20261125.geojson`): `afi_mountain`, `afi_river`, `mbe`, `okwangwo`, `matrix_west`, `matrix_east`.
- **Dates read:** 4 representative dates per year × 5 years = **20 dates** (all-four-tile days first, then lowest scene cloud cover).
- **Pixel access:** Planetary Computer STAC + SAS-signed COG **window reads** of the SCL band only (256 m box → 13 × 13 px at 20 m). No CDSE credentials exist in this environment, so PC is the pixel source (decision D4). Nothing was downloaded in full.
- **Primary mask:** reject SCL {0, 1, 3, 8, 9, 10} (nodata, saturated, cloud shadow, cloud medium/high, thin cirrus).
- **Strict mask (sensitivity):** keep only SCL {4, 5, 6, 11} (vegetation, bare, water, snow) — additionally rejects ambiguous class 2 (dark area) and 7 (unclassified).

**Total reads: 120** (20 dates × 6 points), all in-scene, zero read failures.

## 3. Results

### 3.1 Point → MGRS tile (seam check)

| Point | Tile |
|---|---|
| afi_mountain | T32NMM |
| afi_river | T32NMM |
| mbe | T32NMM |
| matrix_west | T32NMM |
| okwangwo | T32NNM |
| matrix_east | T32NNM |

- The envelope spans **two of the four catalogue tiles** (T32NMM, T32NNM). The other two (T32NMN, T32NNN) cover areas outside the sample points but inside the catalogue footprint.
- **All 359 catalogue dates have all four tiles present** (`n_tiles == 4` for every date, 2020–2024). There is no date where tiles are missing, so no seam is created by tile gaps.
- Per-year days observed: 2020 = 71, 2021 = 72, 2022 = 73, 2023 = 72, 2024 = 71 (5-day revisit, as expected).
- **Seam verdict:** mosaicking four tiles per date is feasible; the practical seam risk is radiometric/processing-baseline differences between tiles, not missing coverage. Baseline mix over the period: N0510 = 739 records, N0500 = 575, N0511 = 148, N0400 = 4 — re-baselining/normalisation must be handled in the full study (methodology §5).

### 3.2 Per-pixel valid-observation counts (worked example)

For `matrix_east` (169 pixels in the 256 m window), stacking all 20 read dates under the primary mask:

| Metric | Value |
|---|---|
| Dates stacked | 20 |
| Pixels | 169 |
| **Mean valid observations per pixel** | **19.99** |
| Min / max | 19 / 20 |
| Histogram | 20 valid: 167 px; 19 valid: 2 px |

Essentially every pixel in the window is valid on every read date. This is the strongest single result of the pilot: **within the dry-season candidate window, per-pixel observation counts are not a limiting factor** at representative locations.

### 3.3 Valid fraction per point (primary vs strict mask)

Mean valid fraction across the 20 read dates (169-px window):

| Point | Primary mask | Strict mask | Notes |
|---|---|---|---|
| afi_mountain | 0.9198 | 0.7095 | Two cloudy dates: 2021-02-28 (12/169 px), 2022-02-08 (55/169 px) |
| afi_river | 1.0000 | 0.8896 | — |
| mbe | 1.0000 | 0.7870 | — |
| okwangwo | 1.0000 | 0.9373 | — |
| matrix_west | 0.9675 | 0.8704 | 2021-02-28 = 59/169 px |
| matrix_east | 0.9994 | 0.8864 | 2020-02-14 = 167/169 px |

- **Primary mask:** 0.92–1.00 mean valid fraction. Even the worst point (afi_mountain) is >91%, driven by two individual cloudy dates, not persistent cloud.
- **Strict mask:** 0.71–0.94. The drop comes from SCL classes 2 and 7 (dark area / unclassified) being rejected — these are frequently shadows in dense forest and mixed pixels, so the strict mask is a useful lower bound but too aggressive as the default.
- **SCL classes observed across all reads:** {2, 4, 5, 7, 8, 9}. Classes 8/9 (cloud) appear only on the few cloudy dates; class 3 (cloud shadow) and 10 (cirrus) were never hit in these windows.

**Mask verdict:** the primary SCL mask behaves as intended and is adequate for the pilot. The full study should still add a cloud-probability layer and shadow buffers (SCL alone is known to miss low cloud/fog) — this stays an open item (decision D5/D10).

### 3.4 Seasonal yield: 2020 vs 2024 (metadata, all 359 dates)

Clear day = all four tiles present **and the day's minimum tile cloud ≤ 20%** (i.e. at least one tile that day is ≤20%; the stricter "every tile ≤20%" rule from the Stage-1 audit is a subset — 8 days in 2020, 11 in 2024).

| | 2020 | 2024 |
|---|---|---|
| Clear days (min tile cloud ≤20%) | **19** | **21** |
| Jan | 6 | 6 |
| Feb | 6 | 4 |
| Mar | 1 | 2 |
| **Apr–Oct** | **0** | **0** |
| Nov | 3 | 3 |
| Dec | 3 | 6 |
| Best month | January | January |

- **Zero clear days in April–October in both endpoint years.** The wet season contributes nothing usable at ≤20% scene cloud.
- **All usable observations fall in November–February** (plus a token 1–2 days in March).
- 2020 and 2024 have essentially identical yield (19 vs 21 clear days), so an endpoint comparison is not biased by one year being systematically cloudier.
- Consistent with the Stage-1 catalogue audit (Nov–Feb median tile cloud 7–42% vs 85–96% Mar–Oct).

## 4. Recommendation: five annual maps, endpoint as headline

**Recommendation: build five annual maps (2020–2024) from dry-season composites, with a 2020-vs-2024 endpoint comparison as the headline change statement.**

Reasoning:

1. **Every year has enough data.** Clear dry-season days exist in every year of the period (19–21 in the endpoint years; the intervening years show the same pattern in the catalogue), and pilot per-pixel valid counts in the window are ~20/20.
2. **Five maps answer objective 1 directly** ("extent and spatial distribution of validated forest/woody cover in each year 2020–2024") and let us distinguish a trend from a two-date difference.
3. **The endpoint comparison stays robust** as the headline: two well-observed, seasonally matched endpoints (Jan 2020 vs Jan/Feb 2024 style composites) support a defensible change statement even if intermediate years are later questioned.
4. **Endpoint-only is the documented fallback**, to be used only if pilot review finds a specific year with inadequate per-pixel valid counts. Nothing in this pilot suggests that will happen, but the fallback is recorded so it is a decision, not an improvisation.

**Gate:** this recommendation requires pilot-review sign-off before any full five-year classification begins (task §8). The seasonal window itself (Nov–Feb vs Dec–Feb vs annual medoid) is pre-registered only *after* that review and *before* any change results are inspected (decision D6/D10).

## 5. Limitations

- The pilot reads **SCL only** in small windows at six points; it does not test reflectance compositing, classification, or the full-envelope mosaicking.
- Scene cloud cover ≤20% is a **catalogue-level proxy** for "clear"; per-pixel cloud probability was not tested.
- 20 representative dates is enough to demonstrate availability, not to estimate annual compositing error.
- Processing-baseline changes across the period (N0400 → N0500 → N0510/N0511) are visible in the catalogue but not yet tested for radiometric impact.

## 6. Outputs

| File | Contents |
|---|---|
| `outputs/pilot/s2_pilot_valid_counts_20261125.csv` | 120 rows: per point × date, valid pixels, strict pixels, SCL class counts, tile, cloud |
| `outputs/pilot/s2_pilot_summary_20261125.json` | Machine-readable summary: point tiles, per-tile clear days, per-point means, worked example, seasonal tables, seam check |
| `outputs/pilot/s2_pilot_monthly_yield_20261125.csv` | Monthly clear-day counts per year (metadata) |
| `outputs/pilot/s2_pilot_seam_days_20261125.csv` | Per date: tiles present, all-four flag, min cloud |

Re-run (from workspace root):

```powershell
.\.venv\Scripts\python.exe "habitat conservation/cross-river-gorilla-forest-connectivity/notebooks/02_sentinel2_readiness_pilot.py"
```

Note: the Planetary Computer SAS sign endpoint rate-limits (HTTP 429) when called heavily; the script caches signatures and backs off automatically, so a re-run takes a few minutes.
