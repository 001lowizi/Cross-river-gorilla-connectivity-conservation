# Abstract and Conclusion verification

The [Abstract](../manuscript/manuscript.md#1-abstract) and [Conclusion](../manuscript/manuscript.md#9-conclusion) synthesise the existing [Methods](../manuscript/manuscript.md#4-data-and-methods) and [Results](../manuscript/manuscript.md#5-results). The title, Sections 2–8, figures, tables and reference list match `d5637cf`. No new results or citations were added.

| Check | Retained evidence |
|---|---|
| Condition and disturbance | The [condition table](../outputs/tmf_v1_2025/annual_forest_condition.csv) confirms the 86.60% to 83.78% undisturbed and 7.75% to 9.92% degraded endpoint shares. The [distinct-cell table](../outputs/tmf_v1_2025/interval_unique_change.csv) gives 3,830.85 ha, 43,104 cells and 2.94% of common valid area. Afi River and the matrix together account for 74.02% of that unique footprint, which is not net forest loss. |
| Patch configuration and continuity | The [patch table](../outputs/tmf_v1_2025/patch_metrics.csv) confirms the three consistent metric directions across all 36 paired full-envelope settings. [One-cell continuity](../outputs/tmf_bottlenecks/pair_persistence.csv) persisted for all pairs at both endpoints; [maximum square clearance](../outputs/tmf_bottlenecks/pair_bottleneck_widths.csv) declined for five pairs using undisturbed forest alone and for all six when degraded forest was included. Afi Mountain–Mbe and Afi Mountain–Okwangwo had the greatest proportional reductions. |
| Sentinel-2 scope | The [limiting-centre coordinates](../outputs/tmf_bottlenecks/bottleneck_locations.csv) and [window record](../outputs/afi_bottleneck_sentinel2/availability_summary.json) confirm that the representative 2020 limiting centres fell outside the window centred on the 2024 candidates. The [visual assessment](afi_bottleneck_sentinel2_report.md) reports nearby openings in both years without establishing physical narrowing or independently validating the JRC classification. |

All 62 repository tests passed. The JRC, width and Sentinel-2 replays matched the retained outputs. Full readiness validation passed for the 27 November inputs; the older check passed for the available files, with two historical preview GeoTIFFs absent. The regenerated 25-page PDF matches the Markdown text, tables, captions, links and seven source figures.

The direct 2023 JRC tile remains unavailable for pixel comparison, and some legal boundary questions remain unresolved. No independent local reference dataset was available to estimate classification accuracy. Ecological use of the mapped links was not established.
