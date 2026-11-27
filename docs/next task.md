# NEXT TASK: Boundary Decision, Project Simplification and Sentinel-2 Readiness Pilot

## Project

**Recent Forest-Cover Dynamics and Forest Structural Connectivity across the Nigerian Cross River Gorilla Landscape, 2020–2024**

We have reviewed the literature review, research-gap assessment, literature comparison matrix, and initial research feasibility report.

The research direction is approved, with the modifications below. Your task is to update the project documentation and prepare the project for its first practical analysis.

This is not a request to restart the literature review or produce another lengthy theoretical report. We want to move towards a meaningful, reproducible scientific contribution while keeping the work achievable.

---

## 1. Adopt the existing boundaries as the working boundaries

We have decided that obtaining the latest official survey or legal boundary files should NOT be a prerequisite for continuing.

Use the previously assembled WDPCA/provisional polygons already examined in the boundary assessment as the primary working boundaries:

- Afi Mountain Wildlife Sanctuary
- Afi River Forest Reserve
- Mbe Mountains
- Okwangwo Division of Cross River National Park

Do not stop the project because newer official maps are difficult to obtain.

However, maintain scientific transparency:

1. Record the source, identifier, available version/date, retrieval date, and licence of each polygon.
2. Preserve the original downloaded geometries.
3. Check geometry validity, coordinate reference systems, overlaps, gaps and topology.
4. Record the discrepancies between the provisional areas and published descriptions.
5. Clearly state that these are working analytical boundaries, not necessarily the latest legally surveyed boundaries.
6. Do not silently modify polygons to make their areas match published figures.
7. If alternative boundary versions are already available, compare them as a sensitivity check. Do not spend excessive time searching for unavailable maps.

### Intervening landscape

The study must include the forest landscape between the conservation areas, not just the four protected/conservation polygons.

Construct a reproducible **analytical landscape envelope** using the available documented boundaries and a defensible geographic method.

- The envelope must include the intervening landscape relevant to the Afi–Afi River–Mbe–Okwangwo network.
- Clip it to the Nigerian side of the study area.
- Explain the method used to construct it.
- Do not call the envelope an official corridor or a confirmed gorilla corridor.
- Do not assume every forest patch within it is occupied by gorillas.

If a minimum convex hull is used, assess whether it includes excessive irrelevant land. Compare it with a reasonable alternative only if this can be done without unnecessary complexity.

Update the boundary report and create a clear boundary-source register.

---

## 2. Simplify the research design

Keep the central research question:

**What changes in forest cover and forest structural connectivity can be observed across the Nigerian Cross River gorilla landscape between 2020 and 2024?**

Retain the three principal conservation localities and their intervening landscape.

The project should concentrate on three measurable things:

1. Forest/woody-cover condition and change between 2020 and 2024.
2. Forest fragmentation and the configuration of remaining patches.
3. Structural connections between forest patches and conservation localities.

Do not expand the project unnecessarily into a full gorilla habitat-suitability or population study.

Important distinctions:

- Forest structural connectivity is measurable from the mapped arrangement of forest patches.
- Potential functional connectivity requires ecological assumptions and a defensible resistance model.
- Actual gorilla movement requires biological evidence such as field observations, telemetry or genetic evidence.

Do not claim to establish actual gorilla movement from satellite imagery.

Keep potential functional connectivity optional. Do not let it delay the main study.

---

## 3. Review the Sentinel-2 feasibility findings

The initial audit identified 1,466 Sentinel-2 Level-2A records across four MGRS tiles for 2020–2024. It also found substantial cloud cover, with November–February generally offering better catalogue-level conditions.

Do not repeat the entire catalogue search unless you identify a specific problem with the existing results.

Instead, conduct a small, practical pilot.

### Pilot objectives

1. Confirm that usable Sentinel-2 Level-2A observations can be obtained for the selected study area.
2. Test cloud and cloud-shadow masking.
3. Examine the number of valid observations for representative locations across the landscape.
4. Check whether the four tiles can be combined without obvious seams or major missing areas.
5. Compare suitable seasonal windows for 2020 and 2024.
6. Determine whether annual composites for all five years are realistic or whether a 2020–2024 endpoint comparison is more defensible.

Use the Copernicus Data Space Ecosystem where appropriate.

Do not download every available scene.

Do not begin full classification yet.

### Important

Product-level cloud percentage is not the same as clear-pixel availability over our study area.

The pilot must produce actual per-pixel observation counts or another defensible measure of valid observation availability.

Record the observation dates, selected seasonal window, masking approach and any major data gaps.

If annual composites are not sufficiently reliable, recommend a 2020 versus 2024 comparison rather than forcing five annual maps.

---

## 4. Resolve the Python environment blocker safely

The previous report found that `pyproj`, `rasterio` and `rioxarray` could not import in the shared root environment because Windows Application Control blocked required DLLs.

Investigate this before any substantial raster processing.

Tasks:

1. Inspect the existing root virtual environment and requirements.
2. Determine whether the problem is caused by package incompatibility, missing DLLs, or Windows security policy.
3. Test a clean, project-specific environment if necessary.
4. Consider compatible binary wheels or a suitable Conda environment if the existing environment cannot be used.
5. Run import tests for the required geospatial packages.
6. Run a small raster read/write and CRS transformation test.

Do not attempt to bypass Windows security controls or weaken system security settings.

Do not unnecessarily reinstall or modify the user's existing working Python environment.

Document the solution and update the environment instructions.

---

## 5. Keep the validation strategy realistic

The literature review correctly identifies independent reference data as a major issue.

Before promising a natural-forest classification, establish what reference information can actually be obtained.

Evaluate:

- ESA WorldCover
- Dynamic World
- Hansen Global Forest Change
- JRC Tropical Moist Forest
- Available high-resolution imagery
- Any accessible WCS, CAMM, conservation organisation or field reference data

Clearly distinguish independent reference information from products derived from Sentinel-2 or Landsat.

Do not treat a global land-cover product as perfect ground truth.

If reliable independent reference data are insufficient to distinguish natural forest from plantations, agroforestry and other woody cover, reconsider the endpoint and use a more defensible term such as woody cover.

Do not promise accuracy figures before validation has been performed.

---

## 6. Do not overengineer the analysis

The minimum useful scientific contribution should prioritise:

- A fixed, documented study extent.
- A consistent 2020–2024 satellite comparison.
- A defensible forest/woody-cover classification.
- Transparent validation and uncertainty.
- A small, interpretable set of fragmentation metrics.
- Structural connectivity analysis across the intervening landscape.

Avoid adding complex models merely to make the project look advanced.

Do not make all of the following compulsory at the beginning:

- Deep-learning classification.
- Multiple satellite missions.
- A large agent-based human-pressure model.
- Complex gorilla habitat-suitability modelling.
- A large collection of redundant landscape metrics.
- Multiple resistance models without ecological justification.

A simple method that is reproducible, validated and clearly explained is preferable to an elaborate method that cannot be defended.

---

## 7. Update the project documentation

Revise the relevant existing files rather than creating unnecessary duplicate documents.

At minimum, update:

- `study_area_and_boundary_report.md`
- `research_gap_assessment.md`
- `methodology.md`
- `data_feasibility_report.md`
- `README.md`

Retain the literature review and comparison matrix, correcting them only if a factual issue is discovered.

Create or update:

- `boundary_source_register.csv`
- `sentinel2_pilot_report.md`
- `environment_setup_report.md`
- `research_decision_log.md`

The decision log should record the selected boundaries, study extent, seasonal window, data sources, forest definition and reasons for each decision.

---

## 8. Required deliverables

When finished, provide:

1. Updated boundary report using the existing provisional polygons.
2. A map showing the four working conservation-area boundaries and the analytical landscape envelope.
3. Boundary-source register.
4. Sentinel-2 pilot report with actual valid-observation results.
5. A clear recommendation: five annual maps or 2020–2024 endpoint comparison.
6. A working Python geospatial environment, or a documented explanation of the remaining blocker.
7. Updated research methodology and project README.
8. A concise list of what is ready, what remains uncertain, and what should happen next.

Do not begin full five-year classification or large-scale image processing until the pilot results have been reviewed.

---

## 9. Final instruction

Our objective is to produce a genuine, useful and scientifically defensible contribution to understanding recent forest-cover change and structural connectivity across the Nigerian Cross River gorilla landscape.

We are not trying to make the project unnecessarily complicated.

Make practical decisions where the available evidence supports them. Document limitations rather than allowing them to stop the entire project.

**Proceed using the existing provisional boundaries. Do not wait for new official boundary maps. Complete the boundary revision, environment checks and small Sentinel-2 pilot, then report the results and recommended next step.**