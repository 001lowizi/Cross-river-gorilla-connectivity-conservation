# Sections 5–6: editorial and scientific verification

## Results corrections

[Section 5](../manuscript/manuscript.md#5-results) explicitly labels the forest-condition summary as Table 1 and the unique-disturbance summary as Table 2 in both Markdown and PDF. In-text references and the Table 3 width caption were checked. All table cells, reported measurements, analysis outputs and seven figure files match `3ebced9`.

The [limiting-centre coordinates](../outputs/tmf_bottlenecks/bottleneck_locations.csv) were projected to the CRS in the [Sentinel-2 window record](../outputs/afi_bottleneck_sentinel2/availability_summary.json). All nine distinct representative 2020 centres for the Afi Mountain–Mbe and Afi Mountain–Okwangwo comparisons fall outside the window; both fixed 2024 markers are inside it. The Results text and Figures 6–7 captions now say so explicitly. The unchanged native classes at the fixed markers are recorded in the [reflectance manifest](../outputs/afi_bottleneck_sentinel2/run_manifest.json).

## Discussion checks

| Section | Interpretation and supporting evidence |
|---|---|
| 6.1 Condition and disturbance | [Annual condition](../outputs/tmf_v1_2025/annual_forest_condition.csv) and [unique transitions](../outputs/tmf_v1_2025/interval_unique_change.csv) support the larger change in undisturbed share than in combined forest share and the different ranks by hectares versus share. Vancutsem et al. (2021) supports interpreting degradation as a mapped disturbance, not complete removal. |
| 6.2 Fragmentation | [Patch metrics](../outputs/tmf_v1_2025/patch_metrics.csv) support consistent edge density, largest-patch valid-area share and mesh-size directions across settings, but variable patch counts and retained-forest shares. The comparison with Fitz et al. (2022) is directional; differences in extents, classes and metrics preclude joining their Okwangwo series to ours. Jaeger (2000) supports the interpretation of effective mesh size. |
| 6.3 Connectivity | [Pair widths](../outputs/tmf_bottlenecks/pair_bottleneck_widths.csv) distinguish minimum-grid continuity, changes in maximum raster clearance, and limiting site contacts. Bergl et al. (2012) provides historical context for Afi–Mbe without supplying a directly comparable width; Imong et al. (2014) distinguishes structural from modelled functional connectivity. Sawyer and Brashares (2013) supports treating habitat selection as scale-dependent, not inferring it from a forest mask. |
| 6.4–6.6 Imagery, management and limits | The [Sentinel-2 assessment](afi_bottleneck_sentinel2_report.md) documents visible openings, vegetated degraded cells and image-quality limits. Oates et al. (2007) and Dunn et al. (2014) ground the monitoring and community-collaboration discussion. Alvarez-Estape et al. (2023) supplies evidence of past gene flow, not present use of a mapped route. |

All Discussion citations match the existing bibliography. Unresolved evidence remains the absent direct 2023 JRC tile, legal boundary discrepancies, and lack of an independent local accuracy dataset or ecological confirmation. The fixed-window comparison does not show physical narrowing at the markers; the short temporal record does not establish a long-term trend.

**Validation:** 62 tests passed. JRC, width and offline Sentinel-2 replays reproduced the retained analytical outputs. The full 27 November readiness validation passed with local caches; the older 25 November retained-evidence check passed for its available files, with two historical preview GeoTIFFs absent. The PDF’s full text, table cells, captions, images, bookmarks and links matched the master and retained figures.
