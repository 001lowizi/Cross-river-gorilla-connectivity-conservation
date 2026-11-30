# Tropical Moist Forest Condition, Disturbance and Structural Connectivity across the Nigerian Cross River Gorilla Landscape, 2020–2024: An Open Satellite-Data Assessment

## 1. Abstract

*To be drafted.*

## 2. Introduction

The Cross River gorilla (*Gorilla gorilla diehli*), a Critically Endangered subspecies of the western gorilla, occupies a small, discontinuous range along the Nigeria–Cameroon border (Bergl et al., 2016). On the Nigerian side, forests at Afi Mountain, in the Mbe Mountains and in Okwangwo have long been recognised as gorilla localities. The regional action plan drew attention to Afi River Forest Reserve in the connection between Afi Mountain and Mbe: the Ikom–Obudu road separates the reserve from Mbe, and the authors documented conversion of forest to farmland along the road (Dunn et al., 2014). Clearing between the localities could narrow the forest joining them while scarcely changing the area of forest counted within either one.

The ecological meaning of continuous forest depends partly on what a land-cover map cannot show. In the Mone–Mt Oko forests of Cameroon, food availability and human activity were the strongest predictors of Cross River gorilla habitat selection at fine scales (Sawyer & Brashares, 2013). On the Nigerian side, genomes recovered from shed hairs provide evidence of past gene flow between Afi Mountain and Mbe (Alvarez-Estape et al., 2023). They do not identify the route taken or demonstrate exchange during 2020–2024. Structural connectivity describes how forest is arranged and where patches adjoin. Ecological connectivity concerns the movement of organisms and the exchange of genes across that landscape, processes for which a map of adjoining patches supplies only part of the evidence.

Forest disturbance can alter that arrangement with little change in total forest area. A canopy disturbance may leave a stand recognisable as forest even when its condition has changed (Vancutsem et al., 2021). If the stand lies at the neck of a larger patch, counting degraded forest can preserve a mapped connection that disappears when only undisturbed forest qualifies. The location of clearing also matters: removing a strip across the neck and clearing the same area along an outer margin can have quite different effects on the land that remains connected. A forest-area total cannot distinguish these cases. Even a patch count that distinguishes two blocks from one says little about how narrowly those blocks are joined before they separate.

Bergl et al. (2012) placed the Afi–Mbe connection in its transboundary context. They combined a 2003 Landsat land-cover map with terrain and distance from farmland to model potential habitat and least-cost dispersal routes. They identified Afi–Mbe as a particularly narrow linkage and used their habitat predictions to guide field surveys. Ten of the twelve areas surveyed yielded new gorilla records. Those observations extended the known distribution; the least-cost paths remained hypotheses about dispersal. The study identifies a locality where a recent change in forest width would be worth investigating, but a linkage delineated from a single scene cannot establish how the width of a particular strip changed over subsequent decades.

Imong et al. (2014) asked how connections changed between 1987, 2000 and 2010. They compared cost-weighted distances based on land cover alone with distances that also incorporated simulated human pressure. Connectivity declined more in the second model, illustrating how two sites might remain structurally linked even as conditions for dispersal deteriorate. Their estimate of potential functional connectivity depended on assumptions linking roads and human population density to hunting pressure. The distinction is useful at Afi: whether forest remains continuous can be assessed without estimating the cost to a gorilla of crossing farmland or disturbed forest.

Within Cross River National Park, Fitz et al. (2022) documented a complementary pattern. In Okwangwo, mapped forest area changed little between 2000 and 2020, yet the patch count rose from 19 to 24, mean patch size fell and total forest edge grew. Their comparison covered the two park divisions, enclaves and surrounding buffers. It shows why configuration matters within Okwangwo, but its extent does not trace connections west to Mbe and Afi. An integrated Afi–Mbe–Okwangwo land-cover assessment was also documented in the regional action plan, and Nigeria’s Gorilla Agreement report records an update in 2018 (Dunn et al., 2014; Nigeria, 2023). The underlying northern-landscape reports and maps were unavailable to us for direct comparison.

For recent monitoring, these studies leave open a more specific question: how strongly does continuity between the Nigerian sites depend on narrow stretches of forest, including those outside their boundaries? The answer can depend on the map itself. Counting cells that meet at a corner as neighbours can join patches that share no edge; omitting small patches can leave a very large patch intact even when only a single cell joins its two halves. Requiring progressively wider forest along a connection tests a property that neither a patch count nor an area threshold captures. Comparing the same sites under different width requirements also avoids presuming that gorillas need a particular corridor width.

Our aim is to assess change in mapped tropical moist forest condition, disturbance and structural connectivity from 2020 to 2024 across Afi Mountain Wildlife Sanctuary, Afi River Forest Reserve, Mbe Mountains Community Wildlife Sanctuary, the Okwangwo Division of Cross River National Park, and the intervening landscape. A fixed analytical envelope clipped to Nigeria includes the four sites. We use their provisional working polygons rather than newly surveyed official boundaries. Land inside the envelope but outside those polygons constitutes the intervening matrix. The envelope defines where we measure forest continuity without prescribing the course of a wildlife corridor.

The European Commission Joint Research Centre’s Tropical Moist Forest Annual Change Collection v1.2025 provides a common Landsat record for this comparison (European Commission Joint Research Centre, n.d.; Vancutsem et al., 2021). All five annual layers are assignments from one retrospective product at nominal 30 m resolution, informed by observations through 2025. They are not independent annual classifications. We compare forest structure at the 2020 and 2024 endpoints and use the 2021–2023 layers to trace changes in mapped condition between them. For example, a cell mapped as undisturbed in 2020 and deforested in 2024 may have passed through a mapped degraded state in the interim. Here, “undisturbed” means that the product detected no qualifying disturbance; it does not imply pristine forest.

Our objectives are to locate changes in forest condition, test the sensitivity of patch and connection measures, and examine a candidate narrow section using finer-resolution imagery. Five questions guide the assessment:

1. **Forest condition.** How did the shares mapped as undisturbed forest, degraded forest, deforested land and regrowth change across the envelope and within each conservation area between 2020 and 2024?
2. **Disturbance distribution.** Where and in which years did mapped degradation and deforestation transitions concentrate, and how did the intervening matrix compare with the four conservation areas?
3. **Patch configuration.** How did edge density, the largest patch’s share of the landscape, effective mesh size and patch counts change between endpoints, and did the direction of each change persist across raster grains, neighbourhood rules and minimum patch areas?
4. **Structural connections.** For all six pairs of Afi Mountain, Afi River, Mbe Mountains and Okwangwo, which connections persisted as the required forest width increased in 2020 and 2024, with and without degraded forest?
5. **Targeted cross-check.** What do matched, quality-screened January–February Sentinel-2 images of Afi River Forest Reserve show about the visual plausibility of a bottleneck on the most width-sensitive mapped connections?

Bringing disturbance and connection width into the same open-data assessment helps distinguish places with extensive mapped change from places where a small interruption could affect a connection. The fixed extent, documented inputs and published code make the comparison reproducible under explicit definitions of forest. The Sentinel-2 images can identify features worth checking on the ground; they provide no independent local estimate of classification accuracy. Whether a narrow section offers suitable habitat or is used by gorillas remains a question for ecological investigation at that site.

## 3. Study Area

The study area lies in Cross River State, south-eastern Nigeria, at the western end of the transboundary Cross River gorilla landscape (Figure 1). It extends from the Afi forest complex in the west, through the Mbe Mountains, to the Okwangwo Division of Cross River National Park in the east. Okwangwo adjoins Takamanda National Park in Cameroon (Nigeria National Park Service, 2014). The international border therefore marks the eastern limit of the assessment even where the forest landscape continues beyond it.

The four site outlines come from Protected Planet’s World Database on Protected and Conserved Areas (WDPCA; UNEP-WCMC & IUCN, 2026). The records retrieved in November 2026 cite source material updated in 2006 for Afi Mountain, Afi River and Mbe, and in 1990 for the park. These are provisional working polygons, neither newly surveyed for this study nor independently verified as legal boundaries. We report GIS areas of the sites and envelope in WGS 84 / UTM zone 32N (EPSG:32632), separately from area estimates in published descriptions.

![Working conservation areas and intervening matrix. The solid red line marks the adopted analytical envelope; the dashed line shows the convex alternative. Triangles mark pilot sampling locations. Site outlines: UNEP-WCMC and IUCN (2026); Nigeria outline: geoBoundaries gbOpen, NGA-ADM0-39225661 (CC BY 4.0).](../outputs/maps/working_boundaries_and_envelope.png)

Afi Mountain Wildlife Sanctuary contains lowland and submontane forest below steep, rocky peaks, with farms adjoining parts of its boundary (Dunn et al., 2014). Oates et al. (2007) describe its establishment in 2000 in roughly 100 km² of the north-western part of the 380 km² Afi River Forest Reserve. The working map shows two adjoining polygons: 103.9 km² for the sanctuary and 309.9 km² for the reserve. Keeping them separate distinguishes the forest on Afi Mountain from the reserve lands extending east towards Mbe. The available records do not establish whether the reserve’s legal perimeter has changed.

Between Afi River and the park, the Mbe Mountains Community Wildlife Sanctuary encompasses forested ridges and valleys. Dunn et al. (2014) describe about 85 km² of forest traditionally owned by nine communities and managed through the Conservation Association of the Mbe Mountains. WDPCA lists Mbe as a community forest; its polygon measures 86.0 km². Nigeria (2023) reports that a boundary survey was completed and the map lodged with the state government. The lodged map was unavailable for comparison with the working polygon, and the survey’s lodgement alone does not establish the sanctuary’s present legal status.

The Okon River separates Mbe from Okwangwo, the northern of the park’s two non-contiguous divisions. The southern Oban Division lies outside the study area. Dunn et al. (2014) describe a progression in Okwangwo from lowland forest in the river valleys to submontane and montane forest towards the Obudu Plateau, and give the division an area of 640 km². The Nigeria National Park Service (2014) gives approximately 1,000 km². The available records do not resolve this discrepancy. The northern component of the working park polygon measures 606.9 km², of which 586.0 km² lies inside the Nigerian analytical envelope and defines the Okwangwo reporting area.

The 1,302.0 km² analytical envelope follows a concave outline around the four working sites, retains the gaps among them and is clipped to Nigeria using the geoBoundaries gbOpen national outline (Runfola et al., 2020). The 216.2 km² inside the envelope but outside the four site polygons constitutes the intervening matrix. It includes land between sites as well as areas enclosed by, but excluded from, the Okwangwo polygon. The matrix can contain forest as well as clearings: it is defined by location, not vegetation. Retaining it allows a forest patch to extend across a management boundary rather than appear to end there. The envelope fixes the spatial extent of the 2020–2024 comparison; it is not an officially designated wildlife corridor.

## 4. Data and Methods

### 4.1 Study design and analytical framework

We used open satellite data to assess change over a fixed Nigerian landscape from 2020 to 2024. The annual maps gave the area assigned to each condition. Tracking the same cells between consecutive years identified mapped disturbance that endpoint totals could conceal. At the two endpoints, patch metrics described the arrangement of mapped forest, and width tests examined whether forest still connected two sites as the required width increased. A large patch can depend on a link only one cell wide, so its area alone cannot answer the connectivity question. Matched Sentinel-2 imagery provided a finer-resolution visual check at one candidate limiting section. No habitat or movement model was fitted.

### 4.2 Spatial data and study boundaries

We used the envelope retained on 25 November 2026 and the Protected Planet polygons retrieved on 28 November (UNEP-WCMC & IUCN, 2026): Afi Mountain (354003), Afi River (36919), Mbe Mountains (354002) and Cross River National Park (20299). Only the park component with the more northerly centroid, Okwangwo, was retained. The boundary script formed a concave hull (ratio 0.10) around the four-site union in WGS 84, restored any omitted input area, filled enclosed gaps and clipped the hull to the geoBoundaries Nigeria outline (Runfola et al., 2020). Vector areas use UTM zone 32N. Each provisional site polygon was intersected with the envelope; the matrix was the envelope minus their union. These working units do not establish legal boundaries.

JRC measurements used native cell centres in EPSG:4326, without fractional allocations at edges. Explicit point-in-polygon tests verified the envelope mask. Although Afi River and Mbe overlap by 38.94 m² in the vector data, no native centre belonged to both. The code required the four site masks plus the matrix to sum to one inside the envelope and zero outside; there was no site-priority rule. The envelope total summarises those same cells. Coarser patch grids used newly rasterised centre masks and rejected multiple site memberships. A full-envelope patch or route could nevertheless serve several site pairs. Sentinel-2 coverage was assessed over a window and its nested core, not by site.

### 4.3 JRC Tropical Moist Forest data

The European Commission Joint Research Centre’s Tropical Moist Forest (TMF) Annual Change Collection v1.2025 supplied the 2020–2024 annual layers (European Commission Joint Research Centre, n.d.; Vancutsem et al., 2021). These are assignments from one retrospective Landsat product informed by observations through 2025, not five independent annual classifications. We read one unsigned 8-bit band per year from Africa tile ID 53, `N10_E0`, at nominal 30 m resolution (0.00026949458523585647° spacing). Tile dimensions, affine transforms and the 1,879-column by 1,414-row read window matched across years; no resampling was required.

Source codes were 1, undisturbed TMF; 2, degraded TMF; 3, deforested land; 4, TMF regrowth; 5, permanent and seasonal water; and 6, other land cover. Undisturbed means no qualifying disturbance was detected. A degraded cell remains mapped as forest after a detected disturbance; deforested land can reflect conversion before 2020. The inputs had all-valid internal masks and no declared NoData value. We excluded undefined code 0, also the internal value for any source-masked cell. Comparison required a code of 1–6 in every year. Derived rasters use 255 outside this common support.

Files for 2020, 2021, 2022 and 2024 came directly from JRC. When the 2023 transfer timed out, we used Epoch’s cloud-optimised GeoTIFF of the same release. Download receipts recorded the URLs; each input had to match its recorded byte size and SHA-256 hash. The endpoint check required direct and mirror values to agree at every inside centre; the available 2021 and 2022 copies were compared separately. For 2023 we verified the catalogued asset and grid alignment but lacked a direct tile for comparison. Mirror agreement checks data transport, not classification accuracy.

### 4.4 Forest condition and area calculations

For each year and reporting unit we counted cells by class and summed their ellipsoidal areas. Geographic cell area varies with latitude. We calculated the area of a four-corner cell on the WGS 84 ellipsoid for each raster row, applied that weight across the row and converted square metres to hectares. A cell contributed its whole area to the unit containing its centre.

Class percentages were 100 times class hectares divided by the area of **all cells valid in all five years in that unit**, including water and other land cover. One of 1,466,112 inside centres was undefined, leaving 1,466,111 cells and 130,302.35 ha. Unweighted percentages over all centres served only to reproduce the preliminary check. Condition tables kept all six classes. Structural masks used undisturbed forest alone (1), undisturbed plus degraded forest (1 and 2), or, for patch sensitivity only, both plus regrowth (1, 2 and 4).

### 4.5 Forest disturbance and transitions

We cross-tabulated all 36 endpoint class pairs and classified changes in each of the four adjacent-year comparisons. A change from 1 to 2 counted as degradation; a change from 1, 2 or 4 to 3 counted as deforestation, including reclearing. Post-deforestation regrowth (3 to 4), other land cover entering regrowth (6 to 4), unchanged classes and other transitions were distinguished. A mapped transition year refers to the later layer, not the date of a field event.

Annual totals count transitions in their respective intervals. For period totals we recorded the first year each of the four named transition types occurred at each cell. The reported **3,831 ha** is the area of the union of cells with any degradation or deforestation (43,104 cells; 3,830.85 ha), not accumulated event area or net forest loss. A sequence of 1 to 2 to 3 contributes to both event types but only once to their union. Site and matrix totals used the same masks and weights as for condition. For descriptive mapping, we divided unique affected area by valid area in each 0.05° longitude–latitude square, assigning cells by centre. Ranking required valid coverage of at least 25% of the square.

### 4.6 Forest patch configuration

At each endpoint we labelled connected forest cells separately within each reporting area. The main setting used undisturbed plus degraded TMF, native grain, four side neighbours and a minimum patch area of 0.5 ha. The sensitivity analysis crossed three forest definitions, two nominal grains (30 and 90 m), two neighbourhoods (four side neighbours or eight including diagonals) and three minimum areas (0, 0.5 and 5 ha): 36 settings per endpoint. For the coarser grain, 3 × 3 blocks began at the upper-left corner of the native window; missing rows or columns at its edges were padded as invalid. A block centre had to fall inside the envelope and at least five native cells had to be valid. A strict forest majority among valid cells defined a forest block; ties were nonforest. Each supported block contributed its whole area to the reporting unit containing its centre.

Patch count included only components meeting the area minimum. Edge density was the summed geodesic length of sides separating retained forest from valid nonforest, in metres per valid landscape hectare. Edges against reporting boundaries or undefined cells were excluded. The largest-patch index was the largest retained patch’s percentage of valid landscape area; its share of retained forest was tabulated separately. With all areas in hectares, effective mesh size was the sum of squared retained patch areas divided by valid landscape area (Jaeger, 2000). Labelling separately within sites before filtering makes their metrics non-additive. We compared the sign and range of 2024-minus-2020 differences under like settings. These ranges describe sensitivity, not statistical uncertainty.

### 4.7 Structural connectivity and bottleneck analysis

We tested all six pairs: Afi Mountain–Afi River, Afi Mountain–Mbe, Afi Mountain–Okwangwo, Afi River–Mbe, Afi River–Okwangwo and Mbe–Okwangwo. For the patch comparison, two sites were connected if the same retained **full-envelope** component contained forest in both. For each site we divided its forest area in shared components by its own retained forest area. This test allows a component to pass through the matrix or a third site and asks only whether a connection exists.

Width tests kept the native grid and four-neighbour path rule fixed, with no minimum patch area, for classes 1 and 1+2 separately at both endpoints. Nonforest, undefined and outside cells were blocked, including a border padding the array. Each forest centre’s chessboard distance *d* to the nearest blocked cell is the larger absolute row or column offset to that cell. The largest grid-aligned forest square centred there has side *2d − 1* cells. At each threshold we retained centres supporting at least that square and labelled side-connected components. A pair passed if one component had a centre in each site. The square could extend beyond a site boundary; a diagonal contact alone could not connect centres.

The scheduled sides were 1, 3, 5, 7, 11, 17, 25 and 35 cells (approximately 29.8–1,043.1 m using the mean north–south side of 29.803 m). At each threshold we recorded which pairs persisted and the proportion out of six. We checked the one-cell baseline against the unfiltered four-neighbour patches. Since increasing width can only remove centres, binary search over odd widths identified each pair’s exact last passing width, beyond 35 if necessary; failure at one cell gave zero. These are raster square-clearance criteria sensitive to grid orientation, not field measurements or biological corridor-width requirements.

At maximum width we ranked shared components by how many of the two sites contained a centre individually meeting the next width (two cells wider), then by component size. Within the selected component, an unweighted Dijkstra search traced one shortest side-connected route between site contacts, preferring wider contacts where available. We marked consecutive cells failing the next width if they linked distinct wider components or touched a route endpoint. The middle cell represented each run. This distinguishes an interior bottleneck candidate from loss of a site contact; the route and its limiting section need not be unique.

To test the envelope edge, we recalculated clearance from the original endpoint tiles with a 66-cell halo on each side of the window, sufficient for the largest next-width test (133 cells). Outside forest on cells valid at both endpoints could support a square; route centres and site contacts remained on the original inside support. We repeated the scheduled and pair-specific next-width tests without allowing routes to leave and re-enter the envelope.

### 4.8 Targeted Sentinel-2 cross-check

We inspected the same 3.2 × 3.2 km window in Afi River Forest Reserve at both endpoints. Its centre was the 2024 undisturbed-only candidate on the representative Afi Mountain–Mbe connection, rounded to the nearest 20 m grid intersection in UTM zone 32N. The window spanned 501,400–504,600 m E and 688,040–691,240 m N; its central 600 × 600 m square included both candidate markers. We queried Earth Search for Copernicus Sentinel-2 Collection 1 Level-2A surface reflectance on tile `T32NMM` in January–February of each endpoint year (European Space Agency, n.d.). For duplicate items on a date, selection favoured a product matching the retained Copernicus catalogue, then the higher processing baseline, then the lexicographically greater item identifier.

Before reading reflectance, we screened 12 dates per year using the 20 m Scene Classification Layer, replicating each cell onto four aligned 10 m cells. We rejected codes 0, 1, 3, 8, 9, 10 and 11 (missing, defective or saturated, shadow, cloud or cirrus, snow or ice). Codes 3, 8, 9 and 10 received a 60 m circular buffer before the read margin was trimmed. Eligibility required at least 90% usable window coverage and 95% core coverage, irrespective of tile cloud percentage. We chose two dates per month per year, pairing them chronologically to minimise the sum, then the maximum, of absolute day-of-month differences. Ties favoured greater summed window coverage, then earlier dates. The 2020 acquisitions were 5 and 20 January and 4 and 19 February; the 2024 acquisitions were 4 and 19 January and 3 and 18 February.

We read 10 m blue (B02), green (B03), red (B04) and near-infrared (B08) windows. Zero digital numbers were excluded. Catalogue and GeoTIFF encodings had to agree: surface reflectance equalled the digital number multiplied by 0.0001 minus 0.1. At each pixel we took the median for each year and band over dates passing the buffered mask with all four bands finite. Common support required at least three accepted dates per pixel in each year; the comparison proceeded only with at least 95% common support in both window and core. We also checked support restricted to vegetation, non-vegetated surfaces and water (classes 4, 5 and 6) under the same buffer.

True-colour (B04/B03/B02) and colour-infrared (B08/B04/B03) composites used identical stretches between years: 0–0.30 for visible bands, 0–0.55 for near-infrared, gamma 1.8. In a central 1.2 km detail we aligned JRC classes to the 10 m display by nearest neighbour and held the 2024 markers and native square footprints fixed. Connectivity calculations remained on the original JRC grid. Thin haze on 19 February 2020 and low contrast on 3 February 2024 limited visual discrimination. January–February imagery can also miss changes later in the year. We inspected visible openings and vegetation at this selected location; the images supplied no independent reference labels for estimating map accuracy.

### 4.9 Software and reproducibility

The analysis used Python 3.10.11 on Windows. The JRC run records NumPy 2.2.6, SciPy 1.15.3, Rasterio 1.4.4 with GDAL 3.10.3, Shapely 2.1.2 and pyproj 3.7.1. The dependency lock also specifies GeoPandas 1.1.4 for vector processing, pandas 2.3.3 for tables and Matplotlib 3.10.9 for figures. The [public repository](https://github.com/adekunladedigba-create/cross-river-gorilla-connectivity-conservation/tree/90bd119f07c53851d7573f35f253a953dee85101) provides the boundary builder (script 01), JRC acquisition and landscape analysis (07–08), width analysis (09), and Sentinel-2 screening and compositing (10). Run manifests record input identities and hashes, grids and settings; the Sentinel-2 availability ledger identifies acquisitions considered as well as those selected. Automated tests cover transition coding, area weighting, component labelling, known-width connections, edge handling, date matching and reflectance masks.

Tables, maps, manifests, the national outline and boundary audit are public. Redistribution restrictions keep the WDPCA polygons and derived envelope out of the repository. Bulk open imagery, cached windows and intermediate GeoTIFFs are also stored locally. Reproduction requires the versioned inputs or matching acquisitions; a fresh boundary download need not match the archived geometry. Once the catalogue and image windows are cached, the Sentinel-2 comparison can be repeated offline.

## 5. Results

*To be drafted.*

## 6. Discussion

*To be drafted.*

## 7. Conservation Implications

*To be drafted.*

## 8. Limitations

*To be drafted.*

## 9. Conclusion

*To be drafted.*

## 10. References

*Working bibliography for the sections drafted to date.*

Alvarez-Estape, M., Pawar, H., Fontsere, C., Trujillo, A. E., Gunson, J. L., Bergl, R. A., Bermejo, M., Linder, J. M., McFarland, K., Oates, J. F., Sunderland-Groves, J. L., Orkin, J., Higham, J. P., Viaud-Martinez, K. A., Lizano, E., & Marques-Bonet, T. (2023). [Past connectivity but recent inbreeding in Cross River gorillas determined using whole genomes from single hairs](https://doi.org/10.3390/genes14030743). *Genes*, 14(3), 743.

Bergl, R. A., Warren, Y., Nicholas, A., Dunn, A., Imong, I., Sunderland-Groves, J. L., & Oates, J. F. (2012). [Remote sensing analysis reveals habitat, dispersal corridors and expanded distribution for the Critically Endangered Cross River gorilla *Gorilla gorilla diehli*](https://doi.org/10.1017/S0030605310001857). *Oryx*, 46(2), 278–289.

Bergl, R. A., Dunn, A., Fowler, A., Imong, I., Ndeloh, D., Nicholas, A., & Oates, J. F. (2016). [*Gorilla gorilla* ssp. *diehli* (errata version published in 2016)](https://doi.org/10.2305/IUCN.UK.2016-2.RLTS.T39998A17989492.en). *The IUCN Red List of Threatened Species*, e.T39998A102326240.

Dunn, A., Bergl, R., Byler, D., Eben-Ebai, S., Etiendem, D. N., Fotso, R., Ikfuingei, R., Imong, I., Jameson, C., Macfie, L., Morgan, B., Nchanji, A., Nicholas, A., Nkembi, L., Omeni, F., Oates, J., Pokempner, A., Sawyer, S., & Williamson, E. A. (Eds.). (2014). [*Revised regional action plan for the conservation of the Cross River gorilla (Gorilla gorilla diehli): 2014–2019*](https://portals.iucn.org/library/sites/library/files/documents/IUCN-2014-013.pdf). IUCN/SSC Primate Specialist Group and Wildlife Conservation Society.

European Commission Joint Research Centre. (n.d.). [*Tropical Moist Forest Annual Change Collection* (v1.2025)](https://forobs.jrc.ec.europa.eu/TMF/data) [Data set].

European Space Agency. (n.d.). [*Sentinel-2 Collection 1 Level-2A*](https://earth-search.aws.element84.com/v1/collections/sentinel-2-c1-l2a) [Data set]. Element 84 Earth Search.

Fitz, J., Adenle, A. A., & Ifejika Speranza, C. (2022). [Increasing signs of forest fragmentation in the Cross River National Park in Nigeria: Underlying drivers and need for sustainable responses](https://doi.org/10.1016/j.ecolind.2022.108943). *Ecological Indicators*, 139, 108943.

Imong, I., Robbins, M. M., Mundry, R., Bergl, R., & Kühl, H. S. (2014). [Informing conservation management about structural versus functional connectivity: A case-study of Cross River gorillas](https://doi.org/10.1002/ajp.22287). *American Journal of Primatology*, 76(10), 978–988.

Jaeger, J. A. G. (2000). [Landscape division, splitting index, and effective mesh size: New measures of landscape fragmentation](https://doi.org/10.1023/A:1008129329289). *Landscape Ecology*, 15(2), 115–130.

Nigeria. (2023). [*Gorilla Agreement national report: Reporting format for the implementation of the Agreement’s action plans*](https://www.cms.int/dugong/sites/default/files/document/Nigeria%20National%20Report%20-%20MOP4.pdf) [Nigeria, MOP4]. Convention on Migratory Species.

Nigeria National Park Service. (2014). [*Cross River National Park*](https://nigeriaparkservice.gov.ng/blog/2014/08/12/cross-river-national-park/).

Oates, J. F., Sunderland-Groves, J., Bergl, R., Dunn, A., Nicholas, A., Takang, E., Omeni, F., Imong, I., Fotso, R., Nkembi, L., & Williamson, E. A. (Eds.). (2007). [*Regional action plan for the conservation of the Cross River gorilla (Gorilla gorilla diehli)*](https://dspace.stir.ac.uk/handle/1893/2809). IUCN/SSC Primate Specialist Group and Conservation International.

Runfola, D., Anderson, A., Baier, H., Crittenden, M., Dowker, E., Fuhrig, S., Goodman, S., Grimsley, G., Layko, R., Melville, G., Mulder, M., Oberman, R., Panganiban, J., Peck, A., Seitz, L., Shea, S., Slevin, H., Youngerman, R., & Hobbs, L. (2020). [geoBoundaries: A global database of political administrative boundaries](https://doi.org/10.1371/journal.pone.0231866). *PLOS ONE*, 15(4), e0231866.

Sawyer, S. C., & Brashares, J. S. (2013). [Applying resource selection functions at multiple scales to prioritize habitat use by the endangered Cross River gorilla](https://doi.org/10.1111/ddi.12046). *Diversity and Distributions*, 19(8), 943–954.

UNEP-WCMC & IUCN. (2026). [*Protected Planet: The World Database on Protected and Conserved Areas (WDPCA)*](https://data-gis.unep-wcmc.org/server/rest/services/ProtectedSites/The_World_Database_of_Protected_Areas/MapServer/1) [Polygon data set; records accessed November 2026].

Vancutsem, C., Achard, F., Pekel, J.-F., Vieilledent, G., Carboni, S., Simonetti, D., Gallego, J., Aragão, L. E. O. C., & Nasi, R. (2021). [Long-term (1990–2019) monitoring of forest cover changes in the humid tropics](https://doi.org/10.1126/sciadv.abe1603). *Science Advances*, 7(10), eabe1603.
