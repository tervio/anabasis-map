# The first web version: review and publication

The steps from the owner's outline of 2026-10-21 (Part B), in order. Everything that does
not publish is done; publishing waits on the owner's go after the review below.

| step | what | state |
| --- | --- | --- |
| 1 | the owner's review of the four pages, the go or no-go | **waiting on the owner**: the tour below |
| 2 | hosting: the repository public, `dist/` on GitHub Pages | prepared: `.github/workflows/pages.yml`, idle while the repository is private; the switch is the commands below |
| 3 | licences: MIT for the code, CC BY-SA 4.0 for the data and docs | done: `LICENSE`, `LICENSE-DATA.md`, `data/release.json`; credits on `index.html#credits` |
| 4 | a way to send corrections | done: GitHub issues (live once public) with a template; the open questions on `provenance.html#open-questions` (`data/questions.json`); every page links both |
| 5 | versions | done: every page states the version from `data/release.json`; `docs/CHANGES.md` logs revisions; the tag `v1.0` at publication |

## The review tour (step 1)

Open `dist/` in a browser (any of the files; they need no server) and look at what changed
since the last review:

1. `index.html`: the new sections at the foot, "Corrections and questions" and "Credits
   and licences", and the version line.
2. `provenance.html#open-questions`: the nine questions put to readers (ten until Charmande was answered in Wave 12). Is the list the
   right one, and is the tone right for strangers?
3. `anabasis_map.html#ophrynium`: the new stage, and the leg from Lampsacus split there.
4. `anabasis_map.html#zapatas_river`: the Zapatas at the Great Zab's mouth; with Caenae at
   Senn and the villages of Parysatis at Ainsworth's distance below it (Wave 12, b1′), the
   leg from Caenae runs at 6.5 km a parasang and the leg from Opis at 5.8, neither
   flagged (`#villages_of_parysatis`, `#caenae`).
5. `anabasis_map.html#centrites_river`: the crossing at the Botan's mouth; the Carduchian
   episodes (III.12 to IV.4) re-placed along the redrawn leg.
6. `anabasis_map.html#halys_river` and `#iris_river`: the two Pleiades points that stand
   92 and 20 km off their rivers. Acceptable for a first version, or should the mouths be
   taken from the river lines (a new rule)?
7. `anabasis_map.html#mariandyni`, `#atarneus`, `#parium`, `#thurii`: some of the 26 new
   places, with "Show places he only mentions" ticked.
8. `anabasis_map.html#antandrus`, `#carsus_river`, `#mossynoeci`: the corrected points and
   labels; the stage slider's region markers (Syria, Arabia, Media) now mid-leg.
9. `anabasis.html#4.7.24`: the text page's version line, and the new links (5.6.9, the
   Pontic rivers).
10. On a phone, or a narrow window: the four pages at phone width (checked in Chrome on
    2026-12-25; not in Firefox, Safari or on a real phone).
11. `anabasis_map.html#ceramon_agora` and `#caystru_pedion`: the two points moved in
    Phrygia, and the line between them.
12. `anabasis_map.html#theches` and `#gymnias`: the alternatives from the papers on
    Theches, and the rewritten open question.

## Before going public

- **The history goes public with the repository.** It holds nothing that cannot be
  redistributed: every file in `data/raw/` is public domain or under a licence that
  allows it (`data/raw/README.md`), `refs/` is ignored and was never committed, and no
  file was ever deleted from the history (checked 2026-10-21). But the commit metadata
  carries two of the owner's e-mail addresses (a personal one, most commits, and a
  university one, 2 commits). Public commits show them. If that is not wanted, the
  history must be rewritten before the switch (a decision for the owner, not a default).
- The Pages workflow uses actions/checkout v4, setup-python v5, configure-pages v5,
  upload-pages-artifact v3 and deploy-pages v4; check for newer majors at publication.

## Publishing (on the owner's go)

1. In `data/release.json` set `status` to `release` and `date` to the day; head the 1.0
   entry of `docs/CHANGES.md` with the same; build twice, commit, push.
2. Make the repository public and turn on Pages from Actions:

   ```
   gh repo edit tervio/anabasis-map --visibility public --accept-visibility-change-consequences
   gh api -X POST repos/tervio/anabasis-map/pages -f build_type=workflow
   gh workflow run pages.yml && gh run watch
   ```

3. Tag the version: `git tag -a v1.0 -m "Version 1.0"` and `git push origin v1.0`.
4. Check the live site, https://tervio.github.io/anabasis-map/: every page loads, the
   links between them work, the fonts arrive, the issue link opens the template.

A revision after feedback: change the data, add an entry to `docs/CHANGES.md` under a
new version, set it in `data/release.json`, build twice, commit and push; the workflow
publishes it, and a tag marks it.
