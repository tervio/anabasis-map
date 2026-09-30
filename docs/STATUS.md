# Status

Recovery point for the roadmap session (`docs/ROADMAP.md`). Updated at every step that
finishes, skips or blocks something.

Branch: `claude/loving-dijkstra-961un9`. PR: draft against `master` (see below).

## Done

- Session set-up: dependencies installed, build passes on `master`, this file created.
- Wave 1a: the text. `scripts/fetch_text.py` parses `data/raw/pg1170.txt` into
  `data/anabasis_dakyns.json` (7 books, 51 chapters, 424 paragraphs, 274 marginal
  section numbers, 157 footnotes, no warnings). `scripts/build_text.py` renders
  `dist/anabasis.html`. `scripts/common.py` now holds the projection, loading,
  validation, citation resolution and link checking; `scripts/build.py` orchestrates
  and `scripts/build_map.py` does what `build.py` used to. Source and licence recorded
  in `docs/SOURCES.md`.
  - Finding that changed the plan: the Gutenberg text prints the section number on
    the line where the section *begins*, and only 79 of 424 paragraphs carry one on
    their first line (167 have one or more mid-paragraph, 177 none). So every marginal
    number is anchored, not only paragraph starts: `<p id="1.2.6">` where the number is
    on the first line, `<span class="sec" id="1.2.8">` where it is mid-paragraph, and
    `1.2.6b` for a paragraph with no number. A citation resolves to the nearest mark
    not above it. `docs/ROADMAP.md` is amended to say so.
  - Quirk of the source: one inline marker, "(3)" after Cleanor's name in II.5, has no
    footnote in the Gutenberg file. It is left as plain text.

- Wave 1b: provenance. `scripts/fetch_pleiades.py` tries the daily dump on
  atlantides.org, then per-place JSON at pleiades.stoa.org, then the GitHub mirror
  `isawnyu/pleiades-datasets` (`places.csv` + `names.csv`). The first two were refused
  by the session's network policy (recorded in `provenance.json` `meta.attempts`); the
  mirror worked. Result: 148 of 176 places matched (by name and respellings, confirmed
  by proximity within a per-feature-type distance; 19 hand-listed candidates by
  Pleiades id in `EXTRA_CANDIDATES`), 19 `stage_count`, 4 `centroid`, 4 `unsourced`,
  1 `modern_site`. `scripts/build_provenance.py` renders `dist/provenance.html`. No
  coordinate was moved.
  - For a human: Pleiades' Thapsacus is a rough point 735 km from ours (their note says
    the site is lost); Gymnias 127 km; Sittace 100 km; the Pontic Chalybes 299 km from
    our Armenian point (not matched); the Colchis region point 257 km from our
    Colchians centroid (not matched); Cayster plain and Caicus plain have only river
    namesakes in Pleiades (not matched, by rule). Unmatched altogether: Peltae, Ceramon
    Agora, Thymbrium, Mascas, Corsote, Pylae, Charmande, the King's Ditch, Cunaxa,
    Physcus, the villages of Parysatis, Caenae, the Armenian snow plain and villages,
    the Thracian villages, the Delta, the Melinophagi, Asidates' tower, Comania,
    Parrhasia, Egypt, Melanditae, Tranipsae.
- Wave 1c: the SVG map. `scripts/build_svg.py` renders `dist/anabasis_map.svg`: basemap,
  route, markers by confidence, anchor labels read from the template's `ANCHORS`,
  CSS-only hover/focus tooltip per marker (name, modern name, confidence, mentions by
  book), `:target` highlight, theme tokens with `prefers-color-scheme`, no script
  element (the build refuses one). Framed to the basemap box; 170 of 176 places drawn,
  the six outside the box named in `<desc>`.
- Wave 1 docs: README, DATA.md, DECISIONS.md, SOURCES.md, CLAUDE.md and the roadmap's
  anchor convention updated to match what exists.

## In progress

- Wave 2: `refs` on every mention.

## Not started

- Wave 3: cross-links.

## Skipped

(nothing yet)

## Blockers

None. Two things were refused by the network policy but did not block: pleiades.stoa.org
and atlantides.org (the GitHub mirror of the Pleiades dump served instead, see Wave 1b),
and the Google Fonts stylesheet when pages were screenshotted (the pages fall back to
system faces, as designed).
