# Context for Claude Code

## What this is

A set of self-contained pages built from one dataset: the places named in Xenophon's
*Anabasis*. The dataset is the substance of the project; the pages are viewers for it.
Four outputs in `dist/`, all from `python3 scripts/build.py`: the interactive map, a
CSS-only SVG map, the text of the *Anabasis* in Dakyns' translation with every section
anchored, and a provenance page for the coordinates. `docs/ROADMAP.md` fixes the anchor
scheme, the data files and the build layout every output shares; `docs/STATUS.md` says
where the work stands; `docs/SOURCE_REVIEW.md` records every external source evaluated,
chosen, kept as second best or rejected, so consult it before searching for one. Read
them before changing anything structural.

## Rules of the road

**Never hand-edit anything in `dist/`.** It is all generated. Edit `src/map.template.html`,
the `scripts/build_*.py` that renders the page, or the data, and run
`python3 scripts/build.py`. The template holds exactly one `__DATA__` placeholder and
exactly one `__GEO__` placeholder, each inside its own `<script type="application/json">`
tag.

**Never hand-edit `data/anabasis_dakyns.json`.** It is `scripts/fetch_text.py`'s parse of
the committed Gutenberg file, `data/raw/pg1170.txt`, which is never edited either. Fix
the parser and re-run it.

**`data/provenance.json` is seeded, then curated.** `scripts/fetch_pleiades.py` writes it
and overwrites it on re-run; lasting hand decisions go into the script's
`EXTRA_CANDIDATES` table or into an entry's `reasoning` with the script left alone.
`data/name_index.json` works the same way with `scripts/seed_name_index.py` and its
`EXTRA` and `NOT_FORMS` tables. `docs/NAME_REPORT.md` is written by the build; do not
edit it.

**Never hand-edit `data/geo.json` either.** It is the Natural Earth basemap, produced by
`python3 scripts/fetch_geo.py` (network, shapely) and committed so that the build stays
offline. To change the box, tolerance or exclusions, change the constants at the top of
that script and re-run it; the file's `meta` block records what it was made with.

**`data/paleo.json` is seeded, then curated, like provenance.** `scripts/seed_paleo.py`
writes it from the committed Gulf reconstruction in `data/raw/` and overwrites it on
re-run; which lines are taken, the replace boxes and what is deliberately left out are
its `LINES`, `BOXES` and `NOT_DRAWN` tables. The substitution of the modern basemap
happens in `common.substitute_paleo`, once, when the build loads the data; every output
draws `ctx.geo` (substituted) and never `ctx.geo_modern`. Don't draw the reconstruction
as an overlay: it is the coast.

**Run the build before saying you're done.** It validates as well as builds, checks
every link in every output, and rewrites `meta.counts` so the numbers in the file can't
drift from the data. Running it twice must give no diff.

**Keep every output self-contained.** One file each, no bundler, no framework, no
runtime fetch, no local storage. The only external request is the Google Fonts
stylesheet. The SVG has no script element at all.

**Dependencies.** The pages have none. Python packages that are free and pip-installable
are fine in the `scripts/fetch_*.py` scripts (list them in `requirements.txt`: shapely,
numpy, scipy, pyproj, pillow, scikit-image today); keep
`scripts/build.py` and everything it imports (`common.py`, every `build_*.py`) on the
standard library so a plain rebuild needs only `python3`.
The rule is that the map stays replicable with free software.

**Don't invent coordinates or mentions.** Every named place in the dataset is a name
Xenophon actually writes and every mention paraphrases something in the text. The seven
places that failed that test (Marathon, Gambrium, the Taurus and four more) are
`context: true`: background labels with a note, no mentions. An `alternatives` entry
needs a citable source; the seeded ones are Pleiades points. If you can't source it, leave it out and say the gap
exists. Where a location is disputed, that goes in `coord_confidence`, not into a more
confident-looking number. Every mention cites its passage in `refs`; find the passage
in `data/anabasis_dakyns.json` and cite the section mark in force there.

**Peoples and nations are labels, and their prominence is derived.** A place of feature
type `people/territory`, `region` or `district` is drawn as a label in spaced capitals on
both maps, never as a ring; `common.prominence()` reads whether the army met it on its
own ground off its mentions (`route` or `route_nearby`), and `common.people_label()` makes
the label. Don't add a prominence flag to the data. `data/areas.json` carries a polygon
only where a cited open-licence map draws the region or a citable source lets an extent
be argued (23 today: 22 from the two Commons maps, the Carduchi argued), each with its
provenance in `docs/DECISIONS.md`; everywhere else the label alone is the honest
rendering. Never draw a boundary nobody has argued for.

**`data/areas.json` is seeded, then curated, like provenance.** `scripts/fetch_regions.py`
writes every entry that has a `map` field and overwrites them on re-run (it needs the
network for Natural Earth and the Pleiades mirror, and the packages in
`requirements.txt`); entries without a `map` are hand-digitised and are kept. Lasting
decisions go into the script's tables (`REGIONS`, `SATRAPIES`, `SATRAPY_NOT_USED`,
`NOTES`, `CONTROL`, `SEED`, `HULLS`, `ARCS`), never into the file. The three source
maps and the AWMC linework under `data/raw/` are never edited. What each map turned
out to hold is in the script's docstring: the Anatolia map has no region geometry, the
satrapy map's borders are rasters, the Greek map is vector. A satrapy polygon is the
map's labelled piece and nothing else; the Pleiades hulls and the AWMC arcs are
consulted for the `checks`, and the AWMC geometry (ODbL) is never copied. Polygons from
the satrapy map are CC BY-SA 4.0 and `docs/SOURCES.md` says so.

**Don't quote the translations at length.** The `detail` strings are short paraphrases
on purpose, and should stay that way. The one place the translation appears in full is
`dist/anabasis.html`.

**Citations are `book.chapter.section`** and resolve through `common.TextIndex`; nothing
else should compute an anchor. Anchors exist for every marginal section number in the
Gutenberg text, most of which sit mid-paragraph; see `docs/ROADMAP.md`.

## Shape of the data

`data/places.json` is `{meta, places[]}`. Each place:

```jsonc
{
  "id": "trapezus",              // stable slug, referenced by ANCHORS in the template
  "name": "Trapezus",
  "alt_names": ["Trebizond"],    // optional
  "feature_type": "city",        // city | river | region | pass | people/territory | ...
  "modern": "Trabzon, Turkiye",
  "lat": 41.0015, "lon": 39.7178,
  "coord_confidence": "high",    // high | medium | low | region
  "route_sequence": 65,          // 1..97 position on the march, or null
  "context": true,               // only on the seven places Xenophon never names: background labels,
  "note": "...", "see": ["3.2.11"],   //   no mentions, no route stage; note says why, see cites the allusion
  "alternatives": [{"lat": 41.67, "lon": 39.98, "source": "Pleiades 874492", "uri": "...", "note": "..."}],
                                 // optional: sourced rival locations, lit on hover (seed_alternatives.py)
  "mentions": [                  // at least one (none on a context object)
    {"kind": "route", "book": 4, "detail": "...", "person": "...",   // person only on *_origin
     "refs": ["4.8.22"], "ref_note": "..."}   // refs required; ref_note only where the text falls short
  ]
}
```

Mention kinds: `route`, `route_nearby`, `person_origin`, `contingent_origin`, `referenced`.
`docs/DATA.md` has the full field reference for this file, for `anabasis_dakyns.json`,
for `provenance.json`, for `paleo.json` and for `areas.json`; `scripts/common.py` is the
enforcing copy.

## Shape of the build

- `scripts/common.py` — paths, the projection (`px`, `py`, the same constants as the
  template), loading, validation, `TextIndex` (anchors and citation resolution),
  `substitute_paleo()` (the Gulf head of c. 400 BC drawn into the basemap, the dropped
  modern coast kept in `geo["dropped"]` for the dotted line), `theme_css()` (the colour
  tokens lifted from the template), `check_links()`.
- `scripts/build.py` — loads, validates, calls each `build_<output>.build(ctx)`, builds
  `index.html`, checks the links across all outputs (the map's fragments are the place
  ids, handled in script), writes `dist/` and `docs/NAME_REPORT.md`. `--check` does
  everything but write.
- Cross-links use the file names in `common.OUTPUTS` and the anchors `common.TextIndex`
  resolves; the map page gets its citation-to-anchor table inlined by `build_map.py`
  (`meta.ref_anchors`) and never resolves a citation itself.
- `common.named()` / `common.context_of()` split the places; every list, count, index
  and marker uses the named ones, and the context objects are drawn as labels only.
- `common.is_people()`, `prominence()`, `people_label()`, `peoples_in_list_order()` and
  `validate_areas()` are the peoples-and-nations rules; `build_map.py` inlines the
  derived `people`, `prominence`, `label` and `area` fields so the page derives nothing.
- `scripts/fetch_regions.py` — authoring time, network: georeferences the two usable
  Commons maps, polygonises or traces their regions, cross-checks and writes
  `data/areas.json`; `build_map.py` inlines `area.alternatives`, `licence` and `fit`.
- `scripts/build_<output>.py` — one per output, each importable and runnable alone.
  They render HTML by string building with `common.esc`; there is no template engine.

## Shape of the page

`src/map.template.html` is one file: CSS in `<style>`, all logic in one IIFE. Roughly in
order:

- **Projection** — equirectangular, standard parallel 38°N. `px(lon)`, `py(lat)`.
- **`GEO`** — the inlined basemap: `coasts` (polylines), `rivers` and `lakes` (named,
  with `pts`), all `[lon, lat]`, with the Gulf head already substituted, and `dropped`
  (the modern coast and lake outlines the reconstruction replaced). Drawn into `scene`
  as the dropped modern shore dotted, then rivers, then lakes, then coasts. The legend
  line for the reconstruction comes from `GEO.meta.paleo.legend`.
- **`SEAS`** — hand-placed sea labels. Still hand-placed on purpose.
- **`ANCHORS`** — ids whose labels show at every zoom.
- **Two SVG groups** — `scene` is transformed for zoom (grid, water, the argued areas,
  route path); `overlay` is untransformed, and markers and labels get their positions
  computed in JS so they stay a constant size. Anything added to the map must pick a
  side.
- **`peopleNode()`** — a people or nation is a label in the overlay, its rect the hit
  and selection target; `draw()` places the people labels after the settlement labels
  have claimed their space, trying `OFFSETS` in order and hiding a label that finds no
  room (never the selected or hovered one). `measure()` reads the label boxes once and
  again when the web font arrives.
- **Transform state** — `tx`, `ty`, `k`, written only through `setT()`, which clamps and
  batches into one `requestAnimationFrame`.
- **`draw()`** — the single render path. Everything that changes the view ends here.
- **`bringIntoView()` / `panTo()`** — pan at the current zoom. Deliberately never touch
  `k`: the zoom level belongs to the viewer.

`scripts/build_svg.py` reads `ANCHORS` out of the template, and every other page reads
the theme tokens out of it, so renaming either breaks the build loudly rather than
silently drifting.

## Conventions

- Theme tokens on `:root`, redefined for `prefers-color-scheme: light` and
  `[data-theme="light"]`. Colors come from tokens, never literals.
- `prefers-reduced-motion` is respected; the intro line-draw and the pan glide both
  check it.
- Plain ES5-ish JS, no build tooling, no transpiling.
- Keyboard: the place list is the accessible path to selection. Keep it working.

## Known weak points

- The desert leg (Corsote → Pylae → Wall of Media) and the Armenian rivers are the least
  certain parts of the route. Don't tidy them into false precision.
- The basemap is Natural Earth 1:10m simplified at 0.015°: good to orient by, not to
  measure against. It is also modern geography. Miletus and Ephesus sit inland of the
  drawn coast because their gulfs have silted; that is correct, not a data error.
- The coast at the head of the Persian Gulf is a reconstruction, not Natural Earth:
  Geyer and Sauvage 2020, the 700–300 BC line, an atlas-scale synthesis that other
  reconstructions disagree with (`docs/DECISIONS.md`). The Euphrates below Nasiriyah
  there is the source's 3000 BC course carried forward, at `low` confidence. Don't tidy
  either into the modern line, and don't move places to meet them.
- Natural Earth has no line for several rivers Xenophon names (Cydnus, Sarus, Chalus,
  Zab, Centrites, Teleboas, Harpasus, Colchian Phasis). Their river places stand with no
  river under them. Don't move the places to the nearest line; it is a different river.
  `docs/DECISIONS.md` lists the offsets.
- Modern reservoirs and canals are filtered out in `fetch_geo.py`. If a new Natural Earth
  release adds more, extend the exclusion lists there rather than editing `geo.json`.
- Cunaxa is not Xenophon's name for the battlefield; it comes from Plutarch. The dataset
  says so in `meta.notes`.
- The Gutenberg text has one footnote marker without a footnote ("(3)" after Cleanor in
  II.5). The parser leaves it as text. Do not "fix" it by inventing a note.
- Pleiades places Thapsacus 735 km from ours and Gymnias 127 km away. Those are
  recorded on the provenance page, not resolved; do not move the points to match.
