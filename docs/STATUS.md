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

## In progress

- Wave 1b: provenance (`scripts/fetch_pleiades.py` written and run; page next).

## Not started

- Wave 1c: SVG map.
- Wave 2: `refs` on every mention.
- Wave 3: cross-links.

## Skipped

(nothing yet)

## Blockers

(none yet)
