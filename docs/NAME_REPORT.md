# Name report

Written by `scripts/build.py` on every build. It lists the capitalised words in Dakyns' text that the name index (`data/name_index.json`) did not link to any place, for a human to review: most are people, gods and sentence-initial words, but a place the dataset lacks, or a spelling the index lacks, would show up here too. A word that also occurs in lower case anywhere in the text is left out as not a proper noun. A word that is not a place goes into `IGNORE` in `scripts/seed_name_index.py`, a form of a place into `EXTRA`, and a word that may name a place the index cannot link into `OPEN` with the note saying why the question is open; re-seed the index and rebuild.

## Summary

- Occurrences of place names linked to the map: 952, across 186 places and 265 surface forms.
- Named places with no linked occurrence: armenian_snow_plain, armenian_villages, asidates_tower, cilician_gates, cunaxa, euphrates_sources, kings_ditch, pyramus_river, selinus_scillus.
- Context objects (never named, never linked): gambrium, larisa_thessaly, marathon, plataea, salamis, taurus, zacynthus.
- Ambiguous forms left unlinked: 0 occurrences.
- Capitalised words set aside as not places (`ignore`): 188.
- Open questions (`open`): 15 words, each with its note below.
- Capitalised words matched by nothing: 0 distinct words.

## Open questions

Words that may name a place but are not linked, with the reason the question is open (the `OPEN` table of `scripts/seed_name_index.py`).

| word | count | first at | why open |
| --- | --- | --- | --- |
| Asia | 11 | 5.3.3c, 7.1.1, 7.1.19c | the continent across the straits from Thrace, and Asia Minor; not in the dataset, and like Hellas a question of whether a continent-scale label belongs on the map |
| Chaldaean | 1 | 4.3.1b | follows the Chaldaeans question |
| Chaldaeans | 2 | 4.3.1b, 5.5.10c | mercenaries beside the Armenians and Mardians, and a free tribe ranked with the Carduchians and Taochians; commentators often identify them with the Chalybes, but the text uses both names, so they are not linked to the Chalybes on a commentator's say-so |
| Euodean | 1 | 7.4.18 | the ethnic of 'Hieronymus, an Euodean'; Dakyns' note says Euodea may be a town or district of Elis, or the text corrupt, so nothing can be mapped until the reading is settled |
| Europe | 1 | 7.1.19c | the European shore over against Asia; follows the Asia question: a form of Asia if it is added, ignored if not |
| Greek | 6 | 1.3.1, 1.8.1, 1.9.28b | Dakyns' English for the Hellenes, and for their language; follows the Hellas question: a form of Hellas if it is added, ignored if not |
| Hellas | 47 | 1.2.1c, 1.3.1, 1.4.3c | Greece as a whole, the army's home and goal, named throughout; the dataset maps Greek cities and regions but no country-scale Hellas, and whether a broad label belongs on the map is the owner's call (one occurrence is a woman's name, the wife of Gongylus) |
| Hellene | 14 | 1.8.16b, 1.9.5c, 2.1.4c | follows the Hellas question: a form of Hellas if it is added, ignored if not |
| Hellenes | 210 | 1.1.1, 1.1.9, 1.2.1c | the army's own name for itself; follows the Hellas question: a form of Hellas if it is added, ignored if not |
| Hellenic | 43 | 1.1.1b, 1.2.1, 1.3.1 | follows the Hellas question: a form of Hellas if it is added, ignored if not |
| Jason | 1 | 6.2.1 | 'Jason's beach', a place on the Pontic coast, but only in the coasting passage of Book VI, chapter 2, that Dakyns' note marks as suspected by commentators; not linked |
| Locrian | 1 | 7.4.18 | the ethnic of Theogenes, from one of three Locrides, and the text says not which; needs a source that does before a point can be chosen (docs/MISSING_PLACES.md, C27) |
| Lycium | 1 | 7.8.1 | the Lyceum at Athens, where Cleagoras' painting hung; a site within Athens, below the map's scale, declined as a place (docs/MISSING_PLACES.md, C30), and only a form of Athens if the owner wants it linked |
| Mardian | 1 | 4.3.1b | a contingent of mercenaries with the Armenians and Chaldaeans; Pleiades has four Mardoi, the nearest queried by Barrington, and nothing ties Xenophon's to one; needs a source that places them (docs/MISSING_PLACES.md, C11) |
| Selinus | 2 | 5.3.7 | two rivers of that name in one sentence, one through Xenophon's estate at Scillus (in the dataset, selinus_scillus), one past the temple of Artemis at Ephesus (no coordinate by an allowed method: docs/MISSING_PLACES.md, C16); the word is left unlinked, since a form would link both to the Scillus river |

## Capitalised words matched by nothing

None: every capitalised word is linked, ignored or an open question.
