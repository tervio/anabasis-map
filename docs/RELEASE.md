# The first web version: review and publication

The steps from the owner's outline of 2026-10-21 (Part B), in order. Everything that does
not publish is done; publishing waits on the owner's go after the review below.

| step | what | state |
| --- | --- | --- |
| 1 | the owner's review of the pages, the go or no-go | **waiting on the owner**: the tour below |
| 2 | hosting: a public repository with a clean history, `dist/` on GitHub Pages | history cleaned; `.github/workflows/pages.yml` prepared, idle while the repository is private; the steps are below |
| 3 | licence: CC BY-SA 4.0 for everything of the project's own, by tervio | done: `LICENSE` (its text), `LICENSE-DATA.md` (credit, exceptions), `data/release.json`; credits on `about.html#credits` |
| 4 | a way to send corrections | done: GitHub issues (live once public) with a template; the open questions on `provenance.html#open-questions` (`data/questions.json`); the About page links both |
| 5 | versions | done: the About page states the version from `data/release.json`; `docs/CHANGES.md` logs revisions; the tag `v1.0` at publication |

## The review tour (step 1)

Open `dist/` in a browser (any of the files; they need no server) and look at what changed
since the last review:

1. `about.html`: "Corrections and questions", "How it was made" (the sentence on Claude), "Credits
   and licences", and the version line.
2. `provenance.html#open-questions`: the nine questions put to readers (ten until Charmande was answered in Wave 12). Is the list the
   right one, and is the tone right for strangers?
3. `index.html#ophrynium`: the new stage, and the leg from Lampsacus split there.
4. `index.html#zapatas_river`: the Zapatas at the Great Zab's mouth; with Caenae at
   Senn and the villages of Parysatis at Ainsworth's distance below it (Wave 12, b1′), the
   leg from Caenae runs at 6.5 km a parasang and the leg from Opis at 5.8, neither
   flagged (`#villages_of_parysatis`, `#caenae`).
5. `index.html#centrites_river`: the crossing at the Botan's mouth; the Carduchian
   episodes (III.12 to IV.4) re-placed along the redrawn leg.
6. `index.html#halys_river` and `#iris_river`, moved to their mouths, and `#kings_ditch`,
   moved to near Falluja; the lakes, with Copais by Thebes, and the names of seas and lakes.
7. `index.html#mariandyni`, `#atarneus`, `#parium`, `#thurii`: some of the 26 new
   places, with "Show places he only mentions" ticked.
8. `index.html#antandrus`, `#carsus_river`, `#mossynoeci`: the corrected points and
   labels; the stage slider's region markers (Syria, Arabia, Media) now mid-leg.
9. `anabasis.html#4.7.24`: the new links (5.6.9, the
   Pontic rivers).
10. On an iPad, upright and lying: the four pages (checked in WebKit at iPad sizes on
    2026-12-31, not on a real iPad; phones are not a target).
11. `index.html#ceramon_agora` and `#caystru_pedion`: the two points moved in
    Phrygia, and the line between them.
12. `index.html#theches` and `#gymnias`: the alternatives from the papers on
    Theches, and the rewritten open question.
13. `index.html#pergamum`: the march ends here, stage 94; the raid on Asidates after it in the list
    and as a thin line on the map (`#asidates_tower`, `provenance.html#branch-raid-on-asidates`).

## Before going public

- **The clean history (the owner, 2026-12-31).** This repository was made on that day from the earlier
  one, which stays private as the archive (`tervio/anabasis-map-archive`). `git filter-repo` left out the HydroRIVERS
  extract, which its licence does not let us pass on by itself, and put `tervio` and the GitHub no-reply address for the
  owner's name and private addresses. Rewriting the old one in place was not enough: on GitHub its old commits stay
  reachable through the pull requests. Commit as `tervio` with the no-reply address, set in the
  repository's own `user.name` and `user.email`.
- Everything else in `data/raw/` is public domain or under a licence that allows it
  (`data/raw/README.md`); `refs/` is ignored and was never committed.
- The workflow has not run yet: it is skipped while the repository is private. Its actions were
  brought to their current versions on 2026-12-31.

## Publishing (on the owner's go)

1. In `data/release.json` set `status` to `release` and `date` to the day; head the 1.0
   entry of `docs/CHANGES.md` with the same; build twice, commit.
2. Make it public and turn on Pages from Actions:

   ```
   gh repo edit tervio/anabasis-map --visibility public --accept-visibility-change-consequences
   gh api -X POST repos/tervio/anabasis-map/pages -f build_type=workflow
   gh workflow run pages.yml && gh run watch
   ```

3. Tag the version: `git tag -a v1.0 -m "Version 1.0"` and `git push origin v1.0`.
4. Check the live site, https://tervio.github.io/anabasis-map/: every page loads, the
   links between them work, the issue link opens the template, and a shared
   link shows its picture (`src/preview.jpg`).

A revision after feedback: change the data, add an entry to `docs/CHANGES.md` under a
new version, set it in `data/release.json`, build twice, commit and push; the workflow
publishes it, and a tag marks it.
