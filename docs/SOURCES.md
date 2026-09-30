# Sources

## The text

Xenophon, *Anabasis*, books I–VII. The compilation follows the standard book and chapter
divisions. Place names, stage counts and parasang figures are Xenophon's own.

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
are not sourced to a standard reference. Anyone wanting citable positions should
reconcile the `high` and `medium` entries against Pleiades (pleiades.stoa.org), which
carries stable URIs, and record the Pleiades id per place. That is a well-defined future
task and would materially improve the dataset.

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

- **Pleiades** — stable URIs and coordinates for ancient places; the obvious backbone
  for a sourced version of this dataset.
- **The Barrington Atlas of the Greek and Roman World** — the standard cartographic
  reference, including for the disputed Armenian and Pontic stretches.
- **Natural Earth** — already the basemap; its `ne_10m_ocean` and land polygons would
  allow a filled sea, and later releases may add rivers this box lacks.
- Commentaries on the *Anabasis* for the route arguments, particularly the Carduchian
  passage, the location of Theches, and the crossing points on the upper Euphrates.
