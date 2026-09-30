# Context for Claude Code

## What this is

A single-file interactive map of the places named in Xenophon's *Anabasis*. The dataset
is the substance of the project; the page is a viewer for it. Three more outputs are
planned and specified in `docs/ROADMAP.md`: a CSS-only SVG map, the text of the
*Anabasis* in Dakyns' translation cross-linked with the map, and a provenance page for
the coordinates. Read the roadmap before starting any of that work; it fixes the anchor
scheme, the data files and the build layout that every output must share.

## Rules of the road

**Never hand-edit `dist/anabasis_map.html`.** It is generated. Edit `src/map.template.html`
or `data/places.json` and run `python3 scripts/build.py`. The template holds exactly one
`__DATA__` placeholder and exactly one `__GEO__` placeholder, each inside its own
`<script type="application/json">` tag.

**Never hand-edit `data/geo.json` either.** It is the Natural Earth basemap, produced by
`python3 scripts/fetch_geo.py` (network, shapely) and committed so that the build stays
offline. To change the box, tolerance or exclusions, change the constants at the top of
that script and re-run it; the file's `meta` block records what it was made with.

**Run the build before saying you're done.** It validates as well as builds, and it
rewrites `meta.counts` so the numbers in the file can't drift from the data.

**Keep every output self-contained.** One file each, no bundler, no framework, no
runtime fetch, no local storage. The only external request is the Google Fonts
stylesheet.

**Dependencies.** The page has none. Python packages that are free and pip-installable
are fine in the `scripts/fetch_*.py` scripts (list them in `requirements.txt`); keep
`scripts/build.py` and everything it imports on the standard library so a plain rebuild
needs only `python3`.
The rule is that the map stays replicable with free software.

**Don't invent coordinates or mentions.** Every place in the dataset is a name Xenophon
actually writes; every mention paraphrases something in the text. If you can't source it,
leave it out and say the gap exists. Where a location is disputed, that goes in
`coord_confidence`, not into a more confident-looking number.

**Don't quote the translations at length.** The `detail` strings are short paraphrases
on purpose, and should stay that way.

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
  "route_sequence": 66,          // 1..99 position on the march, or null
  "mentions": [                  // at least one
    {"kind": "route", "book": 4, "detail": "...", "person": "..."}  // person only on *_origin
  ]
}
```

Mention kinds: `route`, `route_nearby`, `person_origin`, `contingent_origin`, `referenced`.
`docs/DATA.md` has the full field reference; `scripts/build.py` is the enforcing copy.

## Shape of the page

`src/map.template.html` is one file: CSS in `<style>`, all logic in one IIFE. Roughly in
order:

- **Projection** — equirectangular, standard parallel 38°N. `px(lon)`, `py(lat)`.
- **`GEO`** — the inlined basemap: `coasts` (polylines), `rivers` and `lakes` (named,
  with `pts`), all `[lon, lat]`. Drawn into `scene` as rivers, then lakes, then coasts.
- **`SEAS`** — hand-placed sea labels. Still hand-placed on purpose.
- **`ANCHORS`** — ids whose labels show at every zoom.
- **Two SVG groups** — `scene` is transformed for zoom (grid, water, route path);
  `overlay` is untransformed, and markers and labels get their positions computed in
  JS so they stay a constant size. Anything added to the map must pick a side.
- **Transform state** — `tx`, `ty`, `k`, written only through `setT()`, which clamps and
  batches into one `requestAnimationFrame`.
- **`draw()`** — the single render path. Everything that changes the view ends here.
- **`bringIntoView()` / `panTo()`** — pan at the current zoom. Deliberately never touch
  `k`: the zoom level belongs to the viewer.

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
- Natural Earth has no line for several rivers Xenophon names (Cydnus, Sarus, Chalus,
  Zab, Centrites, Teleboas, Harpasus, Colchian Phasis). Their river places stand with no
  river under them. Don't move the places to the nearest line; it is a different river.
  `docs/DECISIONS.md` lists the offsets.
- Modern reservoirs and canals are filtered out in `fetch_geo.py`. If a new Natural Earth
  release adds more, extend the exclusion lists there rather than editing `geo.json`.
- Cunaxa is not Xenophon's name for the battlefield; it comes from Plutarch. The dataset
  says so in `meta.notes`.
