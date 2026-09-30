# Roadmap and conventions

This file is the contract between separate working sessions, human or Claude. It says
what the project is going to produce, the conventions every output must share, and the
order of work. CLAUDE.md holds the standing rules; this holds the plan. When the two
disagree, fix this file rather than working around it.

## Outputs

All in `dist/`, all produced by `python3 scripts/build.py`, all self-contained: no
framework, no runtime fetch, no local storage. The only external request any of them
makes is the Google Fonts stylesheet.

| file | what | script |
| --- | --- | --- |
| `anabasis_map.html` | the interactive map (exists) | `scripts/build_map.py` |
| `anabasis_map.svg` | static SVG map, CSS-only hover tooltips and `:target` highlight, no JavaScript | `scripts/build_svg.py` |
| `anabasis.html` | the text of the *Anabasis* in H. G. Dakyns' translation, every paragraph anchored, every place name linked to the map | `scripts/build_text.py` |
| `provenance.html` | one entry per place: how its coordinates were arrived at, with sources | `scripts/build_provenance.py` |
| `index.html` | a short landing page linking the four | `scripts/build.py` |

The SVG need not match every feature of the HTML map. It must show the same picture:
same projection, same basemap, same route, same markers.

## Conventions

### Citations and anchors

- A **citation** is `book.chapter.section`, e.g. `1.2.6`, the standard reference form.
- The text page anchors **every paragraph** and **every marginal section number**. The
  Gutenberg text prints a section number in the margin on the line where that section
  begins, which is the first line of a paragraph for only about a fifth of paragraphs
  (Wave 1a found 79 of 424); most numbers sit mid-paragraph, some paragraphs carry
  several, and many carry none. So: a paragraph whose first line carries a number is
  `<p id="1.2.6">`; a number printed mid-paragraph is `<span class="sec" id="1.2.8">` at
  the start of its line; a paragraph with no number on its first line shares the most
  recent number's anchor with a letter suffix, `<p id="1.2.6b">`. Chapters get
  `id="1.2"`, books `id="1"`. Not every section is marked, so anchors are as precise as
  the printed numbers, no more.
- A citation **resolves** to the anchor of the greatest marked section of that chapter
  not above the cited section, whether that anchor is a paragraph or a span. `1.2.8`
  resolves to `#1.2.6` if the next mark is `1.2.10`. A chapter citation `1.2` resolves
  to `#1.2`. The build does this resolution (`common.TextIndex.resolve`); nothing else
  should.
- A place on the map is addressed by its id: `anabasis_map.html#trapezus` selects the
  place and pans to it; `anabasis_map.svg#trapezus` highlights it via `:target`;
  `provenance.html#trapezus` is its provenance entry.
- Links between outputs are relative paths within `dist/`.
- The build fails on any link, in any output, whose target does not exist.

### Data files

| file | holds | made by | edited by hand? |
| --- | --- | --- | --- |
| `data/places.json` | the places and their mentions | hand | yes |
| `data/geo.json` | the Natural Earth basemap | `scripts/fetch_geo.py` | never |
| `data/raw/pg1170.txt` | Project Gutenberg eBook #1170 (Dakyns), as downloaded 2026-09-30 | download | never |
| `data/anabasis_dakyns.json` | the text, structured | `scripts/fetch_text.py` from the raw file | never |
| `data/provenance.json` | per-place sourcing | hand, seeded by `scripts/fetch_pleiades.py` | yes |
| `data/name_index.json` | surface forms in the text mapped to place ids | hand, seeded by script | yes |
| `data/paleo.json` | reconstructed ancient geography drawn in place of the modern basemap where it matters (Wave 4) | hand-digitised, each line with a source | yes |
| `data/areas.json` | territories of peoples and nations, one polygon per place id where an extent can be argued or sourced (Waves 5–6) | hand-digitised or seeded by `scripts/fetch_regions.py`, each with a source | yes |

**Mentions** gain one field, `refs`: a non-empty list of citation strings, each of
which must resolve. Because anchors are paragraph-precise, cite the section printed at
the start of the paragraph where the mention occurs. If a passage genuinely cannot be
found, cite the chapter (`"1.2"`) and add `ref_note` saying why. Everything else about a
mention stays as `docs/DATA.md` describes it.

**`data/anabasis_dakyns.json`**:

```jsonc
{
  "meta": {"source": "...", "license": "...", "fetched": "2026-09-30", "translator": "H. G. Dakyns"},
  "books": [{"n": 1, "chapters": [{"n": 1, "paragraphs": [
      {"section": 1, "marks": [[1, 0]], "text": "Darius and Parysatis had two sons...", "notes": [{"n": 1, "text": "Parrhasia, a district..."}]},
      {"section": null, "marks": [[5, 812]], "text": "Now when Darius was dead...", "notes": []}
  ]}]}]
}
```

`section` is the marginal number printed on the paragraph's first line, or `null` for a
paragraph that has none there (then it shares the most recent number's anchor with a
suffix, `1.2.6b`). `marks` lists every marginal number in the paragraph as
`[section, offset]`, the offset being the character position in `text` of the line the
number was printed on; the first mark repeats `section` at offset 0 when there is one.
Books II–VII open with Dakyns' recap of the story so far, kept as the book's `preamble`
(a list of paragraphs, empty for Books I and VI). Dakyns' own footnotes, marked `(1)`
inline, are kept with the paragraph they belong to and keep his per-chapter numbering.
The Project Gutenberg header and footer are stripped; the text is public domain and the
Gutenberg trademark is not used.

**`data/provenance.json`**, keyed by place id, one entry per place, no extras:

```jsonc
{
  "meta": {"compiled": "...", "pleiades_snapshot": "...", "notes": []},
  "places": {
    "trapezus": {
      "method": "pleiades_match",        // pleiades_match | modern_site | stage_count | centroid | disputed | unsourced
      "pleiades": {"id": "857359", "uri": "https://pleiades.stoa.org/places/857359",
                   "title": "Trapezus", "lat": 41.0, "lon": 39.72, "distance_km": 0.4},   // or null
      "references": ["Pleiades 857359", "Barrington Atlas 87 C2"],
      "reasoning": "One sentence saying why these coordinates: the site, the argument, or the stage count.",
      "checked": "2026-10-01"
    }
  }
}
```

The honest starting point is in `docs/SOURCES.md`: the coordinates were compiled from
general knowledge, not transcribed from a gazetteer. Provenance records that, and then
records what a citable source says and how far it is from our point. **Coordinates in
`places.json` are not moved during this roadmap.** A discrepancy is recorded, not fixed;
a human decides later.

**`data/name_index.json`**: `{"forms": {"Trapezus": "trapezus", "Trapezuntines": "trapezus"},
"ambiguous": {"Phasis": ["phasis_river_armenia", "phasis_colchis"]}, "ignore": ["Cyrus"]}`.
Ambiguous forms are resolved per occurrence by book, or left unlinked and reported.

### Build layout

- `scripts/build.py` orchestrates: load, validate everything, then build each output,
  then `index.html`. Keep `--check`.
- `scripts/common.py` holds what outputs share: the projection (equirectangular,
  standard parallel 38°N, the same constants as `px`/`py` in the template), data
  loading, validation, citation resolution.
- One `scripts/build_<output>.py` per output, importable and runnable on its own.
- Anything `build.py` imports stays on the standard library. `fetch_*.py` scripts may
  use free pip-installable packages listed in `requirements.txt`.
- Every commit rebuilds `dist/`. Running the build twice must produce no diff.

### Rules for an autonomous session

- Work on one branch. Open one draft pull request against `master` at the start and
  keep its description current. Commit at least at every wave boundary, with the build
  passing. Mark the PR ready for review at the end.
- Keep `docs/STATUS.md` current: what is done, what is in progress, what was skipped and
  why. It is the recovery point if the session is interrupted.
- A blocker is logged under a **Blockers** heading in `docs/STATUS.md` and the PR, the
  blocked item is skipped, and everything else continues. Do not stop to ask.
- Never invent a place, a mention, or a source. If a provenance entry has nothing
  checkable behind it, its method is `unsourced` and it says so.
- Do not move coordinates. Do not quote the translation at length outside `anabasis.html`
  itself. Keep `detail` strings as short paraphrases.
- Only one session at a time edits `data/places.json`.
- Update `README.md`, `docs/DATA.md`, `docs/DECISIONS.md`, `docs/SOURCES.md` and
  `CLAUDE.md` at the end of each wave to match what now exists.

## Waves

### Wave 1: three independent pieces, in this order

**1a. The text.** `scripts/fetch_text.py` parses `data/raw/pg1170.txt` (and can
download it if missing) into `data/anabasis_dakyns.json`. Check: 7 books, 51 chapters,
about 290 marginal section numbers, 157 footnotes. `scripts/build_text.py` renders
`dist/anabasis.html`: a book and chapter navigation, paragraph anchors, the section
numbers visible in the margin, footnotes readable next to their paragraph, the same
theme tokens as the map. No links to the map yet. Record the source and licence in
`docs/SOURCES.md`.

**1b. Provenance.** `scripts/fetch_pleiades.py` fetches Pleiades data. Try, in order:
the daily dump linked from pleiades.stoa.org/downloads; per-place JSON at
`pleiades.stoa.org/places/<id>/json`; a GitHub mirror of the dump. Record which worked.
Match each place by name and alternative names, confirmed by proximity, and write
`data/provenance.json` with a `pleiades` block and `distance_km` for every match, a
`method`, `references`, and a one-sentence `reasoning`. Where no match exists, say so.
`scripts/build_provenance.py` renders `dist/provenance.html`: places in route order then
alphabetically, each with our coordinates and confidence, the Pleiades match with a
link, the distance, the method, the reasoning, and its mentions. If Pleiades is
unreachable, log the blocker, fill `method` from the existing categories in
`docs/SOURCES.md`, set `pleiades` to null, and build the page anyway.

**1c. The SVG map.** `scripts/build_svg.py` renders `dist/anabasis_map.svg` from
`geo.json` and `places.json` with the shared projection: basemap, route, markers styled
by confidence as on the HTML map, labels for the anchor places, a hover tooltip per
place in CSS only (name, modern name, confidence, mentions by book), `:target`
highlighting, `prefers-color-scheme` handled in the SVG's own stylesheet. No script
element anywhere in the file.

### Wave 2: one piece, touches `places.json`

Add `refs` to every mention. For each, locate the passage in `data/anabasis_dakyns.json`
using the book, the place name and its variants, and the `detail` paraphrase; cite the
paragraph's section. Add Dakyns' spelling to `alt_names` wherever it differs from
`name`. Extend validation: `refs` present, non-empty, every citation resolves. List every
mention that needed a chapter-level `ref_note` in `docs/STATUS.md`. Update `docs/DATA.md`.

### Wave 3: cross-links, all outputs

- HTML map: on load and on `hashchange`, select the place named in the hash and bring
  it into view without changing zoom; write the hash on selection. In the detail
  panel, each mention's refs link to `anabasis.html#<citation>`, and the place links to
  `provenance.html#<id>`.
- SVG: tooltip mentions link to the text; the tooltip stays open while the pointer
  moves onto it.
- Text: seed `data/name_index.json` from `name` and `alt_names`, annotate every
  occurrence of a place name with a link to `anabasis_map.html#<id>`, and write
  `docs/NAME_REPORT.md` listing capitalised words in the text that matched nothing,
  for a human to review. Ambiguous forms follow the rule above.
- Provenance page: links to the map and to each mention's text anchor.
- `index.html` linking the four outputs with one sentence each.
- Validation: every link in every output resolves. The build fails otherwise.

Waves 1 to 3 were completed in one session on 2026-09-30 and merged as PR #2.
`docs/STATUS.md` has the record. The waves below are the next work, in order.

### Wave 4: the Gulf head as it was, not as it is

The basemap is the modern shoreline. At the bottom-right corner of the map the head of
the Persian Gulf and the lower Tigris and Euphrates have changed more since 400 BC than
anywhere else on the map. The map must show the best estimate of the geography of about
400 BC there, **drawn as the coast**, not as an overlay.

**Decision (owner, 2026-09-30): follow Geyer and Sauvage 2020, their coastline for
700–300 BC.** It is the yellow line on de Graauw's synthesis map and the feature named
`Ancient coastline 700-300 BC` in `data/raw/gulf_delta_geyer_sauvage_2020_degraauw.geojson`.
The other three coastlines in that file (4000, 2000–1800, 1500–800 BC) are earlier
states and are not drawn.

- **Rendering rule.** The c. 400 BC coastline renders exactly like every other coastline
  on the map: same token, same weight. The modern coastline, where it differs, is drawn
  as a thin dotted line, unobtrusive, so a reader can see what changed without the
  modern shape competing with the ancient one. The `SEAS` label for the Gulf sits in the
  reconstructed water. The legend has one line: "Persian Gulf head c. 400 BC after Geyer
  and Sauvage 2020; dotted: modern shoreline". Both maps, same result.
- **Data, already in the repo.** `data/raw/gulf_delta_geyer_sauvage_2020_degraauw.geojson`
  (CC BY 4.0) holds the coastline for 700–300 BC and the ancient courses of the lower
  Euphrates, Tigris, Pasitigris and Eulaeus, digitised by A. de Graauw after Geyer and
  Sauvage's maps in the *Atlas historique du Proche-Orient ancien* (2020). That is the
  primary source: the current scholarly synthesis. `data/raw/gulf_shoreline_awmc_barrington.geojson`
  (ODbL) is the Barrington Atlas convention, for comparison; if any of its geometry is
  used, `data/paleo.json` inherits ODbL and `docs/SOURCES.md` says so. See
  `data/raw/README.md`.
- **How it is applied.** A new `data/paleo.json`: `[lon, lat]` polylines in named
  layers (`coast`, `rivers`, optionally `marsh` and `lake`), each line carrying `source`,
  `confidence` and a one-sentence `note`, plus a `replace_box` per layer giving the
  lon/lat rectangle within which the modern basemap geometry of that layer is dropped
  and this drawn instead; the dropped modern coast is kept aside and drawn dotted. The
  substitution happens in `scripts/common.py` so both maps get the same result. Never
  edit `data/geo.json`. Join the reconstructed lines to the Natural Earth coast cleanly
  at the box edge.
- **What to record, in `docs/DECISIONS.md` and `docs/SOURCES.md`.** The reconstructions
  disagree, and the map takes a side: the classic account (de Morgan 1900, reproduced
  in Hansman 1978) has the Gulf near Amara and Ahwaz in the seventh century BC and a
  great tidal lake at the confluence in the fourth; Sanlaville 1989 rejects that on
  core evidence and puts the Hellenistic coast near today's line at the Shatt al-Arab,
  with a lake at the confluence and a broad embayment on the Iranian side; Heyvaert and
  Baeteman 2007 show tidal flats and an embayment well north of Abadan on the Iranian
  side around 2500 cal BP; Geyer and Sauvage 2020 synthesise these into a coast some
  tens of kilometres north of the modern Faw peninsula, a Chaldaean lake south of
  Al-Qurnah, and an embayment at Khor Musa. The AWMC/Barrington shoreline is period-coded: its
  Classical-valid line (`TIMEPERIOD` containing C) is essentially the modern coast,
  never north of 30.06°N and at most 19 km from Natural Earth; its northern embayment
  to 30.78°N is coded Late Antique only and must not be used for 400 BC. The map follows
  Geyer and Sauvage. Say so, and say what the classic line would have looked like,
  without drawing it.
- **Rivers.** The lower Euphrates and Tigris reached the sea separately; the Shatt
  al-Arab is later. Replace their lower courses from the same file, and the Pasitigris
  and Eulaeus (Karun and Karkheh) likewise, within their `replace_box`.
- **Validation.** Every line has at least two vertices inside the map box, a non-empty
  `source`, and lies within its layer's `replace_box`; the coast layer connects to the
  Natural Earth coast at both box edges within a stated tolerance. The provenance page
  gets a short section on the basemap substitution.
- Docs: `README.md` (basemap section), `docs/DECISIONS.md`, `docs/SOURCES.md`,
  `docs/DATA.md`, `CLAUDE.md` (known weak points: the coast there is a reconstruction,
  and which one).

### Wave 5: peoples and nations

Xenophon's geography is as much peoples as places. The dataset already has 50 entries
of `feature_type` `people/territory`, `region` or `district`, each with a representative
centroid and `coord_confidence: region`, drawn today as a hollow ring like any uncertain
point. They should be listed as what they are and drawn as territories.

- **Which are prominent.** Derive it from the mentions, not a new flag: a people or
  nation with a `route` or `route_nearby` mention was **encountered** on its own ground
  (24 today: the Carduchi, Taochi, Chalybes, Macrones, Colchians, Drilae, Mossynoeci,
  Tibareni, Cappadocia, Armenia and so on); the rest (26: Persia, Lydia, the Greek
  regions, Egypt, Phoenicia, Hyrcania...) are **mentioned**. The existing "show places
  he only mentions" toggle governs the mentioned ones.
- **Data.** A new hand-digitised `data/areas.json`, keyed by place id, present only for
  places whose extent can be argued from a citable source: `polygon` as `[lon, lat]`
  rings, `source`, `confidence` (`conventional` for a province with agreed bounds like
  Cilicia, `argued` for a people whose range is inferred from the narrative and the
  commentaries, `vague` where only a general direction is known), and a `note`. The
  boundaries of the Carduchi or the Chalybes are arguments, not surveys. Where no
  extent can be argued, no polygon: the label alone is the honest rendering.
- **Rendering, both maps.** For every people or nation the hollow ring is replaced by
  a **label in spaced small capitals**, in the spirit of the sea labels, distinct from
  settlement labels. Encountered: the label at full weight, and where a polygon exists
  a soft hatched or dashed area with the label inside it. Mentioned: a smaller, muted
  label, no fill. Labels must not collide with settlement labels or each other; the
  HTML map places labels in the overlay in JS and can offset, the SVG is static and
  must be placed by the build. The label is the hover and selection target, so
  tooltips, the detail panel, `:target` highlighting and the hash all keep working.
- **The list.** A "Peoples and nations" section in the sidebar list, encountered ones
  first in route order, then mentioned ones alphabetically, with the same keyboard path
  as the place list. The SVG tooltips, the text cross-links (Dakyns' forms for these
  peoples are already in `alt_names` and the name index) and the provenance page use
  the same ids; the provenance entry gains a line on the area's source.
- **Validation.** Every `areas.json` key is a place of one of the three feature types;
  rings are closed, have at least four vertices, lie within the map box, and the
  place's centroid lies inside or within a stated distance of its polygon; `source` is
  non-empty.
- Docs: `docs/DATA.md` (areas file, the prominence rule), `docs/DECISIONS.md` (each
  polygon's argument in a line), `docs/SOURCES.md`, `README.md`, `CLAUDE.md`.

Waves 4 and 5 were completed in one session on 2026-09-30 as PR #3; `docs/STATUS.md`
has the record, including what was deliberately not drawn and why.

### Wave 6: sourced polygons for the peoples and nations

Wave 5 left 47 of the 50 peoples and nations as labels alone because no citable source
for their bounds was reachable. `docs/SOURCE_REVIEW.md` records the search; three
open-licence vector maps on Wikimedia Commons are the answer, and they are committed
under `data/raw/` so this wave needs no network.

- **Sources, in this order.** (1) `commons_Map_Anatolia_ancient_regions-en.svg`
  (CC BY-SA 3.0) for Mysia, the Troad, the Aeolis, Lydia, Ionia, Greater Phrygia,
  Lycaonia, Pisidia, Cilicia, Cappadocia, Paphlagonia and Bithynian Thrace. (2)
  `commons_Ancient_Regions_Greece_and_Asia-en.svg` (CC BY 4.0) for Arcadia, Boeotia,
  Achaea, Acarnania, Thessaly, Magnesia, Aenis, Dolopia and the Peloponnese as the
  union of its regions. (3) As a second step, `commons_Achaemenid-satrapies.svg`
  (CC BY-SA 4.0, after Jacobs 2006) for Media, Babylonia, Assyria, Persia, Armenia,
  Syria, Phoenicia, Egypt, Hyrcania and Arabia.
- **Georeferencing, in `scripts/fetch_regions.py`.** Parse the SVGs (paths, cumulative
  transforms), and fit each map to coordinates: for the Anatolia map an affine fit of
  its Turkey outline to the Natural Earth country outline is enough (tested: median
  5 km); for the Greek map, label control points from Pleiades then iterative closest
  point against the Natural Earth coast, with a conic model if the affine leaves the
  90th percentile above 25 km (tested affine: median 10 km, p90 49 km); for the
  satrapy map, a curated list of unambiguous city labels (Sinope, Trapezus, Byzantium,
  Cyzicus, Sardis, Ephesus, Tarsus, Babylon, Susa, Ecbatana, Persepolis, Damascus,
  Tyre, Memphis and the like) matched to Pleiades and a fitted conic projection via
  pyproj, since affine and thin-plate-spline fits both failed (120 km and 73 km).
  Record every fit's residuals in the file's `meta`. Free packages are fine
  (`requirements.txt`).
- **From borders to polygons.** Region fills or closed border paths become polygons;
  clip to the map box; simplify to the basemap's tolerance; map the map's region
  names to our place ids through `name` and `alt_names`, and list what did not map.
  Write each into `data/areas.json` with `source` (map, author, licence, URL),
  `confidence: conventional`, the fit residual, and a note. The three argued polygons
  from Wave 5 (Cilicia, the Carduchi, the Peloponnese) are replaced by the sourced
  version where one exists, with the argued outline kept as an `alternative` the way
  disputed places carry one.
- **Cross-check, not copy.** Compare each polygon with the Pleiades member-place hull
  where there is one (Troad, Thessaly, Boeotia, Magnesia, Aeolis, Mysia, Arcadia,
  Ionia) and with the AWMC label arc; report disagreements in `docs/DECISIONS.md`. Do
  not copy AWMC geometry (ODbL).
- **Say what the maps are.** The Anatolia map shows the 2nd century BC: Galatia and
  Pontus exist and Phrygia is smaller than in 400 BC; record that per region. The
  satrapy map is administrative, not ethnic; say so where a people and a satrapy
  differ. Polygons derived from the two CC BY-SA maps are themselves CC BY-SA:
  `docs/SOURCES.md` must state it.
- **Still label-only.** The Pontic peoples (Carduchi, Phasiani, Taochi, Chalybes,
  Scythini, Macrones, Colchians, Drilae, Mossynoeci, Tibareni), the Thracian tribes
  (Thynians, Melinophagi, Melanditae, Tranipsae, the Delta), Parrhasia and Teuthrania
  have no source. Leave them as labels unless an extent can be argued from the text
  and said to be argued.
- **Validation** as in Wave 5, plus: every sourced polygon's fit residual is recorded
  and the build warns above 25 km median. Docs: `docs/DATA.md`, `docs/DECISIONS.md`,
  `docs/SOURCES.md`, `docs/SOURCE_REVIEW.md` (verdicts updated), `README.md`, `CLAUDE.md`.

### Done means

All outputs build from one command, twice, with no diff. `docs/STATUS.md` has no
"in progress" items. Every blocker is listed with what was tried. The PR description
summarises each wave with numbers. For Waves 1 to 3 those were paragraphs anchored,
mentions with refs, places with a Pleiades match, occurrences linked, unmatched names
reported. For Wave 4: lines drawn, vertices, the source chosen. For Wave 5: peoples
listed by prominence, polygons drawn with their confidence, sources cited. For Wave 6:
polygons sourced per map with fit residuals, regions that did not map, and the
licence consequences recorded.
