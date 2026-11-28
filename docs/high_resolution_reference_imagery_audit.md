# Stage 4 — High-resolution reference imagery audit

**Audit date:** 27 November 2026. **Study area:** the established 1,302 km² Nigerian analytical envelope (WGS 84 bounding box: `8.84809, 6.08622, 9.35425, 6.46688`). The target is independent evidence for the provisional **woody-cover** endpoint. The date check follows the proposed **January–February 2020 and January–February 2024** comparison. See the [Stage-3 reference assessment](reference_data_assessment.md) for the sampling and validation design.

**Finding:** Landsat and JRC TMF pixels were read for both study years. Neither Planet nor Google Earth yielded a confirmed, date-matched high-resolution image that this project can use to create its reference labels. The open-data visual pilot below provides comparison context at 30 m. The number of independent labels remains **zero**.

The separate [Stage-3 software and cache check](../outputs/reports/stage3_output_validation_20261127.json) passed for all 70 window/date records in the ten-date Sentinel-2 repeat. Independent reference evidence is still required for a labelling pilot.

## Availability and date evidence

| Source | Date or period found | Local coverage and access | Proposed use |
|---|---|---|---|
| **Planet NICFI historical basemaps** (~4.77 m at the Equator) | The provider documents **Dec 2019–May 2020**, **Jun–Aug 2020**, and monthly mosaics from **Sep 2020**, including the 2024 series. Those are mosaic periods. | Nigeria is in the programme footprint by country; valid pixels in this envelope were not verified. Unauthenticated Basemaps API queries for both 2020 archive intervals and for Jan and Feb 2024 all returned **HTTP 401**. No 2020 or 2024 mosaic was confirmed accessible here. | Priority for visual screening if lawfully accessible. A six-month mosaic alone cannot date a 2020 label to Jan–Feb. |
| **Google Earth Pro historical imagery** | **No displayed acquisition date was observed** at any of the audit locations. | Earth Pro was not installed; the current WinGet package has no per-user installer and this session has no administrator access. The web fallback exposed no historical imagery controls at the pilot locations tried. | Potential manual inspection on a working viewer; actual date, image source, local clarity and label-use terms still need confirmation. |
| **USGS Landsat Collection 2 Level-2 surface reflectance** (30 m) | Landsat 8 captures on **24 Jan 2020** and **4 Feb 2024**, WRS-2 path/row **187/056**. | Both scene footprints cover the envelope. All four pilot windows were read on both dates; each had 5,184 of 5,184 cells pass the applied QA. | Independent-sensor comparison for broader vegetation patterns and selection of candidate inspection sites. |
| **JRC Tropical Moist Forest annual change** (nominal 30 m) | [2020](https://data.source.coop/epoch/jrc-tmf/annual-change/N10_E0_2020/N10_E0_2020.json) and [2024](https://data.source.coop/epoch/jrc-tmf/annual-change/N10_E0_2024/N10_E0_2024.json) annual layers in **v1.2025**, tile **N10_E0**. | The tile covers the envelope. Both COGs served HTTP byte ranges and decoded successfully at all four pilot windows. | Landsat-derived thematic context, not dated field or visual reference labels. |

## 1. Planet NICFI: archive access, local coverage and terms

### Which historical periods matter?

The [Planet NICFI user guide](https://assets.planet.com/docs/NICFI_User_Guide_EN.pdf), §§1.4 and 7.1, includes Nigeria in its tropical forest coverage, and the study area is inside the programme's ±30° latitude band. The guide also describes exclusions for some non- or low-forest areas. Country inclusion establishes a reason to search, but cannot establish usable coverage within the conservation areas or across the agricultural matrix.

| Archive period documented by Planet | Relevance to the endpoints | Result in this audit |
|---|---|---|
| **Dec 2019–May 2020**, `planet_medres_normalized_analytic_2019-12_2020-05_mosaic` | Overlaps the Jan–Feb 2020 target. It can combine observations before and after that target. | Exact legacy mosaic name documented in the guide. Entitlement, local quad coverage and contributing dates unverified. |
| **Jun–Aug 2020**, `planet_medres_normalized_analytic_2020-06_2020-08_mosaic` | Later-2020 context; outside the Jan–Feb window. | Guide lists the terminal archive mosaic. Local availability unverified. |
| **Sep, Oct, Nov and Dec 2020** monthly mosaics | Later-2020 context; outside the Jan–Feb window. | Monthly products documented in the guide. Local availability unverified. |
| **Jan and Feb 2024** monthly mosaics; monthly series documented through **Dec 2024** | January and February are the priority periods; the other months do not match the sampled season. | Programme cadence documented. No entitled 2024 catalogue listing, local quad inventory or contributing scene date was returned. |

The first NICFI contract ended in January 2025. [NICFI cancelled procurement for the next phase](https://www.nicfi.no/2025/09/09/norway-cancels-procurement-for-tropical-forest-satellite-data-program/) later that year. [Collect Earth Online removed free NICFI imagery](https://www.collect.earth/planet-imagery-via-nicfi-is-no-longer-available-on-ceo/) in April 2025; the [new public GNW Horizon access](https://www.globalnaturewatch.org/blog/data-and-tools/planet-imagery-changes-gfw/) applies only to part of the Amazon. The [Earth Engine Africa catalogue](https://developers.google.com/earth-engine/datasets/catalog/projects_planet-nicfi_assets_basemaps_africa) documents the collection and cadence, but its own example says it is not publicly accessible. A HEAD request to the [documented DE Africa visual proxy](https://docs.digitalearthafrica.org/en/latest/data_specs/Planet_NICFI_specs.html) for a February 2024 tile intersecting the envelope returned **503**; this did not verify imagery or a download entitlement.

### Access workflow if entitlement is obtained

1. First check for legitimately archived NICFI imagery held by a licence participant. Planet's [Tropical Forest Observatory](https://www.planet.com/pulse/tropical-forest-observatory-for-reducing-and-reversing-tropical-deforestation/) is the subscription successor. Confirm the account's archive entitlement and area of access; the [TFO FAQ](https://planet.widen.net/s/q9nkbcscnk/planet-document-nicfi-tfo-faq) describes natural-land restrictions that could exclude parts of the woody/non-woody sampling frame. [Planet Education and Research Basic](https://www.planet.com/industries/education-and-research/) is a separate, approval-based route for university-affiliated researchers; check dated **individual PlanetScope scenes** for both endpoints rather than assuming it includes the NICFI archive.
2. In [Planet Insights Platform](https://insights.planet.com/) or the authenticated [Basemaps API](https://docs.planet.com/develop/apis/basemaps/reference/), list mosaics (`GET /basemaps/v1/mosaics` with `name__contains`) and record ID, product type, `first_acquired`, `last_acquired`, grid and `quad_download`. Search for the **overlapping** Dec 2019–May 2020 record, since a filter on mosaic start dates in 2020 would miss it. For 2024, check Jan and Feb separately.
3. List quads for `bbox=8.84809,6.08622,9.35425,6.46688` (`GET /basemaps/v1/mosaics/{id}/quads`). Check coverage at Afi, Mbe, Okwangwo and the intervening sites using the quad footprints and the actual valid imagery. Quad-wide `percent_covered` does not show which part of a quad is usable. Use the [official quad-download workflow](https://docs.planet.com/platform/get-started/access-data/work-with-mosaics/) only when download and use rights are confirmed. Keep credentials and restricted imagery out of the repository.
4. For each candidate sample, prefer a dated individual scene. For mosaics, record contributing scenes if available (`GET /basemaps/v1/mosaics/{id}/quads/{quad_id}/items`) and check [pixel provenance](https://docs.planet.com/develop/apis/basemaps/pixprov/) where the product exposes it. A scene listed for a quad may not supply the sampled pixel. If the date cannot be pinned to the target season, keep the sample uncertain rather than using it as an endpoint label.

### Can derived labels be published?

- **Legacy NICFI:** §§2, 3 and 6 of the [2024 NICFI Participant License Agreement](https://planet.widen.net/s/zfdpf8qxwk/participantlicenseagreement_nicfi_2024) allow eligible participants to create and distribute derivative products from lawfully licensed content for the non-commercial conservation purpose. A qualifying label dataset could be published **under the same licence**, with Planet credit, applicable copyright notices and a link to the agreement. The content licence can continue after download access ends, subject to its terms. Public view-only access does not establish those rights, and this project has not verified a licensed source copy or an entitlement.
- **TFO and Education & Research:** these have separate terms. The [TFO terms](https://planet.widen.net/s/w6bz6jz8qd/v.2-tropical-forest-observatory-self-service---license-terms) address journal publication for eligible scientific research; [E&R sharing guidance](https://support.planet.com/hc/en-us/articles/22540409084701-Dataset-Sharing-Guidelines-for-the-Education-and-Research-Basic-Program) distinguishes eligible derivatives from raw data. Neither route established permission in this audit to release this project's georeferenced label table in a public repository. Confirm the applicable terms for the intended label use and release before doing so.

**Interpretation test:** no Planet pixels were inspected. At 4.77 m, broad canopy edges and open fields could be screened if usable images are obtained, but there is no evidence yet that local mature tree crops or agroforestry can consistently be distinguished from forest. Shaded cocoa and irregular crowns may look similar. Prefer independent dated scenes and check provenance: Planet's general [mosaic specifications](https://docs.planet.com/data/imagery/mosaics/) describe Sentinel-2-derived normalization targets for some products. The original Planet sensor and a visual interpretation protocol matter more than spectral agreement with Sentinel-2.

## 2. Google Earth: historical imagery dates remain unverified

| Locality | Attempt or available evidence | Displayed acquisition dates for 2020 / 2024 |
|---|---|---|
| Afi Mountain / Afi River | Afi Mountain web probe opened the site shell without a historical imagery control. Afi River was not inspected in Earth Pro. | Not observed / not observed |
| Mbe Mountains | Visible Chrome window opened the site navigation; no imagery timeline or displayed acquisition date was accessible. | Not observed / not observed |
| Okwangwo | Web probe opened the site shell without a historical imagery control. | Not observed / not observed |
| Intervening landscape | No working historical viewer was available to inspect the fixed matrix sites. | Not observed / not observed |

This is an access limitation, not evidence that Google has no imagery in those years. A direct request to the public Earth Web entry point returned an unsupported-device page in the audit environment. The [separate Esri Wayback check](reference_data_assessment.md#16a-endpoint-imagery-access-check-27-november-2026) found **2006–2016** imagery at the six sites queried; those are Esri dates and cannot be transferred to Google Earth.

**Manual check on a working viewer:** use [Google's Earth Pro installer instructions](https://support.google.com/earth/answer/21955) or the supported [Earth historical viewer](https://developers.google.com/maps/documentation/earth/view-map-over-time). Open each point from the local `data/external/boundaries/pilot_sample_points_20261125.geojson` in 2D satellite view, with 3D buildings off. If searching by coordinates, enter latitude then longitude; GeoJSON stores them in the opposite order. Use **View → Historical Imagery** or the clock control and compare the same ground footprint in both Jan–Feb windows. Read the **image's displayed imagery date/date range and provider attribution over the target**, and record the selected slider date separately, along with the application version, view scale and imagery seams. Inspect the centre and adjoining patch edges. [Google explains](https://support.google.com/earth/answer/6327779) that the selected slider date can be later than the actual capture date and that dates can vary within a mosaic or be missing. A slider tick from the target year is insufficient evidence.

**Licence and reproducibility:** [Google's Earth terms](https://www.google.com/help/terms_maps-earth/) and [geo guidelines](https://about.google/intl/eng/brand-resource-center/products-and-services/geo-guidelines/) allow certain research viewing, annotations and attributed uses. They restrict copying, redistribution and bulk downloads; third-party imagery remains subject to its applicable rights. For this audit no Google imagery was exported. Confirm terms for any standalone derived label dataset before interpreting for publication. Log visible metadata because coverage, source imagery and the viewer can change.

## 3. Landsat and JRC: verified open comparison products

### USGS Landsat Collection 2 Level-2

The public [LandsatLook STAC](https://landsatlook.usgs.gov/stac-server) collection `landsat-c2l2-sr` and the [Planetary Computer catalogue](https://planetarycomputer.microsoft.com/dataset/landsat-c2-l2) can be searched by WGS 84 envelope and acquisition time. The latter returned 14 items in Jan–Feb 2020 and 18 in Jan–Feb 2024 across instruments. The first full-envelope Landsat 8 scenes by lowest scene-cloud metadata were selected to keep the same sensor at both endpoints. Their catalogued footprints also covered all six candidate 2.16 km windows. This is a separate footprint test from the four actual pixel reads.

| Exact acquisition (UTC) | USGS Collection 2 Tier 1 product | Scene cloud metadata | Inspected windows |
|---|---|---:|---:|
| **2020-01-24 09:38:44.996235** | [`LC08_L2SP_187056_20200124_20201120_02_T1`](https://planetarycomputer.microsoft.com/api/stac/v1/collections/landsat-c2-l2/items/LC08_L2SP_187056_20200124_02_T1) | 0.64% | 4 |
| **2024-02-04 09:38:42.464229** | [`LC08_L2SP_187056_20240204_20240208_02_T1`](https://planetarycomputer.microsoft.com/api/stac/v1/collections/landsat-c2-l2/items/LC08_L2SP_187056_20240204_02_T1) | 1.79% | 4 |

Landsat 9 [11 Jan 2024, path/row 187/056](https://planetarycomputer.microsoft.com/api/stac/v1/collections/landsat-c2-l2/items/LC09_L2SP_187056_20240111_02_T1) also covered the envelope in the catalogue, but its pixels were not read in this pilot. Landsat 8 provides both endpoints (nominal 16-day repeat per satellite); Landsat 9 adds 2024 opportunities. The [USGS open-data use and citation page](https://www.usgs.gov/landsat-missions/landsat-collection-2-surface-reflectance) permits reuse; cite USGS EROS, Landsat 8–9 Level-2 Collection 2 ([DOI](https://doi.org/10.5066/P9OGBGM6)).

For a bounded repeat, read `SR_B5`, `SR_B4`, `SR_B3`, `QA_PIXEL`, and `QA_RADSAT` as COG windows. The pilot used [Digital Earth Africa's public mirror](https://docs.digitalearthafrica.org/en/latest/platform_tools/direct_access.html) for the two published product IDs, after the Planetary Computer signing service rate-limited a read. Asset layout: `https://deafrica-landsat.s3.af-south-1.amazonaws.com/collection02/level-2/standard/oli-tirs/<year>/187/056/<product>/<product>_<band>.TIF`. Alternatively use USGS EarthExplorer/LandsatLook and follow their sign-in requirements. Mixed 30 m pixels, terrain effects, haze and canopy spectral overlap limit the separation of natural forest, agricultural woody cover and non-woody vegetation at 10 m.

### JRC Tropical Moist Forest (TMF)

Use **AnnualChanges**, v1.2025, selecting the **2020** and **2024** layers. The [JRC data portal](https://forobs.jrc.ec.europa.eu/TMF/data) lists the 1990–2025 annual layers. Its [Earth Engine tutorial](https://forobs.jrc.ec.europa.eu/TMF/resources/tutorial/gee) documents the `Dec<year>` bands in `projects/JRC/TMF/v1_2025/AnnualChanges`; select `Dec2020` and `Dec2024`. Both [2020 COG](https://data.source.coop/epoch/jrc-tmf/v1_2025/N10_E0/AnnualChange_2020.tif) and [2024 COG](https://data.source.coop/epoch/jrc-tmf/v1_2025/N10_E0/AnnualChange_2024.tif) were read from the [Epoch mirror](https://data.source.coop/epoch/jrc-tmf/annual-change/README.md), which documents re-encoding without changing pixel values. These are **annual states**, with STAC intervals from 1 January through 31 December of each map year; they have no single acquisition date. The tile footprint is **0–10.000136° E, 0–10.037595° N**. Native spacing is **0.0002694946°** in EPSG:4326 (nominal 30 m). The official download index also provides 10° files; this audit used bounded byte-range reads from the per-year COG mirror.

TMF interprets Landsat trajectories, including observation history through 2025 even when displaying an earlier year. This is independent of Sentinel-2 at the sensor level in the core product. It shares the Landsat evidence base with the other panels, so the pair is not two independent sources of validation. In the [JRC Data Users Guide](https://forobs.jrc.ec.europa.eu/static/tmf/TMF_DataUsersGuide.pdf), class 6 (**Other land cover**) includes non-TMF cover and can include areas without data; class 3 (**Deforested land**) can include conversion to tree plantations. Neither class directly supplies woody/non-woody labels. The ancillary commodity subtypes are incomplete for that purpose, and the separate Sentinel-2 hybrid should not be used as independent reference. Cite **Source: EC JRC**, TMF v1.2025 and [Vancutsem et al. (2021)](https://doi.org/10.1126/sciadv.abe1603), following the [JRC licence and attribution](https://forobs.jrc.ec.europa.eu/TMF/data#license) guidance.

## 4. Visual interpretation pilot using the accessible data

[View the four-site comparison figure](../outputs/figures/stage4_open_reference_pilot_20261127.png). It shows two Landsat 8 false-colour panels (NIR/red/green) and the two TMF product layers for each site. No Google or Planet imagery is included.

**Method:** centred four purposive **72 × 72** cell (2.16 km square) windows on the established Afi Mountain, Mbe, Okwangwo and western intervening points, snapped to the matched Landsat 30 m grid in EPSG:32632. Used the [USGS scaling](https://www.usgs.gov/faqs/how-do-i-use-a-scale-factor-landsat-level-2-science-products) `SR = DN × 0.0000275 − 0.2` with the same display stretch `clip(SR / 0.38, 0, 1)^(1/1.65)` on both dates. Screened `QA_PIXEL` bits 0–5 for fill, dilated cloud, cirrus, cloud, cloud shadow and snow, `QA_RADSAT` bits 2–4 and 11 for selected-band saturation and terrain occlusion, and reflectance fill DN 0. TMF was aligned by nearest neighbour for display only. Microsoft Defender scanned the bounded public-data crops and figure.

| Window | Landsat accepted cells, each date | Native TMF cells with codes 1–6, each annual layer | Interpretation limit observed |
|---|---:|---:|---|
| Afi Mountain | 5,184 / 5,184 | 5,256 | Terrain-related brightness variation and a patchwork of TMF classes are visible. Dark or pale patches cannot be assigned reliably to trees, bare land or shadow. |
| Mbe Mountains | 5,184 / 5,184 | 5,270 | The TMF window is mostly mapped as undisturbed forest, with small peripheral patches. Landsat texture alone cannot establish canopy origin. |
| Okwangwo | 5,184 / 5,184 | 5,329 | Broad vegetation responses and a largely uniform product map are visible. Individual crowns and understory land use cannot be resolved. |
| Intervening landscape (west) | 5,184 / 5,184 | 5,256 | A heterogeneous product mosaic and broader tonal patches are visible. A 30 m pixel can mix tree crops, understory, non-woody fields and shade. |

TMF had **5,184 display cells in the published class range** per site and annual layer after nearest-neighbour alignment. That does not establish valid underlying Landsat observations for every TMF cell. The 2024 Landsat panels look softer and hazier than the 2020 panels despite passing the selected QA flags. This is a visual limitation, not a measured difference in land cover. The pilot shows why good scene coverage and agreement with a Landsat-derived map are insufficient to assign labels. It does not create class labels, map accuracy or change estimates.

## 5. Deadline fallback: compare the open JRC maps

**Proposed scope:** *Mapped tropical moist forest status in the Nigerian Cross River landscape, 2020–2024: an open-data comparison.* This keeps the same study area and years. The research question becomes: **How do the mapped classes in JRC TMF v1.2025 differ between 2020 and 2024 inside the established envelope?** The four-site Landsat figure in §4 illustrates the landscape and the limits of the comparison. This route uses public data with attribution and does not depend on acquiring Planet imagery or training a new classifier.

**Full-envelope check:** read bounded windows from the two `N10_E0` AnnualChanges COGs linked in §3. Checked that both windows had the same native EPSG:4326 grid, transform and shape (1,414 rows × 1,879 columns before masking). Retained the **1,466,112** cell centres inside `analytical_envelope_concave_20261125.geojson` on the native grid, without resampling. One cell had code 0 at the same location in both years; it is reported separately because it is outside the published legend. The percentages are shares of these grid cells, so they are not area estimates.

| JRC TMF annual class | 2020 cells | 2020 share | 2024 cells | 2024 share |
|---|---:|---:|---:|---:|
| 1 — Undisturbed tropical moist forest | 1,269,674 | 86.6014% | 1,228,275 | 83.7777% |
| 2 — Degraded tropical moist forest | 113,590 | 7.7477% | 145,439 | 9.9200% |
| 3 — Deforested land | 36,946 | 2.5200% | 42,456 | 2.8958% |
| 4 — Tropical moist forest regrowth | 5,806 | 0.3960% | 11,257 | 0.7678% |
| 5 — Permanent and seasonal water | 59 | 0.0040% | 68 | 0.0046% |
| 6 — Other land cover; may include unavailable data | 40,036 | 2.7308% | 38,616 | 2.6339% |
| 0 — Outside the published legend | 1 | 0.0001% | 1 | 0.0001% |

**Result for the write-up:** Within the study envelope, the share of grid cells JRC mapped as undisturbed tropical moist forest was **86.60% in 2020** and **83.78% in 2024**. The corresponding share mapped as degraded tropical moist forest was **7.75%** and **9.92%**. Of the cells carrying a published code in both layers, 33,502 were mapped as undisturbed in 2020 and degraded in 2024. These are differences between two annual layers of one retrospective Landsat-derived product, not independent measurements of forest loss. The product does not resolve the project's woody-cover target; no map accuracy or gorilla connectivity inference follows. Cite **Source: EC JRC**, TMF v1.2025 and [Vancutsem et al. (2021)](https://doi.org/10.1126/sciadv.abe1603).

This is a substitute research question for the deadline. If the assessment requires a new, independently validated woody-cover map, confirm the scope change before submitting the product comparison in its place.

## 6. Recommendation for the labelling pilot

- First verify access to a licensed high-resolution source with known acquisition dates at the same representative locations in **both** endpoint seasons. Eligible Planet university access and dated individual scenes are the clearest route to test. Previously licensed NICFI mosaics are useful if the target sample dates can be verified; an undated or six-month composite alone is insufficient. Dated, shareable field observations are another route.
- Once permitted imagery is available, run a small **interpretability** pilot covering continuous canopy, possible woody agriculture and open/non-woody examples in addition to mixed or obscured sites. Keep observers blind to the Sentinel-2 classifications and product-based labels. Record scene, sensor, date/range, licence, spatial support and confidence; retain an **uncertain** category. Evaluate the binary woody/non-woody distinction first. Do not promise separation of natural forest from tree crops without actual local evidence that interpreters agree.
- Keep the demonstrated Landsat/JRC windows for comparison and sample stratification. A later independent accuracy assessment still requires a spatially separated probability sample that represents the full study domain, including agricultural areas.

**Recommendation: DO NOT PROCEED YET to a woody-cover labelling pilot. No sufficiently dated and usable high-resolution image pair or equivalent independent field evidence was verified.**
