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
| `index.html` | the interactive map, the landing page (`anabasis_map.html` until 2026-12-31) | `scripts/build_map.py` |
| `anabasis.html` | the text of the *Anabasis* in H. G. Dakyns' translation, every paragraph anchored, every place name linked to the map | `scripts/build_text.py` |
| `provenance.html` | one entry per place: how its coordinates were arrived at, with sources | `scripts/build_provenance.py` |
| `about.html` | about the set: the outputs, corrections, credits (`index.html` until 2026-12-31) | `scripts/build.py` |

A static SVG of the map (CSS-only tooltips, no script) was an output until 2026-12-31. It is
set aside as a possible follow-up: `scripts/build_svg.py OUT.svg` still makes it, but nothing
builds, publishes or links it, and it is not kept in step with the map. The passages below that
mention it or "both maps" record how it was made.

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
- A place on the map is addressed by its id: `index.html#trapezus` selects the
  place and pans to it;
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
| `data/paleo_aegean.json` | the gulfs of Miletus and Ephesus, Classical (ODbL) | `scripts/seed_paleo_aegean.py` | never |
| `data/paleo_rivers.json` | the Tigris above Baghdad and the Euphrates by Babylon c. 400 BC | `scripts/seed_paleo_rivers.py` | never |
| `data/paleo_lakes.json` | lakes of c. 400 BC the basemap lacks (ODbL) | `scripts/seed_paleo_lakes.py` | never |
| `data/lakes.json` | the names of the lakes on the map | hand | yes |
| `data/paleo.json` | reconstructed ancient geography drawn in place of the modern basemap where it matters (Wave 4) | hand-digitised, each line with a source | yes |
| `data/areas.json` | territories of peoples and nations, one polygon per place id where an extent can be argued or sourced (Waves 5–6) | hand-digitised or seeded by `scripts/fetch_regions.py`, each with a source | yes |
| `data/raw/etopo2022_15s_box.tif` | ETOPO 2022 surface elevation, 15 arc-seconds, cut to the map box, Int16 metres (Wave 7) | download, cut with `gdal_translate`; the command is in `data/raw/README.md` | never |
| `data/raw/hydrorivers_v10_box.geojson.gz` | HydroRIVERS reaches of at least 1 m³/s in the box, with discharge and network ids (Waves 7–8) | download, clipped | never |
| `data/raw/itinere_roads_2024_box.geojson.gz` | Itiner-e roads of the Roman Empire in the box (Wave 8) | download, clipped and simplified to 50 m | never |
| `data/terrain.json` and the relief image beside it | the greyscale relief the pages blend onto the land colour, water masked from vectors (Wave 7) | `scripts/fetch_terrain.py` | never |
| `data/legs.json` | the legs between consecutive point stages (96 in Wave 8, 73 after Wave 9): Xenophon's stages and parasangs, clues from the text, constraints on the path, the regions crossed in `through` with their extents (Waves 8–9) | hand, seeded by `scripts/seed_legs.py` | yes |
| `data/route.json` | the inferred line of march, one polyline per leg with confidence and diagnostics, and a derived marker on the line for every stage (Waves 8–9) | `scripts/infer_route.py` | never |
| `data/raw/ainsworth_1844_travels_archive_ocr.txt` | Ainsworth, *Travels in the Track of the Ten Thousand Greeks* (1844), the archive.org OCR text (Wave 9) | download | never |
| `data/raw/rennell_1816_illustrations_archive_ocr.txt` | Rennell, *Illustrations (chiefly geographical) of the History of the Expedition of Cyrus* (1816), the archive.org OCR text (Wave 9) | download | never |
| `data/raw/paradeisopoulos_2013_grbs.pdf`, `data/raw/paradeisopoulos_2014_grbs.pdf` | Paradeisopoulos, the chronology model and the parasang argument, *GRBS* 53 and 54, CC BY 3.0 (Wave 9) | download | never |
| `data/reconstructions.json` | what researchers have argued about the places the army passed, as cited waypoints per leg, used as attractors by the inference (Wave 9) | hand, from sources that can be read | yes |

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

`section` is the section the paragraph begins with, or `null` for a paragraph that
begins inside one (then it shares the most recent number's anchor with a suffix,
`1.2.6b`). `marks` lists every marginal number in the paragraph as `[section, offset]`,
the offset being the character position in `text` of the words the section begins with
(the Gutenberg file prints the number beside a nearby line, often a line or more late;
Wave 10 placed each, `docs/DECISIONS.md`); the first mark repeats `section` at offset 0
when there is one.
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

Wave 6 was completed on 2026-10-01 as PR tervio/anabasis-map#4; `docs/STATUS.md` has
the record. Two of its premises did not survive contact with the files: the Anatolia
map holds no region geometry (labels over modern country outlines), and the satrapy
map's borders are raster, not paths. The Greek map bounds the Troad, the Aeolis and
Ionia as well as the Greek regions, the satrapy map bounds ten satrapies traced from
its raster, and Mysia, Lycaonia, Pisidia, Paphlagonia and Bithynian Thrace stay labels.

### Wave 7: relief under the lines, and detail that grows with the zoom

The basemap is a line drawing simplified at 0.015°, and it looks like one. The map
should look like a map: relief under the lines, finer coasts and rivers when the viewer
zooms in, and the rivers Xenophon names drawn where Natural Earth has none. Modern
topography is acceptable everywhere except where the geography has been reconstructed
(today only the head of the Gulf, Wave 4): there the reconstruction is the coast, and
the relief must agree with it.

- **Data, already in the repo** (`data/raw/README.md`, `docs/SOURCE_REVIEW.md`).
  `data/raw/etopo2022_15s_box.tif`: ETOPO 2022 surface elevation (NOAA NCEI, public
  domain) at 15 arc-seconds cut to the map box, Int16 metres, 7200 × 4080 cells,
  nodata −32768; its land heights come from the Copernicus GLO-30 DEM. `data/raw/hydrorivers_v10_box.geojson.gz`:
  HydroRIVERS v1.0 reaches in the box with mean discharge of at least 1 m³/s
  (`ORD_FLOW` ≤ 6; 33,940 reaches with `DIS_AV_CMS`, `ORD_FLOW`, `MAIN_RIV`,
  `NEXT_DOWN`), free for any use with attribution. Natural Earth land polygons
  (`ne_10m_land`) come from the GitHub mirror `fetch_geo.py` already uses (reachable
  from the cloud), for the water mask. Nothing else needs the network.
- **`scripts/fetch_terrain.py`** (numpy and GDAL or rasterio; free packages, listed in
  `requirements.txt`) writes `data/terrain.json` (bbox, pixel size, source, method,
  blend, sizes) and the relief image beside it. **The water mask comes from vectors,
  never from elevation** (the Caspian is below sea level, the Dead Sea far below, the
  delta near zero): land is the Natural Earth land polygons, minus the water of
  c. 400 BC, plus the lakes `geo.json` draws. The ancient water is derived, not
  digitised: within each `paleo.json` coast `replace_box`, split the box by the
  reconstructed coastline and take the side the modern sea is on. Every water cell is
  one flat value; every land cell is a hillshade (a slope-shade may be blended in).
  Produce it as **one greyscale image** that the pages blend onto the theme's land
  colour with CSS (`mix-blend-mode`), so that one raster serves both themes and the
  water keeps the theme's water colour; if a hypsometric tint is wanted, add it only if
  it fits the budget and works in both themes. Never draw the relief over the water.
- **Resolution and budget.** Render at the DEM's own resolution first and measure. The
  interactive map stays under **8 MB** on disk and the SVG under **6 MB**; if the full
  resolution does not fit, drop to 30 arc-seconds (3600 × 2040) and say so in
  `terrain.json`. Data URIs are inlined by the build (the self-contained rule); the
  HTML may use WebP, the SVG uses PNG or JPEG so that viewers other than browsers still
  render it. The image is equirectangular in lon/lat, so on both pages it is one
  `<image>` placed by the projection, behind the water group in `scene` on the HTML map.
- **Vector detail at zoom.** `fetch_geo.py` gains a second level: coasts and lakes
  from the same Natural Earth layers at tolerance 0.003°, and rivers from HydroRIVERS
  (geometry only, `ORD_FLOW` ≤ 5, simplified to 0.003°), written into `geo.json` as
  `fine` layers with their own `meta`. The HTML map shows the coarse layers below a
  zoom threshold and the fine ones above it (a class toggled in `draw()`); the SVG,
  which cannot switch, draws the fine coasts and the coarse rivers plus the named
  rivers below. The paleo substitution applies to the fine layers exactly as to the
  coarse ones: `common.substitute_paleo` handles both.
- **The rivers Xenophon names.** A curated table in `fetch_geo.py` maps each river
  place to its HydroRIVERS main stem (`MAIN_RIV`, checked against the reach nearest
  the place): the Cydnus, Sarus (Psarus), Pyramus, Carsus, Chalus, Dardas, Araxes
  (Khabur), Mascas, Physcus, Zapatas (Great Zab), Centrites (Bohtan), Teleboas,
  Harpasus, the Phasis of Book IV (Aras) and the Colchian Phasis (Rioni), so that every
  river place stands on a drawn line at every zoom. Where the identification is the
  conventional one among several (Teleboas, Harpasus, the Armenian Phasis:
  `docs/DECISIONS.md`), the line carries `identification: conventional` and the point
  is not moved. `common.py` warns for any river place more than 5 km from its line.
- **Validation.** `terrain.json`'s bbox equals `geo.json`'s; image dimensions match
  it; every named place whose feature type is not a sea, harbour or coast lies on a
  land cell of the mask (within one cell); the build warns when an output exceeds its
  budget. Running the build twice gives no diff (the image bytes are committed, the
  build only inlines them).
- **Credits.** The legend's credit line gains "Relief: ETOPO 2022 (NOAA NCEI); rivers:
  HydroRIVERS (Lehner and Grill 2013)" on both maps. Docs: `README.md` (basemap),
  `docs/DATA.md` (terrain files, fine layers, the river table), `docs/DECISIONS.md`
  (blend and resolution chosen, each river identification), `docs/SOURCES.md`,
  `docs/SOURCE_REVIEW.md` (verdicts confirmed or changed), `CLAUDE.md` (the relief
  and the fine layers are generated, the mask is vector-derived, and the "rivers
  Natural Earth does not have" weak point is rewritten).

Wave 7 was completed on 2026-10-01 (PR tervio/anabasis-map#5); `docs/STATUS.md` has
the record. The DEM's own 15 arc-seconds fit the budget (the map 3.5 MB, the SVG
4.1 MB); the fine level is Natural Earth at 0.003° with HydroRIVERS rivers of at least
10 m³/s; fifteen of the twenty river places stand on a named stem, five are deliberately
without a line. Two premises shifted: the reach nearest a river place is often a side
stream, so the table anchors each river by hand, and `MAIN_RIV` is the outlet of the
whole system, so the stem is traced through the network.

### Wave 8: the line of march as a path, not a chord

Today the route is 96 straight chords between the 97 stage points. Armies follow
valleys, passes and roads. This wave infers, leg by leg, the most plausible path that
is consistent with the text and the terrain, records how it was inferred, and draws it
as what it is: a hypothesis. Coming up with the method is the task; the specification
below fixes the inputs, the outputs and the rules, not the cost function.

- **Decisions (owner, 2026-09-30).** A cost-surface, least-cost-path inference over
  the Wave 7 DEM, with rivers as barriers priced by discharge, roads as attractors and
  the text as constraints. The coordinates of the stage points do not move (standing
  rule): where the inference argues against a point, that is a diagnostic in
  provenance, not a change. Sea legs are drawn as paths over water. Xenophon's
  parasangs are a diagnostic, not a target. Wave 7 runs first; this wave reads its
  mask, its DEM and its rivers.
- **Step 1, the legs: `data/legs.json`**, seeded by `scripts/seed_legs.py` from the
  text, then curated (like provenance). One record per consecutive pair of stages
  (96): `from`, `to`, `mode` (`march`, `sail`, `mixed`), Xenophon's `stathmoi` and
  `parasangs` where he gives them, `refs`, `halt_days`, `clues` and `constraints`. The
  text has 51 mentions of parasangs (Book I 27, II 6, III 4, IV 14, none after);
  Dakyns writes "three stages--twenty parasangs--" and spells the numbers out, so the
  seeder parses number words and cites the paragraph it read. A clue is a short
  paraphrase with a citation: "kept the Euphrates on the right", "took to the
  mountains because the road along the river was held", "crossed by a bridge of
  boats", "a guide from the village", "snow to the depth of a fathom". Constraints
  are derived from clues and cite them: `via` (points or place ids the path must pass:
  a pass, a crossing), `bank` (a river and the side to keep), `avoid` (a polygon or
  a named area), `corridor` (a river the march followed, and how far from it). Nothing
  from the commentaries goes into `clues`; a commentator's view goes into `notes`
  with its citation. Legs whose two stages are the same point are zero-length legs.
- **Step 2, the cost surface: `scripts/infer_route.py`.** From the DEM, walking time
  per cell by Tobler's hiking function or a stated alternative, anisotropic (the
  slope in the direction of travel), on a window per leg (the bounding box of the
  endpoints and the `via` points padded by 40 % and at least 30 km; coarsen to
  30 arc-seconds if the window exceeds a stated cell count, and say so). Water cells
  are impassable, from the Wave 7 mask. HydroRIVERS reaches are linear barriers priced
  by discharge: free below a stated threshold, a time penalty above it, impassable
  above a higher one, except at `via` crossings and at a leg's endpoint when it is a
  river place, since a river place is a crossing by construction. Roads are attractors:
  cells within a buffer of an Itiner-e segment cost a factor below one, `Certain` main
  roads lower than `Conjectured` ones. **Run every leg with and without the road
  attractor** and record whether and how far the path moved: the Roman-road hypothesis
  is thereby tested, not assumed. Marsh, desert and season are not modelled; say so.
  The search is Dijkstra on 8 or 16 neighbours (scikit-image's `route_through_array`
  or an own implementation); `via` by chaining, `bank` and `avoid` by masking,
  `corridor` by a penalty that grows with distance from the river. Deterministic,
  parameters in the output's `meta`, and under about half an hour on a laptop.
- **Step 3, diagnostics, per leg.** The path length, the chord length, `parasangs`
  when given, the implied kilometres per parasang, and a flag when outside 4.5–6.5 km.
  Herodotus' parasang is 30 stadia, about 5.3 km; Paradeisopoulos (GRBS 2014, CC BY,
  `docs/SOURCE_REVIEW.md`) argues that Xenophon also counts an hour's march of about
  3 km on rough ground, so a low value is a known pattern, not necessarily an error.
  Also the cost with and without roads and the share of the path on a road. All of it
  goes into `data/route.json` under `diagnostics` and into one table in
  `docs/DECISIONS.md`. A mismatch is recorded, not fixed.
- **Step 4, the file and the drawing.** `data/route.json`: `meta` (method, parameters,
  DEM, sources, run date, package versions) and `legs[]` with `from`, `to`, `mode`,
  `confidence`, `points` as `[lon, lat]` simplified to 0.003°, and `diagnostics`.
  `confidence` is `attested` when the text names the road, valley, pass or crossing
  and the path follows it; `inferred` when the least-cost path meets no contradiction;
  `uncertain` when an endpoint is `low` confidence or the diagnostics disagree. Both
  maps draw the route from this file and nothing else: `attested` and `inferred` in the
  route token at full weight, `uncertain` dashed, `sail` legs in a distinct dash over
  the water; the legend says "Line of march, inferred from the terrain; dashed where
  uncertain". The stage slider and the intro line-draw follow the polyline (up to
  stage n means the legs up to n). The chord is no longer drawn; `build.py --chords`
  draws it instead for comparison. The provenance page gets a section "The line of
  march": per leg, the numbers and one sentence of reasoning, linking the passages.
- **Sea legs.** Read the text for who sailed and who marched: the sick by ship from
  Trapezus to Cerasus (V.3), the army by ship from Cotyora to Sinope and on to
  Heraclea (V.5–VI.1), the Arcadians by ship from Heraclea to Calpe while the rest
  marched (VI.2–3), Chrysopolis to Byzantium across the strait (VI.6–VII.1). Set
  `mode` per leg; a `sail` leg is the shortest water path, kept near the coast where
  the text implies coasting; a `mixed` leg draws both.
- **Roman roads, and older routes (the owner's 2b).** Itiner-e (de Soto et al. 2025,
  CC BY 4.0; `data/raw/itinere_roads_2024_box.geojson.gz`, 4,971 segments in the box
  with `Type`, `Segment_s`, `Itinerary`) is the attractor. It shows the network of
  c. AD 150, five centuries after the march; `meta` says so, and the with/without
  comparison is the evidence for or against using it. No dataset of Achaemenid or
  earlier routes exists (`docs/SOURCE_REVIEW.md`): the Royal Road is known from
  Herodotus 5.52–53 as stations and distances, its course through Anatolia is
  disputed, and Cyrus's own route in Book I is the best evidence for the southern
  road, so nothing is drawn for it. The AWMC/Barrington roads (ODbL, on GitHub) are
  the second best: consult, do not copy.
- **What a session must not do.** Move points; take a commentary's route as data;
  present the inferred line as a survey; smooth a leg that the text and the terrain
  cannot reconcile (the desert leg, the Armenian legs, Gymnias to Theches): those are
  `uncertain` with a note saying why.
- **Validation** in the build (standard library): exactly one leg per consecutive
  pair of `route_sequence` places, in order; each leg's first and last point within
  1 km of its stages' coordinates; every point inside the map box; `mode` and
  `confidence` from the fixed vocabularies; every `refs` entry resolves; and the
  fetch script, not the build, checks that no `march` leg crosses a water cell. Docs:
  `docs/DATA.md` (legs, route), `docs/DECISIONS.md` (cost model, the per-leg table),
  `docs/SOURCES.md`, `docs/SOURCE_REVIEW.md`, `README.md`, `CLAUDE.md` (the line is
  inferred; never hand-edit `route.json`; change `legs.json` or the script and re-run).

Wave 8 was completed on 2026-10-01 (PR tervio/anabasis-map#5); `docs/STATUS.md` has
the record and `docs/DECISIONS.md` the method and the per-leg table. 96 legs, 44
parasang counts parsed and cited; 9 legs attested, 10 inferred, 77 uncertain; the road
attractor moved 38 of 88 land paths; 28 of 40 parasang counts flagged. One decision
beyond the specification: an endpoint that is a region's representative centroid makes
a leg uncertain, as a low-confidence point does, because the path through a centroid is
the stage sequence's, not the army's.

### Wave 9: stages as points and regions, and the march as the most likely line

Wave 8 showed the inference working, and showed what the data model forced on it. Of
the 97 stages, 23 are regions or peoples whose `lat`/`lon` is a representative
centroid, and the inference drew the line through those centroids: Media's pulled the
march 260 km east of the Tigris, Armenia's to Erzurum, and 77 of the 96 legs came out
`uncertain` and dashed. The owner's decisions (2026-10-01) replace three of Wave 8's
rules:

1. A stage is a **point** or a **region**. A leg runs between consecutive point
   stages; the regions between them are constraints the path must pass through, not
   places it must visit.
2. The inference uses **external information** where there is any: what researchers
   have argued, or at least speculated, about the places the army passed, with
   citations.
3. A march **never crosses the sea**. A sea path is drawn only where the text says
   there was a voyage, or where there must have been one.
4. The aim is a reader's aid, not a scientific map: the **most likely route is drawn
   solid**, however uncertain, and the uncertainty is said in the data, the sidebar
   and the provenance, not in the line.

- **Two kinds of stage, derived.** `common.stage_kind(place)` is `region` when the
  feature type is `people/territory`, `region` or `district`, and `point` otherwise;
  nothing is stored. Today that is 23 region stages (Lycaonia, Cappadocia, Cilicia,
  Syria, Arabia, Babylonia, Media, the Carduchi, Armenia, the Phasiani, Taochi,
  Chalybes, Scythini, Macrones, Colchians, Drilae, Mossynoeci, Tibareni, Bithynian
  Thrace, the Thynians, the Delta, the Melinophagi, the Troad) and 74 point stages. A
  region stage keeps its `route_sequence`, its mentions, its prominence and its label;
  it stops being a waypoint. Its coordinates are the label's position (standing rule:
  never moved) and are never an endpoint, a `via` or a snapped point of the
  inference. The first and last stages are points; the build fails if a region ever
  becomes one.
- **Legs between points: `data/legs.json` re-seeded.** One leg per consecutive pair
  of point stages (73 today), each with `through`: the region stages between its
  ends, in march order. Xenophon's figures to or through a region ("through Lycaonia
  five stages, thirty parasangs") attach to the leg that crosses it, with the region
  named in the figure. A region the text gives as a sortie from a point and back (the
  Drilae, raided from Trapezus, V.2) is `excursion: true` in its leg and constrains
  nothing; its note says so. The seeder keeps every clue, constraint, figure and note
  of Wave 8 that still applies and reports what it dropped. Zero-length legs stay what
  they are.
- **Regions as constraints.** For every region in `through`, the path must enter the
  region's extent. The extent is the `areas.json` polygon where one exists (eight
  today: Cappadocia, Cilicia, Syria, Babylonia, Media, the Carduchi, Armenia, the
  Troad) unless the text contradicts it: Jacobs' satrapy of Media lies east of the
  Tigris, while the army marched "through Media" along the river's left bank from
  Opis to the villages of Parysatis (II.4), so there the extent is argued from the
  text and the polygon is not used. Where no polygon exists (fifteen regions),
  `legs.json` carries an argued `extent` for the region: a corridor (a river reach, a
  stretch of coast), a disc of stated radius around the label, or a polygon drawn
  from the text and the reconstructions, each with its sources and
  `confidence: argued`. An extent that cannot be argued (the Delta of Thrace, whose
  locality is unknown) is `unknown`, and the region constrains nothing, which the
  note says. `docs/DECISIONS.md` records the extent used for every region stage and
  why. The search chains the regions: a least-cost path from the start to some cell
  of the first region, from there to some cell of the next, and so to the end, found
  by dynamic programming over the sequence with the best entry cell chosen per
  region; `via` points from the text (Wave 8) stay hard and take their place in the
  order.
- **A marker for each region stage, derived.** The stage list, the slider, the intro
  line-draw and the provenance need a position on the line for every stage.
  `route.json` gains `stages[]`: `sequence`, `id`, `kind`, and for a region stage a
  `point` on the inferred path, the midpoint of the path's run inside the extent (the
  entry point when the run is the whole leg), with the kilometres from the previous
  marker. The map's stage marker for a region sits on the line at that point and is
  drawn as a small open mark, unlike a point stage; the label stays where it is; the
  sidebar lists it as "through Lycaonia". Nothing is written back to `places.json`.
  Parasang diagnostics run between consecutive markers, so a count given to a region
  is measured to its marker.
- **External information: `data/reconstructions.json`**, curated by hand from sources
  that can be read, validated by the build. `sources[]`: id, citation, licence, the
  committed file where there is one. `waypoints[]`: `source`, the `leg` or `stage`,
  what the author identifies (the stage's modern place, a crossing, a pass),
  `lat`/`lon`, `coord_method` (the author's own figures; a modern place name looked up
  in Natural Earth or Pleiades; a public-domain map georeferenced as in Wave 6, with
  residuals), the `page` or map, and a paraphrase of at most a sentence. The sources
  committed under `data/raw/`: Ainsworth 1844, who walked the route (public domain,
  the archive.org OCR text); Rennell 1816, the first reconstruction (public domain,
  OCR text); Paradeisopoulos 2013 and 2014 (CC BY 3.0, the PDFs). Lendle, Manfredi,
  Mitford, Brennan, the Landmark edition and Reade are in copyright and unreachable
  from the cloud: a session cites them only from what it can read, and a recollection
  without a page is a note marked unverified, never a waypoint. An author's
  identification is a citable fact; an author's drawn line on a copyrighted map is not
  traced. In the cost surface the waypoints are attractors, like the roads: a corridor
  of stated radius around each, a factor below one that falls as more sources agree,
  **run with and without** and the movement recorded. The text constrains, the
  scholars attract, the terrain decides: a waypoint is never a hard `via`. Where
  sources disagree, the leg's notes list the alternatives and the choice says why;
  the better-supported identification wins unless the terrain or the text argues
  otherwise.
- **The sea rule.** `mode` is `march` or `sail`; `mixed` goes. A leg is `sail` only
  when the text says that the body whose line we draw went by ship, cited in
  `figures` or `clues`, or when no land path can join its ends (the strait from
  Chrysopolis to Byzantium, VII.1; Thrace to Lampsacus, VII.8), recorded as
  `why: must have been`. The line we draw is the main body's, Xenophon's own where
  the army split: Trapezus to Cerasus is a march (the sick sailed, V.3), Heraclea to
  Calpe is a march (the Arcadians sailed, VI.2–3), Cotyora to Sinope and on to
  Heraclea is a voyage (V.5–VI.1). A detachment's voyage is recorded in the leg as
  `also_by_sea` with who and the citation; the interactive map may draw it as a thin
  sea line, the SVG does not. A `march` path never touches a water cell of the Wave 7
  mask: a hard constraint, checked by the fetch script as a failure, not a listing.
  An endpoint that falls on water (six places sit in the sea at 15 arc-seconds:
  Perinthus, Selymbria, the Delta, the Carsus, Antandrus, Phoenicia) is snapped to
  the nearest land cell for the search only, the distance recorded, the point not
  moved. If no land path exists, the leg is `unroutable` and drawn as its chord,
  never routed by sea.
- **The Thracian order.** Wave 8 found that the dataset's order of the Thracian
  stages (VII.2–8) differs from the text's. Correct `route_sequence` to the text's
  order, with the citations in `docs/DECISIONS.md`; it is a data correction, not a
  coordinate move. The sail leg to Lampsacus then starts where the text has the army
  embark.
- **The line is solid.** Both maps draw every `march` leg in the route token at full
  weight whatever its confidence, and `sail` legs in the sea dash. `confidence` and
  `why_uncertain` stay in `route.json`, on the provenance page and, in one sentence,
  in the sidebar's stage entry ("inferred from the terrain; the text gives no
  landmark between Pylae and Babylonia"). The interactive map may offer one layer
  toggle, "show uncertainty", that dashes `uncertain` legs, off by default; the SVG,
  which cannot toggle, is solid. The legend reads "Line of march, inferred from the
  text, the terrain and the reconstructions" and "By sea". `build.py --chords` stays.
- **Validation.** Exactly one leg per consecutive pair of point stages; `through`
  equals the region stages between them, in order; every region stage has an extent
  or `unknown` with a note, and a marker on its leg's path inside its extent; no
  `march` point on water; every `sail` leg cites or says "must have been"; every
  waypoint has a source, a page or map, a coordinate method and lies in the map box;
  `confidence` and `mode` from the fixed vocabularies; the build warns when a region
  stage's extent is not its `areas.json` polygon and the note does not say why.
  Running the build twice gives no diff.
- **Docs.** `docs/DATA.md` (stage kinds, `through`, extents, `reconstructions.json`,
  `stages[]` in `route.json`), `docs/DECISIONS.md` (the extent per region stage, the
  sea legs, the Thracian order, which reconstructions were followed where, the
  per-leg table re-run), `docs/SOURCES.md`, `docs/SOURCE_REVIEW.md` (the
  reconstructions re-verdicted by what could be read), `README.md`, `CLAUDE.md`
  (stages are points or regions; the line is the most likely route and solid; no sea
  without a citation; `reconstructions.json` is curated and never seeded over).

Wave 9 was completed on 2026-10-01 (PR tervio/anabasis-map#6); `docs/STATUS.md` has
the record and `docs/DECISIONS.md` the extents, the sea legs, the Thracian order, the
reconstructions followed and the per-leg table. 74 point stages and 23 region stages;
73 legs, 14 attested, 11 inferred, 48 uncertain, all drawn solid; the extents 4 polygons,
18 argued (9 discs, 7 corridors, 2 polygons) and 1 unknown; 114 waypoints and 88 notes
from four sources; the reconstructions moved 11 of 53 land paths, the roads 26 of 65;
6 sail legs, every one cited; 5 stages snapped for the search; no march path on water.
One decision beyond the specification: figures that share a span are summed before the
parasang diagnostic is taken, and a group in which a figure has stages but no count is
partial and gets no rate.

### Wave 10: the fine-tuning round, locally, in phases

The map is not yet fit to circulate (owner, 2026-10-01). What stands between it and a
minimum viable map is the to-do list in `docs/STATUS.md` ("To do (not blockers)"),
whose items are the specifications; this wave fixes their order, their dependencies,
the points where the owner decides, and what done means for each. The work runs
**locally on the owner's machine** (README, "Working locally"; the venv at
`~/.venvs/anabasis-map`), with the owner present: a checkpoint is a conversation, not a
PR comment. Each phase ends in commits on `master`, pushed, the build run twice with no
diff before each, and a dated entry under Wave 10 in `docs/STATUS.md`'s record. Phases
1, 7 and 8 are independent of the rest and can be taken whenever a session is short;
2 before 3, 4 before 5, and 5 before 6, because the leg cards should be written once,
for the leg schema with branches. The standing rules hold throughout: no coordinate is
moved by an inference, a change to a point is a sourced edit with its reason recorded,
the line stays solid, and nothing is drawn that nobody has argued for.

**Phase 0: ground check.** Before the first change: `git status` clean and Dropbox
synced; `python3 scripts/build.py --check`, then the build twice with no diff; the venv
imports every package in `requirements.txt`; `infer_route.py` re-run once and its
`route.json` identical to the committed one apart from `meta.run`, `meta.seconds` and
`meta.versions` (verified 2026-10-01; to be repeated because packages drift). Done
means: the four outputs rebuilt and unchanged, the sizes noted.

**Phase 1: the scale bar.** Specification: the to-do item. Decisions fixed here: the bar
is true along the standard parallel, 38°N, where one degree of longitude is
111.32 km × cos 38° = 87.7 km, and its caption says "true at 38°N"; the conventional
parasang is 30 stadia (Herodotus); the stadion's length, 177 to 185 m in the
conventions in use, so 5.3 to 5.55 km a parasang, is fixed in this phase from a cited
source and recorded in `docs/DECISIONS.md` with the alternatives and the parasang
diagnostic's finding that Xenophon's own is often shorter; the bar says "a parasang of
30 stadia; Xenophon's is sometimes shorter".
Interactive map: a `scaleBar()` in the overlay, called from `draw()`, picking its
length from a nice-number ladder in kilometres so the bar stays between a fifth and a
third of the viewport, with the parasang and stadion ticks under the same baseline;
theme tokens, no literals; hidden when the viewport is narrower than 420 px. SVG: a fixed
bar in the legend block, the same three units. Touches `src/map.template.html`,
`scripts/build_svg.py`, `docs/DECISIONS.md`, `README.md`. Done means: both maps show the
bar, the interactive one follows the zoom and the window, the SVG's measures right
against the grid at 38°N, both outputs inside their budgets.

**Phase 2: episodes, the candidates.** Specification: the to-do item's first step.
Read `data/anabasis_dakyns.json` through, book by book, and write
`docs/EPISODES.md` as a candidate table: a proposed id, a title, the citation(s), the
place or leg it belongs to, how surely it can be located (at a place; on a leg, with
the fraction along it the text supports; in a region only), and one line of what
happens. Candidates are the memorable incidents a reader would look for: the mad honey
(4.8.20–21), the review at Tyriaeum, the mutiny at Tarsus, Cunaxa, the arrest of the
generals, the crossing of the Centrites, the snow and the bulimia in Armenia, the
underground villages, Theches and the sea, the Mossynoecian customs, the division at
Heraclea, the Thracian winter with Seuthes, and whatever else the reading finds; aim
for forty to sixty rows rather than a short list, so the choice is the owner's.
**Owner checkpoint: the owner marks the chosen rows; nothing in `data/` or `dist/`
changes in this phase.**

**Phase 3: episodes, the data and the symbol.** Specification: the to-do item's second
step, for the chosen rows. `data/episodes.json` is curated by hand like
`reconstructions.json` and never seeded: `{meta, episodes[]}`, each
`{id, title, refs[], at, confidence, summary, kind}` where `at` is one of
`{"place": id}`, `{"leg": n, "fraction": 0–1}` or `{"region": id}`, `confidence`
follows the places' scale, `summary` is a paraphrase capped by the validator at 200
characters, and `kind` is a small closed set (battle, hardship, wonder, custom, council,
crime) for the legend. `common.load_episodes()` and `validate_episodes()` (ids unique,
refs resolve through `TextIndex`, the place or leg exists, a fraction lies on a drawn
leg, the cap). Interactive map: a symbol of its own in the overlay at a constant size,
one legend row, a section "Episodes" in the sidebar listing them in text order, each
entry linking to the passage and to the place's or leg's provenance card; the stage
slider shows an episode once its stage is reached; hover and selection as for places.
SVG: the same symbol, the entries in the tooltip layer and a list in the legend block.
Provenance page: a short card per episode under its own heading. Docs: `docs/DATA.md`
(the file), `docs/DECISIONS.md` (the location rule applied per episode), `CLAUDE.md`
(the file is curated, never seeded; the symbol), `README.md`. Done means: every chosen
episode on both maps and in the text with its links checked, counts in `meta.counts`.
*Revised by the owner on 2026-10-16, at the checkpoint:* all candidates are taken; a
`highlights` list (the owner's for Book I, the rest picked to the same rule) is what the
overall map shows, every episode with a high location appears on zooming in, and a book
menu zooms to each book and shows its episodes; the rest stay in the list until located.
`kind` and the tiers were dropped for one symbol (`docs/DECISIONS.md`).

**Phase 4: divided marches, the cases and the model.** Specification: the to-do
item. First the reading: every stretch where the army moved as two or more large units
on different routes, from the whole text, not only the starting points listed
(Menon's division into Cilicia, 1.2.20–25; the fleet beside the march, 1.4; the sick by
sea from Trapezus and from Cerasus, 5.3, 5.4; the three-way division from Heraclea to
Calpe, 6.2–6.3; the Thracian books, 7.2–7.6). Each case into a table in
`docs/DECISIONS.md`: the units, who led them, their size where the text gives it, the
mode of each, the point stages where they parted and rejoined, what the text says of
each unit's way, the citations, and which unit's line is the main line (Xenophon's own
where he is with a unit; otherwise the larger body). Then the model: a `branches[]`
list at the top level of `legs.json`, each branch `{id, unit, who, size, mode,
from_seq, to_seq, via[], clues[], constraints[], refs[], notes[]}`, running between two
point stages that may be several legs apart (Menon's branch spans Iconium to Tarsus),
cited like a leg and seeded from a `BRANCHES` table in `seed_legs.py`; the `also_by_sea`
field is retired, its three cases becoming sail branches. The main line over the
spanned legs is marked `divided: true` in `route.json` so both maps can draw the
stretch in the divided style. **Owner checkpoint: the case table, before anything is
built.**

**Phase 5: divided marches, the line.** `common.validate_legs()` validates the
branches (endpoints are point stages on the line, from before to, no sea without a
citation, refs resolve); `infer_route.py` runs each branch as it runs a leg, with and
without the attractors, a march branch never on water, a sail branch by the sea graph,
and writes `route.json` `branches[]` with points and diagnostics. Both maps draw a
branch with the route token in a lighter or doubled stroke, and the main line's divided
stretches the same way, so a reader sees where the army was more than one body; the
legend says so; the stage slider and the intro line-draw follow every branch of a
divided stretch together with the main line; the sidebar's leg sentence names the
units. The provenance page lists the branches under their legs. Docs: `docs/DATA.md`
(branches in `legs.json` and `route.json`), `docs/DECISIONS.md` (the per-branch table,
the main-line rule), `CLAUDE.md` (the sea rule rewritten for branches), `README.md`.
Done means: every case of Phase 4 drawn on both maps, no march branch on water, the
inference deterministic twice, `also_by_sea` gone from the data and the code.
*At the checkpoint (2026-10-16) the owner approved D1 to D4, no borderline case as a
branch, and ruled that the body Xenophon was with is the main line in the way it is
drawn: so leg 55 became his voyage and inland march, with the landing argued from
Ainsworth, and the branches are drawn thin; the main line's divided stretches keep the
main style rather than a doubled one (`docs/DECISIONS.md`).*

**Phase 6: provenance cards for the legs.** Specification: the to-do item, applied to
the leg schema as it stands after Phase 5. `build_provenance.py`'s `march_section()`
reshaped: a **method summary** first, a definition list of the terms the cards use
(least-cost path and walking time on the slope; water impassable; river barrier priced
by discharge; extent of a region stage; attractor, run with and without; snapped
endpoint; the parasang diagnostic and its flag; attested, inferred, uncertain; cited and
must-have-been sail legs; branch and divided stretch), each term a `<dfn>` with an
anchor, the summary referring to `scripts/infer_route.py` and `docs/DECISIONS.md` on
GitHub by link and by path in words. Then one **card per leg** in the form of the place
cards, with the anchor `#leg-N` the maps already link to, holding what the item lists:
the two stages and the regions passed, Xenophon's figures with citations, mode and a
sail leg's citation, the extent per region with its source, path and chord length,
what the roads and the reconstructions did and which reconstructions were considered,
the branches, the confidence and in one or two sentences why, links to the passages
and to the two place cards. The build checks that every term a card uses in its fixed
vocabulary is defined in the summary. Done means: 73 cards (plus the branches), every
anchor resolved by `check_links`, the provenance page still well under a megabyte.

**Phase 7: the name report.** Specification: the to-do item. Read the unlinked
capitalised words in `docs/NAME_REPORT.md` once; the words that are not places
(persons, peoples already matched, common words capitalised at sentence start) go into
`IGNORE` in `scripts/seed_name_index.py`, and any form of a place into `EXTRA`; the
seeder is re-run and the build rewrites the report. Done means: the report lists only
genuine open questions, each with a note on why it is open; the before and after
counts recorded in `docs/STATUS.md`.

**Phase 8: the disputed points.** Two parts, both owner decisions. (a) The to-do
item: alternatives beyond Pleiades for Theches, the Armenian rivers and Certonus, taken
from the readable sources in `data/raw/` (Ainsworth 1844, Rennell 1816,
Paradeisopoulos 2013 and 2014) where an author's figures or a name looked up in the two
allowed gazetteers give a citable coordinate, added through `seed_alternatives.py`'s
table with the page cited; none without one. (b) The deficiencies the sessions flagged
for a human, each proposed to the owner with its source and taken only on approval, as
a sourced edit to `places.json` with its reason in the provenance `reasoning` and in
`docs/DECISIONS.md`, never as an inference moving a point: the Zapatas on the Lesser
Zab where every reconstruction reads the Great Zab; the Chalybes, Mossynoeci and
Tibareni labels beyond the legs that pass them; the Centrites 40 km off the Botan;
the Pyramus stage, which the Greek has and Dakyns' text lacks (his one stage of five
parasangs from the Psarus to Issus covers 84 km); the six places in the sea
on the land mask (a finer coast in `fetch_terrain.py` for Perinthus and Selymbria, the
rest to be argued); and the corridor-extent marker at a leg's start, whose rule could
place it at the corridor's midpoint instead. **Owner checkpoint: the list of proposed
corrections, each approved or declined.** Done means: every approved correction made
with its citation, `infer_route.py` re-run once at the end, the diagnostics table in
`docs/DECISIONS.md` refreshed.

**Side tasks in the cloud (launched 2026-10-16).** Two pieces of pure reading went to
cloud sessions while the phases ran locally. The rules for both: branch from `master`,
one draft PR each; do **not** edit `docs/STATUS.md`, which the local session edits
concurrently: the record goes into the task's own document and the PR description, and
the local session folds it into the status record on merge; run the build twice with no
diff and never hand-edit a generated file; open no browser tabs; when done, mark the PR
ready and comment "@tervio" with the task's name and "is ready to inspect".

- **A: the mention audit.** Check every mention of `data/places.json` against the
  passages it cites: each ref resolves through `common.TextIndex`, and the section in
  force there narrates what `detail` says; the `kind` is right as `docs/DATA.md`
  defines the five; `person` is on the `*_origin` kinds only and names the right
  person; a `ref_note` says where the text falls short; the detail is a paraphrase,
  never more than a few words of Dakyns. Then the `clues` and `figures` of
  `data/legs.json` (the `LEGS` table of `scripts/seed_legs.py`): each clue's citation is
  the section its find phrase stands in and its text paraphrases the passage; each
  figure's stathmoi and parasangs are what the text says and its span the stages it
  covers. Start from the "For a human" notes of the Waves 1 to 3 record in
  `docs/STATUS.md` (Gorgion at Halisarna looks like an error for Procles). Fix in
  place what is plainly wrong: a wrong ref, a detail the text contradicts, a wrong kind
  or person, a clue's citation or wording (in `seed_legs.py`, re-seeded). Change no
  figure, span, halt or constraint and nothing else that moves the inferred line: list
  those as proposals; if the build then wants `infer_route.py` re-run, re-run it and
  report that the line did not change. Write `docs/MENTION_AUDIT.md`: the method, the
  counts (mentions and clues checked, fixed, proposed), every fix with its before and
  after, every proposal with its passage and reasoning.
- **B: the research for Phase 8.** Prepare both parts of Phase 8 and change no data:
  for each item, a proposal in `docs/CORRECTIONS.md` with what stands now (the value,
  its source, the diagnostic that flags it), what is proposed, the sources with page or
  passage (only what can be read in `data/raw/`, the text, or the two allowed
  gazetteers through their GitHub mirrors, as `data/reconstructions.json`'s rules
  require), the confidence, and what the change would do: for a coordinate or a rule,
  run `scripts/infer_route.py` on a scratch copy with the change and report the
  affected legs' path length, parasang diagnostic and confidence before and after,
  never committing that run. The items are (a) and (b) of Phase 8 above, with the
  Armenian rivers read as the Centrites, the Teleboas and both Phasis rivers. Where no
  source supports a change, the proposal says so. Each proposal ends with one line for
  the owner: approve, decline, or needs a source.

**Two more side tasks (launched 2026-10-16, while Phase 5 runs locally).** The same
rules as A and B, and one more: **change nothing in `data/`, `scripts/`, `src/` or
`dist/`**, since the local session is rewriting the legs, the route and the pages at
the same time. Each task writes only its own document, and its PR touches nothing else.
Sources as for B: only what can be read in `data/raw/`, the text, or Pleiades and
Natural Earth through their GitHub mirrors (pleiades.stoa.org is refused from the
cloud; `raw.githubusercontent.com/isawnyu/pleiades-datasets/main/data/gis/places.csv`
and `names.csv` work), each coordinate with the method `data/reconstructions.json`'s
rules allow (the author's own figures, a name looked up in a gazetteer, a
georeferenced public-domain map). Every proposal ends with one line for the owner:
approve, decline, or needs a source.

- **C: the places Xenophon names that the dataset lacks.** The open questions of
  `docs/NAME_REPORT.md` (the `OPEN` table of `scripts/seed_name_index.py`) include 30
  places the text names and `data/places.json` does not have, four of them on or
  beside the march (Atarneus, the Carcasus, Ophrynium, Parium; the "To do" list of
  `docs/STATUS.md` has their Pleiades ids). For each of the 30, in
  `docs/MISSING_PLACES.md`: every occurrence with its citation and what the text says
  there; whether the army was there, passed it, or it is only named; a Pleiades match
  (id, title, representative point, precision) or why there is none; a proposed entry
  for `places.json` as `docs/DATA.md` defines it (id, name, feature type, modern name,
  coordinates, `coord_confidence`, and the mentions with kind, book, a short
  paraphrase and refs); which `OPEN` words it would turn into forms; and, for one that
  would touch the line (a new stage, or a place a leg's clue names), what that would
  change, without running anything. The four on the march first, then by book. The
  closing comment: "@tervio The missing places are ready to inspect".
- **D: locating the episodes not drawn.** `data/episodes.json` has 183 episodes; the
  82 whose location is not `high` are listed but not drawn (the rule:
  `docs/DECISIONS.md`, "Episodes: the highlights first"). For each of the 82, in
  `docs/EPISODE_LOCATIONS.md`: what the text says about where it happened (the
  passages, the day counts, the landmarks), whether a place already in the dataset is
  the right `at` after all, whether the text's own figures put it at a share along its
  leg more surely than now, and whether a commentator readable in `data/raw/`
  (Ainsworth 1844, Rennell 1816, Paradeisopoulos 2013 and 2014) or a gazetteer entry
  identifies the spot, with page and a coordinate by an allowed method. Propose the new
  `at`, `confidence` and `location_note`, or say that it stays as it is and why; never
  raise a confidence without a source. Where a sourced point is not a place of the
  dataset, propose how `episodes.json` would carry it (a new `at` form with its
  source) as a question for the owner. Start with the owner's example, the Carduchian
  pass turned by the volunteers (IV.3; case D15 of the divided marches), then the mad
  honey (IV.25), the Taochian stronghold (IV.18) and the rest by book. The closing
  comment: "@tervio The episode locations are ready to inspect".

**Closing.** When the phases are done, `docs/STATUS.md` records the wave with numbers
(the episodes chosen and drawn, the branches and the divided stretches, the cards, the
report's counts before and after, the corrections made), the roadmap gets its
completion note, and the owner judges again whether the map is fit to circulate. If a
later phase is better run in the cloud, the launch procedure of Waves 1 to 9 still
applies and nothing here depends on where the work is done.

### Done means

All outputs build from one command, twice, with no diff. `docs/STATUS.md` has no
"in progress" items. Every blocker is listed with what was tried. The PR description
summarises each wave with numbers. For Waves 1 to 3 those were paragraphs anchored,
mentions with refs, places with a Pleiades match, occurrences linked, unmatched names
reported. For Wave 4: lines drawn, vertices, the source chosen. For Wave 5: peoples
listed by prominence, polygons drawn with their confidence, sources cited. For Wave 6:
polygons sourced per map with fit residuals, regions that did not map, and the
licence consequences recorded. For Wave 7: the relief's
resolution and the size of each output, the fine layers' vertex counts, and the river
places now standing on a line. For Wave 8: legs with parasangs parsed, legs by
confidence, the diagnostics table, and how many legs the road attractor moved. For Wave 9: stages by kind, the extent used per
region stage (polygon, argued or unknown), the reconstructions read and the waypoints
taken per source, how many legs the reconstructions moved, the sea legs with their
citations, the places snapped for the search, and legs by confidence before and after. For Wave 10, per phase: the
check of Phase 0, the scale bar's figures, the episodes offered and chosen, the cases
and branches, the cards, the report's counts, and the corrections approved.

### Wave 11: the first web version

Planned 2026-10-21 with the owner, after Wave 10: (1) the owner's review of the four
pages, the go or no-go; (2) hosting, the repository public and `dist/` on GitHub Pages by
a workflow that rebuilds from `data/` and refuses to deploy a difference; (3) licences,
MIT for the code and CC BY-SA 4.0 for the data and docs, the share-alike inherited from
the satrapy polygons, with full credits; (4) corrections by the repository's issues and
an open-questions section on the provenance page; (5) a version on every page, a log of
revisions, a tag per version. Steps 2 to 5 are prepared and step 1 waits on the owner;
`docs/RELEASE.md` is the checklist and the commands. Not yet planned: stable anchors for
the legs (a renumbering breaks `#leg-N` links from outside), the web fonts served from the
pages themselves instead of Google's, and a last pass at phone width and with the
keyboard.


### Wave 12: research for the first revision, in the cloud

Planned 2026-11-04 with the owner, who asked what further research could improve and
chose three tasks for the cloud, a fourth to follow if the first three show it is worth
it, and GeoNames admitted as a third gazetteer (`docs/DECISIONS.md`; the extract is
`data/raw/geonames_box.tsv.gz`, searched with `scripts/geonames_lookup.py`). Where the
data is weakest: 40 of the 98 stages are `low`, 48 of the 74 legs `uncertain`, and the
115 waypoints of `data/reconstructions.json` come from Rennell 1816, Ainsworth 1844 and
Paradeisopoulos 2013–14 alone. None of this holds up the first version; what the tasks
find is proposed to the owner and lands as a revision logged in `docs/CHANGES.md`.

**Rules for E, F and G**, the side tasks' rules of Wave 10 with these changes:

- Branch from `master`, one draft PR each, its description kept current; mark it ready
  and comment "@tervio" with the task's name and "is ready to inspect" when done. Open no
  browser tabs. Do **not** edit `docs/STATUS.md`, `docs/DECISIONS.md` or
  `docs/CHANGES.md`: the record goes into the task's own document and the PR, and the
  local session folds it in on merge.
- E and F change nothing in `data/`, `scripts/`, `src/` or `dist/` except new files under
  `data/raw/` (a source they cite must be readable there; its row for
  `data/raw/README.md` goes into the task's document, not into that file). G is the one
  task that edits data, as stated below.
- Sources: only what can be read in `data/raw/` (or is added there, public domain or
  openly licensed, with its licence stated), the text, and the three gazetteers:
  Natural Earth and Pleiades through their GitHub mirrors (pleiades.stoa.org is refused
  from the cloud; `raw.githubusercontent.com/isawnyu/pleiades-datasets/main/data/gis/places.csv`
  and `names.csv` work) and GeoNames through the committed extract. Each coordinate by a
  method `data/reconstructions.json` allows (`author`, `gazetteer`, `georeferenced`).
  A GeoNames match is taken only where its province and its distance from the place the
  author describes agree; Pleiades' known traps are listed at the end of the Wave 9
  section of `docs/SOURCE_REVIEW.md`. The copyrighted reconstructions (Lendle, Manfredi,
  Mitford, Brennan, the Landmark edition, Reade) stay uncited.
- Every proposal says what stands now (the value, its source, the diagnostic that flags
  it), what is proposed, the sources with page or passage, the confidence, and for a
  coordinate or a figure what it would do to the line: run `scripts/infer_route.py` on a
  scratch copy and report the affected legs' path length, parasang diagnostic and
  confidence before and after, never committing that run (E and F). It ends with one
  line for the owner: approve, decline, or needs a source.
- Every source looked at gets a verdict line in the task's document in the form of
  `docs/SOURCE_REVIEW.md` (chosen, second best, poor, dead end, with why), including the
  ones that turned out empty, so nobody fetches them again.
- Run the build twice with no diff; never hand-edit a generated file.

- **E: the text checked against the Greek.** Every figure of the route model is Dakyns'
  English, and Dakyns has already been caught without one (b4: the Greek's two stages
  and fifteen parasangs from the Pyramus to Issus). Read the Perseus Greek
  (`PerseusDL/canonical-greekLit`, `data/tlg0032/tlg006/tlg0032.tlg006.perseus-grc2.xml`)
  and Brownson's English (`...perseus-eng2.xml`) beside `data/anabasis_dakyns.json`, by
  standard section. (1) Every stathmos, parasang, stadion, day and other count the Greek
  gives on the march, from 1.2.5 to the end: list each with its section, the Greek
  figure, Dakyns' and Brownson's, and whether `data/legs.json` (the `LEGS` table of
  `scripts/seed_legs.py`) carries it and with what span; every place where Dakyns omits,
  adds or alters a figure is a finding, with what recording it would change (a figure
  is recorded today only in Dakyns' words: say what a rule admitting the Greek's figure
  would take). (2) Every place name: the Greek form at each passage `data/places.json`
  cites, and every passage where the Greek names a place Dakyns does not (or the reverse);
  the forms that would serve `data/name_index.json` and the Pleiades matching.
  (3) The ancient cross-checks, from public-domain or openly licensed texts: Arrian's
  *Periplus Ponti Euxini* for the stadia between the Pontic stations (Trapezus, Cerasus,
  Cotyora, the Thermodon, the Iris, the Halys, Sinope, Harmene, Heraclea, Calpe,
  Byzantium) set against the distances between the dataset's points along the coast;
  Diodorus 14.19–31 where his days or figures differ from Xenophon's; Plutarch,
  *Artaxerxes* 7–8 (Cunaxa and its distance from Babylon); Strabo where he gives
  distances on the route (Thapsacus, the Euphrates crossing, the Armenian rivers). Writes
  `docs/GREEK_CHECK.md`: the method, the counts, the table of figures, the findings, the
  proposals. Closing comment: "@tervio The Greek check is ready to inspect".

- **F: sources for the questions that wait on one.** Each item is recorded where it was
  found; read that first.
  (1) b1′ of `docs/CORRECTIONS.md`, the costliest: the villages of Parysatis and Caenae
  stand about 90 km south of where both commentators put them, so the four desert stages
  to the Zapatas run at 10.5 km a parasang. Ainsworth (p. 117, a note in
  `data/reconstructions.json`) puts the villages at "Tel Kunus" on Lynch's map of the
  Tigris and "Tel Geloos" on Rich's. Find those maps in a public-domain scan (the Indian
  Navy surveys of the Tigris by H. B. Lynch, F. Jones and their colleagues, 1840s–1850s;
  C. J. Rich, *Narrative of a Residence in Koordistan*, 1836; archive.org, Wikimedia
  Commons, the British Library's public-domain images), look the names up in GeoNames,
  and where a single sheet is the source and no gazetteer has the spot, georeference it
  as Wave 6 did the satrapy map (control points with residuals, the fit stated; the
  coordinate method `georeferenced`). That one sheet is also the **pilot for H**: report
  what it took (finding the scan, its resolution, the control points available, the fit,
  the hours) so the owner can judge H. Then Caenae itself (Ainsworth's Senn) the same way.
  (2) The Chalybes on the route (b2c), and whether the place should be split into the
  Chalybes of Book IV and the Pontic Chalybes of 5.5.1.
  (3) A finer coast for Perinthus and Selymbria (b5a): GSHHG at full resolution (LGPL),
  whether the two points then lie on land; if the download is refused from the cloud,
  say so and the local session does it.
  (4) The Mardians (`docs/MISSING_PLACES.md`, C11), the Selinus at Ephesus (C16), Locris
  (C27).
  (5) The three large disagreements no proposal has taken up: Thapsacus (Pleiades 735 km
  from the dataset's point), Gymnias (127 km), and Charmande (55 km up the Euphrates from
  Hit, which Ainsworth p. 84 and Rennell p. 107 both identify as Charmande): what the
  readable sources argue, a sourced `alternatives` entry for each where one can be had,
  and whether the point itself should move.
  Writes `docs/SOURCES_FOUND.md`. Closing comment: "@tervio The sources for the open
  questions are ready to inspect".

- **G: more travellers on the weakest stretches.** Read public-domain commentators and
  travellers who discuss the route and are not yet cited, and add what they identify to
  `data/reconstructions.json` by its rules. Candidates, none read yet: J. Macdonald
  Kinneir, *Journey through Asia Minor, Armenia, and Koordistan* (1818), whose title
  names the retreat of the Ten Thousand; F. R. Chesney, *The Expedition for the Survey of
  the Rivers Euphrates and Tigris* (1850), for Book I and the desert; W. J. Hamilton,
  *Researches in Asia Minor, Pontus, and Armenia* (1842), cited today only through
  Ainsworth; H. F. Tozer, *Turkish Armenia and Eastern Asia Minor* (1881); H. F. B.
  Lynch, *Armenia: Travels and Studies* (1901); K. Koch, *Der Zug der Zehntausend* (1850),
  whose download failed in Wave 8; G. Grote's notes on the route in his *History of
  Greece*. First a verdict on each (what it covers, whether a readable OCR text is
  reachable), recorded in `docs/SOURCE_REVIEW.md` under a new dated section; then the
  identifications, in this order of need: the 40 `low` stages (Armenia, the desert and
  Babylonia, the Pontic and Thracian stages), then the `medium` ones. Each source read
  goes into `data/raw/` (its row in `data/raw/README.md`) and `sources[]`; each
  identification a waypoint with page and coordinate method, or a note with why not.
  Then re-run `scripts/infer_route.py` once and report, per leg, what the new waypoints
  moved (path length, parasang diagnostic, confidence, the with-and-without movement the
  file records). G may edit `data/reconstructions.json`, `data/raw/`, `data/route.json`
  by the script, `data/release.json` (a credit per new source), `dist/` by the build,
  `docs/SOURCE_REVIEW.md` and the reconstructions section of `docs/SOURCES.md`; nothing
  else in `data/`, and no coordinate of `data/places.json`: a traveller who argues
  against a point is a diagnostic and a proposal, as always. Writes
  `docs/TRAVELLERS.md`: the sources with their verdicts, the counts (waypoints and notes
  added per source and per stage, stages that gained a first waypoint), the line's
  changes, and the proposals. Closing comment: "@tervio The travellers are ready to
  inspect".

- **H: the public-domain maps of the march, georeferenced.** Not run (decided
  2026-11-05, after E, F and G). Every host of the scans (archive.org, Commons, the
  British Library, HathiTrust) refuses the cloud, and the Gutenberg mirror carries no
  plates; its main target, Rich's "Tel Geloos" for the villages of Parysatis, is answered
  by Rich's own narrative (1836, vol. II, pp. 136–140: a mound near Qayyarah, above Assur
  and the Lesser Zab, so not Ainsworth's villages 18–20 miles below Senn); and the
  waypoints added in Wave 12 moved no leg by more than 6.6 km. Kiepert's, Rennell's and
  Ainsworth's routes as a comparison layer would be a feature, to weigh after the first
  version's feedback.

- **I: the Gutenberg text collated with the printed Dakyns.** Run instead of H. The
  owner's rule is that the Gutenberg transcription's quirks do not show in the outputs,
  and the transcription has dropped words where the eye skipped between two like
  phrases: three are restored already in `ERRATA` of `scripts/fetch_text.py` (the
  Pyramus clause of 1.4.1, p. 91; Aristeas the Chian in IV.6, p. 199; "to go the round
  of Hellas", 7.1.33, p. 279), and a rough word diff suggests about a dozen more. The
  printed edition is committed: `data/raw/dakyns_1890_vol1_ocr.txt.gz`, the OCR of the
  Cornell scan of *The Works of Xenophon*, vol. I (Macmillan 1890), Hellenica I–II
  first, then the Anabasis (from line 10,348); read it with `zcat`. Its running
  heads ("90 ANABASIS—BK. I." and the like) give the page; the side dates in braces,
  the footnotes at the foot of each page and the OCR's noise are interleaved with the
  text. E's G10 (the six altered counts) is already settled: all six are in the print
  as in Gutenberg, Dakyns' own.
  (1) Collate the whole Anabasis, every book, the preambles and Dakyns' footnotes,
  against the parser's text (`data/anabasis_dakyns.json`, which has the existing
  `ERRATA` applied): normalise both (whitespace, end-of-line hyphenation, "--" against
  the dash, quotation marks, ligatures), strip the running heads, page numbers and side
  dates, align the word sequences chapter by chapter (`difflib` on tokens serves), and
  classify every difference: (a) words the print has and Gutenberg lacks; (b) a word
  Gutenberg misreads where the print is legible; (c) words Gutenberg has and the print
  lacks; (d) spelling or punctuation conventions that change no sense; (e) OCR noise.
  (2) Every (a) and (b) the print shows clearly goes into `ERRATA`, as the three above:
  the file's words as they stand on **one line** of `data/raw/pg1170.txt` (the parser
  applies each to a single raw line and fails unless it occurs exactly once), the words
  read, and a comment with the section and the print's page. Dakyns' own wording,
  spellings and inconsistencies stay; where the OCR is too garbled to read the print's
  words with confidence, the difference is listed and not applied. Report every (c), and
  no more than a count and a few examples of (d) and (e). (3) The footnote marker "(3)"
  after Cleanor in II.5, whose note the Gutenberg file lost: if the print has the note,
  restore it by a small table in the parser (its text, the chapter and the number) and
  say so in the docstring; if not, say that. (4) Then re-run `scripts/fetch_text.py` and
  the build twice. If an erratum changes words that a `find` phrase of
  `scripts/seed_legs.py`, a mention's cited passage or an episode depends on, or brings a
  place name into the text, the build or `docs/NAME_REPORT.md` will show it: a new name
  goes into the tables of `scripts/seed_name_index.py` by its rules and that script is
  re-run; an erratum that would break a `find` phrase is left out and listed for the
  local session. May edit `scripts/fetch_text.py`, `scripts/seed_name_index.py` (its
  tables), `data/anabasis_dakyns.json` and `data/name_index.json` by those scripts, and
  `dist/` and `docs/NAME_REPORT.md` by the build; nothing else in `data/` or `scripts/`.
  The rules for E, F and G above hold otherwise. Writes `docs/COLLATION.md`: the method,
  the counts by class, a table of every (a), (b) and (c) with its section, page, the two
  readings and the verdict (applied, or why not), the errata added, the footnote
  finding, verdict lines for every source looked at, the blockers. Closing comment:
  "@tervio The collation is ready to inspect".

E and F start at once (they write only their documents and new raw files). G starts
after the local session has turned the Wave 9 notes that GeoNames can now coordinate into
waypoints and re-run the line, since both edit `data/reconstructions.json` and
`data/route.json`. E, F and G were merged on 2026-11-05 (PRs #11–#13); I starts from the
master that has them and the three errata.
