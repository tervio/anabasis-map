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
| Wikimedia Commons *Ancient Regions Greece and Asia-en.svg*, UndercoverClassicist | vector regions of Greece and western Anatolia: a "Frontiera" layer of 31 border paths and about 60 labelled regions (Arkadia, Boiotia, Achaia, Akarnania, Thessalia, Magnesia, Ainis, Dolopia …) | CC BY 4.0 | **chosen** for the Greek regions. Georeferencing test: label control points plus ICP on the Aegean coast, median 10 km, p90 49 km with an affine model; a conic model should do better. `data/raw/commons_Ancient_Regions_Greece_and_Asia-en.svg` |
| Commons *Ancient Regions Mainland Greece-en-s.svg*, same author | the same drawing cropped | CC BY-SA 4.0 | **second best**: identical geometry, stricter licence; not needed |
| Commons *Map Anatolia ancient regions-en.svg*, FrozenCourgette | regions of Asia Minor in the 2nd century BC as filled paths over a modern country base: Mysia, Troad, Aeolis, Lydia, Ionia, Caria, Lycia, Pamphylia, Pisidia, Lycaonia, Phrygia, Galatia, Bithynia, Paphlagonia, Pontus, Cappadocia, Cilicia | CC BY-SA 3.0 | **chosen** for Anatolia, with the caveat that it is 2nd-century: Galatia and Pontus exist, Phrygia is smaller than in 400 BC. Turkey outline fits Natural Earth at median 5 km, p90 24 km with a bounding-box affine alone. `data/raw/commons_Map_Anatolia_ancient_regions-en.svg` |
| Commons *Achaemenid-satrapies.svg*, Cattette, uploaded 2026-09-26 | satrapy borders after Bruno Jacobs, "Achaemenid Satrapies", *Encyclopaedia Iranica* 2006; 81 border paths, 37 within our map box; drawn in QGIS over AWMC coastlines and Pleiades names, which are embedded as raster and letter-by-letter text | CC BY-SA 4.0 | **chosen** for the Near East, as a second step: the only source with a scholarly basis for administrative bounds c. 400 BC. Not yet georeferenced: an affine fit fails at 120 km median over 16–80°E, and a thin-plate spline on 81 reassembled city labels still gave 73 km median inside our box, partly from ambiguous label matches. Needs curated control points and a fitted conic projection. `data/raw/commons_Achaemenid-satrapies.svg` |
| Pleiades GIS dump, github.com/isawnyu/pleiades-datasets: `connections.csv` | "part of (regional)" and similar links: member-place hulls for Troad (44 places), Thessaly (35), Peloponnese (24), Boeotia (24), Magnesia (16), Aeolis (13), Mysia (12), Media (12, noisy), Arcadia (10), Ionia (9), Thrace (8); nothing for the Pontic peoples | CC BY | **second best**: a data-driven cross-check for the Greek and Aegean regions |
| AWMC `Cultural-Data/regional_name_linework`, github.com/AWMC/geodata | the Barrington Atlas's label arcs for regions and peoples, with Pleiades ids and date ranges; about 40 of our 50 match by name, including Kardouchoi, Makrones, Taochoi, Skythenoi, Kolchoi, Drilai, Thynias, Persis, Thracia, Gordyene | ODbL | **second best**, for label placement and orientation only; lines, not polygons. Share-alike: do not copy its geometry into `data/areas.json`. `data/raw/awmc_regional_names_linework.geojson` |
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

Working files from the evaluation (SVG path parser, control-point and ICP fits) are in
the session scratchpad and are not committed; `scripts/fetch_regions.py` will supersede
them.
