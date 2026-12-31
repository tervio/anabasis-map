# Source review

What was looked at, what was chosen, what is kept as second best, and what turned out
to be a dead end or too poor to use. Kept so that nobody repeats the search, and so
that a second-best source is at hand when a future task wants it. Dates are when the
evaluation was made. Local copies of copyrighted papers and figures live in `refs/`
on the author's machine (git-ignored); open-licence data that a wave needs is
committed under `data/raw/` with its licence in `data/raw/README.md`.

Verdicts: **chosen** (used by a wave), **second best** (decent, kept at hand),
**dead end** (does not contain what was hoped), **poor** (contains it, but too rough
or too wrong to use).

## River courses and silted gulfs since 400 BC (2026-12-31)

| source | what it gives | licence | verdict |
| --- | --- | --- | --- |
| AWMC `open_water_awmc_work` (github.com/AWMC/geodata): `open_water_base` with `classical_open_water` | the Classical sea at Miletus, Ephesus, the Thermaic Gulf and the Achelous; neither file is a coast without the other | ODbL | **chosen** for Miletus and Ephesus: `data/paleo_aegean.json` |
| AWMC `inland_water` | lakes and marshes; no ancient course of the Tigris or the Euphrates, and it has the modern Lake Razazah | ODbL | **dead end** for the rivers; **chosen** for the lakes Natural Earth lacks: `data/paleo_lakes.json`. Its outlines are not dated, and Copais there climbs the hills |
| Natural Earth `ne_10m_lakes_europe` | modern outlines of İznik, Akşehir, Burdur, Manyas and others; no drained lake | public domain | **second best**: the atlas has them all in one style |
| Mamassis, Moustakas and Zarkadoulas (NTUA, itia.ntua.gr 1539) | the levels of Copais, 92 to 97 m, after Constantinidis 1984 | not stated | **authority** for the level drawn, cited |
| El Ouahabi et al. 2017, *The Holocene*, doi:10.1177/0959683617715702 | the lake of Antioch in cores and settlements over 4,000 years | copyright | **authority** for leaving it out, cited |
| E. Farinetti, *Boeotian Landscapes*, Leiden dissertation | the Copais basin and its settlements by period | open access | **not read**: the one part fetched was not a readable PDF |
| J. Jotheri 2016, *Holocene avulsion history of the Euphrates and Tigris rivers*, Durham thesis 11752 | the courses by period, mapped: the Tigris at Samarra (Fig. 4.4), the Euphrates by Babylon (Fig. 3.3) | no reuse of data without the author's consent | **authority**, cited, not traced |
| O. Pedersén, *ANE Waters* (Zenodo 6384045) | modern, Islamic, ancient and geological waters of the Mesopotamian plain, "incomplete and provisional", most detailed at Babylon | CC BY 4.0 | **chosen** for the Tigris above Baghdad and the Euphrates by Babylon, where the thesis agrees: `data/paleo_rivers.json`; not followed below Baghdad |
| Rutishauser et al. 2017, *Geosciences* 7, 109 | palaeochannels of the Çukurova from TanDEM-X and CORONA, undated for the first millennium BC | CC BY 4.0 | **poor** for 400 BC: calls the history unresolved |
| Brückner 2003, CIESM Workshop Monographs 24, pp. 51-56 | the Maeander's advance from the authors and from cores | not stated | background, cited for the gulf's least certain part |

## The head of the Persian Gulf c. 400 BC (Wave 4, 2026-09-30)

| source | what it gives | licence | verdict |
| --- | --- | --- | --- |
| Geyer and Sauvage 2020, in M. Sauvage (ed.), *Atlas historique du Proche-Orient ancien*, digitised by A. de Graauw (ancientportsantiques.com, KML) | coastlines at 4000, 2000–1800, 1500–800 and 700–300 BC; ancient courses of the lower Euphrates, Tigris, Pasitigris, Eulaeus | CC BY 4.0 | **chosen**: the 700–300 BC line. `data/raw/gulf_delta_geyer_sauvage_2020_degraauw.geojson` |
| Heyvaert and Baeteman 2007, *Marine Geology* 242, Fig. 11 | palaeogeography of Lower Khuzestan at 8000, 7500, 5000, 2500, 1550, 1240, 450 cal BP; Iranian side only | journal copyright; PDF in `refs/paleo/` | **second best**: the 2500 cal BP panel is the nearest dated reconstruction to 400 BC and agrees with Geyer and Sauvage on the Khuzestan embayment |
| Sanlaville 1989, *Paléorient* 15(2), Figs 8–9 | maximal mid-Holocene Gulf; presumed Hellenistic coast, near today's line at the Shatt al-Arab with a lake at the confluence and a broad Iranian-side embayment | open access on Persée | **second best**: the core-based argument behind the modern view |
| AWMC shoreline (Barrington Atlas), github.com/AWMC/geodata | period-coded lines (Archaic … Late Antique); the Classical-valid line is essentially the modern coast, never north of 30.06°N, at most 19 km from Natural Earth; the embayment to 30.78°N is Late Antique only | ODbL | **second best** for the Barrington convention; **poor** as a 400 BC coast. `data/raw/gulf_shoreline_awmc_barrington.geojson` |
| Hansman 1978, *Geographical Journal* 144, Figs 1–2, reproducing de Morgan 1900 | the classic maximal delta: Gulf near Amara and Ahwaz in the 7th century BC, a tidal lake at the confluence in the 4th | journal copyright; PDF in `refs/paleo/` | **dead end** as data: rejected by all core-based work since; kept as the history of the question |
| Wikimedia Commons *Basse Mesopotamie 1mil.png* and the rest of that series | raster maps with the classic coast near Ur and Eridu | CC BY-SA 3.0 | **poor**: raster, classic view |
| Pournelle 2003; Bogemans et al. 2017; Parker et al. 2020 | marshland, sedimentology, Gulf sea level; earlier periods or no shoreline | PDFs in `refs/paleo/` | **dead end** for a 400 BC coastline; useful background |

Comparison plots: `refs/paleo/comparison_gulf_head.png` (all lines; its purple AWMC
line mixes periods) and `refs/paleo/comparison_awmc_periods.png` (AWMC by period).

## Polygons for peoples and nations (Wave 6, 2026-09-30)

The Waves 4–5 session found no citable source for the conventional bounds of provinces
and Greek regions. This is what exists.

| source | what it gives | licence | verdict |
| --- | --- | --- | --- |
| Wikimedia Commons *Ancient Regions Greece and Asia-en.svg*, UndercoverClassicist | vector regions of Greece and western Anatolia: a "Frontiera" layer of 44 border paths (32 for Greece, 12 in a sub-layer for Asia and Thrace), a vector sea polygon, vector relief, about 60 labelled regions | CC BY 4.0 | **chosen** and used (Wave 6, 2026-10-01): twelve polygons. Georeferenced by an affine on twelve Pleiades control points then ICP of its coast against Natural Earth: median 2.3 km, p90 11.1 km over 9,247 vertices (a conic reaches 2.0 and 8.5 km and is not needed by the roadmap's rule). It bounds the Greek regions and the Troad, Aiolis and Ionia; Mysia, Lydia, Phrygia, Karia, Bithynia and Thrake have no inland border on it. `data/raw/commons_Ancient_Regions_Greece_and_Asia-en.svg` |
| Commons *Ancient Regions Mainland Greece-en-s.svg*, same author | the same drawing cropped | CC BY-SA 4.0 | **second best**: identical geometry, stricter licence; not needed |
| Commons *Map Anatolia ancient regions-en.svg*, FrozenCourgette | the regions of Asia Minor in the 2nd century BC **as text labels only**, over modern country outlines (ISO-coded paths: `tr`, `gr`, `sy`...) with an inset; the earlier reading of "filled paths" was wrong, every path is a country | CC BY-SA 3.0 | **dead end** for polygons (revised 2026-10-01): no region geometry exists in the file. Its Turkey outline fits Natural Earth at median 2.7 km, p90 10.9 km by ICP, and its labels were used for one sanity check of our centroids (`data/areas.json` `meta.fits.anatolia`). `data/raw/commons_Map_Anatolia_ancient_regions-en.svg` |
| Commons *Achaemenid-satrapies.svg*, Cattette, uploaded 2026-09-26 | satrapy borders after Bruno Jacobs, "Achaemenid Satrapies", *Encyclopaedia Iranica* 2006; drawn in QGIS over AWMC coastlines and Pleiades names. **Its 81 paths are settlement markers and the frame**: the borders (pink, dotted by rank), the empire fill, the coasts, rivers, roads and the graticule are three embedded PNGs of 3390 × 1913 pixels (about 1.7 km a pixel); the text is vector, curved labels letter by letter | CC BY-SA 4.0 | **chosen** and used (Wave 6, 2026-10-01): ten polygons. Georeferenced by a Lambert conformal conic with the map's vertical 50E meridian, seeded from fourteen city labels matched to Pleiades and refined by ICP on the graticule raster: median 0.6 km, p90 1.1 km, max 1.6 km over 23,183 pixels; 40 city markers matched to Pleiades check it at median 3.0 km, p90 7.6 km. The great- and main-satrapy borders are recoverable from the raster; the minor-satrapy borders are dots about 15 px apart and are not (Paphlagonia, Pontus and Sittakene stay inside their satrapies). The map leaves some pieces unnamed (east of Armenia; along the Taurus), and a polygon is only ever the labelled piece. `data/raw/commons_Achaemenid-satrapies.svg` |
| Pleiades GIS dump, github.com/isawnyu/pleiades-datasets: `connections.csv` | "part of" and "in" links: member-place hulls for Troas (41 places), Thessalia (33), Boeotia (14), Magnesia (13), Media (10), Ionia (7), Peloponnese (7), Assyria (7), Aeolis (6), Armenia (6), Achaea (5), Mysia (4); Arcadia has 2 members, nothing for the Pontic peoples | CC BY | **second best**, used as the cross-check `checks.pleiades_hull` on the sourced polygons (Wave 6); the members of a region are a loose set (Troas reaches to Lampsacus, Ionia counts its islands), so a hull is a sanity check, not a boundary |
| AWMC `Cultural-Data/regional_name_linework`, github.com/AWMC/geodata | the Barrington Atlas's label arcs for regions and peoples (`TITLE`, `PID`, date ranges); 27 of our 50 matched by title for the cross-check, including Kardouchoi, Taochoi, Skythenoi, Kolchoi, Drilai, Thynias, Thracia, (As)Syria | ODbL | **second best**, used as the cross-check `checks.awmc_arc` on the sourced polygons (Wave 6) and for nothing else: lines, not polygons, and share-alike, so its geometry is never copied into `data/areas.json`. `data/raw/awmc_regional_names_linework.geojson` |
| AWMC `political_shading/roman_empire_ce_200_provinces` | Roman province boundary arcs, AD 200 | ODbL | **poor** for 400 BC: anachronistic; kept in `refs/regions/` for comparison |
| Pleiades `location_polygons.csv` | "polygons" for region places | CC BY | **dead end**: they are Barrington map-grid cells (e.g. "BAtlas 101 P4"), not extents |
| iDAI.gazetteer (DAI), gazetteer.dainst.org | region records for Kappadokien, Kilikien, Phrygien | CC BY 4.0 | **dead end**: no shapes on these records |
| Natural Earth admin-1 (v4.1.0 and v5.1.2); geoBoundaries GRC ADM1–3 | modern Greek units | public domain / CC BY / CC0 | **dead end**: Greece stops at its 13 regions plus municipalities; the regional-unit level that would proxy Arcadia or Boeotia is absent |
| jaam-e-jam Achaemenid example (GitHub) | one coarse empire outline | project's own | **poor**: no satrapies |
| DARMC / Mapping Past Societies (Harvard) | Roman and medieval layers | CC BY-NC | **dead end**: no Achaemenid layer |
| worldhistory.org "Regions of Ancient Anatolia" and similar raster maps | pictures | copyright | **poor**: raster, not reusable |

No source of any kind was found for the Pontic peoples (Carduchi, Phasiani, Taochi,
Chalybes, Scythini, Macrones, Colchians, Drilae, Mossynoeci, Tibareni), the Thracian
tribes (Thynians, Melinophagi, Melanditae, Tranipsae, the Delta), Parrhasia or
Teuthrania. Their extents, if drawn at all, are arguments from the text.

`scripts/fetch_regions.py` (Wave 6) holds the SVG parser, the fits, the raster tracing
and the cross-checks, and writes `data/areas.json`; its docstring says what each map
turned out to hold. Regions still without a source after this wave: Mysia, Lycaonia,
Pisidia, Paphlagonia, Bithynian Thrace, the eastern half of Armenia, and everything in
the paragraph above.

## Relief and rivers for the basemap (Wave 7, 2026-09-30)

The owner's target: modern topography under the map everywhere except in the
reconstructed zones, more detail as the viewer zooms, and the rivers Xenophon names
drawn where Natural Earth has none. Cloud sessions cannot reach the data hosts below,
so the chosen files are cut to the map box and committed.

| source | what it gives | licence | verdict |
| --- | --- | --- | --- |
| ETOPO 2022, 15 arc-second surface elevation, NOAA NCEI, doi:10.25921/fd45-gt74 | global relief on land and sea floor; land heights from the Copernicus GLO-30 DEM; 15° × 15° GeoTIFF tiles of about 29 MB in the NCEI directory `mgg/global/relief/ETOPO2022/data/15s/15s_surface_elev_gtif/` (the THREDDS subset service and the catalogued GeoTIFF paths returned 404) | public domain (US government work) | **chosen** and used (Wave 7, 2026-10-01): nine tiles cut to the box with `gdal_translate` as `data/raw/etopo2022_15s_box.tif`, 7200 × 4080 cells, Int16 metres; read with tifffile, no GDAL; rendered at its own resolution, which fits the budget (WebP 2.0 MB, JPEG 2.8 MB). It is a surface model where the GLO-30 data has forest or buildings, which at atlas scale does not show |
| Copernicus DEM GLO-90, AWS Open Data bucket `copernicus-dem-90m` | 3 arc-second (90 m) 1° tiles as Cloud-Optimised GeoTIFF, about 5 MB each, no login; a tile came down in under a second here | Copernicus DEM licence: free use and redistribution with attribution to the European Union, ESA, DLR and Airbus | **second best**: the upgrade path for passes and gorges, about 330 land tiles for the box (around 1.5 GB), so only a corridor subset would ever be committed; whether the cloud environment can reach the bucket is untested |
| GEBCO 2024 grid | 15 arc-second land and bathymetry; download by web tool or a 7.5 GB global file | public domain | **second best**: same resolution as ETOPO, no subset endpoint found; not tested |
| SRTM 1 and 3 arc-second (USGS) | 30 and 90 m | public domain | **dead end** for us: the download needs an Earthdata login |
| Natural Earth shaded-relief rasters (SR_HR, GRAY_HR) | 1:10m relief, 21600 × 10800 global | public domain | **poor** for zooming: about 1800 × 1020 pixels over the box |
| HydroRIVERS v1.0, Europe and Middle East (data.hydrosheds.org, Lehner and Grill 2013) | 938,544 reaches, 152,283 in the box, each with mean discharge, stream order, network ids; every river place in the dataset is within 5 km of a reach of at least 1 m³/s except the Marsyas (32 km) and the Carsus (15 km), so the Cydnus, Sarus, Chalus, Zapatas, Centrites, Teleboas, Harpasus and both Phasis rivers can be drawn | HydroSHEDS licence: free for non-commercial and commercial use, attribution required (`refs/terrain/HydroRIVERS_TechDoc_v10.pdf` §4) | **chosen** and used (Wave 7, 2026-10-01): reaches of `ORD_FLOW` ≤ 6 (33,940) as `data/raw/hydrorivers_v10_box.geojson.gz`; the fine river level and the named stems come from it. One revision: the reach *nearest* a river place is often a side stream (a 1 m³/s brook 3 km from the Zab point, the Great Zab itself 8 km off), so the named rivers are anchored by hand to the intended stem, and `MAIN_RIV` turned out to be the outlet of the whole system (the Zab's is the Shatt al-Arab's), so the stem is traced through the network rather than selected by that field. The Botan runs 40 km north of the dataset's Centrites point |
| Natural Earth 10m rivers and lake centrelines | in use since Wave 1 | public domain | **kept** as the coarse layer; lacks nine of Xenophon's rivers (`docs/DECISIONS.md`) |
| Natural Earth 10m land polygons (`ne_10m_land`), GitHub mirror at the pinned tag | the land as polygons, the Caspian as a hole, the lakes not cut out | public domain | **chosen** (Wave 7) as the start of the water mask; the lakes come from the basemap's own lake layer and the Gulf head from the reconstruction |
| Natural Earth 10m ocean polygons (`ne_10m_ocean`) | the sea as polygons | public domain | **second best**: the complement of the land layer; not needed |
| OpenStreetMap waterways | everything | ODbL | **poor** fit: share-alike, and far more than a map at this scale needs |

## Roads, routes and the march itself (Wave 8, 2026-09-30)

For inferring the path between stages. Two kinds of source: data that can enter the
cost surface, and reconstructions of the route that can only be argued against.

| source | what it gives | licence | verdict |
| --- | --- | --- | --- |
| Itiner-e, static version 2024 (de Soto, Pažout, Brughmans et al. 2025, *Scientific Data*; Zenodo 10.5281/zenodo.17122148, v1.3) | 14,769 road segments of the Roman Empire c. AD 150, 299,171 km; 4,971 segments in the box with `Type` (main or secondary), `Segment_s` (Certain 723, Conjectured 4,063, Hypothetical 185), `Itinerary` (Peutinger, Antonine), dates, bibliography; the GeoPackage is in World Mercator | CC BY 4.0 | **chosen** and used (Wave 8, 2026-10-01) as the road attractor: `data/raw/itinere_roads_2024_box.geojson.gz`, reprojected, clipped, simplified to 50 m, seven fields kept; the full record is on Zenodo. The file holds 17 multi-part lines, two points and a geometry collection besides its 4,951 line strings; the points are skipped. Run with and without on every leg: the roads moved 38 of 88 land paths by more than a kilometre, in Anatolia, Syria, Thrace and along the Pontic coast, and none of the Mesopotamian or Armenian ones (`docs/DECISIONS.md`) |
| AWMC `Cultural-Data/roads` (Barrington Atlas), github.com/AWMC/geodata | 3,166 road lines, 911 in the box; `Major_or_M` and `Known_or_a` flags, sparse period codes (mostly R and RL), a few names (via Sebaste, Strata Diocletiana, Via Egnatia) | ODbL | **second best**: reachable from the cloud on GitHub; consult, do not copy. Copy in `refs/route/awmc_roads.geojson`. Not consulted in Wave 8: Itiner-e supersedes it and the share-alike licence would taint the route file |
| DARMC Roman roads (Harvard) | the older digitisation Itiner-e supersedes | CC BY-NC-SA | **second best**, superseded |
| ORBIS (Stanford) | a travel network with coarse road geometry | CC BY | **poor** for paths: its edges are corridors at atlas scale |
| David French, *Roman Roads and Milestones of Asia Minor* (BIAA electronic monographs) | the ground survey behind the Anatolian roads in Itiner-e, with route maps | free PDFs from the BIAA | **second best** for reading a leg; not data |
| The Persian Royal Road | Herodotus 5.52–53 gives stations and distances; its Anatolian course is disputed (north via the Halys and Cappadocia, or south through the Cilician Gates); French 1998 (*Iran* 36), Graf 1994, the PersianTRAIL project (Cambridge, ongoing) and Salaris 2025 (*Antiquity*, Susa–Persepolis by least-cost path) | no data released by anyone | **dead end** for data: an argued corridor, of which Book I itself is the main witness |
| OWTRAD, Old World Trade Routes (T. M. Ciolek) | route nodes and links, 4000 BC to AD 1820 | CC BY-NC 2.5; every page under ciolek.com/OWTRAD returned 404 on 2026-09-30 | **dead end**: the site is gone; the World Historical Gazetteer copy (dataset 12, CC BY 4.0) is places only |
| Pleiades | places, with `road` and `bridge` types, no lines | CC BY | **dead end** for paths, useful for `via` points |

Reconstructions of the march. None is data; they are what the inferred line is
compared with, and the public-domain ones could one day be georeferenced as
`alternative` routes.

| source | what it gives | licence | verdict |
| --- | --- | --- | --- |
| Paradeisopoulos, "A Chronology Model for Xenophon's Anabasis", *GRBS* 53 (2013) 645–686, and "Route and Parasangs in Xenophon's Anabasis", *GRBS* 54 (2014) 220–254 | the parasang problem: Herodotus' 30 stadia (about 5.3 km) fits the highways, but 125 parasangs from the Khabur to Pylae cover 379 km, about 3 km each, which he reads as an hour's march; Diodorus' extra days; an eastward loop along the Araxes | CC BY 3.0; `refs/route/` | **chosen** and used (Wave 8) as the diagnostic's frame: two parasang lengths, both known. The inferred path from the Araxes to Pylae comes to 433 km over 125 parasangs, 3.5 km each, which is his pattern; it is recorded as a note on the leg to Pylae, never as a clue or a target |
| Ainsworth, *Travels in the Track of the Ten Thousand Greeks* (1844) | an itinerary walked on the ground with a map; archive.org `travelsintrackt00ainsgoog` | public domain; `refs/route/` | **second best**: a route to compare with, especially Mesopotamia and Kurdistan |
| Rennell 1816 (archive.org `10216448bsb`, a 304 MB scan, not kept); Koch, *Der Zug der Zehntausend* 1850 (`bub_gb_ewZYAAAAcAAJ_2`, download failed); Kiepert's maps in the Anthon 1848 and Crosby 1875 editions | the first reconstructions and their maps | public domain | **second best**, at hand on archive.org |
| Lendle, *Kommentar zu Xenophons Anabasis* (1995); Manfredi, *La strada dei Diecimila* (1986); Mitford, "Thalatta, Thalatta", *Anatolian Studies* 50 (2000); Brennan, *In the Tracks of the Ten Thousand* (2005); Brennan and Thomas, *The Landmark Xenophon's Anabasis* (2021, forty maps); Reade, "Xenophon's Route through Babylonia and Assyria", *Iraq* 77 (2015) 173–202 | the modern reconstructions, leg by leg | copyright | **second best**: cite, do not copy |
| Rayburn, "How Modern Geospatial Analyses Reveal Authorial Intent", CAMWS 2025 poster (`refs/route/`); Colgan, "Tracking the Ten Thousand", DH Benelux 2026 proposal (Zenodo 20549629, CC BY) | GIS reconstructions with viewshed and cost-surface analysis, an interactive map promised | no data released | **dead end** for data today; worth checking again |
| Tobler 1993, "Three presentations on geographical analysis and modeling", NCGIA Technical Report 93-1 | the hiking function, v = 6 exp(-3.5 \|s + 0.05\|) km/h | public | **chosen** (Wave 8) for the walking time; the usual choice, and simple enough to state in one line |
| Natural Earth land polygons and the Wave 7 mask | the water the inference cannot cross | public domain | **chosen** (Wave 8): the mask is read directly, so the Bosporus and the Dardanelles are open water for the sea legs at 15 arc-seconds |

## The reconstructions, re-verdicted by what could be read (Wave 9, 2026-10-01)

The Wave 8 table above listed the reconstructions as things to compare the line with.
Wave 9 reads the ones that can be read and takes their identifications into
`data/reconstructions.json` as cited waypoints (coordinates from the author's own
figures or a gazetteer) and notes (no coordinate under the rule). What each turned out
to hold, and the verdict now.

| source | what it gives | licence | verdict |
| --- | --- | --- | --- |
| Ainsworth, *Travels in the Track of the Ten Thousand Greeks* (1844), the archive.org OCR text `travelsintrackt00ainsgoog` (`data/raw/`) | a running commentary in seven books with his own itinerary from Cilicia to Trebizond and the Euphrates Expedition's observed positions (Appendix, pp. 237–238: latitudes and longitudes of Rakkah, Ba'lis, Deir, Werdi/Irzah, Hit, Felujah, Betlis and others, the longitude column partly scrambled by the OCR); identifications for 79 stages (Tyana, the Gülek pass, the Sarus at Adana, the Pyramus low near Karataş, the Gates on the shore at the Merkez-su, the Beilan pass, Thapsacus at Sura, Corsote at Irzah, the Pylae 14 miles above Falluja, Sittace near Ukbara, Opis at the Adhaim mouth, Caenae at Senn, Larisa at Nimrud, Mespila at Nineveh, the entry into Kurdistan at Fenik, the Teleboas as the Karasu of Muş, the Murat forded at Malazgirt, Gymnias at Erzurum, Theches as Kop Dağı, Cotyora at Perşembe, Calpe at Kerpe) | public domain | **chosen** and used: 51 waypoints, 29 notes. Pages come from the running heads; where the OCR lost a head the page is a range. The Appendix's comparative table is OCR-garbled and unusable |
| Rennell, *Illustrations (chiefly geographical)* (1816), the archive.org OCR text `10216448bsb` (`data/raw/`) | the first reconstruction, from travellers' itineraries in geographical miles and bearings; identifications for 77 stages (Colossae at Honaz, Celaenae at Sandıklı, Ceramon Agora at Kütahya, Tyana, the Pyramus at Mopsuestia, the Gates on the shore at the Mahersy, Myriandus by Jacob's Well, Thapsacus at Deir ez-Zor, the Khabur, Corsote at Erzi, the Pylae 20 geographical miles below Hit, Cunaxa below Falluja, Opis at Akbara, Caenae at Senn, the Great Zab near its mouth, the Zakho ridge, the ascent 11 miles above Cizre, the Phasiani at Pasin, the Harpasus as the Arpaçay, Gymnias at Comasour on the Aras, the Macrones at Bayburt, Thynias near İğneada); the book's own definitions of Xenophon's Syria, Arabia, Babylonia and Media, which support the argued extents | public domain | **chosen** and used: 41 waypoints, 44 notes; his bearings and distances from Erzurum are turned into coordinates (the underground villages, the guide's desertion). The whole Harpasus–Gymnias–Theches stretch is carried far east, against the dataset; recorded, not followed |
| Paradeisopoulos, *GRBS* 53 (2013) and 54 (2014), the PDFs (`data/raw/`) | the Araxes loop: the Centrites crossing 2 km north of Çattepe, Siirt, Bitlis, the Teleboas as the Murat at Muş, the Armenian villages between Erzurum and Aşkale, the Phasis as the Aras west of Pasinler, the Taochi in the Oltu–Narman–Tortum valleys, the Chalybes as the Khaldians north of the Aras, the Harpasus as the Akhurian, the Scythini about Yerevan, Gymnias at Gyumri, Theches 8 km north of Aydıntepe, the Zigana as the Colchian mountain, Cerasus at Giresun, Cotyora at Ordu; kilometre figures per stretch; the parasang at 5.768 km on the highways and about 3 km in the desert | CC BY 3.0 | **chosen** and used: 22 waypoints, 15 notes. His eastern loop lies outside every leg's window and attracts nothing; his Armenian, Pontic and Mesopotamian identifications do |
| Natural Earth 10m populated places (v5.1.2, the GitHub mirror) | 405 towns in the box, the provincial capitals and larger towns; none of the villages the reconstructions name in eastern Anatolia (Hınıs, Pasinler, Kağızman, Aydıntepe, Oltu) | public domain | **chosen** as one of the two gazetteers the roadmap allows for coordinating an identification |
| Pleiades `places.csv` and `names.csv` (the isawnyu/pleiades-datasets mirror) | the ancient sites at the modern places the authors name (Tyana at Kemerhisar, Kelainai at Dinar, Colossae at Honaz, Myriandos, Soura, Circesium, Nimrud, Nineveh, Ukbara, al-Sinn, Baiberdon at Bayburt, Zigana, Phasiane at Pasinler, the Taochoi, Kalpe, Salmydessos, Thynias, Bizye), and records whose description names a modern place | CC BY | **chosen** as the other gazetteer; its rough points (Thapsacus, Sittace, the Chalos) were not used |
| HydroRIVERS (above) | the confluences the authors name: the Great Zab's, the Botan's, the Adhaim's | HydroSHEDS licence | **chosen** for three waypoints, the point read off the reach data |
| R. D. Barnett, "Xenophon and the Wall of Media", *JHS* 83 (1963) 1-26, doi:10.2307/628451 | the trench at Umm Raus, the battlefield at al-Nasiffiyat, the distances between | copyright; read as archive.org's text on 2026-12-31, not committed | **chosen** as a citation for the King's Ditch and its alternative (`docs/DECISIONS.md`); no waypoint, since the text is not in `data/raw/` |
| Lendle 1995, Manfredi 1986, Mitford 2000, Brennan 2005, the Landmark *Anabasis* 2021, Reade 2015 | the modern reconstructions, leg by leg | copyright | **dead end** for this session: unreachable; where the readable sources report their views (Paradeisopoulos on Lendle's Phasis, on Lehmann-Haupt, on Sagona) the view is in a note with the reporting page, never a waypoint |
| Koch 1850, Kiepert's maps (Anthon 1848, Crosby 1875) | the other public-domain reconstructions and their maps | public domain | **second best**: not committed; a georeferenced Kiepert map would be the `georeferenced` coordinate method the file provides for |
| GeoNames, OpenStreetMap Nominatim | the modern villages the allowed gazetteers lack | CC BY / ODbL | **not tried** in Wave 9, on purpose: the roadmap allowed Natural Earth and Pleiades, and the villages stayed notes until a gazetteer was admitted |
| GeoNames, the country dumps (download.geonames.org, fetched 2026-11-04) | 273,005 records in the box from 16 countries: every populated place, ruins and ancient sites, castles, bridges, the hills, passes, plains and streams a commentator locates a stage by; alternate names in many scripts and older spellings | CC BY 4.0 | **chosen** (the owner, 2026-11-04) as the third gazetteer, for the villages the other two lack; committed as `data/raw/geonames_box.tsv.gz` by `scripts/fetch_geonames.py`, searched with `scripts/geonames_lookup.py`. Village names repeat across Turkey and Iraq: a match is taken only where its province and its distance from the place the author describes agree. OpenStreetMap stays untried (ODbL would bind the file) |

A finding of the gazetteer work, recorded for a human: the dataset's Zapatas point
(35.25 N, 43.63 E) lies on the Lesser Zab, whose HydroRIVERS reaches there carry 135–139
m³/s, and the `NAMED_RIVERS` anchor of `scripts/fetch_geo.py` traced that river as "the
Great Zab"; the Great Zab joins the Tigris 80 km north, at 35.99 N, 43.34 E, where
Rennell and Ainsworth put Xenophon's crossing. Nothing was moved; the provenance page
carries both.
The owner moved it there on 2026-10-21 (`docs/CORRECTIONS.md`, b1), and the stem with it.

Traps in Pleiades met in Wave 10, for whoever looks names up next: 641191183 "Ḫinis" is in
northern Iraq, not the Armenian Hınıs of Paradeisopoulos' palace and pass, which neither
gazetteer has; 884166 "Kapan" is Kafan in Armenia, not Ainsworth's Kapan Tagh; 874373
(Erzurum) carries "Ilıca" among its name forms, while the village of the hot spring is
874410 Calcidava (Barrington Directory: Ilıca), and 874461 Elegeia, the spring's ancient
name, is placed at Pekeriç, far to the west; Ainsworth's tabled latitude for Fenik meets
the Tigris twice, and the gazetteer's 874648 Pinaka/Phaenica (Directory: "Eski Yapı,
formerly Fenek") is the place he means.

## Where the standard sections begin (Wave 10, the text's quirks, 2026-10-16)

The Gutenberg file of Dakyns prints 274 of the standard section numbers, each beside a
line near where the section begins and often a line or several after it. To place them,
a text that prints every standard section was needed, read for the boundaries only.

| source | what it gives | licence | verdict |
| --- | --- | --- | --- |
| Brownson's Loeb translation (1922), Perseus TEI, `PerseusDL/canonical-greekLit`, `data/tlg0032/tlg006/tlg0032.tlg006.perseus-eng2.xml` (commit 7042732, SHA-256 f4c88203…, read 2026-10-16) | all 1,469 standard sections, book, chapter and section as TEI divisions; English, so its opening words can be matched to Dakyns' by eye | CC BY-SA 4.0 (the encoding); the translation is public domain in the US | **chosen**: each of the 274 marks was read beside Brownson's first and last words of the section, and the 196 that do not begin their printed line placed at the words they begin with (`SECTION_STARTS` in `scripts/fetch_text.py`). Nothing of Brownson is copied into the repository; the file is not committed, since the parser does not read it |
| The Perseus Greek, same repository, `tlg0032.tlg006.perseus-grc2.xml` | the same sections in Greek | CC BY-SA 4.0 | **second best**: not needed once the English matched; at hand for a disputed boundary |

## More travellers on the weakest stretches (Wave 12, task G, 2026-11-04)

The cloud session reaches GitHub and nothing else: archive.org, HathiTrust, Google Books
(and its API, which answered 429), gutenberg.org, Wikisource, Wikimedia Commons, the
Bayerische Staatsbibliothek, Gallica and Perseus were refused by the proxy or did not
resolve. Project Gutenberg's books are mirrored on GitHub by the GITenberg organisation,
one repository per eBook, and those can be cloned; every text below was found by a search
of GitHub's repositories (`gh api search/repositories`, by title, author and subject),
cloned, and searched for Xenophon, the Ten Thousand, the commentators and each stage's
name. The full record, with what each one gave, is `docs/TRAVELLERS.md`.

| source | what it gives | licence | verdict |
| --- | --- | --- | --- |
| J. Macdonald Kinneir, *Journey through Asia Minor, Armenia, and Koordistan* (London 1818) | the journey of 1813–14 through Cilicia, Armenia and Kurdistan, which its title ties to the retreat | public domain | **dead end from the cloud**: not on Gutenberg or anywhere on GitHub, and archive.org and HathiTrust are refused. Two of its views reach us through Grote (the Teleboas as the Ak-Su, p. 484; Kerasus as Kerasoun, p. 327), as notes. To be read locally from archive.org |
| F. R. Chesney, *The Expedition for the Survey of the Rivers Euphrates and Tigris* (London 1850) | the survey of the Euphrates and a reconstruction of Book I, with a map | public domain | **dead end from the cloud**, as above. The most valuable of the unread: Grote reports its Pylae (25 miles below Hit), its Cunaxa (the Mounds of Mohammed), its Thapsacus and its Harpasus, without the positions that would make waypoints |
| W. J. Hamilton, *Researches in Asia Minor, Pontus, and Armenia* (London 1842) | western Asia Minor, the Pontus, Erzurum and Trebizond, walked | public domain | **dead end from the cloud**, as above; Grote reports its Kerasus by the Kerasoun Dere Su (about 39° 20′ E) and its Theches as perhaps a peak off the road, as notes |
| H. F. Tozer, *Turkish Armenia and Eastern Asia Minor* (London 1881) | Armenia and the Pontus | public domain | **dead end from the cloud**: not on GitHub; Lynch cites it in passing (vol. II, notes) |
| K. Koch, *Der Zug der Zehntausend* (Leipzig 1850) | the reconstruction by the one commentator of the period who knew Armenia and the country east of the Tigris on the ground | public domain | **dead end from the cloud**: not on GitHub; archive.org refused (its download had failed in Wave 8 too). Grote reports a dozen of its views with Koch's own pages (the Centrites crossed near Sert, the warm spring at Bashkan in Wardo, the Murat forded above the Tscharbahur about 39° 3′ N, Thymbrium and Tyriaeum between the Emir and Sultan Dagh, the Harpasus as the Çoruh, Kop Dagh rejected for Theches, and more): the first book to read when the network allows; GeoNames already has Kaynarca (alternate name Baskan) for the spring |
| G. Grote, *A History of Greece*, vol. IX (New York 1880), chs. LXIX–LXXI and the Appendix to ch. LXX; Gutenberg #51182 via GITenberg (`data/raw/`) | a historian's narrative with full footnotes; his own identifications are few (Pylae four miles below Hit, the battlefield a little below Felujah, the trench thirty-two miles beyond Pylae, the villages of Parysatis on the Lesser Zab, the Tigris left near Jezireh, Gymnias at Gümüşhane), and he doubts every point after the Teleboas; his notes are the only reachable record of Chesney, Kinneir, Hamilton and Koch | public domain | **chosen** and used: 12 waypoints, 21 notes, 6 of the notes views he reports from unread books |
| A. H. Layard, *Discoveries among the Ruins of Nineveh and Babylon* (New York 1853, abridged); Gutenberg #39897 via GITenberg (`data/raw/`) | the excavator of Nimrud and Kouyunjik, who rode down the Bohtan to Tilleh and wrote a page on the route from the Zab to the Euphrates (pp. 55–60, 188–189): the Zab ford 25 miles up, Batnai, the pass to Zakho, Fynyk, Funduk, the Centrites at Tilleh, the Teleboas as the river of Bitlis | public domain | **chosen** and used: 9 waypoints, 6 notes; the best of the new sources for the Tigris and Carduchian legs. The unabridged London edition and *Nineveh and its Remains* (1849) are not on GitHub |
| H. F. B. Lynch, *Armenia: Travels and Studies* (London 1901), 2 vols; Gutenberg #51492 and #53568 via GITenberg (`data/raw/`) | the standard survey of Armenia, which does not discuss the route: Xenophon's camp beyond the mouth of the Pyxitis at Trebizond (I, 31), the Centrites as the Bohtan (II, 69); its bibliography points to Briot (printed Rorit) on Theches (*JRGS* 40, 1870) and Strecker and Kiepert on the retreat in Armenia (*ZGE* 4, 1869; 18, 1883) | public domain | **chosen**, little used: 1 waypoint, 1 note; its maps are not in the Gutenberg files |
| I. L. Bird, *Journeys in Persia and Kurdistan*, vol. II (London 1891); Gutenberg #38828 via GITenberg (`data/raw/`) | the ride from Van by the plain of Rahwan to Bitlis: the Ten Thousand entered Armenia by the eastern sources of the Tigris near the junction of the roads to Mush, Van and Bitlis (p. 348) | public domain | **chosen**, one waypoint and one note. Vol. I (#38827) is a **dead end** (the parasang as the farsakh only) |
| E. Talbot, tr., *Expédition des dix mille*, ed. C. Rousset (Paris 1872); Gutenberg #70846 via GITenberg (`data/raw/`) | the translator's notes, mostly modern names: the Physcus as the Odorneh (Adhaim), d'Anville's Centrites as the Khabour, Cerasus as Keresount, Trapezus, Scutari; no page numbers in the file | public domain | **chosen**, minor: 4 waypoints, 1 note; the Physcus gets its first waypoint |
| J. S. Watson, *The First Four Books of Xenophon's Anabasis, literally translated with explanatory notes* (New York, Hinds); Gutenberg #22003 | a crib whose geographical notes quote Ainsworth and Rennell | public domain | **poor**: derivative of two sources already cited |
| C. Witt, *The Retreat of the Ten Thousand*, tr. F. Younghusband, preface by Dakyns (London 1891); Gutenberg #71894 | a retelling for the young | public domain in the US | **dead end**: no identifications; its route map is an illustration not in the text |
| F. Burnaby, *On Horseback through Asia Minor* (London 1877), 2 vols; Gutenberg #58768, #58738 | an unsigned appendix of routes (vol. II, App. XIV) says Ketch Hissar is Xenophon's Dana and that travellers have taken a torrent near Ayas for the Carsus | public domain | **poor**: one passing equation where Tyana already has two waypoints; not committed |
| J. Garstang, *The Land of the Hittites* (London 1910); Gutenberg #68806 | reports Ramsay's suggestion that pre-Hellenic Tyriaion lay at Kölit-oghlu Yaila near Ilgın, the Roman town at Ilgın itself, and the march as opening the southern road by Ilgın to the Cilician Gates | public domain in the US; Garstang died in 1956, so the book stays in copyright where life plus seventy runs until 1 January 2027 | **second best**: not committed or cited until 2027; Ramsay's view would be a note at second hand, and Ramsay's own *Historical Geography of Asia Minor* (1890) is the source to find |
| R. Curzon, *Armenia: a Year at Erzeroom* (1854); J. Morier, *A Journey through Persia, Armenia and Asia Minor* (1812); W. E. Curtis, *Around the Black Sea* (1911); E. B. Soane, *To Mesopotamia and Kurdistan in Disguise* (1912); *Journeys to Bagdad*; *Bagdad, Babylon, Ninive*; Gutenberg #58361, #51819, #64843, #70715, #20095, #71601 | allusions to the retreat (the snows of Kurdistan, the caravan road to Trebizond "the same that Xenophon followed", the Karduchi as the Kurds) | public domain | **dead end**: no identification of a place |
| D. Anastasopoulos, tr., *Κύρου Ἀνάβασις*, vol. II (Athens 1911); Gutenberg #40061 | a translation into modern Greek | public domain | **not read** for notes; a translation, outside the task |
| Pleiades 857295 Pyxites | Barrington's Pyxites, "near Prytanis", Directory: Değirmendere | CC BY | **a trap**, recorded for whoever looks names up next: Barrington's Pyxites is a river east of Rize; the Pyxitis of the nineteenth-century writers is the Değirmendere at Trabzon, whose valley leads to Bayburt |

## The text checked against the Greek (Wave 12, task E, 2026-11-04)

From `docs/GREEK_CHECK.md`, folded in on merge (2026-11-05).

| source | what it gives | licence | verdict |
| --- | --- | --- | --- |
| Perseus, Xenophon *Anabasis*, Greek, Marchant (Oxford 1904), `tlg0032.tlg006.perseus-grc2.xml` (canonical-greekLit `282e6f5`) | all 1,469 standard sections; the figures and names read here | CC BY-SA 4.0 (the encoding); the text public domain | **chosen**: `data/raw/perseus_xenophon_anabasis_grc2.xml.gz` |
| Perseus, Brownson's English (Loeb 1921–22), `…perseus-eng2.xml` | the second witness; translated from Brownson's own Greek, so it records some readings Marchant does not (4.5.3, 4.7.16) | CC BY-SA 4.0 (the encoding); the translation public domain in the US | **chosen**: `data/raw/perseus_xenophon_anabasis_eng2.xml.gz` (the same file as Wave 10's, SHA-256 `f4c88203…`) |
| Perseus, Arrian *Periplus Ponti Euxini*, Hercher–Eberhard (Teubner 1885), `tlg0074.tlg004.perseus-grc2.xml` | the stadia of the south coast of the Pontus, Byzantium to Trapezus and on to Dioscurias | CC BY-SA 4.0; the text public domain | **chosen**: `data/raw/perseus_arrian_periplus_grc2.xml.gz` |
| Perseus, Diodorus Books 11–17, Greek of the Loeb (Oldfather, vol. VI, 1954, for Book 14), `tlg0060.tlg001.perseus-grc4.xml` | 14.19–31, the expedition in brief, with days of its own | CC BY-SA 4.0 as Perseus licenses it; the Loeb Greek may be in copyright in the US, which Perseus' licence covers | **chosen**: `data/raw/perseus_diodorus_11-17_grc4.xml.gz`; the only Book 14 in the repository (`grc5` and `grc6` are Books 1–5 and 18–20) |
| Vogel's Teubner Diodorus, vol. 3 (1893), on archive.org | the public-domain Greek of Book 14 | public domain | **second best**, not fetched: archive.org is refused from the cloud; at hand locally if the Loeb Greek's status matters |
| Perseus, Plutarch *Artaxerxes*, Perrin (Loeb 1926), Greek and English, `tlg0007.tlg064.perseus-grc2.xml`, `…eng2.xml` | 7.1 the ditch, 8.2 Cunaxa and its distance from Babylon | CC BY-SA 4.0; the 1926 texts public domain in the US | **chosen**: `data/raw/perseus_plutarch_artaxerxes_grc2.xml.gz`, `…_eng2.xml.gz` |
| Perseus, Strabo *Geographica*, Meineke (Teubner 1877), `tlg0099.tlg001.perseus-grc2.xml` | 2.1.21–24 and 16.1.21–24 (Thapsacus), 11.12.3 (the sources), 12.2.9 (Tyana), 16.1.11 | the repository's CC BY-SA 4.0 (the file itself states none); the text public domain | **chosen**: `data/raw/perseus_strabo_geography_grc2.xml.gz` |
| Perseus, Strabo in English: Jones (Loeb 1924–29, `eng4`) and Hamilton–Falconer (Bohn 1854–57, `eng3`) | translations | CC BY-SA 4.0 | **second best**: not needed, the Greek read directly; not committed |
| Perseus, Strabo 12.3 (the Pontic coast in stadia) | a second set of coastal distances | as above | **second best**: Arrian's itinerary is complete station by station and Strabo's is not; not tabled |
| Pleiades `places.csv`, `names.csv`, the mirror `isawnyu/pleiades-datasets` (HEAD `9277abf`) | Greek attested forms and unlocated records: the nine of §2c, Metropolis (860834), the Zeugma (658636), Tyana (648801), Thapsacus' rough point (674270) | CC BY | **chosen** for the lookups; not committed (the roadmap's rule) |
| Dakyns' printed *Works of Xenophon*, vol. I (Macmillan 1890), on archive.org | the check of G10: Dakyns' own words or the transcription's | public domain | **dead end** from the cloud: archive.org refused by the proxy (403) |
| The Perseus catalogue at `api.github.com` | listing the repository's files | — | **dead end**: refused for repositories outside the session; a shallow `git clone` of `PerseusDL/canonical-greekLit` served instead |

## Sources for the open questions (Wave 12, task F, 2026-11-04)

From `docs/SOURCES_FOUND.md`, folded in on merge (2026-11-05), with the local check of Rich.

| source | what it gives | licence | verdict |
| --- | --- | --- | --- |
| C. J. Rich, *Narrative of a Residence in Koordistan* (1836), vol. II, the text (University of Toronto scan on archive.org, read locally 2026-11-05) | ch. XVIII, pp. 136–140: Tel Geloos is a mound by Kyara (Qayyarah), above Assur and the Lesser Zab's mouth | public domain | **chosen** as the check of F1a: Rich's Tel Geloos is not GeoNames' Tall ‘Allūs, 95 km lower, and Ainsworth's naming of the villages contradicts his own distances; committed, `data/raw/rich_1836_koordistan_vol2_ocr.txt.gz` |
| Lynch's survey of the Tigris (Indian Navy, before 1844), Ainsworth's "Lynch's map" | Tel Kunus | public domain | **dead end** from the cloud: no host with a scan answered (archive.org, Commons, BL, HathiTrust, Google Books); for the local session or H |
| C. J. Rich, *Narrative of a Residence in Koordistan* (1836), its map | Tel Geloos | public domain | **dead end** from the cloud, as above |
| GeoNames extract, `data/raw/geonames_box.tsv.gz` | Tall ‘Allūs (417355), Dibsi Faraj (170679), Kırkgözeler/Komasor (742749), Zivin (739232, 750227), Micingirt (745161, 738699, 749800), Çaldıran (319823, 319822), Hīt (95788), Aski Kalak (96833); no Kunus, no Senn, no Gopar | CC BY 4.0 | **chosen**: each match with its province and distance stated |
| Pleiades `places.csv`, `names.csv` (GitHub mirror, 2026-11-04) | Senn 894088, Hit 894008, Soura 668376, Athis/Neocaesarea (Dibsi Faraj) 668201, Chalybes 857083, the Mardoi records, the Locrides; 674270 Thapsacus is a rough placeholder | CC BY | **chosen** for the points; 674270 **poor** (no location) |
| `basemap-data-hires` 2.0.0 on PyPI, `gshhs_f.dat` (GSHHG 2.3.6 full, via GMT 5) | the full-resolution shoreline | LGPL-3.0-or-later | **chosen** for b5a: the first route to GSHHG from the cloud; extract committed; the move it made possible was declined on 2026-11-05 |
| GSHHG at www.soest.hawaii.edu and www.ngdc.noaa.gov | the same, at the source | LGPL | **dead end** from the cloud (403), as in Wave 10 |
| conda-forge `gshhg-gmt` | GSHHG in GMT's netCDF form | LGPL | **second best**: the host answered, the package was not fetched, since the PyPI copy served |
| Natural Earth 10m land v5.1.2 (mirror) | the current mask's land | public domain | **kept**, for the comparison |
| Perseus Greek, `tlg0032.tlg006.perseus-grc2.xml` (Marchant) | Μάρδοι (4.3.4), Σελινοῦς (5.3.8), Λοκρόν (7.4.18), the 2.4.27–28 and 1.5.10 figures | CC BY-SA 4.0 (the encoding); the text public domain | **chosen** for the name forms; committed, kept as task E's gzipped copy |
| Brownson, `...perseus-eng2.xml` | the note on 5.5.1 (the Pontic Chalybes an outlying tribe of the Book IV people); no note on the Mardians, the Selinus or Locris | CC BY-SA 4.0 (the encoding); the translation public domain in the US | **chosen** for F2b; committed, kept as task E's gzipped copy |
| Paradeisopoulos 2013 and 2014 (`data/raw/`), re-read | p. 648 (2013) and p. 232 n. 46 (2014): Bayburt the conventional Gymnias, Lendle's; pp. 235–236 (2014): the Khaldians at Zivin, the conventional route Pasinler–Yusufeli with the Chalybes undocumented | CC BY 3.0 | **chosen** for F2a and F5b |
| Ainsworth 1844 (`data/raw/`), re-read pp. 117–119 | the two distances for the villages; the Zab ferries Kelek Yezidi and Kelek Gopar | public domain | **chosen** for F1a and the side finding |
| Rennell 1816 (`data/raw/`), re-read pp. 236–237 | Comasour's description | public domain | **chosen** for F5b |
| Ainsworth, Rennell, Paradeisopoulos on the Mardians, the Ephesian Selinus, Locris | nothing | — | **dead end** |
| archive.org, Wikimedia Commons, the BL, HathiTrust, Google Books, Gallica, the Library of Congress, David Rumsey, Old Maps Online, the Leventhal Center, the MDZ, Heidelberg, e-rara, the Bodleian, Europeana, Wikipedia, Wikisource, Wikidata (2026-11-04) | scans and their catalogues | various | **not reachable** from this cloud environment (proxy 403); not a verdict on the sources |

## The printed Dakyns (Wave 12, 2026-11-05)

| source | what it gives | licence | verdict |
| --- | --- | --- | --- |
| Dakyns, *The Works of Xenophon*, vol. I (Macmillan 1890), the Cornell University Library scan on archive.org (`cu31924072144953`) | the printed text the Gutenberg transcription was made from; OCR good enough to read every page, running heads give the page | public domain | **chosen**: `data/raw/dakyns_1890_vol1_ocr.txt.gz`; the source of the `ERRATA` that restore the words the transcription dropped, and of task I |
| The same volume, the Google scan of the Oxford copy on archive.org (`worksxenophon00xenogoog`) | the same text and pagination | public domain, with Google's usage notice | **second best**: read first (2026-11-04, the six counts of E's G10 all Dakyns' own); the Cornell scan carries no usage notice and was committed instead |

## Koch, read locally (Wave 12's P6, 2026-11-06)

The first of the books that the cloud could not reach, read in the owner's local session
from archive.org. The full record is the last section of `docs/TRAVELLERS.md`.

| source | what it gives | licence | verdict |
| --- | --- | --- | --- |
| K. Koch, *Der Zug der Zehntausend nach Xenophons Anabasis, geographisch erläutert* (Leipzig 1850), the Google Books scan on archive.org (`bub_gb_ewZYAAAAcAAJ_2`), its OCR text (`…_djvu.txt`); the page images for three figures the OCR loses | the botanist's reconstruction, stage by stage, with his own ground in Armenia and Pontus (1843–44): the warm spring at Baskan, the earth houses of Gümgüm, the Kaçkar as Theches, Gymnias perhaps at Ardanuç, Caenae at Assur, Thapsacus opposite Raqqa, the Centrites crossed below Siirt, the Chalybes on the route | public domain; the OCR text carries no usage notice, only Google's page marks | **chosen**: `data/raw/koch_1850_zug_der_zehntausend_ocr.txt.gz`; 53 waypoints, 30 notes. Three of Grote's reports of it do not match its pages (Thymbrium and Tyriaeum, the latitude and Koili at the Euphrates ford, the Tekieh-Dagh), so a view Grote reports from an unread book stays a note. The names on pp. 1–32 were printed without the author's proofs (p. VI). Its overview map is not used |
| Chesney 1850, Kinneir 1818, Hamilton 1842, Tozer 1881, Ramsay 1890 | the other books of P6 | public domain | read on 2026-12-25: the last section of this file |

## The Theches papers, read locally (2026-12-25)

The items Lynch's bibliography pointed to, and the newest study. The record is the last
section of `docs/TRAVELLERS.md`.

| source | what it gives | licence | verdict |
| --- | --- | --- | --- |
| W. Strecker and H. Kiepert, *Beiträge zur geographischen Erklärung des Rückzuges der Zehntausend durch das armenische Hochland* (Berlin 1870), archive.org `bub_gb_RDBPAAAAYAAJ` | Strecker's route west of the Bingöl, Gymnias near Sünür, Theches on the Kolat range; Kiepert's reply | public domain | **chosen**: OCR text committed |
| M. P. Briot, "Identification of the Mount Thêchês", *JRGS* 40 (1870) 463–473, printed as Rorit, archive.org `in.ernet.dli.2015.70706` | the summit with a stone mound south of the Vavuk pass, Gymnias near İspir | public domain | **chosen**: the article's pages committed |
| H. Kiepert, "Der Berg Theches", *ZGE* 5 (1870) 456–460, German Wikisource | a summary of Briot's memoir (as Borit) with Kiepert's doubts | the article public domain; Wikisource's transcription CC BY-SA | **chosen**, for the notes only |
| H. Kiepert after W. Strecker, "Nachträgliches über Hocharmenien", *ZGE* 18 (1883) 388–392, archive.org `zeitschriftdergesellschafterdku18` | Strecker keeps Kolat; Briot's right name | public domain | **chosen**, for the notes only |
| S. G. Brennan and C. J. Tuplin, "Theches: an elusive mountain", *Anatolian Studies* 73 (2023) 129–149 | the sites visited, with coordinates; a list of all proposals; the finding that none can be proved | CC BY 4.0 | **chosen**: the PDF committed |
| T. B. Mitford, "Thalatta, thalatta", *Anatolian Studies* 50 (2000) | the site on the Roman road over the Kolat range, the leading contender | in copyright | **not read**; reported from Brennan and Tuplin, a note |

## The remaining travellers, read locally (Wave 12's P6, 2026-12-25)

The record is the last section of `docs/TRAVELLERS.md`; the files, links and checksums are
in `data/raw/README.md`. All from archive.org's OCR texts, all public domain.

| source | what it gives | verdict |
| --- | --- | --- |
| F. R. Chesney, *Expedition for the Survey of the Rivers Euphrates and Tigris* (London 1850), `b30455121_0001`, `b30455121_0002` | the whole march in chapter VIII of vol. II, with measured distances on the Euphrates; volume I describes the ground | **chosen**: 40 waypoints, 11 notes. The best single source for Book I's river stages. His index and route maps are separate sheets, not in the text and not used |
| J. M. Kinneir, *Journey through Asia Minor, Armenia, and Koordistan* (London 1818), `journeythrougha00kinngoog` | a ride from Trebizond to Mosul, and a chapter on the retreat | **chosen**, early and often superseded: 19 waypoints, 9 notes. The OCR is poor; the pages were counted where the heads are misread |
| W. J. Hamilton, *Researches in Asia Minor, Pontus, and Armenia* (London 1842), `researchesinasia01hami`, `researchesinasia02hami` | Celaenae to Iconium argued from the distances; Cerasus; the honey country | **chosen**: 11 waypoints, 3 notes |
| H. F. Tozer, *Turkish Armenia and Eastern Asia Minor* (London 1881), `turkisharmeniaea00tozeuoft` | Bitlis to Trebizond compared with the text | **chosen**, mostly agreement: 4 waypoints, 5 notes |
| W. M. Ramsay, *The Historical Geography of Asia Minor* (London 1890), `bub_gb_Y0sZAAAAYAAJ` | the Phrygian stages from his own surveys | **chosen**, the best source for them: 6 waypoints, 0 notes |
