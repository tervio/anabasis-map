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

## Coastlines and rivers

Hand-drawn `[lon, lat]` arrays in `src/map.template.html` (`COASTS`, `RIVERS`). Drawn
from memory as an orientation aid, not derived from any dataset. Not suitable for
measurement. The replacement path is Natural Earth 1:50m physical vectors
(naturalearthdata.com, public domain), clipped to roughly 25–48°E and 30–43°N,
simplified, and baked into the template at build time.

## Worth consulting for the next pass

- **Pleiades** — stable URIs and coordinates for ancient places; the obvious backbone
  for a sourced version of this dataset.
- **The Barrington Atlas of the Greek and Roman World** — the standard cartographic
  reference, including for the disputed Armenian and Pontic stretches.
- **Natural Earth** — public-domain basemap vectors.
- Commentaries on the *Anabasis* for the route arguments, particularly the Carduchian
  passage, the location of Theches, and the crossing points on the upper Euphrates.
