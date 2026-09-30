# Context for Claude Code

## What this is

A single-file interactive map of the places named in Xenophon's *Anabasis*. The dataset
is the substance of the project; the page is a viewer for it.

## Rules of the road

**Never hand-edit `dist/anabasis_map.html`.** It is generated. Edit `src/map.template.html`
or `data/places.json` and run `python3 scripts/build.py`. The template holds exactly one
`__DATA__` placeholder, inside a `<script type="application/json" id="data">` tag.

**Run the build before saying you're done.** It validates as well as builds, and it
rewrites `meta.counts` so the numbers in the file can't drift from the data.

**Keep the page self-contained.** One HTML file, no bundler, no framework, no runtime
fetch, no local storage. The only external request is the Google Fonts stylesheet. If a
change would require a dependency, say so before adding it.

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
- **`COASTS` / `RIVERS` / `SEAS`** — hand-drawn `[lon, lat]` guides. Not survey data.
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
- Coastlines are drawn from memory and are good enough to orient by, not to measure
  against. Replacing them with real Natural Earth data is a reasonable future task and
  would need a network fetch at build time, not at view time.
- Cunaxa is not Xenophon's name for the battlefield; it comes from Plutarch. The dataset
  says so in `meta.notes`.
