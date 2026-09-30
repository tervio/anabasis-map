# Raw inputs

Files here are committed exactly as obtained and never edited. Each is turned into
something usable by a script under `scripts/`, so the build stays offline.

| file | what | source | licence | fetched |
| --- | --- | --- | --- | --- |
| `pg1170.txt` | Xenophon, *Anabasis*, tr. H. G. Dakyns | Project Gutenberg eBook #1170, https://www.gutenberg.org/ebooks/1170 | public domain text; Gutenberg header and footer are stripped by `scripts/fetch_text.py` and the trademark is not used | 2026-09-30 |
| `gulf_delta_geyer_sauvage_2020_degraauw.geojson` | ancient coastlines of the head of the Persian Gulf at 4000, 2000–1800, 1500–800 and **700–300 BC**, and ancient river courses (Euphrates, Tigris, Pasitigris, Eulaeus, Karun and others), as digitised by Arthur de Graauw after B. Geyer and M. Sauvage in M. Sauvage (ed.), *Atlas historique du Proche-Orient ancien*, Les Belles Lettres, 2020 | https://ancientportsantiques.com/wp-content/uploads/Documents/ETUDESarchivees/TigrisEuphrates/PubliMOM/TigrisEuphrates.kml (converted KML → GeoJSON with ogr2ogr, geometry untouched) | CC BY 4.0, "Ancient Ports – Ports Antiques", Arthur de Graauw, https://www.ancientportsantiques.com/ | 2026-09-30 |
| `gulf_shoreline_awmc_barrington.geojson` | the Ancient World Mapping Center's ancient shoreline, derived from VMAP0 and the Barrington Atlas, clipped to 44–51°E, 28–33°N. Lines carry a Barrington `TIMEPERIOD` code (A Archaic 750–550 BC, C Classical 550–330 BC, H Hellenistic 330–30 BC, R Roman 30 BC–AD 300, L Late Antique AD 300–640); only lines whose code contains C apply to 400 BC, and those run close to the modern coast. The `L`-only line is the late-antique embayment | https://github.com/AWMC/geodata, `Physical Data/shoreline/shoreline.geojson` | ODbL 1.0 (share-alike for derived databases: if any of this geometry is carried into `data/paleo.json`, that file inherits ODbL and `docs/SOURCES.md` must say so) | 2026-09-30 |
# Raw inputs

Files here are committed exactly as obtained and never edited. Each is turned into
something usable by a script under `scripts/`, so the build stays offline.

| file | what | source | licence | fetched |
| --- | --- | --- | --- | --- |
| `pg1170.txt` | Xenophon, *Anabasis*, tr. H. G. Dakyns | Project Gutenberg eBook #1170, https://www.gutenberg.org/ebooks/1170 | public domain text; Gutenberg header and footer are stripped by `scripts/fetch_text.py` and the trademark is not used | 2026-09-30 |
| `gulf_delta_geyer_sauvage_2020_degraauw.geojson` | ancient coastlines of the head of the Persian Gulf at 4000, 2000–1800, 1500–800 and **700–300 BC**, and ancient river courses (Euphrates, Tigris, Pasitigris, Eulaeus, Karun and others), as digitised by Arthur de Graauw after B. Geyer and M. Sauvage in M. Sauvage (ed.), *Atlas historique du Proche-Orient ancien*, Les Belles Lettres, 2020 | https://ancientportsantiques.com/wp-content/uploads/Documents/ETUDESarchivees/TigrisEuphrates/PubliMOM/TigrisEuphrates.kml (converted KML → GeoJSON with ogr2ogr, geometry untouched) | CC BY 4.0, "Ancient Ports – Ports Antiques", Arthur de Graauw, https://www.ancientportsantiques.com/ | 2026-09-30 |
| `gulf_shoreline_awmc_barrington.geojson` | the Ancient World Mapping Center's ancient shoreline, derived from VMAP0 and the Barrington Atlas, clipped to 44–51°E, 28–33°N. Lines carry a Barrington `TIMEPERIOD` code (A Archaic 750–550 BC, C Classical 550–330 BC, H Hellenistic 330–30 BC, R Roman 30 BC–AD 300, L Late Antique AD 300–640); only lines whose code contains C apply to 400 BC, and those run close to the modern coast. The `L`-only line is the late-antique embayment | https://github.com/AWMC/geodata, `Physical Data/shoreline/shoreline.geojson` | ODbL 1.0 (share-alike for derived databases: if any of this geometry is carried into `data/paleo.json`, that file inherits ODbL and `docs/SOURCES.md` must say so) | 2026-09-30 |
| `commons_Ancient_Regions_Greece_and_Asia-en.svg` | vector map of the regions of ancient Greece and western Anatolia, border layer "Frontiera" | Wikimedia Commons, UndercoverClassicist, https://commons.wikimedia.org/wiki/File:Ancient_Regions_Greece_and_Asia-en.svg | CC BY 4.0 | 2026-09-30 |
| `commons_Map_Anatolia_ancient_regions-en.svg` | vector map of the regions of Asia Minor in the 2nd century BC over a modern country base | Wikimedia Commons, FrozenCourgette, https://commons.wikimedia.org/wiki/File:Map_Anatolia_ancient_regions-en.svg | CC BY-SA 3.0 (share-alike: polygons derived from it are CC BY-SA and `docs/SOURCES.md` must say so) | 2026-09-30 |
| `commons_Achaemenid-satrapies.svg` | satrapy borders after B. Jacobs, "Achaemenid Satrapies", *Encyclopaedia Iranica* 2006, drawn over AWMC coastlines and Pleiades names | Wikimedia Commons, Cattette, https://commons.wikimedia.org/wiki/File:Achaemenid-satrapies.svg | CC BY-SA 4.0 (share-alike as above) | 2026-09-30 |
| `awmc_regional_names_linework.geojson` | the Barrington Atlas's label arcs for regions and peoples, with Pleiades ids and date ranges | https://github.com/AWMC/geodata, `Cultural-Data/regional_name_linework` | ODbL 1.0: for checking label placement only; its geometry is not to be copied into `data/areas.json` | 2026-09-30 |

The Gulf files exist so that Wave 4 of `docs/ROADMAP.md` needs no network; the region
maps do the same for Wave 6. `docs/SOURCE_REVIEW.md` records why these and not others. The
comparison of all candidate reconstructions, with the papers behind them, is in
`refs/paleo/` on the author's machine (git-ignored) and summarised in
`docs/ROADMAP.md`.
 of `docs/ROADMAP.md` needs no network. The
comparison of all candidate reconstructions, with the papers behind them, is in
`refs/paleo/` on the author's machine (git-ignored) and summarised in
`docs/ROADMAP.md`.
