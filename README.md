# Anabasis Map

An interactive map of every place Xenophon names in the *Anabasis* — 169 of them, 97 on
the line of march from Sardis to Pergamum — with the mentions that attach to each, and
seven more places drawn as background for context; the
text of the *Anabasis* in Dakyns' translation, anchored by section; a static SVG of the
same map; and a provenance page saying where every coordinate came from.

Every output is one self-contained file. No framework, no runtime fetch. Open anything
in `dist/` in a browser and it works.

```
data/places.json            the dataset — the real work lives here
data/anabasis_dakyns.json   the text, structured (generated from data/raw/pg1170.txt)
data/provenance.json        per-place sourcing: Pleiades match, distance, method, reasoning
data/name_index.json        surface forms of place names in the text -> place ids (seeded by script, hand-curated)
data/geo.json               the basemap: Natural Earth coasts, rivers and lakes, clipped and simplified
data/paleo.json             the head of the Persian Gulf c. 400 BC, drawn in place of the modern basemap (seeded by script, hand-curated)
data/areas.json             territories of peoples and nations: a polygon where a cited map draws the region (scripts/fetch_regions.py) or the text lets an extent be argued (hand)
data/raw/pg1170.txt         Project Gutenberg eBook #1170, Dakyns' translation, as downloaded
data/raw/*.geojson          the digitised Gulf reconstructions (Geyer and Sauvage 2020 via de Graauw; AWMC for comparison), as obtained
src/map.template.html       the interactive map: markup, CSS, and the map code, with __DATA__ and __GEO__ slots
scripts/build.py            validates everything, builds every output and index.html, checks every link, writes docs/NAME_REPORT.md
scripts/common.py           what the outputs share: projection, loading, validation, citations, link checking
scripts/build_map.py        dist/anabasis_map.html   the interactive map
scripts/build_text.py       dist/anabasis.html       the text
scripts/build_provenance.py dist/provenance.html     the provenance page
scripts/build_svg.py        dist/anabasis_map.svg    the static map, CSS only, no script
scripts/fetch_text.py       parses the Gutenberg file into data/anabasis_dakyns.json (offline; --download to refetch)
scripts/fetch_pleiades.py   matches places to Pleiades and seeds data/provenance.json (network)
scripts/fetch_regions.py    georeferences the two Commons region maps and writes the sourced polygons of data/areas.json (network)
scripts/seed_name_index.py  seeds data/name_index.json from the names and the text (offline)
scripts/fetch_geo.py        regenerates data/geo.json from Natural Earth (network)
scripts/seed_paleo.py       seeds data/paleo.json from the committed Gulf reconstruction (offline)
requirements.txt            what fetch_geo.py needs (shapely); everything else needs nothing
dist/                       the built outputs (committed, so the repo is usable without running anything)
docs/DATA.md                field-by-field description of the data files
docs/DECISIONS.md           why things are the way they are, and what is known to be shaky
docs/SOURCES.md             the text, the gazetteer, the basemap: where everything came from
docs/ROADMAP.md             the plan and the conventions every output shares
docs/STATUS.md              what is done, in progress, skipped
docs/NAME_REPORT.md         capitalised words in the text the name index did not link, for review (written by the build)
CLAUDE.md                   context for Claude Code
```

## Build

```bash
python3 scripts/build.py           # validate data/, rebuild every output in dist/, check links
python3 scripts/build.py --check   # the same, writing nothing
python3 scripts/build_text.py      # any one output on its own
```

Python 3.9+, standard library only, offline. The build fails loudly on duplicate ids,
gaps in the route sequence, out-of-range coordinates, unknown mention kinds, mentions
outside books 1–7, citations that do not resolve in the text, provenance entries that
do not line up with the places, basemap vertices outside the clipping box, and any link
in any output whose target does not exist. Running it twice produces no diff.

## Basemap

The coasts, rivers and lakes come from Natural Earth (public domain), fetched at
authoring time and committed as `data/geo.json`, so a plain rebuild never touches the
network. To regenerate it, for a new Natural Earth release or a different box or
tolerance:

```bash
pip install -r requirements.txt    # shapely, for the clipping and simplification
python3 scripts/fetch_geo.py       # downloads ~22 MB of GeoJSON, writes data/geo.json
python3 scripts/build.py
```

Everything that can be made from free software, is: `fetch_geo.py` pins a release tag of
the Natural Earth GitHub mirror and depends on nothing but Python and shapely.

At the head of the Persian Gulf the modern shoreline is not the ancient one, and the
map draws the coast of about 400 BC there instead: Geyer and Sauvage's 700–300 BC
coastline (*Atlas historique du Proche-Orient ancien*, 2020), as digitised by A. de
Graauw (CC BY 4.0) and committed under `data/raw/`. `scripts/seed_paleo.py` turns it
into `data/paleo.json`; the build drops the modern geometry inside a box and draws the
reconstruction as the coast, with the Tigris entering at the head of the bay and the
Euphrates at a separate mouth near Teredon, and draws the modern shoreline it replaced
(the Shatt al-Arab, Faw, Bubiyan, Lake Hammar) as a thin dotted line underneath. Both
maps get the same result. Why this reconstruction and not another is in
`docs/DECISIONS.md`.

## Text and provenance

The text is Project Gutenberg eBook #1170, H. G. Dakyns' translation, committed
unchanged as `data/raw/pg1170.txt` and parsed by `scripts/fetch_text.py` into
`data/anabasis_dakyns.json`. `dist/anabasis.html` shows it with the section numbers in
the margin and an anchor on every one of them: `anabasis.html#4.7.21` is Book IV,
chapter 7, section 21, where the sea is sighted. Every place name in it links to the
map (`data/name_index.json` says which words are which place), and every mention on
the map links back to its passage, so `anabasis_map.html#trapezus` and
`anabasis.html#4.8.22` are two ends of the same thread. `dist/index.html` links the four
outputs.

`data/provenance.json` records, for each place, the Pleiades entry that matches it by
name and proximity, the distance between the two points, the method behind our
coordinates and a sentence of reasoning. `scripts/fetch_pleiades.py` seeds it from
Pleiades (via the project's GitHub mirror when pleiades.stoa.org is not reachable);
`dist/provenance.html` shows it. Nothing was moved to fit; see `docs/SOURCES.md`.

## Viewing

```bash
open dist/anabasis_map.html                      # macOS
xdg-open dist/anabasis_map.html                  # Linux
python3 -m http.server -d dist 8000              # or serve it
```

The pages load two typefaces from Google Fonts; everything else is inline. Offline they
fall back to system faces and are otherwise unaffected. The SVG opens in a browser on
its own: hover a marker for its record, or open `anabasis_map.svg#trapezus` to
highlight a place.

## What the map does

- The brass line follows `route_sequence` 1 → 97 in order.
- The slider walks the march stage by stage, hiding everything not yet reached.
- Clicking a place opens its record: position, certainty, and every mention Xenophon
  attaches to it, tagged by kind and book.
- A checkbox drops the 77 places he only refers to, leaving the march alone.
- Pan and zoom are the viewer's; selecting a place never changes the zoom level, and
  only pans when the place is off-screen.
- The hash names the selected place: `anabasis_map.html#trapezus` opens on Trapezus,
  and selecting a place writes its id to the hash without adding a history entry.
- Each mention's citations link to the passage in the text; each place links to its
  provenance entry and to the SVG map.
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

Treat the coordinates as three different things. 40 places are secure archaeological
sites. 30 are approximate. 53 are regional centroids standing in for peoples and
territories rather than settlements, and are drawn as labels rather than points. The
remaining 53 are reconstructed from Xenophon's own stage-and-parasang counts and are
drawn as hollow rings on the map because they may be out by a great deal — Gymnias, Mount Theches, Corsote, Pylae and Charmande worst of
all. The line between Corsote and the Wall of Media is a confident-looking guess.

The coastlines, rivers and lakes are Natural Earth 1:10m data, simplified for a map
that is read at the scale of a whole march. They are the modern shoreline and the modern
river courses, which are not everywhere the ancient ones, except at the head of the
Persian Gulf, where the coast is a reconstruction of about 400 BC and its Euphrates the
least certain line on the map. See `docs/DECISIONS.md`.
