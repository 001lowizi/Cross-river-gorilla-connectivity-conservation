# Initial research feasibility report
## Recent forest-cover dynamics and forest structural connectivity across the Nigerian Cross River gorilla landscape, 2020–2024

**Report completed:** 22 November 2026  
**Stage:** Stage 1 — research design and feasibility  
**Main satellite analysis:** **Not started.** No Sentinel-2 imagery was downloaded, composited or classified.

## 1. Executive summary

### 1.1 Overall finding

The project is scientifically worthwhile **only in a modified form**. The original direction has strong conservation relevance and sufficient data at catalogue level, but its broad novelty premise is not defensible.

Earlier work has already:

- mapped land cover, potential habitat linkages and least-cost corridors and tested predictions with field surveys ([Bergl et al., 2012](https://doi.org/10.1017/S0030605310001857));
- quantified structural and modelled functional connectivity across the full transboundary range for 1987–2010 ([Imong et al., 2014](https://doi.org/10.1002/ajp.22287));
- analysed Afi–Mbe–Okwangwo land cover through a 2013 WCS report reportedly updated in 2018 ([Dunn et al., 2014](https://portals.iucn.org/library/sites/library/files/documents/IUCN-2014-013.pdf); [CMS/Nigeria, 2023](https://www.cms.int/dugong/sites/default/files/document/Nigeria%20National%20Report%20-%20MOP4.pdf)); and
- quantified CRNP/Okwangwo fragmentation through 2020 ([Fitz et al., 2022](https://doi.org/10.1016/j.ecolind.2022.108943)).

The defensible opportunity is narrower:

> a reproducible, independently validated and uncertainty-aware assessment of **forest structural connectivity** across the complete Nigerian Afi–Afi River–Mbe–Okwangwo landscape during 2020–2024.

This must not be presented as the first corridor/connectivity study, as confirmed gorilla habitat or as evidence of current gorilla movement.

### 1.2 Key feasibility findings

| Topic | Finding | Decision implication |
|---|---|---|
| Prior literature | Substantial overlap exists; dates alone are not novelty. | Reframe contribution around complete recent Nigerian scope, validation, uncertainty and reproducibility. |
| 2018 northern assessment | Existence and three rates were verified, but the report, maps, imagery, methods and accuracy were not located. | Request original files; do not use secondary rates as validation truth or claim first integrated analysis. |
| Boundaries | Current WDPCA polygons are valid but old/incompletely sourced; Okwangwo area differs materially among WDPCA, action plans and NPS. | Reconcile official survey/legal geometry before zonal analysis; WDPCA is provisional only. |
| Sentinel-2 | Every year and all four intersecting tiles are represented. Median tile cloud is 75.7–86.4%; dry months are much better. | Feasible conditionally; run a per-pixel valid-observation pilot and retain an endpoint fallback. |
| Reference data | Several global products exist, but most are Sentinel/Landsat-derived and not independent local truth. | Confirm high-resolution/field reference access before promising natural-forest classification. |
| Python environment | Root packages exist, but Windows Application Control currently blocks `pyproj` and `rasterio` DLL imports. | Fix and smoke-test the shared root venv before Stage 2. |
| Scientific inference | Satellite structure cannot prove occupancy, movement, gene flow or population change. | Use “forest structural connectivity”; keep functional resistance models optional/scenario-based. |

### 1.3 Recommendation

**Proceed with modifications.** Proceed to Stage 2 only after the user approves this report and the boundary, reference-data, cloud-pilot and environment gates are addressed. If independent validation or sufficient clear observations cannot be secured, reduce the design to a validated 2020/2024 endpoint comparison or reconsider publication-level claims.

## 2. Existing-project architecture assessment

The Benue flood repository supplies useful architecture, not transferable methodology.

### Reuse

- root `.venv` and root `requirements.txt` as the shared dependency baseline;
- `config/` for explicit parameters and no notebook “magic numbers”;
- separated `data/raw`, `interim`, `processed`, `external` tiers;
- reusable source modules with notebooks as documented orchestration;
- tests, output subdirectories, `.env`/`.env.example`, provenance and Git exclusions; and
- clear distinction between observations, model assumptions and interpretation.

### Improve for this publication-oriented project

- retain the package namespace `src/cross_river_gorilla/` rather than root-level scripts;
- add data manifests/checksums and machine-readable processing metadata;
- add independent accuracy/area-estimation and synthetic landscape-metric tests;
- keep manuscript/references/CITATION and data/code-availability statements current; and
- do not inherit flood-specific methods, thresholds or CRS choices.

The shared-environment choice remains reasonable, but package presence alone is not enough. Import tests on 22 November 2026 found `pyproj`, `rasterio` and `rioxarray` unusable because Windows Application Control blocked required DLLs. This is a Stage-2 blocker documented in [`data_feasibility_report.md`](data_feasibility_report.md).

## 3. Literature review findings

The detailed review and source-access record are in [`literature_review.md`](literature_review.md); row-level comparisons are in [`literature_comparison_matrix.csv`](literature_comparison_matrix.csv).

### 3.1 Bergl et al. (2012)

Using 2003 Landsat 7, seven-class maximum-likelihood classification, 449 GPS controls and a suitability/cost model, Bergl et al. identified potential linkages across the Nigeria–Cameroon range. Field surveys in 2004–2008 found new gorilla evidence in 10 of 12 targeted areas. The paper reported more than 8,000 km² of forest and an Afi–Mbe linkage only about 750 m wide in places. It also disclosed farmland underclassification and subjective elements in resistance scoring ([Bergl et al., 2012](https://doi.org/10.1017/S0030605310001857)).

**Consequence:** identifying potential corridors from imagery is established, not novel.

### 3.2 Imong et al. (2014)

Imong et al. classified Landsat from 1987, 2000 and 2010 over about 12,000 km² and coupled land cover with an agent-based human-pressure model. Forest declined from 9,091 to 7,927 km²; median structural connectivity declined 5.35%, while modelled functional connectivity declined 10.95%. Afi–Mbe and Mbe–Okwangwo cost-weighted separations increased. The model relied on projected population, digitised roads, assumed pressure relationships and approximately 920 m final cells ([Imong et al., 2014](https://doi.org/10.1002/ajp.22287)).

**Consequence:** structural and potential functional connectivity were already quantified. A new study should not duplicate or overstate this contribution.

### 3.3 Fitz et al. (2022)

Fitz et al. mapped 2000, 2015 and 2020 CRNP land cover and computed total area, patch count, mean patch size, edge and Landscape Division Index. One cloudy 2020 Landsat tile was replaced by Sentinel-2 resampled to 30 m. Overall accuracies were approximately 90%, but class user accuracies fell to 62.86% (2015 agriculture/disturbed) and 63.33% (2020 built/bare). Whole-CRNP forest declined 52.46 km², but Okwangwo declined only 1 km² while patch and edge structure worsened ([Fitz et al., 2022](https://doi.org/10.1016/j.ecolind.2022.108943)).

**Consequence:** Okwangwo fragmentation is not new. A useful extension must include Afi/Mbe/intervening land and improve change validation and sensitivity.

### 3.4 Yager et al. (2022)

This Afi paper combines questionnaires, Landsat and NDVI, but the mapped extent is about 491 km² while AMWS is described as about 100 km². It reports no map accuracy, mixes years, gives incompatible 2021 forest totals (155.64 versus 198.64 km²) and reports an impossible NDVI maximum of 2.98 ([Yager et al., 2022](https://www.worldnewsnaturalsciences.com/wp-content/uploads/2021/12/WNOFNS-41-2022-51-73-1.pdf)).

**Consequence:** prior Afi work must be acknowledged, but its numerical results are not a reliable benchmark.

### 3.5 Adendem et al. (2025)

Full-text inspection found that imagery years in the methods (1991, 2000, 2021) conflict with mapped/tabulated years (1990, 2000, 2010, 2025/2024). Total mapped area grows from 139,520 to 184,412 ha, no accuracy assessment is reported, and transition totals therefore do not support the stated 37,445 ha vegetation loss ([Adendem et al., 2025](https://doi.org/10.59324/ejeba.2025.2(6).13); [full text](https://zenodo.org/records/17798587)).

**Consequence:** this is topical overlap, but not a reproducible quantitative benchmark.

### 3.6 Biological and strategy evidence

Resource-selection modelling shows habitat use is scale dependent and influenced by more than forest cover ([Sawyer & Brashares, 2013](https://doi.org/10.1111/ddi.12046)). Whole-genome work found recent inbreeding and **past** Afi–Mbe gene flow, which is biological evidence but not proof of current movement ([Alvarez-Estape et al., 2023](https://doi.org/10.3390/genes14030743)). The 2007/2014 plans and 2026 Alliance strategy establish longstanding landscape/corridor priorities; strategy novelty cannot be claimed ([Oates et al., 2007](https://dspace.stir.ac.uk/bitstream/1893/2809/1/Cross_River_Gorilla_Action_Plan_2007.pdf); [Dunn et al., 2014](https://portals.iucn.org/library/sites/library/files/documents/IUCN-2014-013.pdf); [CRG Alliance, 2026](https://crossrivergorilla.org/conservation/a-new-strategy-to-reconnect-the-worlds-rarest-gorilla-from-kagwene-to-ebo/)).

## 4. Literature comparison matrix

The completed matrix contains 15 verified evidence records and distinguishes:

- peer-reviewed journal articles;
- unpublished/technical WCS analyses;
- IUCN conservation plans;
- an intergovernmental CMS national report; and
- an institutional 2026 strategy webpage.

For every entry it records location, period, data, methods, metrics/connectivity, findings, limitations, relevance, opportunity and DOI/source. See [`literature_comparison_matrix.csv`](literature_comparison_matrix.csv).

## 5. Investigation of the 2018 Afi–Mbe–Okwangwo assessment

### 5.1 Verified chain of evidence

The 2014 action plan gives an exact predecessor citation:

> Okeke, F. (2013). *Land Cover Change Analysis in the Afi-Mbe-Okwangwo Landscape, Cross River State, Nigeria.* Unpublished report to CRSFC and UN-REDD, WCS Nigeria.

It reports annual deforestation of 0.09% for 1986–2000 and 2.22% for 2000–2012 ([Dunn et al., 2014, pp. 17, 47](https://portals.iucn.org/library/sites/library/files/documents/IUCN-2014-013.pdf)).

The December 2023 Nigeria CMS report says the analysis was updated in 2018 and reports 1.36%/yr for 2010–2018, compared with 2.22% for **2000–2010** and 0.09% for 1986–2000. It directs readers only to the WCS homepage and reports continuing Afi River encroachment/logging ([CMS/Nigeria, 2023, pp. 8–9](https://www.cms.int/dugong/sites/default/files/document/Nigeria%20National%20Report%20-%20MOP4.pdf)).

The 2000–2012 versus 2000–2010 inconsistency cannot be resolved without the original files.

### 5.2 Searches completed

- exact-title Crossref/OpenAlex/general searches;
- IUCN and CMS full reports;
- current WCS publication filters for `land cover`, `landcover`, `Afi-Mbe`, `Okeke`, `deforestation` and `2018`;
- a 21 August 2019 Wayback snapshot of WCS's 24-page publication archive;
- direct WCS document entries around the 2018 uploads; and
- full WCS 2018 annual reports for Afi Mountain, Mbe and Okwangwo.

No northern integrated report/maps were found. The search did locate a different report—Okeke and Imong's 2018 **Oban Division and adjacent forests** analysis. That report used Landsat 2000/2018 and maximum-likelihood classification, but it is geographically different and cannot substitute for the Afi–Mbe–Okwangwo update ([WCS report](https://programs.wcs.org/nigeria/DesktopModules/Bring2mind/DMX/API/Entries/Download?EntryId=34510&PortalId=139&DownloadMethod=attachment)).

### 5.3 Unknowns and required action

Unknown: update authors, boundary, imagery/dates, forest definition, classifier, training/validation, gross/net calculation, accuracy, connectivity method and data licence.

Before Stage 2, request the 2013/2018 reports, maps and metadata from WCS Nigeria, Francis Okeke, Inaoyom Imong, Andrew Dunn, CRSFC and UN-REDD contacts. If unavailable, the manuscript must state that direct methodological comparison was impossible and must not treat the three reported rates as ground truth.

## 6. Research-gap assessment

The complete assessment is in [`research_gap_assessment.md`](research_gap_assessment.md).

### 6.1 What is not a gap

- use of remote sensing for Cross River gorilla landscapes;
- identifying potential links/corridors;
- combining Afi, Mbe and Okwangwo;
- forest fragmentation metrics in Okwangwo; or
- structural/potential functional connectivity analysis.

### 6.2 Conditional defensible gap

No located transparent study combines all of the following:

1. a fixed and documented complete Nigerian Afi–Afi River–Mbe–Okwangwo envelope;
2. consistent recent 2020–2024 Sentinel-2 data;
3. independent class/change validation and area-adjusted uncertainty;
4. fragmentation sensitivity to grain, minimum patch and edge depth; and
5. graph-based forest structural connectivity across core and intervening patches.

This combination—not the dates or individual techniques—is the potential contribution.

### 6.3 Recommended title modification

Replace “structural habitat connectivity” with the observable endpoint:

> **Recent Forest-Cover Dynamics and Forest Structural Connectivity across the Nigerian Cross River Gorilla Landscape, 2020–2024**

Potential functional modelling may be a secondary sensitivity exercise. Confirmed connectivity remains outside the evidence supplied by this study.

## 7. Preliminary study-area boundary assessment

Full details are in [`study_area_and_boundary_report.md`](study_area_and_boundary_report.md).

### 7.1 Current WDPCA audit

| Area | WDPCA site | GIS area | Provenance concern |
|---|---:|---:|---|
| Afi Mountain | [354003](https://www.protectedplanet.net/354003) | 103.956 km² | Source is an unnamed Cross River dataset updated 2006; responsible party/status year unreported. |
| Afi River | [36919](https://www.protectedplanet.net/36919) | 310.177 km² | Same old source; differs from the 380 km² 2007 description, likely because AMWS treatment differs. |
| Mbe | [354002](https://www.protectedplanet.net/354002) | 86.049 km² | Same 2006 source may predate the recently lodged survey. |
| CRNP whole / northern part | [20299](https://www.protectedplanet.net/20299) | 3,296.871 km² / about 608 km² | Source is Nigerian Conservation Foundation 1990, before park designation; WDPCA reported area says 8,000 km². |

All queried geometries were valid. They touch one another topologically, but legal polygon contact does not prove forest continuity.

### 7.2 Material discrepancies

- Okwangwo is about 608 km² in the current WDPCA northern component, 640 km² in both action plans and approximately 1,000 km² on the official NPS profile ([NPS](https://nigeriaparkservice.gov.ng/blog/2014/08/12/cross-river-national-park/)).
- Mbe was described as lacking full formal protection in 2014, while WDPCA now calls it a designated Community Forest. The CMS report confirms a completed/lodged survey but says a Certificate of Occupancy remained outstanding ([CMS/Nigeria, 2023, pp. 23–24](https://www.cms.int/dugong/sites/default/files/document/Nigeria%20National%20Report%20-%20MOP4.pdf)).
- Afi River/AMWS inclusion differs among published areas.

### 7.3 Boundary recommendation

Obtain legal/survey layers first. Then create a reproducible Nigerian analytical envelope enclosing the four verified/provisional areas and all intervening land, clipped to Nigeria. Report each protected/conservation area, intervening matrix and full envelope separately. Use 2/5/10 km outer context buffers only for sensitivity. Label this an **analytical landscape envelope**, never an official or ecological corridor.

A preliminary corridor map was deliberately not produced because it would make provisional boundaries look validated. Historical plan maps should be shown only with source/positional uncertainty, and no sensitive occurrence points should be published.

## 8. Data availability and feasibility

The full inventory is [`data_inventory.csv`](data_inventory.csv), and detailed analysis is in [`data_feasibility_report.md`](data_feasibility_report.md).

### 8.1 Sentinel-2 catalogue findings

The CDSE OData audit used the provisional bbox `[8.5, 5.9, 9.6, 6.8]`, 2020-01-01 through 2024-12-31, collection `SENTINEL-2`, Level-2A products, and expanded cloud/tile/processing attributes. It returned 1,466 records over four MGRS tiles (`T32NMM`, `T32NMN`, `T32NNM`, `T32NNN`).

| Year | Records | Distinct dates | Median tile cloud | Dates all four tiles ≤20% cloud |
|---:|---:|---:|---:|---:|
| 2020 | 284 | 71 | 75.68% | 8 |
| 2021 | 291 | 72 | 78.18% | 3 |
| 2022 | 296 | 73 | 86.44% | 6 |
| 2023 | 291 | 72 | 77.34% | 6 |
| 2024 | 304 | 71 | 77.51% | 11 |

Dry-season metadata are much better: November–February median product cloud ranged from 7.1% to 41.9%, whereas March–October medians ranged from 78.8% to 95.8%. Product cloud is tile-wide, not AOI/pixel clear coverage; per-pixel audit remains mandatory. The nominal five-day revisit, band resolutions, Level-2A content and Collection-1 processing are documented by Copernicus ([CDSE/ESA](https://documentation.dataspace.copernicus.eu/Data/SentinelMissions/Sentinel2.html); [S2 Products](https://sentiwiki.copernicus.eu/web/s2-products)).

### 8.2 Processing consistency

2020–2021 records are N05.00; 2022–2023 are predominantly N05.10; 2024 is N05.10/N05.11. Collection-1 is explicitly reprocessed for harmonized calibration/geometry ([ESA processing baseline](https://sentiwiki.copernicus.eu/web/s2-processing)). Four very cloudy 2022 records remain N04.00 and should be excluded or replaced. Reflectance offsets must be read from metadata.

### 8.3 Supporting/reference data

- WorldCover 2020/2021: useful strata/comparison, not change truth because algorithm versions differ; global OA 74.4%/76.7% ([ESA WorldCover](https://esa-worldcover.org/en/data-access)).
- Dynamic World: useful 10 m probabilities, not independent because it is Sentinel-2-derived ([dataset](https://developers.google.com/earth-engine/datasets/catalog/GOOGLE_DYNAMICWORLD_V1)).
- Hansen v1.12: independent Landsat gross-loss comparison through 2024, not natural-forest ground truth ([dataset](https://developers.google.com/earth-engine/datasets/catalog/UMD_hansen_global_forest_change_2024_v1_12)).
- JRC Tropical Moist Forest: 30 m annual degradation/deforestation/regrowth support ([JRC TMF](https://forobs.jrc.ec.europa.eu/TMF/)).
- Copernicus DEM GLO-30: suitable terrain DSM with caveats ([CDSE DEM](https://dataspace.copernicus.eu/explore-data/data-collections/copernicus-contributing-missions/collections-description/COP-DEM)).
- OSM: usable pressure context under ODbL; completeness/date uncertain ([OSM licence](https://www.openstreetmap.org/copyright)).
- contemporaneous high-resolution or WCS/CAMM/NPS/CRSFC field data: potentially decisive but not yet secured.

### 8.4 Feasibility judgment

Sentinel-2 is feasible at catalogue level, but the primary plan must retain a fallback:

- attempt annual condition maps only after clear-observation and year-specific reference checks;
- make validated 2020–2024 endpoint change primary; and
- suppress annual trends that are smaller than uncertainty.

## 9. Recommended objectives, questions and hypotheses

### 9.1 Revised objectives

1. Produce independently validated annual forest/woody-cover condition maps for 2020–2024 **where observation/reference sufficiency permits**.
2. Estimate area-adjusted persistent cover, loss and gain for 2020–2024 with confidence intervals.
3. Quantify a pre-selected fragmentation set and sensitivity to raster grain, minimum patch and edge depth.
4. Quantify threshold-based forest structural connectivity among Afi, Mbe, Okwangwo and intervening patches.
5. Identify structurally important bridge/stepping-stone candidates robust to assumptions.
6. Examine spatial associations with roads, settlements/agriculture, protection and terrain without causal or movement claims.

### 9.2 Revised research questions

- RQ1: What validated forest/woody-cover condition is observable each year, and where do data gaps prevent annual inference?
- RQ2: Where did persistent cover, validated loss and validated gain occur from 2020–2024, and how large are area uncertainties?
- RQ3: Which fragmentation changes remain robust across grain/MMU/core-depth and map-error scenarios?
- RQ4: How did structural patch-network configuration between the three localities change under multiple gap thresholds?
- RQ5: Which intervening patches are consistently important to network structure, without implying gorilla use?

### 9.3 Hypotheses

Retain H1–H4 as testable propositions, not presumed results. Operational measurements and interpretation limits are specified in [`methodology.md`](methodology.md). Use “significant” only with a stated test/interval.

## 10. Recommended methodology

The full reproducible design is in [`methodology.md`](methodology.md). Core decisions are:

1. **Define before classifying:** distinguish natural forest from generic woody cover; if tree crops cannot be validated, rename the endpoint.
2. **Fixed grid/season:** EPSG:32632, aligned 10 m grid, Collection-1 Level-2A, pre-registered season/composite rule and observation-count layers.
3. **Robust cloud QA:** SCL plus cloud probability, shadow projection/buffer and terrain/fog visual audit; no cloud as a land-cover class.
4. **Harmonized model:** pooled multi-year Random Forest plus a simpler benchmark, spatial block validation and year/tile transfer diagnostics; avoid unrelated yearly models.
5. **Independent validation:** separate training/model-selection/final samples; weighted confusion matrices; class accuracies; area-adjusted estimates and confidence intervals following [Olofsson et al. (2014)](https://doi.org/10.1016/j.rse.2014.02.015).
6. **Validate change separately:** persistent forest/nonforest, loss and gain strata; temporal multi-observation confirmation.
7. **Focused fragmentation:** area, patch distribution/count, largest patch, edge, core and nearest-neighbour; sensitivity at 10/20/30 m, 0.5/1/5 ha, 4/8 neighbourhood and 100/250/500 m edge depths.
8. **Structural graph:** patch nodes and edge-to-edge gap scenarios (0.5/1/2/5 km); component, bridge and node-removal analyses; no centroid corridors.
9. **Optional functional scenarios:** only after resistance literature/assumptions are documented and sensitivity tested ([Zeller et al., 2012](https://doi.org/10.1016/j.landurbplan.2012.09.008)).
10. **Reproducibility:** manifests, checksums, fixed configuration, code/tests, output metadata, no large imagery or sensitive occurrence data in Git.

## 11. Potential scientific contribution

If the gates are met, a paper could credibly contribute:

- the first *located* open/reproducible recent assessment explicitly spanning all three Nigerian localities **and** the complete intervening matrix;
- robust recent evidence after the 2018 WCS update and 2020 Fitz endpoint;
- uncertainty-aware forest transition rather than raw classified-pixel subtraction;
- sensitivity-tested structural network evidence rather than one visually persuasive path; and
- an auditable comparison that identifies where previous published totals are not methodologically comparable.

The contribution is methodological integration and recent evidence, not invention of corridor conservation.

## 12. Limitations and risks

| Risk | Severity | Consequence / response |
|---|---|---|
| Original 2018 methods unavailable | High | Direct historical comparability remains uncertain; state this and request source files. |
| Boundary discrepancies | High | Protected-area totals could change with polygon choice; reconcile and run boundary sensitivity. |
| Persistent cloud/fog/terrain shadow | High | Annual maps may be unequal; audit per pixel and use endpoint fallback. |
| Independent reference access | High | Natural-forest claims may be impossible; secure imagery/field data or use “woody cover”. |
| Tree crops/agroforestry confusion | High | Structural tree links may not be natural habitat; use land-use evidence and uncertainty. |
| Small change versus map error | High | False trends/fragmentation; area/change validation and stochastic/probability sensitivity. |
| Root venv DLL blocking | High/technical | No geospatial processing until WDAC/AppLocker/environment is fixed and tested. |
| Metric/resistance subjectivity | Medium-high | Pre-select metrics and run grain/MMU/threshold/resistance scenarios. |
| OSM incompleteness and temporal ambiguity | Medium | Context only; completeness audit; no causal attribution. |
| Sensitive gorilla data | High/ethical | Generalise/withhold; no precise occurrences in repository/publication. |
| Scope inflation | Medium | Use minimum viable design; add SAR/functional modelling only if necessary and justified. |

## 13. Recommended next steps

No main satellite processing should occur until this report is approved.

### Immediate, non-processing actions

1. Review and approve/revise the modified title, aim and questions.
2. Send documented requests for:
   - Okeke (2013) and the 2018 update/maps/data;
   - Mbe lodged survey map/certificate;
   - AMWS and Afi River gazette/survey geometry; and
   - NPS Okwangwo boundary/enclave geometry.
3. Confirm reference-imagery/field-data access and licences.
4. Resolve the shared root venv's blocked DLLs; run import/CRS/raster smoke tests; add only approved missing dependencies to the root requirements.
5. Freeze a boundary-source decision log and forest definition.

### After explicit Stage-2 approval

6. Run a small per-pixel clear-observation/season/tile-seam pilot—still not full classification.
7. Present the pilot and final annual-versus-endpoint decision for approval.
8. Only then acquire the selected assets and begin preprocessing/classification.

## 14. Final recommendation

### **Proceed with modifications**

The study is feasible and potentially publishable because no located work combines a transparent complete-Nigerian 2020–2024 extent, independent validation, uncertainty-aware change, fragmentation sensitivity and patch-network structural connectivity. However:

- previous corridor/connectivity work is extensive;
- the 2018 integrated assessment is real but methodologically inaccessible;
- official boundaries are unresolved;
- cloud/reference feasibility is not yet proven at pixel level; and
- the reused Python environment is currently blocked for core geospatial imports.

Proceed only with the modified **forest structural connectivity** framing and the decision gates above. If those conditions fail, narrow to a validated 2020/2024 woody/forest-structure comparison or reconsider the publication design.
