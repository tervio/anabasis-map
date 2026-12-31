# Sources

## The text

Xenophon, *Anabasis*, books I–VII. The compilation follows the standard book and chapter
divisions. Place names, stage counts and parasang figures are Xenophon's own.

**The translation shown in `dist/anabasis.html`** is H. G. Dakyns', from *The Works of
Xenophon* (Macmillan, 1890–97), as digitised by Project Gutenberg: eBook #1170,
"Anabasis", produced by John Bickers and David Widger, most recently updated by
Gutenberg on 29 October 2024. The plain-text file is committed unchanged as
`data/raw/pg1170.txt` (downloaded 2026-09-30 from
`https://www.gutenberg.org/cache/epub/1170/pg1170.txt`); `scripts/fetch_text.py` parses
it into `data/anabasis_dakyns.json`, and its `meta.raw_sha256` ties the two together.

Licence: the translation is in the public domain (Dakyns died in 1911). The Project
Gutenberg header, footer and licence text are stripped from everything this project
builds, and the Project Gutenberg trademark is not used, as the Gutenberg licence
requires of copies that drop it. The eBook's own reference numbers, marginal section
numbers and Dakyns' footnotes are kept.

What the file gives, and what it doesn't: 7 books, 51 chapters, 421 paragraphs, 274
marginal section numbers and 157 footnotes. The section numbering is the standard one
but not every section is marked, which is why a citation resolves to the nearest marked
section not above it. The file prints each number beside a line near where its section
begins, often a line or several after it; the parser places each at the words the
section begins with, read against Brownson's Loeb translation (Perseus,
`canonical-greekLit`, `tlg0032.tlg006.perseus-eng2.xml`, CC BY-SA 4.0, consulted for the
section boundaries only, nothing copied). The Greek that Dakyns quotes is the
transcriber's transliteration, in braces, which the text page sets in italics. The
transcription was made from Dakyns' printed edition, *The Works of Xenophon*, vol. I
(Macmillan 1890; the Cornell University Library scan on archive.org, public domain,
`data/raw/dakyns_1890_vol1_ocr.txt.gz`), and Wave 12 collated the two in full
(`docs/COLLATION.md`). The parser's `ERRATA` restore the print's words wherever the file
departs from them: its evident misprints ("enojoying", "Syenesis"), the clauses the eye
skipped between two like phrases (the Pyramus clause of 1.4.1 among ten), single words
dropped, misread or added, and slips inside the notes, 243 entries in all; the volume's
own printed errata, which the transcriber applied, stand. The note Gutenberg lost after
Cleanor's name in II.5 ("Of Orchomenus in Arcadia.", p. 138) is restored by `LOST_NOTES`.
The file abridges Dakyns' notes (158 of about 315, those kept shortened); the cuts are
listed in the collation and not restored.
The continuation of note 4 to VII.5 (the Aeschylus lines), unindented in the file, is
attached to the note.

The Greek and the ancient cross-checks (Wave 12, task E, `docs/GREEK_CHECK.md`): the
*Anabasis* in E. C. Marchant's Oxford text (1904) and in Brownson's English; Arrian's
*Periplus Ponti Euxini*, Diodorus 14.19–31, Plutarch's *Artaxerxes* and Strabo, all in
the Perseus Digital Library's TEI (`PerseusDL/canonical-greekLit`, CC BY-SA 4.0 for the
encoding; the texts public domain, Diodorus' Loeb Greek as Perseus licenses it),
committed gzipped in `data/raw/`. They are read, not carried into the data: where a
note or a clue gives the Greek's reading (the Psarus' three plethra, Diodorus' days,
Plutarch's 500 stadia), it is a few words of a public-domain text, cited.

Names vary between manuscripts and editions. Where they do, the dataset takes the
commonest form and records the variant in `alt_names`. The known trouble spots:

- **Ceramon Agora** — also read as one word, and its location is unfixed.
- **Caystru-pedion / Caystrou Pedion** — "plain of the Cayster", not the Lydian Cayster.
- **Certonus** — appears as Carene and Cytonium in different texts.
- **Dardas / Daradax** — the river by Belesys's park.
- **Phasis** — Book IV's Armenian river is not the Colchian Phasis of Book V. Both are
  in the dataset, as `phasis_river_armenia` and `phasis_colchis`.

## Coordinates

Assembled per place, not from a single gazetteer, and graded by `coord_confidence`:

- **`high`** (40) — securely identified sites: Sardis, Colossae, Celaenae, Tarsus,
  Trapezus, Sinope, Byzantium, Pergamum, Babylon, Susa, and the Greek cities.
- **`medium`** (30) — agreed identifications where the exact point is approximate:
  Thapsacus at Dibsi Faraj, Larisa at Nimrud, Mespila at Nineveh, Cerasus at Giresun.
- **`region`** (53) — representative centroids for peoples and territories: the
  Carduchi, Chalybes, Taochi, Macrones, Mossynoeci, and the named provinces.
- **`low`** (53) — reconstructed from Xenophon's stage-and-parasang counts, or disputed:
  Gymnias, Mount Theches, Corsote, Pylae, Charmande, Certonus, the Armenian rivers.

**Note on provenance.** The coordinates were compiled from general geographic knowledge
in a session without network access, not transcribed from Pleiades, the Barrington
Atlas, or another citable gazetteer. They are good enough to plot and reason with; they
are not sourced to a standard reference. `data/provenance.json` and
`dist/provenance.html` now record, per place, what Pleiades says and how far its point
is from ours (see the next section). The coordinates themselves were not moved.

## Pleiades

**Pleiades**, the community gazetteer of ancient places (pleiades.stoa.org), CC-BY 3.0,
copyright its contributors, the Ancient World Mapping Center and the Institute for the
Study of the Ancient World. Consulted by `scripts/fetch_pleiades.py` on 2026-09-30.

- pleiades.stoa.org itself and the daily dump on atlantides.org were not reachable from
  the session that ran the script (the network policy refused the connections; the
  attempts and their errors are in `provenance.json` `meta.attempts`). The data came
  from the project's own GitHub mirror of the dump, `isawnyu/pleiades-datasets`, `main`
  branch: `data/gis/places.csv` (title, representative point, precision, Barrington
  Atlas reference) and `data/gis/names.csv` (every name and romanised form).
- Matching: each place's name, its `alt_names`, and a set of respellings (Greek
  endings, k for c, kh for ch, a dropped initial H, a doubled s) are looked up among
  the Pleiades titles and names. Candidates whose title carries the name outrank those
  that merely list it; a region is matched only on a title; a Pleiades river is never
  matched to the plain, city or region named after it. The best candidate is taken if
  it lies within the distance the feature type allows (settlements 100 km, 200 km where
  our own point is a reconstruction; peoples 150 km; regions 400 km; rivers 600 km,
  since Pleiades' point for a river is the whole river's). Nineteen entries that the
  respellings cannot reach (Kilikiai Pylai for the Cilician Gates, Gordyene for the
  Carduchian country, Meninx/Lotophagitis for the Lotus-eaters) are listed by id in the
  script's `EXTRA_CANDIDATES`, each with the note that explains it; they pass the same
  distance rule.
- What the match means: the same name, close enough. Where the two points differ by
  more than a few km the difference is recorded as `distance_km` and shown on the
  provenance page; nothing was moved. The rough Pleiades locations (`precision:
  rough`) are as approximate as ours.
- Worth a human's eye: Pleiades places Thapsacus at a rough point on the lower
  Euphrates, 735 km from our Dibsi Faraj, with a note that the site is lost; Gymnias is
  127 km from ours; the Pontic Chalybes (Pleiades 857083) are 299 km from our Armenian
  Chalybes and were not matched; the Colchis region point is 257 km from our centroid,
  which stands for the Colchians of Book IV near Trapezus.

## Coastlines, rivers and lakes

**Natural Earth**, version 5.1.2, 1:10m physical vectors. Public domain: Natural Earth
places no restriction on use or attribution (naturalearthdata.com/about/terms-of-use).

- Layers: `ne_10m_coastline`, `ne_10m_rivers_lake_centerlines`, `ne_10m_lakes`.
- Fetched as GeoJSON from the project's GitHub mirror at the `v5.1.2` release tag,
  `https://raw.githubusercontent.com/nvkelso/natural-earth-vector/v5.1.2/geojson/`,
  by `scripts/fetch_geo.py`, and not from naturalearthdata.com, which is not always
  reachable.
- Processed: clipped to 19–49°E, 29–46°N; simplified with Douglas-Peucker at 0.015° in
  the page's projected space (topology preserved); rounded to three decimals; pieces
  under 0.06° across dropped. Reservoirs (`featurecla = Reservoir`) and the Suez,
  Ismailiya and Gharraf canals and the Hindiyah channel are excluded as modern works.
- Result: `data/geo.json`, whose `meta` block repeats all of the above so the file
  describes its own provenance. About 4,500 vertices in all.

- Wave 7 adds a fine level from the same layers at 0.003° (pieces down to 0.012°), and
  the `ne_10m_land` polygons, fetched from the same mirror by `scripts/fetch_terrain.py`,
  as the start of the water mask.

The basemap is the modern shoreline and modern river courses. Where those differ from
the geography of 401 BC (the silted gulfs of the Maeander and Cayster, the Cilician
deltas), `docs/DECISIONS.md` says so. Not suitable for measurement: a coast simplified
at 1.5 km is an orientation aid. The one place the modern basemap is replaced is the
head of the Persian Gulf, next.

## Relief and rivers

**ETOPO 2022**, NOAA National Centers for Environmental Information, 15 Arc-Second
Global Relief Model, doi:10.25921/fd45-gt74, public domain (US government work); its
land heights come from the Copernicus GLO-30 DEM. Nine 15° tiles were cut to the map
box with `gdal_translate` (the command is in `data/raw/README.md`) and committed as
`data/raw/etopo2022_15s_box.tif`, 7200 × 4080 cells, Int16 metres. `scripts/fetch_terrain.py`
renders it as one greyscale hillshade (azimuth 315°, altitude 45°, vertical
exaggeration 2, a slope shade blended in) at the DEM's own resolution, which fits the
size budget, with every water cell flat; `data/terrain.json` records the parameters
and the sizes. Cite: NOAA National Centers for Environmental Information (2022), ETOPO
2022 15 Arc-Second Global Relief Model.

**HydroRIVERS v1.0**, Lehner, B. and Grill, G. (2013), "Global river hydrography and
network routing: baseline data and new approaches to study the world's large river
systems", *Hydrological Processes* 27(15): 2171–2186; https://www.hydrosheds.org.
Licence: the HydroSHEDS licence, free for non-commercial and commercial use with
attribution and the citation. The Europe and Middle East shapefile was clipped to the
box and cut to reaches of mean discharge of at least 1 m³/s (`ORD_FLOW` ≤ 6, 33,940
reaches) as `data/raw/hydrorivers_v10_box.geojson.gz`, which the licence does not let us
pass on by itself: `scripts/fetch_rivers.py` makes it and git ignores it. `scripts/fetch_geo.py` draws the
reaches of at least 10 m³/s at the fine level (geometry only) and, from its
`NAMED_RIVERS` table, one main stem per river place Xenophon names, identified by hand
against the discharge and the modern course; the route inference (Wave 8) prices the
same reaches as barriers. The identifications that are the conventional one among
several (the Teleboas as the Karasu of Muş, the Harpasus as the Çoruh, Book IV's
Phasis as the upper Aras, the sources of the Euphrates as the Murat headwaters nearest
the point) are marked so in the file; the Physcus is left undrawn because the Adhaim and
the Diyala are both read for it, and the Marsyas, Carsus, Dardas and Mascas are too
small for the data or not separate rivers.

## The head of the Persian Gulf, c. 400 BC

**Geyer and Sauvage 2020**: B. Geyer and M. Sauvage, the maps of the head of the Gulf
through time in M. Sauvage (ed.), *Atlas historique du Proche-Orient ancien*, Les Belles
Lettres, 2020, as digitised by Arthur de Graauw for his synthesis map of the ancient
Tigris and Euphrates (Ancient Ports – Ports Antiques, ancientportsantiques.com, file
`TigrisEuphrates.kml`), licence CC BY 4.0. Committed as
`data/raw/gulf_delta_geyer_sauvage_2020_degraauw.geojson` (KML converted to GeoJSON,
geometry untouched; see `data/raw/README.md`).

- What is taken: the feature `Ancient coastline 700-300 BC` (the yellow line on de
  Graauw's map), and the river courses `R Tigris Modern`, `R Pasitigris` (the last reach
  of the Tigris from Qurnah to the bay head), `R Euphrates, Purattum, Buranun 3000 BC`
  below Nasiriyah, `R Eulaeus, Ulai, Ulaya` (the Karun's course K2) and `R Choaspes`
  (the Karkheh). `scripts/seed_paleo.py` selects them, reverses the rivers to run
  downstream, cuts them at the reconstructed coast, clips them to the replace boxes,
  simplifies with Douglas-Peucker at the basemap's 0.015° (vertices kept or dropped,
  never moved) and writes `data/paleo.json`, which carries the same licence. Every line
  there names its feature, a confidence and a note; the file's `meta.not_drawn` lists
  the features left out and why (the earlier coastlines and courses, the canals, the
  Dez, the Karun's other tracks).
- The Euphrates course is labelled 3000 BC in the file (after Adams 1981) and is the
  only Euphrates the file has; below Nasiriyah de Graauw carries it to a mouth at
  Teredon (Diridotis), which Nearchus reached at the mouth of the Euphrates in 325 BC
  (Arrian, *Indica* 41.6–8). It is drawn at `low` confidence and said so.
- De Graauw's own notes on the features cite Adams 1981, Aqrawi 2001, Heyvaert and
  Baeteman 2007, Heyvaert 2012 and 2013, Pournelle 2003 and 2007, Salles 2012 and
  Walstra 2010; the descriptions are in the raw file.

**The gulfs of Miletus and Ephesus** come from AWMC's open water, base and Classical layer
(`data/raw/awmc_open_water_classical_miletus_ephesus.geojson`, ODbL 1.0), through
`scripts/seed_paleo_aegean.py`. `data/paleo_aegean.json` is a derivative database and is under
ODbL too, unlike the rest of `data/`; the pages carry the credit.

**The Tigris above Baghdad and the Euphrates by Babylon** come from Olof Pedersén's *ANE Waters*
(`data/raw/ane_waters_pedersen_ancient.geojson`, CC BY 4.0), through `scripts/seed_paleo_rivers.py`.

**The added lakes** come from AWMC's `inland_water` (`data/raw/awmc_inland_water_lakes.geojson`, ODbL 1.0),
Copais from ETOPO 2022, through `scripts/seed_paleo_lakes.py`; `data/paleo_lakes.json` is under ODbL too.

**The AWMC/Barrington shoreline** (`data/raw/gulf_shoreline_awmc_barrington.geojson`,
from `AWMC/geodata`, ODbL 1.0) is committed for comparison and is not used: its
Classical-period line is essentially the modern coast and its northern embayment is
coded Late Antique only. Nothing in `data/paleo.json` or the outputs derives from it,
so nothing inherits its share-alike licence.

**The reconstructions the map does not follow**, and what they would have looked like,
are summarised in `docs/ROADMAP.md` (Wave 4) and `docs/DECISIONS.md` from the papers
in the author's `refs/paleo/` (git-ignored): de Morgan 1900 and Hansman 1978 (the
classic account), Sanlaville 1989, Heyvaert and Baeteman 2007. This session did not
read those papers; it followed the owner's decision and the digitised file.

## Territories of peoples and nations

`data/areas.json` holds 23 polygons: 22 from two open-licence maps on Wikimedia Commons
(Wave 6, written by `scripts/fetch_regions.py`), and the Carduchi argued from the text
(Wave 5). The maps are committed under `data/raw/` with their licences in
`data/raw/README.md`; `docs/SOURCE_REVIEW.md` records why these and not others.

- **Ancient Regions Greece and Asia-en.svg**, by UndercoverClassicist, Wikimedia Commons,
  https://commons.wikimedia.org/wiki/File:Ancient_Regions_Greece_and_Asia-en.svg,
  **CC BY 4.0**. Twelve polygons: Arcadia, Boeotia, Achaea, Acarnania, Thessaly,
  Magnesia, Aenis, Dolopia, the Troad, the Aeolis, Ionia and the Peloponnese. Each is
  the map's border polygonised with the Natural Earth coast; the georeferencing is an
  affine on Pleiades control points refined by iterative closest point against the
  Natural Earth coastline (median 2.3 km, p90 11.1 km). These polygons are CC BY 4.0,
  attribution as above.
- **Achaemenid-satrapies.svg**, by Cattette, Wikimedia Commons,
  https://commons.wikimedia.org/wiki/File:Achaemenid-satrapies.svg, **CC BY-SA 4.0**,
  after Bruno Jacobs, "Achaemenid Satrapies", *Encyclopaedia Iranica* (2006). Ten
  polygons: Armenia, Media, Cappadocia, Assyria, Babylonia, Syria, Greater Phrygia,
  Lydia, Cilicia and Thrace, each the piece of the map's raster that carries the
  satrapy's label, traced and inverse-projected through a conic fitted on the map's
  graticule (median 0.6 km, p90 1.1 km), the sea sides Natural Earth's. **These ten
  polygons are derived from a CC BY-SA 4.0 work and are themselves CC BY-SA 4.0**: anyone
  redistributing `data/areas.json`, or a map built from it, carries the share-alike
  condition for them, with attribution to Cattette and to Jacobs. The map embeds AWMC
  coastlines and Pleiades names as rasters; none of that geometry enters the data (the
  sea sides are Natural Earth), so nothing inherits ODbL from it.
- **Map Anatolia ancient regions-en.svg**, by FrozenCourgette, Wikimedia Commons,
  **CC BY-SA 3.0**: sources nothing, because it holds no region geometry; used only to
  check that its region labels sit within reach of our centroids
  (`data/areas.json` `meta.fits.anatolia`). Nothing derives from it.
- **Natural Earth** (above) for every sea side, and its admin-0 countries for the land
  the Greek borders are polygonised against.
- **Pleiades** (above): control points for both fits, and the member-place hulls used
  only as a cross-check (`checks.pleiades_hull`).
- **AWMC regional-name linework** (`data/raw/awmc_regional_names_linework.geojson`,
  ODbL 1.0): the Barrington Atlas label arcs, consulted as a cross-check
  (`checks.awmc_arc`) and never copied; nothing in `data/areas.json` derives from it.
- **Xenophon's text**, cited by section and resolving in `dist/anabasis.html`, for the
  Carduchi: the Carduchian mountains entered from the Tigris (4.1.2–3) and bounded by
  the Centrites, "the frontier river between Armenia and the country of the
  Carduchians" (4.3.1), seven days across (4.3.2); and, as the kept alternatives of
  Cilicia and the Peloponnese, the Cilician plain "shut in on all sides by a steep and
  lofty wall of mountains from sea to sea" (1.2.22) with its two Gates, and the basemap
  coast closed across the Isthmus.

The peoples the text alone describes (the Pontic and Armenian peoples, the Thracian
tribes, Parrhasia, Teuthrania) and the regions no usable map bounds (Mysia, Lycaonia,
Pisidia, Paphlagonia, Bithynian Thrace, Phoenicia, Egypt, Persia, Hyrcania, Arabia, the
Delta) stay labels alone; `docs/DECISIONS.md` lists them with the reason each.

## Roads and the line of march

**Itiner-e**, static version 2024 (v1.3): P. de Soto, A. Pažout, T. Brughmans et al.
(2025), "Itiner-e: a high-resolution dataset of roads of the Roman Empire", *Scientific
Data*; Zenodo, https://doi.org/10.5281/zenodo.17122148; CC BY 4.0. The 4,971 segments in
the map box, reprojected and simplified to 50 m, are committed as
`data/raw/itinere_roads_2024_box.geojson.gz` with `Type` (main or secondary) and
`Segment_s` (Certain, Conjectured, Hypothetical). `scripts/infer_route.py` uses them as
an attractor on the cost surface (a factor of 0.6 to 0.95 on cells within 1 km of a
segment, Certain main roads lowest) and runs every leg with and without them: the
network is that of c. AD 150, five centuries after the march, so its relevance is
tested per leg and recorded, never assumed. No dataset of Achaemenid or earlier roads
exists (`docs/SOURCE_REVIEW.md`); the Royal Road is known from Herodotus 5.52–53 as
stations and distances and nothing is drawn for it.

**HydroRIVERS** (above) enters the inference a second time, as linear barriers: every
reach of at least 10 m³/s costs a crossing, and every reach of 300 m³/s or more cannot
be crossed except at a stage that is a river place or a via point.

**ETOPO 2022** (above) is the surface the paths are walked on, with **Tobler's hiking
function** (W. Tobler, "Three presentations on geographical analysis and modeling",
NCGIA Technical Report 93-1, 1993) for the walking time.

**Paradeisopoulos**, "Route and Parasangs in Xenophon's Anabasis", *GRBS* 54 (2014)
220–254, CC BY 3.0, frames the parasang diagnostic: Herodotus' parasang of 30 stadia
(about 5.3 km) fits the highways, and a figure near 3 km an hour's march on rough
ground. It enters `data/legs.json` only as a note on the leg to Pylae, never as a clue;
his identifications enter `data/reconstructions.json` (below).

## The reconstructions (Wave 9)

`data/reconstructions.json` records what researchers identify about the places the
army passed, as cited waypoints the inference uses as attractors (a factor of 0.8 per
agreeing source on cells within 3 km of a waypoint, never below 0.5, run with and
without) and as notes where no coordinate can be had. Only sources that can be read
from `data/raw/` are cited, with the page; an author's drawn line on a copyrighted map
is never traced; a recollection without a page is never a waypoint.

- **W. F. Ainsworth**, *Travels in the Track of the Ten Thousand Greeks* (London 1844);
  public domain; the archive.org OCR text (`travelsintrackt00ainsgoog`) committed as
  `data/raw/ainsworth_1844_travels_archive_ocr.txt`, pages from its running heads. He
  walked the route from Cilicia to Trebizond. 51 waypoints, 29 notes.
- **J. Rennell**, *Illustrations (chiefly geographical) of the History of the Expedition
  of Cyrus* (London 1816); public domain; the archive.org OCR text (`10216448bsb`) as
  `data/raw/rennell_1816_illustrations_archive_ocr.txt`. The first reconstruction, in
  geographical miles and bearings. 41 waypoints, 44 notes.
- **I. K. Paradeisopoulos**, "A Chronology Model for Xenophon's Anabasis", *GRBS* 53
  (2013) 645–686, and "Route and Parasangs in Xenophon's Anabasis", *GRBS* 54 (2014)
  220–254; CC BY 3.0; the PDFs as `data/raw/paradeisopoulos_2013_grbs.pdf` and
  `_2014_grbs.pdf`. 22 waypoints from the 2013 paper, 15 notes from both.

(The counts above are Wave 9's; `meta.counts` in the file, rewritten by every build, is
the current tally.) Wave 12's task G (2026-11-04, `docs/TRAVELLERS.md`) added five
public-domain sources, each Project Gutenberg's file cloned from the GITenberg mirror on
GitHub and committed unedited (gzipped) under `data/raw/`, cited by the printed page:

- **G. Grote**, *A History of Greece*, vol. IX (New York 1880), chapters LXIX–LXXI and
  the Appendix to ch. LXX; `data/raw/grote_1880_history_of_greece_vol9_gutenberg51182.htm.gz`.
  A historian's own identifications (Pylae four miles below Hit, the battlefield below
  Felujah, the villages of Parysatis on the Lesser Zab, Gymnias at Gümüşhane) and the
  only reachable record of Chesney, Kinneir, Hamilton and Koch, whose views are notes at
  second hand. 12 waypoints, 21 notes.
- **A. H. Layard**, *Discoveries among the Ruins of Nineveh and Babylon* (New York 1853);
  `data/raw/layard_1853_discoveries_nineveh_babylon_gutenberg39897.htm.gz`. The route
  from the Zab ford to the Teleboas, walked: Nimrud, Kouyunjik, Batnai, Zakho, Fynyk,
  Funduk, Tilleh, Bitlis. 9 waypoints, 6 notes.
- **H. F. B. Lynch**, *Armenia: Travels and Studies* (London 1901), both volumes;
  `data/raw/lynch_1901_armenia_vol1_gutenberg51492.htm.gz` and `…vol2_gutenberg53568.htm.gz`.
  1 waypoint (the camp at Trebizond), 1 note.
- **I. L. Bird**, *Journeys in Persia and Kurdistan*, vol. II (London 1891);
  `data/raw/bird_1891_journeys_persia_kurdistan_vol2_gutenberg38828.htm.gz`. 1 waypoint
  (the entry into Armenia by the plain of Rahwan), 1 note.
- **E. Talbot**, the notes to his translation, *Expédition des dix mille* (Paris 1872);
  `data/raw/talbot_1872_expedition_des_dix_mille_gutenberg70846.txt.gz`, cited by note
  number, the file having no pages. 4 waypoints, 1 note.

Their coordinates use the same three gazetteers and the HydroRIVERS stems of
`data/geo.json` for an author's distance along a river (Grote's Pylae, trench and
battlefield, Layard's Zab ford). Kinneir (1818), Chesney (1850), Hamilton (1842), Tozer
(1881) and Koch (1850) could not be reached from the cloud; all were read locally since
(below).

Koch was read locally on 2026-11-06 (`docs/TRAVELLERS.md`, the last section):

- **K. Koch**, *Der Zug der Zehntausend nach Xenophons Anabasis, geographisch erläutert*
  (Leipzig: J. C. Hinrichs 1850); public domain. The OCR text of the Google Books scan on
  archive.org (`bub_gb_ewZYAAAAcAAJ_2`) is committed unedited as
  `data/raw/koch_1850_zug_der_zehntausend_ocr.txt.gz` and cited by the printed page. Koch
  was a botanist who crossed Armenia and Pontus in 1843–44. He gives the warm spring at
  Baskan, the villages in Gümgüm (Varto), Gymnias perhaps at Ardanuç, the Kaçkar for
  Theches, Caenae at Assur, Thapsacus opposite Raqqa and the Centrites crossed below
  Siirt, and he puts the Chalybes on the route. 53 waypoints, 30 notes.

The papers on Theches were read locally on 2026-12-25 (`docs/TRAVELLERS.md`, the last
section); the files and their links are in `data/raw/README.md`:

- **W. Strecker** and **H. Kiepert**, *Beiträge zur geographischen Erklärung des Rückzuges
  der Zehntausend* (Berlin 1870), public domain. Strecker 7 waypoints and 4 notes, Kiepert
  2 and 2. Their later notes (*ZGE* 5, 1870; 18, 1883) are cited in the entries.
- **M. P. Briot**, *JRGS* 40 (1870) 463–473, where he is misprinted Rorit; public domain.
  3 waypoints, 2 notes.
- **S. G. Brennan and C. J. Tuplin**, "Theches: an elusive mountain", *Anatolian Studies*
  73 (2023) 129–149, doi:10.1017/S0066154623000054, CC BY 4.0. 6 waypoints, 1 note.

The remaining travellers were read locally on 2026-12-25 (`docs/TRAVELLERS.md`, the last
section), from the OCR text of archive.org's scans; all are public domain:

- **F. R. Chesney**, *The Expedition for the Survey of the Rivers Euphrates and Tigris*
  (2 vols, London 1850): the whole march, on his own survey of the two rivers.
  40 waypoints, 11 notes.
- **J. M. Kinneir**, *Journey through Asia Minor, Armenia, and Koordistan* (London 1818).
  19 waypoints, 9 notes.
- **W. J. Hamilton**, *Researches in Asia Minor, Pontus, and Armenia* (2 vols, London
  1842): Phrygia and the Pontic coast. 11 waypoints, 3 notes.
- **H. F. Tozer**, *Turkish Armenia and Eastern Asia Minor* (London 1881).
  4 waypoints, 5 notes.
- **W. M. Ramsay**, *The Historical Geography of Asia Minor* (London 1890): Cyrus' detour
  through Phrygia. 6 waypoints, 0 notes.

The coordinates of the waypoints come from three places, each named in the waypoint's
`coord_method`: the author's own figures (a distance and bearing from a town, a point on
a river he names, Ainsworth's table of observed positions, p. 237); **Natural Earth 10m
populated places** (v5.1.2, the GitHub mirror, public domain) for modern towns;
**Pleiades** (the `places.csv` of the isawnyu/pleiades-datasets mirror, CC BY) for
ancient sites and the modern places their records name; and three confluences read off
**HydroRIVERS**. Where none of these reached a place the author names (Hınıs, Pasinler,
Kağızman, Aydıntepe, Sandıklı and the like), the identification was a note with the
reason, never a guessed coordinate. On 2026-11-04 the owner admitted a third gazetteer
for those villages: **GeoNames** (geonames.org, CC BY 4.0), an extract of its country
dumps for the map box committed as `data/raw/geonames_box.tsv.gz`
(`scripts/fetch_geonames.py`), cited in a waypoint by its geonameid. Lendle, Manfredi, Mitford, Brennan, the Landmark
edition and Reade remain uncited: in copyright and unreachable from the session.

**Xenophon's text**, through `data/legs.json`: every stage and parasang figure
(44 parasang counts in 60 figures), every halt and every clue is cited to the section
mark in force where Dakyns' sentence stands, computed by `scripts/seed_legs.py` from a
verbatim phrase.

## Worth consulting for the next pass

- **Pleiades** — now consulted (above); the next pass is a human reading of the
  entries with a large `distance_km`, and of the places Pleiades has no entry for.
- **The Barrington Atlas of the Greek and Roman World** — the standard cartographic
  reference, including for the disputed Armenian and Pontic stretches; the AWMC label
  arcs derived from it are now consulted as a cross-check, and its plates would be the
  source for the regions still without a polygon (Mysia, Lycaonia, Pisidia, Paphlagonia,
  Bithynia) and for the eastern half of Armenia.
- **Natural Earth** — already the basemap; its `ne_10m_ocean` and land polygons would
  allow a filled sea, and later releases may add rivers this box lacks.
- **Geyer and Sauvage 2020** in the original, for the extent of the Chaldaean lake and
  the marshes, which the digitised file has only as a point.
- Commentaries on the *Anabasis* for the route arguments, particularly the Carduchian
  passage, the location of Theches, and the crossing points on the upper Euphrates:
  Lendle 1995, Manfredi 1986, Brennan 2005 and the Landmark edition would add their
  identifications to `data/reconstructions.json` once a session can read them, with
  the page; Kiepert's maps are public domain and on archive.org (Koch 1850 is read, above).
- A gazetteer for the modern villages of eastern Anatolia (Hınıs, Pasinler, Kağızman,
  Aydıntepe) that the two allowed ones lack, so that the reconstructions' notes without
  a coordinate can become waypoints.
