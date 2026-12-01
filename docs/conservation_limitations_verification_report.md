# Sections 6–8: manuscript verification

## Editorial changes

- [Discussion](../manuscript/manuscript.md#6-discussion) retains the interpretation of mapped change, fragmentation, clearance and the Sentinel-2 views, and the comparisons with earlier research. The management and limitations subsections were removed and their substantive content moved to Sections 7 and 8.
- [Conservation Implications](../manuscript/manuscript.md#7-conservation-implications) sets out monitoring and field-inspection priorities. The [disturbance table](../outputs/tmf_v1_2025/interval_unique_change.csv) supports the emphasis on Afi River and the intervening matrix: together they contain 74.02% of the unique mapped footprint. The [pair widths](../outputs/tmf_bottlenecks/pair_bottleneck_widths.csv) and [limiting-centre coordinates](../outputs/tmf_bottlenecks/bottleneck_locations.csv) support inspecting both Afi River candidates without treating them as confirmed ecological bottlenecks. The existing regional action plans support the recommendations on monitoring and collaboration.
- [Limitations](../manuscript/manuscript.md#8-limitations) separates the limits of product, reference data, boundaries, width measures and study scope. It retains the distinction between repeatable comparisons of mapped forest and claims that require field or ecological evidence.

## Verification and unresolved evidence

Sections 1–5, Section 9 and the reference list match `22a1362`. The Abstract and Conclusion remain placeholders. There are no duplicate paragraphs across Sections 6–8. Word counts exclude headings, tables, captions, references and placeholders.

The [JRC manifest](../outputs/tmf_v1_2025/run_manifest.json) records the same-release 2023 mirror; the direct tile is still unavailable for pixel comparison. Afi and Mbe boundary questions and the published Okwangwo area discrepancies remain unresolved. No independent local accuracy or ecological reference dataset was available. The [window record](../outputs/afi_bottleneck_sentinel2/availability_summary.json) and limiting-centre coordinates confirm that the representative 2020 locations were outside the imagery window centred on the 2024 candidates.

All 62 tests passed. The JRC, width and Sentinel-2 replays matched the retained outputs, and full readiness validation passed for the 27 November inputs. The older retained-evidence check passed for its available files; two preview GeoTIFFs remain absent and do not feed the manuscript analysis. The regenerated PDF matches the Markdown text, captions, tables and seven source figures.
