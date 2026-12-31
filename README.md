# Anabasis Map

**The map: https://tervio.github.io/anabasis-map/**

An interactive map of every place Xenophon names in the *Anabasis* — 195 of them, 94 on
the line of march from Sardis to Pergamum — with the mentions that attach to each, and
seven more places drawn as background for context; the
text of the *Anabasis* in Dakyns' translation, anchored by section; and a provenance page saying where every coordinate came from.

Every output is one self-contained file. No framework, no runtime fetch. Open anything
in `dist/` in a browser and it works.

```
data/places.json            the dataset — the real work lives here
data/anabasis_dakyns.json   the text, structured (generated from data/raw/pg1170.txt)
data/provenance.json        per-place sourcing: Pleiades match, distance, method, reasoning
data/name_index.json        surface forms of place names in the text -> place ids (seeded by script, hand-curated)
data/geo.json               the basemap: Natural Earth coasts, rivers and lakes at two levels of detail, HydroRIVERS rivers at the fine level, and the rivers Xenophon names
data/terrain.json           the relief under the map: resolution, method, blend, sizes; with relief.webp (the HTML map), relief.jpg (for the unpublished SVG) and terrain_mask.png (the vector-derived water mask) beside it
data/paleo.json             the head of the Persian Gulf c. 400 BC, drawn in place of the modern basemap (seeded by script, hand-curated)
data/paleo_aegean.json      the gulfs of Miletus and Ephesus in the Classical period, the same way (ODbL, unlike the rest; scripts/seed_paleo_aegean.py)
data/paleo_rivers.json      the Tigris above Baghdad and the Euphrates by Babylon in their ancient beds (scripts/seed_paleo_rivers.py)
data/paleo_lakes.json       lakes of c. 400 BC the basemap lacks, Copais among them (ODbL; scripts/seed_paleo_lakes.py)
data/lakes.json             the names of the lakes on the map, each with its earliest witness (hand-curated)
data/areas.json             territories of peoples and nations: a polygon where a cited map draws the region (scripts/fetch_regions.py) or the text lets an extent be argued (hand)
data/legs.json              the 70 legs between the point stages, the regions each passes with their extents, Xenophon's stages and parasangs, clues and constraints, cited, and the branches where the army divided (seeded by scripts/seed_legs.py, curated in its tables)
data/reconstructions.json   what Ainsworth 1844, Rennell 1816 and Paradeisopoulos 2013/2014 identify, as cited waypoints and notes (hand-curated, never seeded over)
data/episodes.json          the 183 episodes of the story, numbered by book, cited and placed, with the owner's highlights (hand-curated, never seeded)
data/route.json             the line of march inferred leg by leg, a marker on the line for every stage, with diagnostics (scripts/infer_route.py; never hand-edited)
data/questions.json         the open questions put to readers where the data stops for want of a source (hand-curated)
data/release.json           the version the About page states, where corrections go, the licences and the credits (hand-curated)
data/raw/pg1170.txt         Project Gutenberg eBook #1170, Dakyns' translation, as downloaded
data/raw/*.geojson          the digitised Gulf reconstructions (Geyer and Sauvage 2020 via de Graauw; AWMC for comparison), as obtained
data/raw/etopo2022_15s_box.tif, itinere_roads_2024_box.geojson.gz   the DEM and the Roman roads, cut to the map box
src/fonts/                  the two typefaces and their licences, inlined into every page by the build
src/preview.jpg             the picture a shared link shows, copied to dist/ by the build
src/map.template.html       the interactive map: markup, CSS, and the map code, with __DATA__ and __GEO__ slots
scripts/build.py            validates everything, builds every output and the About page, checks every link, writes docs/NAME_REPORT.md
scripts/common.py           what the outputs share: projection, loading, validation, citations, link checking
scripts/build_map.py        dist/index.html          the interactive map, the landing page
scripts/build_text.py       dist/anabasis.html       the text
scripts/build_provenance.py dist/provenance.html     the provenance page
scripts/build_svg.py        the map as a static SVG; not built or published, a possible follow-up
scripts/fetch_text.py       parses the Gutenberg file into data/anabasis_dakyns.json (offline; --download to refetch)
scripts/fetch_pleiades.py   matches places to Pleiades and seeds data/provenance.json (network)
scripts/fetch_geonames.py   cuts the GeoNames country dumps to the map box: data/raw/geonames_box.tsv.gz (network)
scripts/geonames_lookup.py  looks a name up in that extract, for coordinating a commentator's identification (offline)
scripts/fetch_regions.py    georeferences the two Commons region maps and writes the sourced polygons of data/areas.json (network)
scripts/seed_name_index.py  seeds data/name_index.json from the names and the text (offline)
scripts/fetch_rivers.py     makes the HydroRIVERS extract that fetch_geo.py and infer_route.py read, which the licence keeps out of the repository (network)
scripts/fetch_geo.py        regenerates data/geo.json from Natural Earth and HydroRIVERS (network)
scripts/fetch_terrain.py    makes the relief image, the water mask and data/terrain.json from the ETOPO DEM (network for the land polygons)
scripts/seed_legs.py        seeds data/legs.json from the text and its curated table (offline)
scripts/infer_route.py      infers data/route.json: a least-cost path per leg over the DEM through the regions passed, rivers as barriers, roads and reconstructions as tested attractors, never over water (offline, about two minutes)
scripts/seed_paleo.py       seeds data/paleo.json from the committed Gulf reconstruction (offline)
requirements.txt            what the fetch_*.py scripts need (shapely, numpy, tifffile, Pillow...); the build needs nothing
dist/                       the built outputs (committed, so the repo is usable without running anything)
docs/DATA.md                field-by-field description of the data files
docs/DECISIONS.md           why things are the way they are, and what is known to be shaky
docs/SOURCES.md             the text, the gazetteer, the basemap: where everything came from
docs/ROADMAP.md             the plan and the conventions every output shares
docs/STATUS.md              what is done, in progress, skipped
docs/NAME_REPORT.md         capitalised words in the text the name index did not link, for review (written by the build)
docs/EPISODES.md            the episode candidates as read in Wave 10, Phase 2, with their tiers (now data/episodes.json)
docs/MENTION_AUDIT.md       every mention and clue checked against its passage, with the fixes and proposals (Wave 10)
docs/CORRECTIONS.md         proposed corrections and alternatives for the owner's approval, with their effect on the line (Wave 10, Phase 8)
docs/EPISODE_LOCATIONS.md   proposed locations for the episodes not drawn, for the owner's approval (Wave 10, side task D)
docs/MISSING_PLACES.md      proposed entries for the 30 places Xenophon names that the dataset lacks, for the owner's approval (Wave 10, side task C)
CLAUDE.md                   context for Claude Code
```

## Build

```bash
python3 scripts/build.py           # validate data/, rebuild every output in dist/, check links
python3 scripts/build.py --check   # the same, writing nothing
python3 scripts/build.py --chords  # draw the straight chords between the stages instead of the inferred line, for comparison
python3 scripts/build_text.py      # any one output on its own
```

Python 3.9+, standard library only, offline. The build fails loudly on duplicate ids,
gaps in the route sequence, out-of-range coordinates, unknown mention kinds, mentions
outside books 1–7, citations that do not resolve in the text, provenance entries that
do not line up with the places, basemap vertices outside the clipping box, and any link
in any output whose target does not exist. Running it twice produces no diff.

## Working locally

The scripts that make the committed data (`scripts/fetch_*.py`, `scripts/seed_*.py`,
`scripts/infer_route.py`) need the packages in `requirements.txt`; the build does not.
Keep them in a virtual environment outside the Dropbox folder, so that machine-specific
files are neither synced nor committed, and so that the system Python, which refuses
package installs, is left alone:

```bash
python3 -m venv ~/.venvs/anabasis-map
~/.venvs/anabasis-map/bin/pip install -r requirements.txt
~/.venvs/anabasis-map/bin/python scripts/fetch_rivers.py    # once: the rivers are not in the repository
~/.venvs/anabasis-map/bin/python scripts/infer_route.py
```

Verified on 2026-10-01 (Python 3.12 on Ubuntu, against the cloud's Python 3.11):
`seed_legs.py` reproduces `data/legs.json` byte for byte; `infer_route.py` reproduces
`data/route.json` apart from the run date, the timings and the package versions in its
`meta` (42 s here, 126 s in the cloud); `fetch_terrain.py` reproduces the WebP relief and
the water mask byte for byte and the JPEG to within a few dozen bytes of its libjpeg
build, so a re-run touches `relief.jpg` and two sizes in `terrain.json` without changing
the picture. Re-run a script to change its result; otherwise leave the committed files.

Network: `fetch_geo.py`, `fetch_regions.py`, `fetch_terrain.py` (the Natural Earth land
polygons) and `fetch_pleiades.py` reach GitHub mirrors, `fetch_geonames.py` download.geonames.org; every other script reads
`data/raw/`. The sources a session may need to read are committed there too.

Dropbox: the folder, `.git/` and the git-ignored `refs/` included, syncs between
machines, so no second clone is needed; let Dropbox finish syncing before committing on
another machine, and do not work in two checkouts at once. The GitHub remote and the
cloud sessions stay available for later stages (`gh auth login` on a new machine);
`docs/ROADMAP.md` is the brief for either way of working.

## Basemap

The coasts, rivers and lakes come from Natural Earth (public domain), fetched at
authoring time and committed as `data/geo.json`, so a plain rebuild never touches the
network. They come at two levels: the coarse layers (simplified at 0.015°) that the
interactive map shows at the zooms of a whole march, and a fine level (0.003°, with
rivers from HydroRIVERS of at least 10 m³/s) that it switches to above a zoom
threshold. The rivers Xenophon names, most of which Natural Earth lacks (the
Cydnus, Sarus, Chalus, Great Zab, Centrites, Teleboas, Harpasus, both Phasis rivers),
are drawn at every zoom as one HydroRIVERS stem each, from a curated table in
`scripts/fetch_geo.py` that says which identification is secure and which is the
conventional one among several. To regenerate it, for a new Natural Earth release or a
different box or tolerance:

```bash
pip install -r requirements.txt    # shapely, for the clipping and simplification
python3 scripts/fetch_geo.py       # downloads ~22 MB of GeoJSON, writes data/geo.json
python3 scripts/build.py
```

Under the lines lies the relief: ETOPO 2022 (NOAA NCEI, public domain) at its own 15
arc-seconds, cut to the map box and committed under `data/raw/`, rendered by
`scripts/fetch_terrain.py` as one greyscale hillshade that both pages blend onto the
theme's land colour, so that one image serves the dark and the light theme and the
water keeps its colour. The water is cut out with a mask made from vectors (Natural
Earth land, the reconstructed Gulf head, the lakes), never from elevation, because the
Caspian and the Dead Sea lie below sea level. The image is inlined as a data URI (WebP);
the interactive map is about 3.9 MB on disk, under the budget of 8 MB that `docs/ROADMAP.md`
sets.

```bash
python3 scripts/fetch_terrain.py   # downloads the land polygons, writes terrain.json, relief.webp, relief.jpg, terrain_mask.png
```

Everything that can be made from free software, is: `fetch_geo.py` and
`fetch_terrain.py` pin a release tag of the Natural Earth GitHub mirror and depend on
nothing but Python and the packages in `requirements.txt`; the build depends on nothing.

The gulfs of Miletus and Ephesus, silted up since, are drawn as they were in the Classical
period, from the open-water data of the Ancient World Mapping Center (ODbL;
`scripts/seed_paleo_aegean.py`, `data/paleo_aegean.json`). The Tigris between Samarra and
Baghdad and the Euphrates by Babylon run in the beds they had then, after Olof Pedersén's
*ANE Waters* (CC BY 4.0; `scripts/seed_paleo_rivers.py`, `data/paleo_rivers.json`). Lakes since drained, or missing from Natural Earth, are added after the
Ancient World Mapping Center (ODbL; `scripts/seed_paleo_lakes.py`, `data/paleo_lakes.json`).

At the head of the Persian Gulf the modern shoreline is not the ancient one, and the
map draws the coast of about 400 BC there instead: Geyer and Sauvage's 700–300 BC
coastline (*Atlas historique du Proche-Orient ancien*, 2020), as digitised by A. de
Graauw (CC BY 4.0) and committed under `data/raw/`. `scripts/seed_paleo.py` turns it
into `data/paleo.json`; the build drops the modern geometry inside a box and draws the
reconstruction as the coast, with the Tigris entering at the head of the bay and the
Euphrates at a separate mouth near Teredon, and draws the modern shoreline it replaced
(the Shatt al-Arab, Faw, Bubiyan, Lake Hammar) as a thin dotted line underneath, with the modern course of a river Xenophon names. Why this reconstruction and not another is in
`docs/DECISIONS.md`.

## The line of march

The brass line is the most likely route, inferred rather than drawn by hand, and drawn
solid however uncertain: the uncertainty is said in words, in the sidebar's stage entry
and on the provenance page, not in the line. A stage is a point or a region
(`common.stage_kind`: a people, region or district is a region, 23 of the 94 stages).
`scripts/infer_route.py` finds, for each of the 70 legs between consecutive point
stages, the least-cost path over the ETOPO DEM, walking time by Tobler's hiking
function on the slope in the direction of travel, the water impassable from the
vector-derived mask (a march never crosses water; a leg is by sea only where the text
says so or no land path exists), every HydroRIVERS reach a barrier priced by its
discharge, and the regions the leg passes as constraints the path must enter, in order,
chained by dynamic programming over their extents (the `areas.json` polygon where the
text does not contradict it, else an argued disc, corridor or polygon, else unknown).
Two attractors are tested rather than assumed, each leg being run with and without
them: the Roman roads of Itiner-e (c. AD 150) and the researchers' reconstructions,
`data/reconstructions.json`, where what Ainsworth (1844), Rennell (1816) and
Paradeisopoulos (2013, 2014) identify is recorded as cited waypoints with coordinates
from the authors' own figures or a gazetteer. The text constrains, the scholars attract,
the terrain decides. What Xenophon says about each leg is in `data/legs.json`, seeded
from the text by `scripts/seed_legs.py` and curated in its tables: his stages and
parasangs, parsed from Dakyns' number words and cited, each figure with the span of
stages it is measured between; the clues; the constraints derived from them; the regions
passed with their extents. Every stage gets a marker on the line (`route.json`
`stages[]`): a point stage its own coordinate, a region the midpoint of the path's run
inside its extent, drawn as a small open mark and listed as "through Lycaonia".
Parasangs are a diagnostic, not a target: the file records the implied kilometres per
parasang for every count and flags the ones outside 4.5 to 6.5 km. A leg is `attested`
where the text names the way, `inferred` where the path meets no contradiction, and
`uncertain` where an endpoint is a reconstructed point or the diagnostics disagree with
the text; the interactive map can dash the uncertain legs on request. The provenance
page has the numbers per leg and the reconstructions considered; the method and the
table are in `docs/DECISIONS.md`. The stage coordinates never move.

```bash
python3 scripts/seed_legs.py       # re-seed data/legs.json from the text and the script's tables
python3 scripts/infer_route.py     # re-infer data/route.json (about two minutes, deterministic)
python3 scripts/build.py
```

## Text and provenance

The text is Project Gutenberg eBook #1170, H. G. Dakyns' translation, committed
unchanged as `data/raw/pg1170.txt` and parsed by `scripts/fetch_text.py` into
`data/anabasis_dakyns.json`. `dist/anabasis.html` shows it with the section numbers in
the margin and an anchor on every one of them: `anabasis.html#4.7.24` is Book IV,
chapter 7, section 24, where the sea is sighted. (Dakyns' edition prints only some of the
standard numbers, so a citation of an unprinted section lands on the last one printed
before it.) Every place name in it links to the
map (`data/name_index.json` says which words are which place), and every mention on
the map links back to its passage, so `index.html#trapezus` and
`anabasis.html#4.8.22` are two ends of the same thread. `dist/about.html` links the four
outputs.

`data/provenance.json` records, for each place, the Pleiades entry that matches it by
name and proximity, the distance between the two points, the method behind our
coordinates and a sentence of reasoning. `scripts/fetch_pleiades.py` seeds it from
Pleiades (via the project's GitHub mirror when pleiades.stoa.org is not reachable);
`dist/provenance.html` shows it. Nothing was moved to fit; see `docs/SOURCES.md`.

## Viewing

```bash
open dist/index.html                             # macOS
xdg-open dist/index.html                         # Linux
python3 -m http.server -d dist 8000              # or serve it
```

Everything is inline, the two typefaces (`src/fonts/`) included: the pages ask no other server for
anything and look the same offline.

## What the map does

- The brass line follows the stages in order, as the most likely route inferred leg by
  leg from the text, the terrain and the reconstructions (`data/route.json`): solid
  whatever its confidence, dotted over the water where the army sailed. Where the army
  divided, the line is Xenophon's own body's and the others' ways are thin (dotted by
  sea): Menon into Cilicia, the sick by sea from Trapezus and Cerasus, the Arcadians and
  Cheirisophus from Heraclea. A region the march passed through (Lycaonia, the Carduchi) is a label,
  not a point, with a small open marker on the line where the path enters its extent;
  the sidebar lists it as "through Lycaonia". The "show uncertainty" toggle dashes the
  uncertain legs.
- The slider walks the march stage by stage, hiding everything not yet reached, and
  draws each leg up to the marker of the stage reached.
- A scale bar in kilometres and in the book's units, parasangs and stadia, follows the
  zoom. It is true at 38°N, the projection's standard parallel, and says so. The parasang is the conventional 30
  stadia at Dakyns' 5.63 km, and the bar says that Xenophon's own is sometimes shorter
  (`docs/DECISIONS.md`).
- Clicking a place opens its record: position, certainty, and every mention Xenophon
  attaches to it, tagged by kind and book.
- A checkbox drops the 97 places he only refers to, leaving the march alone.
- Pan and zoom are the viewer's; selecting a place never changes the zoom level, and
  only pans when the place is off-screen.
- The hash names the selected place: `index.html#trapezus` opens on Trapezus,
  and selecting a place writes its id to the hash without adding a history entry.
- Each mention's citations link to the passage in the text; each place links to its
  provenance entry.
- Places whose location is disputed carry sourced alternative points; hovering or
  selecting the place lights them up, dashed, with the explanation on the point.
- Peoples and nations (50: the Carduchi, Armenia, Cilicia, Lydia, the Greek regions...)
  are labels in spaced capitals, not points: at full weight where the army met them on
  their own ground (24, derived from their mentions), smaller and muted where they are
  only mentioned (26, under the same checkbox). They have their own section in the
  list. 23 of them carry an extent, drawn as a soft dashed area: 22 as two open-licence
  maps on Wikimedia Commons draw the region (a map of the Greek regions, CC BY 4.0, and
  a map of the Achaemenid satrapies after Jacobs, CC BY-SA 4.0), georeferenced by
  `scripts/fetch_regions.py` with the fit's residual recorded on each, and the Carduchi
  argued from the text; the rest are labels alone, because no citable source bounds
  them. Cilicia and the Peloponnese keep their earlier argued outlines as alternatives,
  dotted while the place is lit.
- Places Xenophon never names (Marathon, the Taurus, Gambrium and four more) are
  background labels, like the coastlines of regions the army never saw: drawn for
  context, never listed or selected, with their explanation as a tooltip.

## The state of the data

Treat the coordinates as three different things. 55 places are secure archaeological
sites. 39 are approximate. 54 are regional centroids standing in for peoples and
territories rather than settlements, and are drawn as labels rather than points. The
remaining 54 are reconstructed from Xenophon's own stage-and-parasang counts and are
drawn as hollow rings on the map because they may be out by a great deal — Gymnias, Mount Theches, Corsote, Pylae and Charmande worst of
all. The line between Corsote and the Wall of Media is uncertain for that reason, as is
every leg that starts or ends at such a point; it is drawn solid all the same, and each
stage's entry says in a sentence how its leg was inferred and why it is uncertain.

The coastlines, rivers and lakes are Natural Earth 1:10m data, simplified for a map
that is read at the scale of a whole march, with a finer level for the zooms at which a
single leg is read, and the relief under them is a modern DEM. They are the modern
shoreline and the modern river courses, which are not everywhere the ancient ones,
except at Miletus and Ephesus and at the head of the Persian Gulf, where the coast is a
reconstruction; the Gulf's Euphrates is the least certain line on the map. See `docs/DECISIONS.md`.

## Corrections, versions and licences

The About page states the version (`data/release.json`); `docs/CHANGES.md` logs what changed
in each, and every decision behind the data is in `docs/DECISIONS.md`, open to revision.
Where the data stops for want of a source, the provenance page's open questions
(`data/questions.json`) say what would settle it. Corrections, best with their source,
go to the repository's issues. `docs/RELEASE.md` is the checklist for publishing a
version.

Everything is by tervio under CC BY-SA 4.0 (`LICENSE`), the share-alike inherited from the
satrapy map ten region outlines derive from. What is public domain or under its own
licence is listed in `LICENSE-DATA.md` and in the credits on the About page.
