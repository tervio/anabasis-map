# Anabasis Map

An interactive map of every place Xenophon names in the *Anabasis* — 176 of them, 99 on
the line of march from Sardis to Pergamum — with the mentions that attach to each.

The output is one self-contained HTML file. No build step beyond inlining the data, no
framework, no runtime fetch. Open `dist/anabasis_map.html` in a browser and it works.

```
data/places.json          the dataset — the real work lives here
data/geo.json             the basemap: Natural Earth coasts, rivers and lakes, clipped and simplified
src/map.template.html     the page: markup, CSS, and the map code, with __DATA__ and __GEO__ slots
scripts/build.py          inlines both data files into the template, validates, fixes meta counts
scripts/fetch_geo.py      regenerates data/geo.json from Natural Earth (the only script that needs the network)
requirements.txt          what fetch_geo.py needs (shapely); build.py needs nothing
dist/anabasis_map.html    the built page (committed, so the repo is usable without running anything)
docs/DATA.md              field-by-field description of the dataset
docs/DECISIONS.md         why things are the way they are, and what is known to be shaky
docs/SOURCES.md           the text, editions, and where the coordinates and basemap came from
CLAUDE.md                 context for Claude Code
```

## Build

```bash
python3 scripts/build.py           # rebuild dist/ from data/ + src/
python3 scripts/build.py --check   # validate the data, write no page
```

Python 3.9+, standard library only, offline. The build fails loudly on duplicate ids,
gaps in the route sequence, out-of-range coordinates, unknown mention kinds, mentions
outside books 1–7, and basemap vertices outside the clipping box.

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

## Viewing

```bash
open dist/anabasis_map.html                      # macOS
xdg-open dist/anabasis_map.html                  # Linux
python3 -m http.server -d dist 8000              # or serve it
```

The page loads two typefaces from Google Fonts; everything else is inline. Offline it
falls back to system faces and is otherwise unaffected.

## What the map does

- The brass line follows `route_sequence` 1 → 99 in order.
- The slider walks the march stage by stage, hiding everything not yet reached.
- Clicking a place opens its record: position, certainty, and every mention Xenophon
  attaches to it, tagged by kind and book.
- A checkbox drops the 77 places he only refers to, leaving the march alone.
- Pan and zoom are the viewer's; selecting a place never changes the zoom level, and
  only pans when the place is off-screen.

## The state of the data

Treat the coordinates as three different things. 40 places are secure archaeological
sites. 30 are approximate. 53 are regional centroids standing in for peoples and
territories rather than settlements. The remaining 53 are reconstructed from Xenophon's
own stage-and-parasang counts and are drawn as hollow rings on the map because they may
be out by a great deal — Gymnias, Mount Theches, Corsote, Pylae and Charmande worst of
all. The line between Corsote and the Wall of Media is a confident-looking guess.

The coastlines, rivers and lakes are Natural Earth 1:10m data, simplified for a map
that is read at the scale of a whole march. They are the modern shoreline and the modern
river courses, which are not everywhere the ancient ones. See `docs/DECISIONS.md`.
