# Forest connectivity bottlenecks in the Nigerian Cross River landscape

**Question:** How sensitive are the mapped connections between Afi Mountain, Afi River, Mbe Mountains and Okwangwo to the removal of narrow forest connections, and how does including degraded forest change the answer?

**Finding:** Mapped connectivity was less robust in 2024. All six pairs still connect under the one-cell test. Afi Mountain’s undisturbed-only links to Mbe and Okwangwo no longer survive the three-cell test. Degraded forest contributes to wider connections, but it does not restore 2020 widths.

## Method

The [JRC assessment](jrc_landscape_analysis_report.md#4-fragmentation-and-structural-continuity) varied raster grain, patch area, neighbourhood and forest definition. All six pairs shared a mapped component in those scenarios. An area filter can retain a large patch whose two sides are joined by a one-cell strip. The new analysis holds grain and four-neighbour adjacency fixed and tests the width of continuous forest within patches. A one-cell test without an area filter matches the existing native four-neighbour, 0 ha scenario for every pair and endpoint.

The analysis reuses the 2020 and 2024 JRC TMF v1.2025 endpoint rasters, the retained Nigerian envelope and the same four clipped working polygons. Both maps are on an aligned north-up EPSG:4326 grid with 0.000269494585° spacing. Native cells measure **29.803 m north–south** and **29.810–29.832 m east–west**. The common support comprises 1,466,111 valid cells; one undefined inside cell and all outside cells are blocked. Input fingerprints, grid and software are recorded in the [run manifest](../outputs/tmf_bottlenecks/run_manifest.json). Forest definitions use class `1` (undisturbed) and classes `1+2` (undisturbed plus degraded) separately.

**Width test.** For each forest cell, compute its chessboard distance `d` in cells to the nearest blocked cell on a grid padded with blocked cells. The largest forest square centred on the cell has side `2d − 1`. For each width, retain centres with a square at least that large, label their four-connected components and test whether the same component has a centre in each site. Squares can extend beyond a site boundary; route centres must remain inside the envelope. Any contacts in each site are eligible, and a route may also intersect a third site. A component may link the same two sites through different contacts as width increases.

| Required square side (cells) | 1 | 3 | 5 | 7 | 11 | 17 | 25 | 35 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Approximate shorter side (m) | 29.8 | 89.4 | 149.0 | 208.6 | 327.8 | 506.6 | 745.1 | 1,043.1 |

The tables also give each pair’s exact last supported **odd cell** width, found by testing intervening sizes as needed. The metre values are approximate square sides, not measurements across a surveyed strip. For example, an aligned two-cell strip supports a one-cell centred square but fails the three-cell test, and an oblique connection can lose clearance sooner. A one-cell result is weak evidence at Landsat scale. None of these thresholds describe gorilla requirements.

**Locating a limiting section.** At the last supported width, choose a shared component that contacts wider forest in both sites if one exists, otherwise choose the component with more such contacts, preferring the largest on ties. Trace a shortest side-connected route in that component between eligible site cells, using the contacts that survive the next two-cell increment where possible. Record minimum-width runs that join different wider components, or that include an endpoint where the site contact drops out of the chosen component. A plotted point is the middle cell of a candidate run on one representative route. Equally wide alternatives can exist; the point is not a demonstrated unique cut or a claim about a corridor used by wildlife.

**Envelope edge check.** Recalculate clearance using the audited source GeoTIFFs with an outward halo large enough for the highest scheduled threshold and each pair’s next two-cell increment. Observed forest immediately outside the envelope may support a square in this diagnostic. Route centres and site contacts remain inside the original valid mask. Compare both scheduled and pair-specific break tests to determine whether removing the artificial width penalty at the envelope edge changes them. The check does not address possible routes that leave the envelope and re-enter.

## Results and interpretation

The table shows the number of the six pairs still connected. The [pair table](../outputs/tmf_bottlenecks/pair_persistence.csv) identifies each loss and distinguishes pairs that connect only when degraded forest is counted at that width.

| Required side | 2020 undisturbed | 2024 undisturbed | 2020 incl. degraded | 2024 incl. degraded |
|---|---:|---:|---:|---:|
| 1 cell (~30 m) | 6 | 6 | 6 | 6 |
| 3 cells (~89 m) | 6 | 4 | 6 | 6 |
| 5 cells (~149 m) | 4 | 4 | 6 | 6 |
| 7 cells (~209 m) | 4 | 4 | 6 | 6 |
| 11 cells (~328 m) | 4 | 3 | 6 | 4 |
| 17 cells (~507 m) | 3 | 1 | 4 | 4 |
| 25 cells (~745 m) | 2 | 1 | 4 | 3 |
| 35 cells (~1.04 km) | 1 | 1 | 3 | 1 |

### Maximum width supported by each pair

Values are the largest supported odd square side in cells. Multiply by 29.8 m for an approximate side length; full metre values and limiting types are in the [pair-width table](../outputs/tmf_bottlenecks/pair_bottleneck_widths.csv).

| Pair | 2020 undisturbed | 2024 undisturbed | 2020 incl. degraded | 2024 incl. degraded |
|---|---:|---:|---:|---:|
| Afi Mountain – Afi River | 17 | 9 | 31 | 23 |
| Afi Mountain – Mbe Mountains | 3 | 1 | 15 | 7 |
| Afi Mountain – Okwangwo | 3 | 1 | 15 | 7 |
| Afi River – Mbe Mountains | 25 | 13 | 55 | 31 |
| Afi River – Okwangwo | 13 | 13 | 55 | 31 |
| Mbe Mountains – Okwangwo | 105 | 57 | 131 | 119 |

The maximum declined for **five of six pairs** under the undisturbed-only definition and for **all six** when degraded forest was included. At ~507 m in 2024, **one of six pairs (17%)** survives on undisturbed forest alone and **four of six (67%)** survive when degraded forest is included. At ~1.04 km, only **Mbe–Okwangwo** survives in 2024 under either definition; three pairs survived in 2020 when degraded forest was included. Mbe–Okwangwo supports the widest square at both endpoints, but its exact test failure reflects loss of a site contact in the chosen component; it does not identify a narrow strip between the two areas.

### Where the most vulnerable connections narrow

In 2024, the representative undisturbed-only routes linking Afi Mountain to Mbe and Okwangwo share a limiting section in the working **Afi River Forest Reserve**, near **9.0271° E, 6.2392° N**. They pass at one cell (~30 m) and fail at three (~89 m). When degraded forest is included, both survive at seven cells (~209 m) but fail at nine (~268 m). The representative broad route places its limiting section about 60 m east of the strict marker. Its centre cell is undisturbed, but **six of the 49 cells** in the seven-cell square are degraded. This illustrates how degraded cover can contribute width at a connection even where the centre cell is undisturbed. In 2020, the same pair comparisons supported 3 cells (undisturbed) and 15 cells (including degraded); the representative routes traced different sections. The comparison does not establish that the exact same strip narrowed. The two pairs share a limiting section, so their losses do not imply two independent breaks.

The observed-halo check used **66 cells (~1.97 km) on each side** of the native bounding window. No pair was restored at any scheduled threshold or at the next increment above its measured maximum. The next-step square at one mapped section (2020 Afi River–Okwangwo, including degraded forest) extends beyond the envelope, but observed surrounding forest did not restore that pair at the higher width.

**Conservation implication.** The Afi River section shared by Afi Mountain’s eastern links is a priority for checking local forest width and condition. Forest mapped as degraded contributes to structural continuity, while its condition and suitability for gorillas remain unknown. Wider mapped connections and site contacts warrant separate attention. These results are sensitive to forest classification, grid orientation and provisional boundaries. They describe the topology of a Landsat-based product; they do not validate a wildlife corridor or establish gorilla movement, habitat use or ecological connectivity.

## Outputs and reproduction

- [Pair persistence by width and year](../outputs/tmf_bottlenecks/pair_persistence.csv) and [counts, proportions and newly disconnected pairs](../outputs/tmf_bottlenecks/width_summary.csv).
- [Last supported widths and edge checks by pair](../outputs/tmf_bottlenecks/pair_bottleneck_widths.csv) and [candidate locations](../outputs/tmf_bottlenecks/bottleneck_locations.csv).
- [Map of vulnerable connections and limiting sections](../outputs/tmf_bottlenecks/forest_width_bottlenecks.png).

Run [`notebooks/09_forest_connectivity_bottlenecks.py`](../notebooks/09_forest_connectivity_bottlenecks.py) with the existing local endpoints, working boundaries and direct JRC endpoint tiles under Python 3.10. See the [README](../README.md#2-reproduce-the-width-analysis). Synthetic tests compare the width calculation with explicit square erosion and check known-width strips, diagonal contacts, edge effects, degraded-forest dependence and site-contact loss.
