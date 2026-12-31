# Revisions

Every version the pages state (`data/release.json`), newest first, with what changed and
why. The decisions themselves, with their reasons, are in `docs/DECISIONS.md`; this file
says which version a reader saw a given point, line or reading in, so that a revision
prompted by outside feedback can be traced back to the report that prompted it (the
owner, 2026-10-21: every decision stays open to revision once the first version is on
the web).

## Since 1.0

- The name of the Mediterranean stands further west, clear of the Levant coast on an iPad (the owner, 2027-01-01).
- On an upright iPad "Fit the march" shows the whole march, centred, and there is no scale bar.
- The note "Drag to pan, scroll to zoom" is gone from the map.
- The card of a place on the march has links to the place before and the place after it, always in sight at its foot.

## 1.0 (31 December 2026)

The first version meant for readers outside the project, after twelve waves of work
(`docs/ROADMAP.md`, `docs/STATUS.md`). It was first prepared on 21 October 2026 and not
published then; the research done since is part of it (the owner, 2026-12-25).

- **The dataset:** 195 places Xenophon names and 7 drawn for context, 262 mentions, each
  cited to its section of Dakyns' translation; 94 stages of the march, 71 points and 23
  regions; 51 peoples and nations, 23 with an argued extent; 183 episodes of the story,
  107 drawn; sourced alternative locations for 19 places.
- **The line of march:** 70 legs inferred from the text, the terrain, the Roman roads and
  309 cited waypoints from 19 sources, Rennell (1816) to Brennan and Tuplin (2023); 13
  attested by the text, 13 inferred, 44 uncertain, each saying why; 25 of 39 parasang
  figures flagged; five branches where the army divided, and the raid on Asidates.
- **The text:** Dakyns' translation as printed in 1890, with every printed section number
  at the words its section begins with; the Gutenberg file's abridgement of his notes is
  left.
- **Provenance:** a card for every place, leg, branch and episode, and nine open questions
  where the data stops for want of a source.

### What changed between the October pre-release and this one

For anyone who saw the October pages; the decisions are in `docs/DECISIONS.md` ("Wave 12:
the research folded in" and after).

- **The text** follows Dakyns' printed edition of 1890 wherever the Gutenberg file
  departs from it: ten skipped clauses (among them the Pyramus clause of 1.4.1), about
  two hundred words dropped, misread or added, slips in the notes, and the note lost
  after Cleanor (2.5.37) restored (`docs/COLLATION.md`). The file's abridgement of the
  notes is not undone.
- **Points moved:** Caenae to Senn and the villages of Parysatis to Ainsworth's distance
  below it (b1′), so Book II's figures from Opis to the Zapatas fall in the band;
  Charmande to Hit; and (2026-12-25) the Ceramon Agora to İslamköy by Banaz (Ramsay) and the
  plain of Caystrus to Çay (Hamilton, Chesney, Ramsay for the plain). Each old position is in its provenance.
- **The line:** leg 15 (to Issus) carries Dakyns' two stages and fifteen parasangs; legs
  34–36 redrawn; Media's marker placed by a mended rule; 25 of 40 parasang figures
  flagged (27 in October). Koch's waypoints move nine legs, none by as much as a kilometre.
- **Sources:** five more travellers and historians (Grote, Layard, Lynch, Bird, Talbot)
  and, on 2026-11-06, Koch's *Zug der Zehntausend* (1850), read from archive.org, with
  53 waypoints and 30 notes; GeoNames as a third gazetteer; the Greek and the ancient
  cross-checks (Arrian, Diodorus, Plutarch, Strabo); 309 reconstruction waypoints (115 in
  October); sourced
  alternatives for Thapsacus, Gymnias, the villages, the Teleboas, Pylae and Cunaxa,
  and (2026-11-06) for the Delta of Thrace (Dakyns' Delcus) and the Drilae (Pleiades);
  a people's or district's label now lights its alternatives as a point does.
- **Mount Theches (2026-12-25):** the papers of Strecker, Kiepert and Briot (1870) and
  Brennan and Tuplin (2023) read, with 18 waypoints and 9 notes; five more alternatives
  for Theches and one for Gymnias; the open question rewritten from them. The line and
  both points are where they were. The source labels of a place's alternatives no longer
  overlap on either map: one with no room is left out (on the interactive map, until the
  zoom makes room), its ring still drawn and its source in the panel or tooltip.
- **The remaining travellers (2026-12-25):** Chesney (1850), Kinneir (1818), Hamilton
  (1842), Tozer (1881) and Ramsay (1890) read, with 80 waypoints and 28 notes. The line
  from Mespila to the Centrites now goes by Fındık and the one from Celaenae to Peltae by
  Işıklı. The two points moved in Phrygia bring the thirty parasangs between them from 1.8
  to 4.1 km each and the ten to Thymbrium from 8.6 to 4.5. Alternatives added for the
  Ceramon Agora (Hamilton), Thymbrium (Ramsay), the Dardas and Sittace (Chesney) and
  Cerasus (Hamilton).
- **The pages (2026-12-25),** after a check in a browser at phone, laptop and desktop
  sizes: the map's legend folds away and starts open only where it hides none of the
  march; the march and every place now fit a phone, and a fit keeps clear of the scale
  bar; a short window shows more
  of the place list; the provenance page no longer overflows a phone; a region's panel
  says its marker stands at the middle of the line's run inside the region, as it does;
  the Chalybes' question cites Koch; every working note cited is a link.
- **Open questions:** nine; Charmande's is answered, and the villages' and Perinthus'
  questions say what is still wanted.
- **The look (2026-12-31):** both maps draw the land in an earth colour and the sea in the
  lakes' colour; lines of prose run to 234 mm, an A4 page's 170 mm enlarged as the type is, where the
  window allows; the line with the version, the credits and the corrections link is gone
  from the map, the text and the provenance page (the About page keeps all three).
  The text, the provenance and the About page are justified, with hyphens, where the column is wide enough.
- **The map's edge (2026-12-31):** the interactive map no longer zooms or pans beyond its
  basemap. Egypt's label moved into the Nile Delta; Persia, Hyrcania, Syracuse, Leontini,
  Thurii and the Lotus-eaters are listed but not drawn, and their record says so.
- **Mended (2026-12-31):** a mouse click on a marker opens its record (it opened nothing);
  a drag or a double click no longer selects the map's labels as text; on an upright tablet
  the map stands above the lists, in one window with them; the record opens on the left
  where it would hide the place chosen.
- **Markers and labels (2026-12-31):** the maps' title gives the years, 401–399 BC; the
  places off the march are terracotta, no longer the coastline's colour; markers and labels
  grow a little as the map is zoomed; a place's label moves to the side of its marker that
  has room, so labels no longer run into each other, and one with no room waits for a closer
  zoom or the pointer.
- **Larger type (2026-12-31):** all type on every page and on both maps is about 30%
  larger; the side column, the panels and the SVG's boxes are resized to suit, and on the
  text page the notes stand under their paragraph in a window under 1300 px.
- **Labels at every zoom (2026-12-31):** both maps name every place and people that has room,
  visited or only mentioned, instead of ten places until the reader zooms in; a place or a
  people under the pointer is underlined and ringed, and a click on its label opens its record.
- **The map's introduction (2026-12-31):** rewritten to say what a click opens and how to
  see more, and shown in full except in a window under 760 px high. The map page no longer
  links to the SVG; the About page does.
- **The map is the landing page (2026-12-31):** `index.html` is the interactive map (it was
  `anabasis_map.html`), and the page that was the index is `about.html`. A message stands in for
  the map until it is drawn, or where the script does not run, with links to the SVG and the
  text; a phone-sized screen is told that the map is made for a larger one.
- **A figure mended (2026-12-31):** the About page counts 176 places matched to Pleiades, as the
  provenance page does; it said 174. The build now recounts them.
- **Ancient names, modern names (2026-12-31):** a place's line says "modern" before a name that
  differs from that of 400 BC (171 of 202 places); Turkey, and Turkish towns with their letters;
  the sea label is Euxine (Black Sea); no nineteenth-century spellings in our own prose, only
  where a traveller is quoted. The river by Heraclea is the Gülüç, not "Gulunc".
- **Two stages renamed (2026-12-31):** "Snowy plain in Armenia" and "Underground villages in
  Armenia", for "near Erzurum": Armenia is the name the villagers give Xenophon (4.5.34).
- **Three rivers moved (2026-12-31):** the Halys (from 39.925, 35.169) and the Iris (from 40.584,
  36.557) to their mouths, which the fleet passed; the Armenian Phasis (from 39.95, 41.6) to
  Chesney's ford on the Aras near Köprüköy. The line of march changes only on either side of the
  Phasis. The rivers Xenophon names are no longer drawn twice.
- **The SVG's labels of peoples (2026-12-31):** each stands in or beside its own country; the
  Mossynoeci and the Tibareni had been pushed far west and inland.
- **A selected river is lit (2026-12-31):** its whole line turns a darker blue on the interactive
  map, and a click on the line selects the river. The Maeander is drawn to the sea, and from the
  side of Celaenae.
- **No SVG map (2026-12-31):** the static SVG is no longer published or linked; it may come back
  as a separate piece of work.
- **The sea at Miletus and Ephesus (2026-12-31):** both stand by the water again. The gulfs that the
  Maeander and the Cayster have filled are drawn as in the Classical period, after the Ancient World
  Mapping Center, with the modern shore and the Maeander's modern course dotted; at the head of the
  Persian Gulf the modern Euphrates and Shatt al-Arab are dotted too. Lake Razazah, a modern basin,
  is gone, and the Euphrates' Hilla branch by Babylon stays when one zooms in.
- **The Tigris and the Euphrates in their ancient beds (2026-12-31):** the Tigris between Samarra and
  Baghdad up to 14 km west of today's, and the Euphrates through Babylon, after Olof Pedersén's
  *ANE Waters*; the modern beds are dotted. No leg of the
  march changes for it.
- **The King's Ditch before the battlefield (2026-12-31):** moved from 33.0, 44.25 to 33.28, 43.818, near
  Falluja, on Xenophon's distances, with Barnett's Umm Raus as an alternative. The march no longer
  passes the battlefield and turns back.
- **Lakes (2026-12-31):** named on the map, a modern name always in parentheses, and seventeen added that the
  basemap lacked, among them Copais by Thebes and Boebeis, both since drained; the Dead Sea is whole. The
  lake of Antioch is left out, because it was very small or absent about 400 BC. No leg changes.
- **Play (2026-12-31):** a button beside the stage counter plays the march over the whole map in a minute and a
  half; pausing opens the card of the place or the episode reached, whose name stands there while
  it plays; a second button changes the speed. It takes the place of "Replay".
- **The end of the march (2026-12-31):** the line stops at Pergamum, stage 94, where the army was handed over; the
  Tower of Asidates and Parthenium are on the raid from there and back, a thin line, and Halisarna and
  Apollonia, where the army never was, are only mentioned. No other stage or leg changes its number.
- **Licence (2026-12-31):** CC BY-SA 4.0 for all of it, by tervio; the code was under MIT.
- **Before publication (2026-12-31):** the About page says how the site was made; every page has an icon and
  a picture for shared links; the typefaces are in the pages, which now ask no other server for anything; the HydroRIVERS extract is no longer in the repository, and its notice is in the credits.
- **Seas (2026-12-31):** the Mediterranean is "The Sea (Mediterranean)", and the Propontis (Marmara Sea) is named
  once one zooms in a little.
- **Mount Taurus is "Mountains of Cilicia" (2026-12-31):** the name Taurus is not found before Theophrastus.
