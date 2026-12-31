# Context for Claude Code

## What this is

A set of self-contained pages built from one dataset: the places named in Xenophon's
*Anabasis*. The dataset is the substance of the project; the pages are viewers for it.
Three outputs in `dist/`, all from `python3 scripts/build.py`: the interactive map (the
landing page, `index.html`), the text of the *Anabasis* in Dakyns' translation with every section
anchored, and a provenance page for the coordinates; `about.html` introduces them. `docs/ROADMAP.md` fixes the anchor
scheme, the data files and the build layout every output shares; `docs/STATUS.md` says
where the work stands; `docs/SOURCE_REVIEW.md` records every external source evaluated,
chosen, kept as second best or rejected, so consult it before searching for one;
`docs/SOURCES_WANTED.md` lists the studies still to be got. Read
them before changing anything structural.

## Rules of the road

**Never hand-edit anything in `dist/`.** It is all generated. Edit `src/map.template.html`,
the `scripts/build_*.py` that renders the page, or the data, and run
`python3 scripts/build.py`. The template holds exactly one `__DATA__` placeholder, one
`__GEO__` placeholder and one `__TERRAIN__` placeholder, each inside its own
`<script type="application/json">` tag.

**Never hand-edit `data/anabasis_dakyns.json`.** It is `scripts/fetch_text.py`'s parse of
the committed Gutenberg file, `data/raw/pg1170.txt`, which is never edited either. Fix
the parser and re-run it. The owner's rule: Gutenberg quirks do not show in the outputs.
Where the transcription departs from the printed edition it was made from (Dakyns, *Works*,
vol. I, Macmillan 1890, `data/raw/dakyns_1890_vol1_ocr.txt.gz`, collated in full in
`docs/COLLATION.md`), the print's words go into the parser's `ERRATA` (a misprint, a
word dropped, misread or added) and a note it lost into `LOST_NOTES`; each section number stands at the words its
section begins with (`SECTION_STARTS`, read against Brownson's Loeb translation, because
the file prints the numbers beside nearby lines); the text page gives transliterated
Greek in italics and curly quotes. Dakyns' own spellings stay.

**`data/provenance.json` is seeded, then curated.** `scripts/fetch_pleiades.py` writes it
and overwrites it on re-run; lasting hand decisions go into the script's
`EXTRA_CANDIDATES` table or into an entry's `reasoning` with the script left alone.
`data/name_index.json` works the same way with `scripts/seed_name_index.py` and its
`EXTRA`, `NOT_FORMS`, `IGNORE` and `OPEN` tables: a word that is not a place goes into
`IGNORE`, a form of a place into `EXTRA`, and a word that may name a place the index
cannot link into `OPEN` with the note saying why. `docs/NAME_REPORT.md` is written by
the build and lists the open questions with their notes; do not edit it.

**Never hand-edit `data/geo.json` either.** It is the Natural Earth basemap, produced by
`python3 scripts/fetch_geo.py` (network, shapely) and committed so that the build stays
offline, at two levels: the coarse layers (0.015°) and `fine` (0.003°, with rivers from
HydroRIVERS) that the interactive map switches to above its zoom threshold; plus
`named_rivers`, one HydroRIVERS stem per river place, drawn at every zoom. To change
the box, tolerances or exclusions, change the constants at the top of that script and
re-run it; the river identifications live in its `NAMED_RIVERS` table (anchor reach,
`secure`, `conventional` or `none` with the reason); the file's `meta` block records
what it was made with. The build warns for a river place more than 5 km from its line
and for one with no line; the point is never moved to meet the line.

**The HydroRIVERS extract is never committed.** `data/raw/hydrorivers_v10_box.geojson.gz` is git-ignored:
its licence forbids passing the data on by itself. `scripts/fetch_rivers.py` makes it; the build does not need it.

**`data/terrain.json`, `data/relief.webp`, `data/relief.jpg` and `data/terrain_mask.png`
are generated** by `python3 scripts/fetch_terrain.py` (network for the Natural Earth
land polygons; numpy, tifffile, Pillow, shapely) from the committed ETOPO DEM and never
hand-edited. The water mask is derived from vectors, never from elevation: Natural Earth
land, minus the ancient water inside each `paleo.json` coast box (the box split by the
reconstructed coast, the modern sea's side taken), minus the lakes the basemap draws.
The relief is one greyscale image, water flat at mid-grey, that both pages blend onto
the land colour (`--land`) with `mix-blend-mode` (tokens `--relief-blend`, `--relief-opacity`
per theme); the build inlines it as a data URI and checks the dimensions, the bbox and
that places lie on land. Keep the interactive map under 8 MB;
the build warns above it.

**`data/paleo.json` is seeded, then curated, like provenance.** `scripts/seed_paleo.py`
writes it from the committed Gulf reconstruction in `data/raw/` and overwrites it on
re-run; which lines are taken, the replace boxes and what is deliberately left out are
its `LINES`, `BOXES` and `NOT_DRAWN` tables. The substitution of the modern basemap
happens in `common.substitute_paleo`, once, when the build loads the data; every output
draws `ctx.geo` (substituted) and never `ctx.geo_modern`. Don't draw the reconstruction
as an overlay: it is the coast.

**`data/paleo_aegean.json` is generated and under ODbL.** `scripts/seed_paleo_aegean.py` makes it
from the AWMC extract in `data/raw/`; the boxes, islands and what is left out are in its tables.
Never copy its geometry into another data file: it is separate because its licence is
(`LICENSE-DATA.md`). `data/paleo_rivers.json` (CC BY 4.0) is generated the same way by
`scripts/seed_paleo_rivers.py`, which is run again after `fetch_geo.py`; `data/paleo_lakes.json` (ODbL, the
lakes Natural Earth lacks, Copais first) by `scripts/seed_paleo_lakes.py`, whose `NOT_DRAWN` says why the lake
of Antioch is absent. `data/lakes.json`, the lakes' names, is curated by hand; a lake is a label, not a place. `ctx.paleos` is the list of all
reconstructed regions. After a change to any
reconstruction run `fetch_terrain.py` (the mask), then `infer_route.py`.

**Stages are points or regions, and the line runs between the points.**
`common.stage_kind()` derives it from the feature type: a `people/territory`, `region` or
`district` is a region (23 of 94 stages), everything else a point. A region stage keeps
its number, mentions and label but is never an endpoint, a via point or a snapped point
of the inference: a leg runs between consecutive point stages (70 legs) and the regions
between them are constraints the path must enter, in order, each with an extent in
`legs.json` `through` (the `areas.json` polygon where the text does not contradict it,
else an argued disc, corridor or polygon with its sources, else `unknown`, which
constrains nothing). The region's coordinates are its label's position and never move
for the inference's sake.
Every stage gets a marker on the line in `route.json` `stages[]`; nothing is written
back to `places.json`. The first and last stages are points; the build fails otherwise.

**`data/legs.json` is seeded, then curated, like provenance.** `scripts/seed_legs.py`
writes it from the text and overwrites it on re-run; every lasting decision (mode,
figures and their spans, halts, clues, constraints, notes, the regions' extents) lives
in the script's `LEGS` and `REGIONS` tables, each clue with a verbatim `find` phrase from
Dakyns that the seeder cites from the text. Nothing from a commentary goes into `clues`;
a commentator's view goes into `notes` with its citation.

**No sea without a citation.** `mode` is `march` or `sail`. A leg is `sail` only where
the text says the body whose line we draw went by ship (`sail.why: cited`, with the
passage) or where no land path joins its ends (`must have been`). The line is the main
body's, Xenophon's own where the army split (the owner's rule). Every other large body
that went its own way between two point stages is a **branch** (`legs.json`
`branches[]`, from the `BRANCHES` table of `seed_legs.py`, the cases D1 to D4 of
`docs/DECISIONS.md`), cited like a leg, run like a leg, drawn thin on both maps (dotted
by sea); a small party out and back from a camp is not a branch, though it may be an
episode. The one exception is the raid on Asidates (D29; the owner, 2026-12-31): the march ends at Pergamum,
stage 94, and the raid is a **sortie**, a branch that leaves and returns to one stage by the places in
its `via` (`common.is_sortie()`, `sortie_places()`): they have no number, and stand after the last
stage in the lists under the raid's name. A march leg whose body first went by ship has a `voyage` to its landing, cited,
the landing argued with its source (leg 55). A march path or branch never touches
a water cell of the mask: `infer_route.py` fails if one does. A stage that lies in the
sea on the mask is routed from the nearest land cell for the search only, the distance
recorded; an unroutable leg is drawn as its chord, never by sea.

**`data/reconstructions.json` is curated by hand and never seeded over.** It records
what researchers identify about the places the army passed, as cited waypoints the
inference uses as attractors (never as hard via points), and as notes where no
coordinate can be had. Cite only what can be read from `data/raw/`, with the page; an
author's identification is a fact to cite, an author's drawn line on a copyrighted map
is never traced, a recollection without a page is a note marked unverified, never a
waypoint. A coordinate comes from the author's own figures, from a name looked up in
Natural Earth populated places, Pleiades or GeoNames (the committed extract
`data/raw/geonames_box.tsv.gz`, written by `scripts/fetch_geonames.py`, searched with
`scripts/geonames_lookup.py`; admitted by the owner on 2026-11-04 for the villages the
other two lack), or from a georeferenced public-domain map, and the waypoint says which. The build validates the file.

**`data/episodes.json` is curated by hand and never seeded.** The episodes of the story,
each numbered by its book (`II.3`, a number kept once given), cited, and placed at a
place, at a share along a leg or a branch, in a region or nowhere, with a note saying
why. A stage the text describes but does not name counts as named for the episode it
is the halt of (the owner's answer to E1 of `docs/EPISODE_LOCATIONS.md`). Its
`highlights` list, by number, is the owner's choice of what the interactive map shows at
every zoom; change the list, not the code. An episode is drawn (a
diamond beside the place, token `--episode`) only where its location is `high`; the rest
stay in the lists with their note until a location is found. Don't raise a confidence to
get an episode drawn.

**Never hand-edit `data/route.json`.** It is the line of march inferred by
`python3 scripts/infer_route.py` (numpy, scipy, tifffile, Pillow, shapely; about two
minutes) from the DEM, the mask, the rivers, the roads, the reconstructions and
`legs.json`; the parameters and package versions are in its `meta`, and every leg is run
with and without the roads and with and without the reconstructions, the movement
recorded. To change the line, change `legs.json` (through `seed_legs.py`),
`reconstructions.json` or the script's parameters and re-run. The stage coordinates
never move: where the inference or a researcher argues against a point, that is a
diagnostic in the file and on the provenance page, until the owner approves a sourced
correction (Phase 8 moved seven points that way, each with its old position and sources
in its provenance `reasoning`; `docs/DECISIONS.md`). Both maps draw the route from this
file and nothing else, **every march leg solid whatever its confidence**: the most
likely route is the reader's aid, and the uncertainty is said in words (`confidence`,
`why_uncertain`, `sentence`) in the sidebar and on the provenance page; the interactive
map's "show uncertainty" toggle dashes the uncertain legs, off by default.
`python3 scripts/build.py --chords` draws the straight chords instead, for comparison.

**`data/release.json` and `data/questions.json` are curated by hand.** The first is the
version the About page states (the other pages carry no version line, the
owner's choice of 2026-12-31), the issues URL, the licence (CC BY-SA 4.0 for everything of the project's own, by "tervio", never the owner's name) and the credits; the second the
open questions the provenance page puts to readers, legs named by their two stages so a
renumbering never breaks them. Publishing a version follows `docs/RELEASE.md`, and every
revision gets an entry in `docs/CHANGES.md`. The repository is public since
31 December 2026, and every push to `master` publishes `dist/` at https://tervio.github.io/anabasis-map/ through
`.github/workflows/pages.yml`, which refuses pages that `data/` does not build. The archive with the old history
(`tervio/anabasis-map-archive`) stays private. Never change a visibility or push a tag without the owner's word.

**Run the build before saying you're done.** It validates as well as builds, checks
every link in every output, and rewrites `meta.counts` so the numbers in the file can't
drift from the data. Running it twice must give no diff.

**Keep every output self-contained.** One file each, no bundler, no framework, no
runtime fetch, no local storage. No external request at all: the fonts are
inlined from `src/fonts/` by `common.font_css()` (`__FONTS__` in the template), the files as Google serves them.

**The SVG map is set aside (the owner, 2026-12-31).** `scripts/build_svg.py OUT.svg` still
makes it, but it is not built, published or linked, and it need not follow changes to the
interactive map: don't revise it, and don't add it back, until the owner takes it up. Where
this file says "both maps", only the interactive one counts for now.

**Dependencies.** The pages have none. Python packages that are free and pip-installable
are fine in the `scripts/fetch_*.py`, `seed_*.py` and `infer_route.py` scripts (list
them in `requirements.txt`: shapely, numpy, scipy, pyproj, pillow, scikit-image, tifffile
today); keep `scripts/build.py` and everything it imports (`common.py`, every
`build_*.py`) on the standard library so a plain rebuild needs only `python3`.
The rule is that the map stays replicable with free software. Run those scripts from a
virtual environment outside the Dropbox folder, `~/.venvs/anabasis-map` (README,
"Working locally"): the system Python refuses installs and a venv inside the folder
would sync.

**Don't invent coordinates or mentions.** Every named place in the dataset is a name
Xenophon actually writes and every mention paraphrases something in the text, except the
stages the text describes but does not name (the snow plain, the underground villages),
which carry a descriptive name the owner asked for, with the country as Xenophon names it
("Snowy plain in Armenia"), its source in the provenance entry's `reasoning`. The seven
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
  "route_sequence": 65,          // 1..94 position on the march, or null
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
  `about.html`, checks the links across all outputs (the map's fragments are the place
  ids, handled in script), writes `dist/` and `docs/NAME_REPORT.md`. `--check` does
  everything but write.
- Cross-links use the file names in `common.OUTPUTS` and the anchors `common.TextIndex`
  resolves; the map page gets its citation-to-anchor table inlined by `build_map.py`
  (`meta.ref_anchors`) and never resolves a citation itself.
- `common.stage_kind()`, `point_stages()`, `region_stages()` and `legs_between()` are
  the stage rules; `validate_legs()`, `validate_route()` (with `marker_in_extent()`)
  and `validate_reconstructions()` enforce Wave 9's invariants; `route_for_drawing()`
  gives both maps the legs and the stage markers.
- `common.named()` / `common.context_of()` split the places; every list, count, index
  and marker uses the named ones, and the context objects are drawn as labels only.
- `common.validate_episodes()`, `episode_drawn()`, `episodes_for_drawing()` and
  `book_extents()` are the episode rules: what is drawn, where, from which stage, and
  the box each book of the menu zooms to; the build inlines the result, the pages derive
  nothing, and the map's `#ep-<id>` fragments are checked as virtual ids.
- `common.is_people()`, `prominence()`, `people_label()`, `peoples_in_list_order()` and
  `validate_areas()` are the peoples-and-nations rules; `build_map.py` inlines the
  derived `people`, `prominence`, `label` and `area` fields so the page derives nothing.
- `scripts/fetch_regions.py` — authoring time, network: georeferences the two usable
  Commons maps, polygonises or traces their regions, cross-checks and writes
  `data/areas.json`; `build_map.py` inlines `area.alternatives`, `licence` and `fit`.
- `build_provenance.py`'s `TERMS` is the fixed vocabulary of the leg and branch cards
  (Wave 10, Phase 6): the method summary defines each term once with an anchor
  `#term-<key>`, a card links every term it uses, and the build fails on a term the
  summary does not define. Cards are `#leg-N` and `#branch-<id>`.
- `scripts/build_<output>.py` — one per output, each importable and runnable alone.
  They render HTML by string building with `common.esc`; there is no template engine.

## Shape of the page

`src/map.template.html` is one file: CSS in `<style>`, all logic in one IIFE. Roughly in
order:

- **Projection** — equirectangular, standard parallel 38°N. `px(lon)`, `py(lat)`.
- **`GEO`** — the inlined basemap: `coasts` (polylines), `rivers` and `lakes` (named,
  with `pts`), all `[lon, lat]`, with the reconstructed regions already substituted, and `dropped` (the modern coast, lake outlines and named rivers' courses they replaced, drawn dotted); `fine`, the same
  layers at 0.003° with HydroRIVERS rivers, shown above `FINE_ZOOM` instead of the
  coarse ones; `named_rivers`, the rivers Xenophon names, drawn at every zoom. Drawn
  into `scene` as the dropped modern shore dotted, then rivers, then lakes, then
  coasts. The legend line for the reconstruction comes from `GEO.meta.paleo.legend`.
- **`TERRAIN`** — the relief image as a data URI, placed by the bbox over a
  land-coloured rect (`--land`) and blended (`--relief-blend`, `--relief-opacity`).
- **`GEO.sea`** — the sea, drawn over the relief and under the grid in the lakes' colour
  (`--water`): the coasts closed round the box edge by `common.sea_rings()` in the build,
  filled even-odd, at both levels, and checked against the water mask by
  `validate_sea()`. Beyond the basemap box there is no land or sea, only the page's
  `--ground`.
- **`ROUTE`** — the legs of the line of march from `data/route.json` and its stage
  markers: one path per leg in `gRoute`, every march leg solid, sail legs dotted, a
  leg with a voyage dotted to its landing, the branches thin under the legs (dotted by
  sea, shown by the slider in step with the main line), uncertain legs dashed only under the "show
  uncertainty" toggle; the stage slider shows the legs up to the marker of the stage
  reached (a region's marker is a vertex of its leg), the intro draws one solid overlay
  path and then hands over to the legs. A region stage's marker is a small open mark in
  the overlay at `stages[].point`, its label staying where it is. The page infers
  nothing: the sentence it shows for a stage is the leg's `sentence`.
- **Play** (`play()`, `pause()`, `playTick()`, `showHead()`) — the button left of the stage counter: the march over
  the widest view in `PLAY_MS`, each stage's time half fixed and half by the square root of its length, the slider
  in step; `head` is the place between two stages, shown by its own two paths and a dot, and `setStage()` drops it
  unless `playStep` says the march itself moved on. Pausing opens the card of the last place or its episodes;
  while it plays the place's name stands where that card will open (`showNow()`, `marchWest()`), and `SPEEDS` is the speed button's round.
- **`SEAS`** — hand-placed sea labels. Still hand-placed on purpose.
- **`scaleBar()`** — the scale bar: the last group in the overlay, rebuilt from `draw()`
  only when the zoom or the viewport changes; kilometres over one baseline, parasangs
  and their stadia under it (stadia alone once a parasang no longer fits), each unit the
  largest value of its ladder no longer than a third of the viewport (kilometres on
  1, 1.5, 2, 3, 5, 7.5, so always between a fifth and a third; whole parasangs and
  stadia on 1, 2, 3, 5); at the bottom right, hidden under 420 px. `PARASANG_KM` and
  `STADIA_PER_PARASANG` sit beside the projection constants (`docs/DECISIONS.md`).
- **The legend** — a `<details>`, closed at first unless the fitted march clears it
  (`openLegendIfClear()`, measured against the line, not a window size). `fit()` leaves
  a strip at the foot for the scale bar (`scaleRoom()`), whose caption becomes a tooltip on
  a map under 860 px high. An upright tablet has no scale bar (`noScale()`; the owner, 2027-01-01),
  and the march has the full height; `hold()` keeps the march in view at the least zoom.
- **`EPISODES`** — the episodes (`DATA.episodes`, `DATA.meta.books`): one diamond per
  location in the overlay, above and to the left of the place's marker; the highlights at
  every zoom, every drawn one above `EP_ZOOM` or when its book
  is chosen; the stage slider shows one once its stage is reached. The sidebar's
  "Episodes" tab lists all of them by book, a highlight in heavier type, one not drawn
  muted. The **book menu** is the one control that sets `k`, because the viewer asks it
  to: it fits the book's stretch of the march and shows that book's episodes.
- **`ANCHORS`** — ids whose labels are placed first and show at every zoom, room or not.
- **Two SVG groups** — `scene` is transformed for zoom (grid, water, the argued areas,
  route path); `overlay` is untransformed, and markers and labels get their positions
  computed in JS and one scale, `overlaySize()`, that grows slowly with the zoom (1 to
  1.6). Anything added to the map must pick a side.
- **`layoutLabels()`** — where every label goes, in map pixels, run by `draw()` only when
  the zoom or what is shown changes, never for a pan: a place's label takes the best of
  the eight `spotsFor()` clear of labels, markers and diamonds, or is left out until there
  is room (shown on hover and when selected). No zoom switches labels on: whatever has
  room is named, in one order (anchors, peoples met, stages, peoples mentioned, places
  mentioned, context). A label is a target like its marker; the class `hot` underlines and
  rings what is under the pointer, to say that a click opens its record. Anything new in the overlay that a label
  must avoid goes into `markBoxes`.
- **`TRAIL`** — the stages in order, then the sortie's places: `trailRow()` puts links to the previous and the next at the foot
  of a place's card (and of an episode card headed by its place), pinned there while a long card scrolls, and `wireTrail()` makes them work.
- **`peopleNode()`** — a people or nation is a label in the overlay, its rect the hit
  and selection target; `layoutLabels()` places the people labels at the nearest clear one of `OFFSETS`, and hides a label that
  finds no room (never the selected or hovered one). `measure()` reads the label boxes once and
  again when the web font arrives.
- **Transform state** — `tx`, `ty`, `k`, written only through `setT()`, which clamps and
  batches into one `requestAnimationFrame`. The view never leaves the basemap box:
  `minZoom()` is the zoom at which the box still covers the map, `within()` holds the pan.
  The pointer is captured only once a drag has begun (`DRAG_PX`); captured at the press,
  it takes the click away from the marker.
- **`draw()`** — the single render path. Everything that changes the view ends here.
- **`bringIntoView()` / `panTo()`** — pan at the current zoom. Deliberately never touch
  `k`: the zoom level belongs to the viewer.

Every other page reads the theme tokens out of the template, so renaming one breaks the build loudly rather than
silently drifting.

## Conventions

- Built for Chrome, Firefox and Safari, in that order, from an iPad (touch, upright or
  lying) upward. The map is not meant for phones (the owner, 2026-12-31): don't spend
  layout on them.
- Place names are ancient (as the humanities write them) or modern, never a nineteenth-century
  spelling, except where the named source is the subject. The `modern` line of a place puts
  "modern" before the first name that differs from 400 BC; Turkey, not Turkiye; Turkish letters
  except Istanbul and Izmir; Euxine (Black Sea) (`docs/DECISIONS.md`, "Ancient names, modern names").
- Lines of prose run to `--measure` (234 mm: the 170 mm of an A4 text column, enlarged until 12 pt is our 22 px; change the two together), hyphenated, and are justified only where the
  column is about 600 px or wider; notes, lists and panels stay ragged.
- Theme tokens on `:root`, redefined for `prefers-color-scheme: light` and
  `[data-theme="light"]`. Colors come from tokens, never literals.
- `prefers-reduced-motion` is respected; the intro line-draw and the pan glide both
  check it.
- Plain ES5-ish JS, no build tooling, no transpiling.
- Keyboard: the place list is the accessible path to selection. Keep it working.

## Known weak points

- The desert leg (Corsote → Pylae → Wall of Media), the Armenian legs and Gymnias to
  Theches are the least certain parts of the route; the line is drawn solid there like
  everywhere else, and the sidebar and the provenance page say why it is uncertain.
  Don't tidy them into false precision, and don't dash them: the uncertainty lives in
  words and in the toggle.
- The region stages (Lycaonia, Cappadocia, Cilicia, Syria, Arabia, Babylonia, Media, the
  Carduchi, Armenia, the Pontic peoples, the Thracians, the Troad) are passed through,
  not visited: their extents are argued in `seed_legs.py`'s `REGIONS` table and listed
  in `docs/DECISIONS.md`, and the Cappadocia, Syria, Babylonia, Armenia and Media polygons of
  `areas.json` are not used as extents because the text puts the march outside them.
  Every region's marker is the midpoint of the path's run inside its extent, even where
  a corridor covers the whole leg (Cilicia, Syria, Arabia, Media, Armenia, Bithynian
  Thrace: the owner's answer to b6 of `docs/CORRECTIONS.md`); where the line leaves the
  extent and comes back and that midpoint falls outside, the marker is at the middle of
  the length inside (Media, since the villages of Parysatis moved in Wave 12).
- The Chalybes' label stands west of the Harpasus the dataset then reaches, so the path
  loops west and back and the diagnostics show what it costs (0.6 to 1.8 km a parasang);
  only Koch places them on the route, his line making the same loop by the Massat's
  sources, 12 km from the label (b2c, a note). The Mossynoeci and Tibareni labels stand at
  Pleiades' points since the owner's answers to b2a and b2b, the Tibareni still 28 km
  beyond Cotyora, which the text puts in their country.
- The Zapatas stands at the Great Zab's mouth and the Centrites crossing at the Botan's
  (b1, b3). Caenae stands at Senn and the villages of Parysatis at Ainsworth's eighteen to
  twenty miles below it (b1′, the owner's answer of 2026-11-05), which brings Book II's
  two figures there into the band; the villages rest on Ainsworth's distances alone, his
  name for the spot contradicting them (Rich), and Grote's Lesser Zab is an alternative.
  Don't move them again without a source that places the villages.
- Three stages lie in the sea on the mask (Perinthus, Selymbria, Salmydessus) and are
  routed from the nearest land cell for the search; the Thracian order of `places.json`
  was corrected in Wave 9 (Selymbria after Salmydessus).
- The basemap is Natural Earth 1:10m simplified at 0.015° (0.003° at the fine level),
  with ETOPO 2022 relief under it: good to orient by, not to measure against. It is
  also modern geography. Miletus and Ephesus have their Classical gulfs back (`paleo_aegean.json`); the Tigris above Baghdad and the Euphrates by Babylon run in their ancient beds (`paleo_rivers.json`; `docs/DECISIONS.md`, "Rivers and coasts that have moved"). Three places lie in the sea on
  the land mask (Perinthus and Selymbria within a kilometre of the 1:10m coast, which
  GSHHG's full shoreline would cure but which is declined while the drawn coast stays
  Natural Earth, b5a; the Delta of Thrace, whose locality is
  unknown): the build lists them as warnings and nothing is moved.
- The coast at the head of the Persian Gulf is a reconstruction, not Natural Earth:
  Geyer and Sauvage 2020, the 700–300 BC line, an atlas-scale synthesis that other
  reconstructions disagree with (`docs/DECISIONS.md`). The Euphrates below Nasiriyah
  there is the source's 3000 BC course carried forward, at `low` confidence. Don't tidy
  either into the modern line, and don't move places to meet them.
- The rivers Xenophon names are drawn from HydroRIVERS where Natural Earth has none
  (Cydnus, Sarus, Chalus, Zab, Centrites, Teleboas, Harpasus, both Phasis rivers and
  the rest of `NAMED_RIVERS` in `fetch_geo.py`), but five river places still stand on no
  line (Marsyas, Carsus, Dardas, Mascas, the Selinus at Scillus: too small for the data
  or not a separate river) and the Physcus is left undrawn because its identification
  is open. The Halys and the Iris stand at their mouths, which the fleet passed, and the
  Armenian Phasis at Chesney's ford on the Aras (the owner, 2026-12-31); the Colchian
  Phasis stands 6 km from its line, at the city. Don't move another place to its line
  without the owner's word; `docs/DECISIONS.md` lists the offsets and the build warns
  above 5 km. Below the close zoom Natural Earth's own line of a named river is left out
  (`common.drop_doubled_rivers`), so that a river is drawn once. `lightRiver()` in the
  template lights every line of the selected river: its stem and the pieces marked `of`.
- Modern reservoirs and canals are filtered out in `fetch_geo.py`. If a new Natural Earth
  release adds more, extend the exclusion lists there rather than editing `geo.json`.
- Cunaxa is not Xenophon's name for the battlefield; it comes from Plutarch. The dataset
  says so in `meta.notes`.
- The Gutenberg text lost Dakyns' note "(3)" after Cleanor in II.5, restored from the
  1890 print by `LOST_NOTES`, and abridges his other notes (about 315 in the print, 158
  in the file, and some 4,000 words cut from those it keeps: page cross-references, Greek,
  sterling values, readings). The cuts are listed in `docs/COLLATION.md` and left as
  they are for now (the owner's answer, 2026-11-05). Never write a note the print does
  not have.
- Pleiades places Thapsacus 735 km from ours and Gymnias 127 km away. Those are
  recorded on the provenance page, not resolved; do not move the points to match.
