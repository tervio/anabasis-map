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

### Done means

All four outputs build from one command, twice, with no diff. `docs/STATUS.md` has no
"in progress" items. Every blocker is listed with what was tried. The PR description
summarises each wave with numbers: paragraphs anchored, mentions with refs, places with
a Pleiades match, occurrences linked, unmatched names reported.
