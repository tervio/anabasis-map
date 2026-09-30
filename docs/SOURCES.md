# Sources

## The text

Xenophon, *Anabasis*, books I–VII. The compilation follows the standard book and chapter
divisions. Place names, stage counts and parasang figures are Xenophon's own.

**The translation shown in `dist/anabasis.html`** is H. G. Dakyns', from *The Works of
Xenophon* (Macmillan, 1890–97), as digitised by Project Gutenberg: eBook #1170,
"Anabasis", produced by John Bickers and David Widger, most recently updated by
Gutenberg on 29 October 2024. The plain-text file is committed unchanged as
`data/raw/pg1170.txt` (downloaded 2026-09-30 from
`https://www.gutenberg.org/cache/epub/1170/pg1170.txt`); `scripts/fetch_text.py` parses
it into `data/anabasis_dakyns.json`, and its `meta.raw_sha256` ties the two together.

Licence: the translation is in the public domain (Dakyns died in 1911). The Project
Gutenberg header, footer and licence text are stripped from everything this project
builds, and the Project Gutenberg trademark is not used, as the Gutenberg licence
requires of copies that drop it. The eBook's own reference numbers, marginal section
numbers and Dakyns' footnotes are kept.

What the file gives, and what it doesn't: 7 books, 51 chapters, 424 paragraphs, 274
marginal section numbers (printed where a section begins, so most sit mid-paragraph)
and 157 footnotes. The section numbering is the standard one but not every section is
marked, which is why a citation resolves to the nearest marked section not above it.
The Greek that Dakyns quotes is the transcriber's transliteration, in braces. One
footnote marker, "(3)" after Cleanor's name in II.5, has no note in the Gutenberg text;
it is left as plain text.

Names vary between manuscripts and editions. Where they do, the dataset takes the
commonest form and records the variant in `alt_names`. The known trouble spots:

- **Ceramon Agora** — also read as one word, and its location is unfixed.
- **Caystru-pedion / Caystrou Pedion** — "plain of the Cayster", not the Lydian Cayster.
- **Certonus** — appears as Carene and Cytonium in different texts.
- **Dardas / Daradax** — the river by Belesys's park.
- **Phasis** — Book IV's Armenian river is not the Colchian Phasis of Book V. Both are
  in the dataset, as `phasis_river_armenia` and `phasis_colchis`.

## Coordinates

Assembled per place, not from a single gazetteer, and graded by `coord_confidence`:

- **`high`** (40) — securely identified sites: Sardis, Colossae, Celaenae, Tarsus,
  Trapezus, Sinope, Byzantium, Pergamum, Babylon, Susa, and the Greek cities.
- **`medium`** (30) — agreed identifications where the exact point is approximate:
  Thapsacus at Dibsi Faraj, Larisa at Nimrud, Mespila at Nineveh, Cerasus at Giresun.
- **`region`** (53) — representative centroids for peoples and territories: the
  Carduchi, Chalybes, Taochi, Macrones, Mossynoeci, and the named provinces.
- **`low`** (53) — reconstructed from Xenophon's stage-and-parasang counts, or disputed:
  Gymnias, Mount Theches, Corsote, Pylae, Charmande, Certonus, the Armenian rivers.

**Note on provenance.** The coordinates were compiled from general geographic knowledge
in a session without network access, not transcribed from Pleiades, the Barrington
Atlas, or another citable gazetteer. They are good enough to plot and reason with; they
are not sourced to a standard reference. `data/provenance.json` and
`dist/provenance.html` now record, per place, what Pleiades says and how far its point
is from ours (see the next section). The coordinates themselves were not moved.

## Pleiades

**Pleiades**, the community gazetteer of ancient places (pleiades.stoa.org), CC-BY 3.0,
copyright its contributors, the Ancient World Mapping Center and the Institute for the
Study of the Ancient World. Consulted by `scripts/fetch_pleiades.py` on 2026-09-30.

- pleiades.stoa.org itself and the daily dump on atlantides.org were not reachable from
  the session that ran the script (the network policy refused the connections; the
  attempts and their errors are in `provenance.json` `meta.attempts`). The data came
  from the project's own GitHub mirror of the dump, `isawnyu/pleiades-datasets`, `main`
  branch: `data/gis/places.csv` (title, representative point, precision, Barrington
  Atlas reference) and `data/gis/names.csv` (every name and romanised form).
- Matching: each place's name, its `alt_names`, and a set of respellings (Greek
  endings, k for c, kh for ch, a dropped initial H, a doubled s) are looked up among
  the Pleiades titles and names. Candidates whose title carries the name outrank those
  that merely list it; a region is matched only on a title; a Pleiades river is never
  matched to the plain, city or region named after it. The best candidate is taken if
  it lies within the distance the feature type allows (settlements 100 km, 200 km where
  our own point is a reconstruction; peoples 150 km; regions 400 km; rivers 600 km,
  since Pleiades' point for a river is the whole river's). Nineteen entries that the
  respellings cannot reach (Kilikiai Pylai for the Cilician Gates, Gordyene for the
  Carduchian country, Meninx/Lotophagitis for the Lotus-eaters) are listed by id in the
  script's `EXTRA_CANDIDATES`, each with the note that explains it; they pass the same
  distance rule.
- What the match means: the same name, close enough. Where the two points differ by
  more than a few km the difference is recorded as `distance_km` and shown on the
  provenance page; nothing was moved. The rough Pleiades locations (`precision:
  rough`) are as approximate as ours.
- Worth a human's eye: Pleiades places Thapsacus at a rough point on the lower
  Euphrates, 735 km from our Dibsi Faraj, with a note that the site is lost; Gymnias is
  127 km from ours; the Pontic Chalybes (Pleiades 857083) are 299 km from our Armenian
  Chalybes and were not matched; the Colchis region point is 257 km from our centroid,
  which stands for the Colchians of Book IV near Trapezus.

## Coastlines, rivers and lakes

**Natural Earth**, version 5.1.2, 1:10m physical vectors. Public domain: Natural Earth
places no restriction on use or attribution (naturalearthdata.com/about/terms-of-use).

- Layers: `ne_10m_coastline`, `ne_10m_rivers_lake_centerlines`, `ne_10m_lakes`.
- Fetched as GeoJSON from the project's GitHub mirror at the `v5.1.2` release tag,
  `https://raw.githubusercontent.com/nvkelso/natural-earth-vector/v5.1.2/geojson/`,
  by `scripts/fetch_geo.py`, and not from naturalearthdata.com, which is not always
  reachable.
- Processed: clipped to 19–49°E, 29–46°N; simplified with Douglas-Peucker at 0.015° in
  the page's projected space (topology preserved); rounded to three decimals; pieces
  under 0.06° across dropped. Reservoirs (`featurecla = Reservoir`) and the Suez,
  Ismailiya and Gharraf canals and the Hindiyah channel are excluded as modern works.
- Result: `data/geo.json`, whose `meta` block repeats all of the above so the file
  describes its own provenance. About 4,500 vertices in all.

The basemap is the modern shoreline and modern river courses. Where those differ from
the geography of 401 BC (the silted gulfs of the Maeander and Cayster, the Cilician
deltas, the lower Mesopotamian rivers), `docs/DECISIONS.md` says so. Not suitable for
measurement: a coast simplified at 1.5 km is an orientation aid.

## Worth consulting for the next pass

- **Pleiades** — now consulted (above); the next pass is a human reading of the
  entries with a large `distance_km`, and of the places Pleiades has no entry for.
- **The Barrington Atlas of the Greek and Roman World** — the standard cartographic
  reference, including for the disputed Armenian and Pontic stretches.
- **Natural Earth** — already the basemap; its `ne_10m_ocean` and land polygons would
  allow a filled sea, and later releases may add rivers this box lacks.
- Commentaries on the *Anabasis* for the route arguments, particularly the Carduchian
  passage, the location of Theches, and the crossing points on the upper Euphrates.
