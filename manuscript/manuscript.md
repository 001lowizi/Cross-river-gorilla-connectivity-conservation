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

*To be drafted.*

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

Fitz, J., Adenle, A. A., & Ifejika Speranza, C. (2022). [Increasing signs of forest fragmentation in the Cross River National Park in Nigeria: Underlying drivers and need for sustainable responses](https://doi.org/10.1016/j.ecolind.2022.108943). *Ecological Indicators*, 139, 108943.

Imong, I., Robbins, M. M., Mundry, R., Bergl, R., & Kühl, H. S. (2014). [Informing conservation management about structural versus functional connectivity: A case-study of Cross River gorillas](https://doi.org/10.1002/ajp.22287). *American Journal of Primatology*, 76(10), 978–988.

Nigeria. (2023). [*Gorilla Agreement national report: Reporting format for the implementation of the Agreement’s action plans*](https://www.cms.int/dugong/sites/default/files/document/Nigeria%20National%20Report%20-%20MOP4.pdf) [Nigeria, MOP4]. Convention on Migratory Species.

Nigeria National Park Service. (2014). [*Cross River National Park*](https://nigeriaparkservice.gov.ng/blog/2014/08/12/cross-river-national-park/).

Oates, J. F., Sunderland-Groves, J., Bergl, R., Dunn, A., Nicholas, A., Takang, E., Omeni, F., Imong, I., Fotso, R., Nkembi, L., & Williamson, E. A. (Eds.). (2007). [*Regional action plan for the conservation of the Cross River gorilla (Gorilla gorilla diehli)*](https://dspace.stir.ac.uk/handle/1893/2809). IUCN/SSC Primate Specialist Group and Conservation International.

Runfola, D., Anderson, A., Baier, H., Crittenden, M., Dowker, E., Fuhrig, S., Goodman, S., Grimsley, G., Layko, R., Melville, G., Mulder, M., Oberman, R., Panganiban, J., Peck, A., Seitz, L., Shea, S., Slevin, H., Youngerman, R., & Hobbs, L. (2020). [geoBoundaries: A global database of political administrative boundaries](https://doi.org/10.1371/journal.pone.0231866). *PLOS ONE*, 15(4), e0231866.

Sawyer, S. C., & Brashares, J. S. (2013). [Applying resource selection functions at multiple scales to prioritize habitat use by the endangered Cross River gorilla](https://doi.org/10.1111/ddi.12046). *Diversity and Distributions*, 19(8), 943–954.

UNEP-WCMC & IUCN. (2026). [*Protected Planet: The World Database on Protected and Conserved Areas (WDPCA)*](https://data-gis.unep-wcmc.org/server/rest/services/ProtectedSites/The_World_Database_of_Protected_Areas/MapServer/1) [Polygon data set; records accessed November 2026].

Vancutsem, C., Achard, F., Pekel, J.-F., Vieilledent, G., Carboni, S., Simonetti, D., Gallego, J., Aragão, L. E. O. C., & Nasi, R. (2021). [Long-term (1990–2019) monitoring of forest cover changes in the humid tropics](https://doi.org/10.1126/sciadv.abe1603). *Science Advances*, 7(10), eabe1603.
