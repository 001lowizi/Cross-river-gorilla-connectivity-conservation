# STAGE 3 — CLASSIFICATION READINESS AND REFERENCE-DATA ASSESSMENT

## Project

**Recent Forest-Cover Dynamics and Forest Structural Connectivity across the Nigerian Cross River Gorilla Landscape, 2020–2024**

Repository: https://github.com/Lowizi/cross-river-gorrila-forest-connectivity

## 1. Your assignment

Continue the existing research project from its current state.

Before doing anything, inspect the complete repository, including its documentation, existing scripts, notebooks, data directories, pilot outputs, decision logs and configuration files.

Read the existing research guide, boundary documentation, Sentinel-2 feasibility and pilot reports, environment setup report, and decision log.

Do not recreate completed work. Do not overwrite useful existing results. Build on the existing project structure and update the relevant files.

Your task is to determine whether the project is scientifically and technically ready for forest-cover classification.

**This stage is a readiness assessment, not the full classification stage.**

## 2. Research scope — do not change

Study area:
- Afi Mountain Wildlife Sanctuary
- Afi River Forest Reserve
- Mbe Mountains Community Wildlife Sanctuary
- Okwangwo Division of Cross River National Park
- The intervening forest landscape within the established Nigerian analytical envelope.

Study period: 2020–2024.

Primary data source: Sentinel-2 Level-2A imagery from Copernicus Data Space.

Primary analytical environment: Python and Jupyter Notebook in VS Code.

The existing provisional WDPCA boundaries remain the working boundaries. Do not delay this task by searching indefinitely for newer official boundaries.

Preserve the distinction between:
- Forest structural connectivity
- Modelled potential functional connectivity
- Confirmed ecological connectivity

Do not claim that satellite imagery demonstrates gorilla movement, population change or current occupancy.

## 3. Task A — Audit the existing Sentinel-2 pilot

Review the existing catalogue audit and pilot results.

The previous pilot sampled six locations and 120 SCL windows. It provides preliminary information about cloud conditions but does not establish full-area reflectance-composite quality.

Clearly establish:
- What the existing pilot has demonstrated.
- What it has not demonstrated.
- Which assumptions still need testing.
- Whether the existing pilot code can be reused.

Do not present sample-point results as representative of the entire study area.

## 4. Task B — Conduct a small reflectance-compositing experiment

Build a limited, reproducible Sentinel-2 Level-2A reflectance-compositing experiment.

Use the existing study-area boundary and established CRS/grid decisions.

Test representative parts of the actual study area, including:
- Afi complex
- Mbe Mountains
- Okwangwo
- At least one intervening forest landscape area.

Use actual Sentinel-2 surface reflectance bands, not only the Scene Classification Layer.

Assess:
- Data availability.
- Cloud and cloud-shadow contamination.
- Valid-pixel coverage.
- Number of usable observations per pixel.
- Seasonal differences.
- Visual quality of the resulting composites.
- Whether tile boundaries or missing observations introduce visible artefacts.

Compare reasonable seasonal windows, especially:
- November–February
- December–February

Use the available SCL information and other appropriate cloud-screening information. Explain the masking approach and its limitations.

Do not assume that a scene-level cloud percentage represents the percentage of clear pixels over the study area.

Create a small number of preview composites and quality-control visualisations. Keep the experiment computationally manageable.

Do not download or process the entire five-year archive unnecessarily.

## 5. Task C — Assess the forest classification problem

Investigate whether Sentinel-2 imagery and accessible reference sources can distinguish the following classes reliably:

1. Natural or semi-natural forest.
2. Other woody vegetation, including plantations and agroforestry where distinguishable.
3. Non-woody vegetation or agricultural land.
4. Bare or built-up land.
5. Water, where relevant.

Do not assume these classes can all be separated reliably.

Pay particular attention to the distinction between natural forest and other woody vegetation.

If the available imagery and reference evidence cannot reliably distinguish natural forest from plantations or agroforestry, recommend a more defensible endpoint such as woody cover.

Explain the scientific consequences of that decision.

Do not choose a forest definition merely because it produces attractive maps.

## 6. Task D — Investigate reference and validation data

Assess the practical availability of independent reference data for the 2020–2024 study period.

Investigate relevant sources, including:
- High-resolution satellite imagery that can be visually interpreted.
- ESA WorldCover 2020 and 2021.
- Hansen Global Forest Change.
- JRC Tropical Moist Forest products.
- Available Nigerian conservation or forest-management data.
- Other suitable sources if they add genuine value.

For every source, record:
- Spatial and temporal coverage.
- Relevant classes or information.
- Resolution.
- Whether it is independent of Sentinel-2.
- Known limitations.
- Whether it can support training, validation, comparison or only contextual interpretation.

Important:
- ESA WorldCover and Dynamic World must not automatically be treated as ground truth.
- Dynamic World is derived from Sentinel-2 and is not an independent validation source.
- Hansen is Landsat-derived and can provide a useful independent comparison, but it is not ground truth for natural forest.
- A reference product's classification agreement does not establish actual classification accuracy.

Identify what would be required for a credible validation dataset.

Recommend a practical sampling strategy that considers spatial autocorrelation and avoids randomly splitting neighbouring pixels into training and validation sets.

If genuinely independent validation data are unavailable, state that clearly and propose realistic alternatives. Do not invent reference observations.

## 7. Task E — Recommend the classification approach

Based on the actual evidence from Tasks A–D, recommend:

- The most defensible land-cover class scheme.
- Whether annual maps for all five years are feasible.
- Whether a 2020 versus 2024 comparison is more defensible.
- A suitable classification approach, such as Random Forest, if supported by the available data.
- A practical training and validation design.
- The minimum useful spectral and derived features.
- The uncertainty and accuracy assessment required.

Do not implement the full classification yet.

Do not introduce deep learning, complex models or unnecessary satellite missions.

Keep the approach reproducible and achievable with the current Python environment.

## 8. Task F — Produce visual evidence

Produce a small set of useful figures, where technically possible:

1. Study-area overview showing the four conservation areas and analytical envelope.
2. Example Sentinel-2 reflectance composite.
3. Comparison of seasonal composite quality.
4. Valid-observation coverage map.
5. Example reference-data comparison, if appropriate.

All figures must have:
- Clear titles.
- Legends.
- Scale bars where appropriate.
- North arrows where appropriate.
- CRS and data-source information.
- Appropriate captions.

Do not make maps that imply gorilla presence or movement where no such evidence exists.

## 9. Required outputs

Update the existing repository rather than creating a separate project.

Produce the following:

### Documentation
- `docs/classification_readiness_report.md`
- `docs/reference_data_assessment.md`
- `docs/classification_method_recommendation.md`

Adapt the paths if the existing repository uses a different documentation structure.

### Code and outputs
- A reproducible pilot script or notebook.
- Small preview composites.
- Quality-control figures.
- A configuration file or clearly documented settings.
- A record of the data sources and acquisition dates.

Do not commit large raw satellite archives or unnecessary downloaded data.

### Decision log

Update the existing decision log with:
- Whether annual 2020–2024 mapping is feasible.
- Whether the endpoint should be natural forest or woody cover.
- Which reference sources are suitable.
- What validation data are still missing.
- The recommended next stage.

## 10. Scientific and technical standards

- Preserve all existing useful work.
- Use reproducible paths and configuration.
- Document data versions, dates, CRS and processing choices.
- Do not invent results or reference data.
- Clearly distinguish measured results from assumptions and recommendations.
- Report limitations honestly.
- Do not claim accuracy without validation.
- Do not describe structural connectivity as actual gorilla movement.
- Do not claim that the project is publication-ready simply because the pilot runs.
- Do not weaken Windows security controls to resolve technical problems.

## 11. What NOT to do

Do not:
- Start full five-year classification.
- Generate final forest-loss statistics.
- Produce final fragmentation or connectivity results.
- Build a complex habitat suitability model.
- Model gorilla movement.
- Introduce an elaborate resistance surface without ecological evidence.
- Spend excessive time searching for unavailable official boundaries.
- Treat existing global land-cover products as ground truth.
- Create unnecessary folders or duplicate documentation.

## 12. Final report to the project owner

At completion, provide a concise but evidence-based summary answering:

1. Can we produce usable Sentinel-2 composites across the study area?
2. Which seasonal window is preferable, and why?
3. Can we distinguish natural forest from other woody vegetation?
4. What independent reference data can we actually use?
5. Is annual mapping from 2020 to 2024 defensible?
6. What classification and validation strategy do you recommend?
7. What are the remaining scientific risks?
8. What exactly should the next stage involve?

End with one clear recommendation:

**PROCEED TO CLASSIFICATION**, or **DO NOT PROCEED YET**, explaining the evidence behind your decision.

Do not start the full classification until this readiness assessment is complete.