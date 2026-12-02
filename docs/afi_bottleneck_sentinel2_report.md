# Targeted Sentinel-2 cross-check of the Afi River bottleneck

**Adequate for a targeted visual cross-check.** Four matched Sentinel-2 dates per endpoint gave at least three usable observations at every 10 m pixel in the 3.2 km window. Both years show a real linear opening near the candidate, but these images do not confirm a break as narrow as one JRC cell or show that the same physical connection narrowed between years.

## Availability

The retained [Sentinel-2 feasibility pilot](sentinel2_pilot_report.md), [catalogue audit](../outputs/pilot/stage3_catalogue_audit_20261127.json), and [reflectance readiness report](classification_readiness_report.md) supported a January–February comparison. Their coverage evidence did not reach the candidate: the archived Afi River reflectance window starts at northing 690,540 m, about 893 m north of the candidate. The other pilot windows and retained previews also miss both markers. The local CDSE catalogue contains 12 January–February dates in 2020 and 11 in 2024 on tile `T32NMM` (8 and 7 scenes with tile cloud ≤20%, respectively). These are tile-wide statistics.

The reference window is a 3.2 × 3.2 km square (10.24 km²) in **EPSG:32632**, bounds `(501400, 688040, 504600, 691240)` m. It is centred on the 2024 undisturbed-only candidate snapped to the 20 m QA grid. The 600 × 600 m central window covers both 2024 markers: the strict centre near **9.027125° E, 6.239204° N**, and the broader centre near **9.027664° E, 6.239204° N**. Both results refer to the Afi Mountain–Mbe and Afi Mountain–Okwangwo connections. The alternative 2020 locations are outside this window; the comparison intentionally examines the same ground in both years. Coordinates follow the [original JRC bottleneck analysis](forest_connectivity_bottleneck_report.md#where-the-most-vulnerable-connections-narrow).

A bounded [Earth Search](https://earth-search.aws.element84.com/v1/collections/sentinel-2-c1-l2a) query found **12 Collection 1 L2A acquisitions for each year** on `T32NMM`, including 28 February 2024, which is absent from the retained CDSE catalogue. The screen read only a 166 × 166-cell window from each 20 m Scene Classification Layer (SCL), including a 60 m halo. All 24 reads succeeded. The 28 February addition had 49.14% usable coverage in the 3.2 km window and 3.39% in its centre; it was not selected. The [availability table](../outputs/afi_bottleneck_sentinel2/availability.csv) records all dates, exact SAFE names, STAC item IDs, cloud and shadow fractions, and screening outcomes.

| January–February | Local SCL reads | Dates passing screen | Matched dates selected |
|---|---:|---:|---:|
| 2020 | 12 | 10 | 4 |
| 2024 | 12 | 9 | 4 |

**Screen.** Replicate aligned 20 m SCL pixels onto the 10 m grid by nearest neighbour. Exclude SCL `0, 1, 3, 8, 9, 10, 11` (NoData, defective/saturated, cloud shadow, clouds/cirrus, snow), and dilate cloud and shadow (`3, 8, 9, 10`) by 60 m before trimming the halo. Retain dark-area (`2`) and unclassified (`7`) SCL pixels in the main mask; a strict sensitivity checks only `4, 5, 6` (vegetation, non-vegetated and water), with the same buffer. A date was eligible with at least **90% buffered support over the window** and **95% in its centre**. The script chooses two dates per month per year by minimizing paired differences in day of month, using coverage and chronological order to break ties. It does not filter on tile cloud metadata or on the vegetation signal. For example, an entire tile can be cloudy while this target is clear.

| 2020 dates | 2024 dates | Buffered 3.2 km support (2020 / 2024) | Buffered central support |
|---|---|---|---|
| 5 Jan | 4 Jan | 100% / 100% | 100% both |
| 20 Jan | 19 Jan | 100% / 100% | 100% both |
| 4 Feb | 3 Feb | 100% / 100% | 100% both |
| 19 Feb | 18 Feb | 99.35% / 100% | 100% both |

These are SCL results before checking spectral NoData. In the selected dates, the only window cloud detected was **0.168% on 19 February 2020** and there was no SCL cloud shadow. Other dates were much less suitable: on 13 February 2024 the target had 41.69% cloud and 13.28% cloud shadow, with no buffered support in the centre. The first bounded check used the older Earth Search collection; all 24 SCL windows were pixel-identical for the same SAFE products in Collection 1. The final selection and reflectance processing use Collection 1 only.

## Reflectance and overlay method

The spectral reads use the same padded 3.32 km window, in native 10 m **B02 (blue), B03 (green), B04 (red), and B08 (near-infrared)**. No product archive or full tile is stored. [Surface reflectance](https://sentiwiki.copernicus.eu/web/s2-products) uses the Collection 1 COG and STAC scale/offset (`DN × 0.0001 − 0.1` for these products), with DN zero excluded before conversion. Collection 1 was used because [offsets in older Earth Search items can disagree with the stored DN encoding](https://github.com/Element84/earth-search/issues/9). GeoTIFF tags match STAC for all 32 band reads. A 400 m spot check in the overlap with the retained 3 February 2024 pilot compared C1 B04 with the prior XML-calibrated Planetary Computer B04: median reflectance was 0.09475 versus 0.09470 over 1,600 finite cell pairs, with some pixel differences (maximum absolute difference 0.0272).

Within each year, compute the per-band median of the four cloud-screened dates where all four bands are finite. Both endpoint pictures use the common support of at least **three dates per pixel in each year**. The comparison requires that this support cover 95% of both the full window and the centre. For display, true colour uses B04/B03/B02 with fixed limits 0–0.30, while colour infrared uses B08/B04/B03 with limits 0–0.55, 0–0.30 and 0–0.30; both use gamma 1.8. No scene-specific colour normalization is applied.

All **102,400 pixels** met the common-support rule, including all 3,600 central pixels. In 2020, 101,734 pixels had four valid dates and 666 had three; in 2024, all pixels had four. Requiring strict SCL classes as well as the 60 m buffer still gave 100% common three-date support. These are mask-based counts. Thin atmospheric features can survive the screen. See the [reflectance run manifest](../outputs/afi_bottleneck_sentinel2/run_manifest.json) for exact products, band encodings, asset URLs, input checksums and support counts.

The 1.2 km detail aligns the original JRC TMF annual classes to the Sentinel-2 view by nearest neighbour **for display only**. The cyan outline is the native JRC cell at the strict marker; the yellow outline is the 7 × 7 native JRC square supporting the broader marker in the 2024 analysis. The squares and centres are held fixed on both dates. The underlying JRC grid and connectivity results are unchanged.

## Visual interpretation

[2020 and 2024 true-colour and colour-infrared composites](../outputs/afi_bottleneck_sentinel2/sentinel2_composite_panels.png) · [1.2 km JRC overlay and marker detail](../outputs/afi_bottleneck_sentinel2/jrc_tmf_overlay.png)

- **Apparent tree cover and openings.** Textured vegetation consistent with tree cover surrounds both markers in the two endpoints. A pale, winding, track-like feature enters from the northwest and bends southwest of the markers. A narrower line leads east from that bend, just north of the markers. Both features recur in the composites and in individual acquisitions, including 4 February 2020 and 4 January 2024. Small angular or irregular openings are visible farther northeast in the full window. Some could be cultivation or other clearings; the images do not establish their use or distinguish natural forest from agricultural trees. There is no clear, broad field or clearing across the markers.
- **Agreement and discrepancy with JRC.** The stronger western opening largely coincides with a band of JRC deforested and degraded cells. Around the markers, several degraded cells still look vegetated in the 10 m imagery, and the thinner line is only partly separated from surrounding cover on the 30 m map. This is consistent with a disturbance class that can retain vegetation and with mixed pixels at narrow edges. Both marker centres are class 1 in both years. Each of the 49 cells in the broader square kept the same JRC class (43 undisturbed, six degraded), even though the landscape-wide width test found different routes or limits.
- **Atmosphere and timing.** Some SCL-accepted dates are visibly hazy. A pale wisp near the markers on 19 February 2020 and the low contrast on 3 February 2024 limit fine interpretation. Omitting the last matched pair (19 February 2020 and 18 February 2024) from the medians kept the main linear features visible and did not reveal a broad break across the markers. The January–February images can miss later changes captured in the annual, retrospectively produced JRC layers; colour differences cannot be attributed to land-cover change alone.

**Conclusion.** The opening and adjoining vegetation make this a credible location for a field check. The imagery supports the local setting of the bottleneck candidate but does not confirm the one-cell connection or its physical width. Grid placement, mixed cells, class history and timing can affect that result. This targeted check does not establish JRC accuracy, ground-truth forest condition, confirmed habitat or gorilla movement.

## Reproduce the check

Use [`notebooks/10_afi_bottleneck_sentinel2.py`](../notebooks/10_afi_bottleneck_sentinel2.py) in the project’s Python 3.10 environment. Run `probe` first, then `composite` after reviewing the local SCL decision. The overlay uses the local JRC `forest_condition_2020.tif` and `forest_condition_2024.tif` from step 08. With cached windows, both stages accept `--offline`. See the [README](../README.md#3-reproduce-the-afi-river-sentinel-2-check). The published [availability summary](../outputs/afi_bottleneck_sentinel2/availability_summary.json) records the bounds and screening thresholds. No new land-cover model, reference labels or accuracy estimate were produced.
