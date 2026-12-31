#!/usr/bin/env python3
"""Seed data/provenance.json from Pleiades: match every place in data/places.json to a
Pleiades place by name, confirmed by proximity, and record the match and its distance.

This is an authoring-time script. It touches the network; the build does not. Its
output, data/provenance.json, is committed and may be hand-edited afterwards: re-running
the script overwrites the seeded fields (method, pleiades, references, reasoning,
checked) but it is meant to be run once and then curated by hand.

Sources, tried in this order, and recorded in meta.attempts:

  1. the daily JSON dump linked from https://pleiades.stoa.org/downloads
     (pleiades-places-latest.json.gz on atlantides.org);
  2. per-place JSON at https://pleiades.stoa.org/places/<id>/json, used to confirm
     the matches when the site is reachable;
  3. the GitHub mirror of the dump, isawnyu/pleiades-datasets, as places.csv and
     names.csv from its main branch.

The dump or the mirror gives the table of places and names; per-place JSON needs ids
and so can only confirm, not find. If neither table source is reachable the script
writes nothing and exits 2: the roadmap then says to log the blocker and seed
provenance.json from the categories in docs/SOURCES.md instead (--offline does that).

Matching: every surface form of a place (name without "River", "Mount", "Country of
the"..., plus alt_names, plus a Greek-style respelling: Celaenae -> Kelainai) is looked
up in the Pleiades names; of the candidates found, the nearest to our coordinates is
taken if it lies within the distance allowed for the feature type (settlements 100 km, or 200 km
when our own point is only a reconstruction; peoples 150 km; regions 400 km; rivers 600 km, since Pleiades' point for a river is the
whole river's representative point, not our crossing). Homonyms further away are
reported in the reasoning, not matched. Coordinates in places.json are never changed.

    python3 scripts/fetch_pleiades.py                    # fetch, match, write
    python3 scripts/fetch_pleiades.py --cache /tmp/pl    # keep the downloads
    python3 scripts/fetch_pleiades.py --offline          # no network: seed from categories only

Pleiades data is CC-BY 3.0 (Ancient World Mapping Center and Institute for the Study of
the Ancient World); the credit line goes into meta.license.
"""

import argparse
import csv
import datetime
import gzip
import io
import json
import math
import pathlib
import re
import sys
import unicodedata
import urllib.error
import urllib.request

ROOT = pathlib.Path(__file__).resolve().parent.parent
PLACES = ROOT / "data" / "places.json"
OUT = ROOT / "data" / "provenance.json"

DUMP_URL = "https://atlantides.org/downloads/pleiades/json/pleiades-places-latest.json.gz"
PLACE_JSON_URL = "https://pleiades.stoa.org/places/{id}/json"
MIRROR = "https://raw.githubusercontent.com/isawnyu/pleiades-datasets/main/"
MIRROR_FILES = {"places": "data/gis/places.csv", "names": "data/gis/names.csv"}
URI = "https://pleiades.stoa.org/places/{id}"

TODAY = datetime.date.today().isoformat()

# how far a name match may lie from our point and still be the same place, by feature type
LINEAR = {"river", "river headwaters", "river/city"}
PEOPLES = {"people/territory"}
BROAD = {"region", "district", "plain", "mountain range", "sea", "strait",
         "peninsula", "region/city", "legendary place"}


def allowed_km(place):
    ft = place["feature_type"]
    if ft in LINEAR:
        return 600
    if ft in PEOPLES:
        return 150
    if ft in BROAD or place["coord_confidence"] == "region":
        return 400
    if place["coord_confidence"] == "low":
        return 200
    return 100


# ---- names -----------------------------------------------------------------------

STRIP = re.compile(r"^(river|mount|the|plain of the|plain of|country of the|territory of the|"
                   r"sources of the|land of the|villages of|tower of|gates of|delta of|"
                   r"battlefield)\s+", re.I)
STRIP_TAIL = re.compile(r"\s+(harbour|sea|plain|gates|villages)$", re.I)

# Pleiades entries the respelling rules cannot reach from our names: a Greek title
# (Kilikiai Pylai for the Cilician Gates), a people's land under its district's name
# (Phasiane for the Phasiani), or a later name (Gordyene for the Carduchian country).
# Each is looked up by its Pleiades id, still has to pass the distance rule, and
# carries the note that explains it into the reasoning. Ids were read off the
# Pleiades table by title; none of them is a guess.
EXTRA_CANDIDATES = {
    "cilician_gates": ("648670", "Pleiades titles the pass Kilikiai Pylai."),
    "syrian_gates": ("658508", "Pleiades titles the coastal pass by the Pillar of Jonah Kilikiai Pylai; "
                     "Xenophon's Gates of Cilicia and Syria are usually placed there. The Belen pass, "
                     "Syriai Pylai, is Pleiades 658608."),
    "castolus": ("609426", "Pleiades titles the plain Kastolou Pedion."),
    "acherusian_chersonese": ("844849", "Pleiades titles the headland Acherousias Pr."),
    "carduchia": ("874488", "Pleiades lists the Carduchian country under its later name, Gordyene/Corduena."),
    "scythini": ("857328", "Pleiades titles the people Skythenoi."),
    "thynians": ("511441", "Pleiades titles the people Thynoi."),
    "persia": ("922698", "Pleiades titles the Persian homeland Persis/Pars."),
    "greater_phrygia": ("609502", "Pleiades titles the region Phrygia; Greater Phrygia is Xenophon's distinction."),
    "chersonese": ("501386", "Pleiades titles the Thracian Chersonese Chersonesus."),
    "phoenicia": ("678334", "Pleiades titles the region Phoenice."),
    "lusi": ("570438", "Pleiades titles the city Lousoi."),
    "phlius": ("570602", "Pleiades titles the city Phleious."),
    "gambrium": ("550542", "Pleiades titles the town Gambreion; Palaegambrium has no entry."),
    "phasiani": ("874643", "Pleiades has the district Phasiane, the land of the Phasiani."),
    "lotus_eaters": ("344440", "Pleiades names Meninx, the island of Djerba, Lotophagitis: the traditional "
                     "identification of the Lotus-eaters' land, which is all our point stands for."),
    "bithynian_thrace": ("511189", "Pleiades titles the region Bithynia; Xenophon calls it Thrace in Asia."),
    "euxine": ("1224", "Pleiades titles the sea Pontus Euxinus."),
    # the places added on the owner's answers to docs/MISSING_PLACES.md (2026-10-21): each
    # point is the Pleiades record's own, pinned here so that a homonym never wins
    "atarneus": ("550469", "Added on the owner's answer to C1 of docs/MISSING_PLACES.md. 550470 Atarneus sub "
                 "Pitanem is a different, later place by Pitane. It lies 37.5 km from our Certonus and 11.9 km "
                 "from Ainsworth's (p. 230 has the Greeks go by Atarneus, between Adramyttium and Pitane)."),
    "carcasus_river": ("550624", "Added on the owner's answer to C2 of docs/MISSING_PLACES.md. The point is the "
                       "Barrington label's, on the Ilyas Cayi; the crossing the text describes cannot be placed, "
                       "hence low. If this stream is the Carcasus, a retreat from the tower to Pergamum that "
                       "crosses it puts the tower east or north-east of it, not south-east across the Caicus where "
                       "the dataset has the tower (not moved)."),
    "ophrynium": ("550787", "Added as a stage on the owner's answer to C3 of docs/MISSING_PLACES.md. Ainsworth "
                  "(1844, p. 229) has it a town of Dardania, by the grove of Hector."),
    "parium": ("511354", "Added on the owner's answer to C4 of docs/MISSING_PLACES.md."),
    "abydos": ("501325", "Added on the owner's answer to C5 of docs/MISSING_PLACES.md; the other Abydos, 756512, is in Egypt."),
    "aspendus": ("638776", "Added on the owner's answer to C6 of docs/MISSING_PLACES.md."),
    "soli": ("648781", "Added on the owner's answer to C7 of docs/MISSING_PLACES.md; the other Soloi, 707624, is on "
             "Cyprus, and the text's is Cilician."),
    "tralles": ("599987", "Added on the owner's answer to C8 of docs/MISSING_PLACES.md; 614866 Tralleis (in Lydia) "
                "has no coordinates and its own note keeps it apart from the city at Aydin."),
    "phocaea": ("550823", "Added on the owner's answer to C9 of docs/MISSING_PLACES.md."),
    "argos": ("570106", "Added on the owner's answer to C10 of docs/MISSING_PLACES.md; eight other records share "
              "the name, and the Argolid city is the one an Argive names."),
    "oeta": ("540968", "Added on the owner's answer to C12 of docs/MISSING_PLACES.md; Pleiades has no record for the "
             "Oetaeans or for Oitaia, and the mountain is what their name means."),
    "thurii": ("452457", "Added on the owner's answer to C13 of docs/MISSING_PLACES.md; it lies west of the map's frame."),
    "pellene": ("570576", "Added on the owner's answer to C14 of docs/MISSING_PLACES.md. Two others share the name "
                "(570575 Pellana in Laconia, 573434 an Achaean village); the text says only 'of Pellene', and the "
                "Achaean city, the city of that name in the period, is our choice."),
    "selinus_scillus": ("570659", "Added on the owner's answer to C15 of docs/MISSING_PLACES.md: the river past "
                        "Krestena, ancient Skillous. The other Selinous records are other rivers and towns; the "
                        "Ephesian river has none. The word is left unlinked in the text, one sentence naming both."),
    "pholoe": ("570607", "Added on the owner's answer to C17 of docs/MISSING_PLACES.md; 573457 Pholoe is an unlocated settlement."),
    "thermodon_river": ("857352", "Added on the owner's answer to C18 of docs/MISSING_PLACES.md; the point is by the "
                        "mouth, which the fleet passed. 543884 is the Boeotian Thermodon."),
    "iris_river": ("857171", "Added on the owner's answer to C19 of docs/MISSING_PLACES.md. Moved on 2026-12-31 from "
                   "Pleiades' point, the centre of a box over the whole course, to the mouth as HydroRIVERS draws it, "
                   "which the fleet passed (6.2.1); Arrian's 160 stadia from Amisus agree. data/provenance.json has the full entry."),
    "halys_river": ("857148", "Added on the owner's answer to C20 of docs/MISSING_PLACES.md. Moved on 2026-12-31 from "
                    "Pleiades' point, the centre of a box over the whole course, to the mouth as HydroRIVERS draws it, "
                    "which the fleet passed (6.2.1). data/provenance.json has the full entry."),
    "parthenius_river": ("845036", "Added on the owner's answer to C21 of docs/MISSING_PLACES.md; the point is by the "
                         "lower course. 609495 Parthenios is an inland namesake, and the Mysian Parthenium of 7.8 "
                         "another place."),
    "lycus_river": ("845006", "Added on the owner's answer to C22 of docs/MISSING_PLACES.md; the record's river empties "
                    "into the Black Sea near Heraclea, and ten other Lykos records are other rivers."),
    "mariandyni": ("845013", "Added on the owner's answer to C23 of docs/MISSING_PLACES.md; a label, with no polygon."),
    "cyzicus": ("511218", "Added on the owner's answer to C24 of docs/MISSING_PLACES.md; Ainsworth (1844, p. 227) "
                "has it in the ruins of Bal Kiz."),
    "bisanthe": ("511187", "Added on the owner's answer to C25 of docs/MISSING_PLACES.md; Dakyns' note gives its later "
                 "name, Rhaedestus. 507377 Bisanthe is unlocated."),
    "macistus": ("570453", "Added on the owner's answer to C26 of docs/MISSING_PLACES.md; medium, the site being the "
                 "Atlas's identification at a modern village, not an excavated city."),
    "ganos": ("511415", "Added on the owner's answer to C28 of docs/MISSING_PLACES.md."),
    "neontichos": ("511334", "Added on the owner's answer to C29 of docs/MISSING_PLACES.md; medium, the Atlas querying "
                   "the site. The two other records are not Thracian. Dakyns' note seems to put it below Ganos, but "
                   "the note is loose and the Atlas is the citable source."),
}


def norm(s):
    s = unicodedata.normalize("NFKD", s)
    s = "".join(ch for ch in s if not unicodedata.combining(ch))
    return re.sub(r"[^a-z0-9]", "", s.lower())


def respellings(s):
    """Spellings Pleiades may use for a Latinised name: Greek endings (Celaenae ->
    Celaenai, Mantinea -> Mantineia, Phlius -> Phlious), k for c, kh for ch, and a
    dropped initial H (Harmene -> Armene), a doubled s (Larisa -> Larissa). Each step optional, so the set covers the
    mixed forms too."""
    base = s.lower()
    out = {base}
    endings = base
    for a, b in (("ae", "ai"), ("oe", "oi"), ("ea", "eia"), ("ius", "ios"), ("ius", "ious")):
        endings = endings.replace(a, b) if not a.startswith("i") else re.sub(a + r"\b", b, endings)
    out.add(endings)
    out.add(re.sub(r"us\b", "os", endings))
    out.add(re.sub(r"us\b", "ous", endings))
    out.add(re.sub(r"um\b", "on", endings))
    out.add(re.sub(r"i\b", "oi", endings))
    for v in list(out):
        out.add(v.replace("c", "k"))
    for v in list(out):
        out.add(v.replace("ch", "kh"))
    for v in list(out):
        if v.startswith("h"):
            out.add(v[1:])
    for v in list(out):
        out.add(re.sub(r"(?<=[aeiou])s(?=[aeiou])", "ss", v))   # Larisa -> Larissa
    return out


def forms(place):
    """Surface forms to look up, most specific first."""
    out = []
    name = re.sub(r"\s*\(.*?\)\s*", " ", place["name"]).strip()   # "Larisa (Assyrian)" -> "Larisa"
    raws = [name, STRIP.sub("", name), STRIP_TAIL.sub("", STRIP.sub("", name))] + list(place.get("alt_names", []))
    m = re.match(r"^(?:the )?(\w+) gates$", name.lower()) or re.match(r"^gates of (\w+)$", name.lower())
    if m:   # "Cilician Gates" -> Pylae Ciliciae, Ciliciae Pylae
        adj = m.group(1)
        raws += [f"pylae {adj}", f"{adj} pylae", f"pylae {adj}e", f"{adj}e pylae"]
    for raw in raws:
        raw = raw.strip()
        if not raw:
            continue
        for v in sorted(respellings(raw)):
            n = norm(v)
            if n and n not in out:
                out.append(n)
    return out


# ---- sources ---------------------------------------------------------------------

def fetch(url, cache, timeout=180):
    if cache:
        cached = cache / url.rsplit("/", 1)[1]
        if cached.exists():
            return cached.read_bytes()
    print("fetching", url, file=sys.stderr)
    req = urllib.request.Request(url, headers={"User-Agent": "anabasis-map fetch_pleiades.py"})
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        data = resp.read()
    if cache:
        cache.mkdir(parents=True, exist_ok=True)
        cached.write_bytes(data)
    return data


def table_from_dump(cache):
    """{id: record} from the daily JSON dump."""
    raw = gzip.decompress(fetch(DUMP_URL, cache))
    doc = json.loads(raw)
    table = {}
    for p in doc.get("@graph", []):
        pid = str(p.get("id") or p.get("uri", "").rsplit("/", 1)[-1])
        rp = p.get("reprPoint")
        names = title_forms(p.get("title", ""))
        for n in p.get("names", []):
            for k in ("romanized", "attested"):
                for part in (n.get(k) or "").split(","):
                    if norm(part):
                        names.add(norm(part))
        table[pid] = {
            "id": pid, "title": p.get("title", ""),
            "lat": rp[1] if rp else None, "lon": rp[0] if rp else None,
            "precision": p.get("locationPrecision") or "", "description": p.get("description", ""),
            "batlas": batlas(p.get("provenance", "")),
            "names": names,
        }
    return table


def table_from_mirror(cache):
    """{id: record} from the GitHub mirror's places.csv and names.csv."""
    places_csv = fetch(MIRROR + MIRROR_FILES["places"], cache).decode("utf-8-sig")
    table = {}
    for row in csv.DictReader(io.StringIO(places_csv)):
        pid = row["id"]
        lat, lon = row.get("representative_latitude"), row.get("representative_longitude")
        table[pid] = {
            "id": pid, "title": row["title"],
            "lat": float(lat) if lat else None, "lon": float(lon) if lon else None,
            "precision": row.get("location_precision", ""), "description": row.get("description", ""),
            "batlas": batlas(row.get("provenance", "")),
            "names": title_forms(row["title"]),
        }
    names_csv = fetch(MIRROR + MIRROR_FILES["names"], cache).decode("utf-8-sig")
    for row in csv.DictReader(io.StringIO(names_csv)):
        rec = table.get(row["place_id"])
        if not rec:
            continue
        rec["names"].update(title_forms(row["title"]))
        for k in ("romanized_form_1", "romanized_form_2", "romanized_form_3", "attested_form"):
            for part in (row.get(k) or "").split(","):
                n = norm(part)
                if n:
                    rec["names"].add(n)
    return table


def title_forms(title):
    """A Pleiades title, 'Sardis/Hyde?' or 'Maeander (river)', as its bare names."""
    bare = re.sub(r"\s*\(.*?\)", "", title)
    return {norm(part.replace("?", "")) for part in bare.split("/") if norm(part)}


def batlas(provenance):
    m = re.search(r"BAtlas (\d+ [A-Z]\d)", provenance or "")
    return f"Barrington Atlas {m.group(1)}" if m else None


def load_table(cache, attempts):
    for label, fn in (("dump", table_from_dump), ("mirror", table_from_mirror)):
        url = DUMP_URL if label == "dump" else MIRROR + MIRROR_FILES["places"]
        try:
            table = fn(cache)
            attempts.append({"source": label, "url": url, "result": f"ok, {len(table)} places"})
            return table, label
        except Exception as e:  # network, HTTP, parse: all mean "try the next"
            attempts.append({"source": label, "url": url, "result": f"failed: {type(e).__name__}: {e}"[:200]})
    return None, None


def probe_site(attempts, cache):
    """Whether per-place JSON at pleiades.stoa.org answers; used only to confirm."""
    url = PLACE_JSON_URL.format(id="857359")
    try:
        doc = json.loads(fetch(url, cache, timeout=30))
        attempts.append({"source": "site", "url": url, "result": f"ok: {doc.get('title')}"})
        return True
    except Exception as e:
        attempts.append({"source": "site", "url": url, "result": f"failed: {type(e).__name__}: {e}"[:200]})
        return False


# ---- matching --------------------------------------------------------------------

def haversine_km(lat1, lon1, lat2, lon2):
    r = 6371.0
    p1, p2 = math.radians(lat1), math.radians(lat2)
    dp, dl = p2 - p1, math.radians(lon2 - lon1)
    a = math.sin(dp / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dl / 2) ** 2
    return 2 * r * math.asin(math.sqrt(a))


def index_names(table):
    idx = {}
    for rec in table.values():
        for n in rec["names"]:
            idx.setdefault(n, []).append(rec["id"])
    return idx


def title_rank(rec, forms_):
    """How well the Pleiades title itself carries the name: 0 when one of its
    slash-separated parts is a form exactly, 1 when a part shares its stem with a
    form (Thessalia for Thessaly, Troas for the Troad), 2 when the name only appears
    among the names listed under the title. A city outranks a house or temple within
    it, and a region's own entry outranks the city it is named after."""
    bare = re.sub(r"\s*\(.*?\)", "", rec["title"])
    parts = [norm(x.replace("?", "")) for x in bare.split("/")]
    parts = [x for x in parts if x]
    if any(f in parts for f in forms_):
        return 0
    for f in forms_:
        need = max(4, len(f) - 2)
        if any(len(x) >= need and x[:need] == f[:need] for x in parts):
            return 1
    return 2


def match(place, table, idx):
    """(record, distance_km, matched_form, rejected) for the best candidate within
    range, else (None, None, None, rejected), where rejected is the nearest homonym
    as (record, distance, how many, whether they were only rivers).
    Candidates whose title carries the name rank before those that merely list it
    among their names (see title_rank); a region is only ever matched on a title.
    Within a rank the nearest wins."""
    seen, cands, rivers = set(), [], []
    all_forms = forms(place)
    extra = EXTRA_CANDIDATES.get(place["id"])
    if extra and extra[0] in table and table[extra[0]]["lat"] is not None:
        rec = table[extra[0]]
        seen.add(rec["id"])
        cands.append((0, haversine_km(place["lat"], place["lon"], rec["lat"], rec["lon"]), rec, "extra"))
    for form in all_forms:
        for pid in idx.get(form, []):
            rec = table[pid]
            if pid in seen or rec["lat"] is None:
                continue
            seen.add(pid)
            if "(river)" in rec["title"] and place["feature_type"] not in LINEAR:
                # a river namesake is not the plain, city or region named after it
                rivers.append((haversine_km(place["lat"], place["lon"], rec["lat"], rec["lon"]), rec))
                continue
            rank = title_rank(rec, all_forms)
            if place["coord_confidence"] == "region" and rank > 1:
                continue
            d = haversine_km(place["lat"], place["lon"], rec["lat"], rec["lon"])
            cands.append((rank, d, rec, form))
    if not cands:
        if rivers:
            d, rec = min(rivers, key=lambda r: r[0])
            return None, None, None, (rec, d, len(rivers), True)
        return None, None, None, None
    within = sorted((c for c in cands if c[1] <= allowed_km(place)), key=lambda c: (c[0], c[1]))
    if within:
        _, d, rec, form = within[0]
        return rec, d, form, None
    nearest = min(cands, key=lambda c: c[1])
    return None, None, None, (nearest[2], nearest[1], len(cands), False)


# ---- the seeded entry ------------------------------------------------------------

def stage_phrase(place):
    for m in place["mentions"]:
        if m["kind"] in ("route", "route_nearby"):
            s = re.search(r"\d+ stages?[^.;]*", m["detail"])
            if s:
                return s.group(0).strip()
    return None


def entry(place, rec, d, form, rejected):
    conf = place["coord_confidence"]
    on_route = bool(place.get("route_sequence"))
    if rec:
        refs = [f"Pleiades {rec['id']}"] + ([rec["batlas"]] if rec["batlas"] else [])
        pleiades = {"id": rec["id"], "uri": URI.format(id=rec["id"]), "title": rec["title"],
                    "lat": round(rec["lat"], 5), "lon": round(rec["lon"], 5),
                    "precision": rec["precision"] or None, "distance_km": round(d, 1)}
        who = f"Pleiades {rec['id']} ({rec['title']}, {rec['precision'] or 'unknown'} precision)"
        if d < 0.05 and place["feature_type"] in LINEAR:
            reason = f"{who} is the river, and our point is its representative point, not a crossing."
        elif d < 0.05:
            reason = f"Our point is the representative point of {who}."
        elif place["feature_type"] in LINEAR:
            reason = (f"{who} is the river; its point is the river's representative point, {d:.0f} km "
                      f"from our crossing point, which is placed from the text.")
        elif conf == "region":
            reason = f"Our point is a representative centroid for the region or people; {who} puts its point {d:.0f} km away."
        elif conf == "low":
            sp = stage_phrase(place)
            how = f"reconstructed from Xenophon's stage counts ({sp})" if sp else "placed from the text and the line of march"
            reason = f"{who} carries the name and lies {d:.1f} km from our point, which is {how}; the identification is uncertain either way."
        else:
            reason = f"{who} is {d:.1f} km from our point, which was placed at {place['modern']} from general knowledge."
        if form == "extra":
            reason += " " + EXTRA_CANDIDATES[place["id"]][1]
        return {"method": "pleiades_match", "pleiades": pleiades, "references": refs,
                "reasoning": reason, "checked": TODAY, "matched_name": form}

    if rejected and rejected[3]:
        r, rd, n, _ = rejected
        tail = (f" The only Pleiades namesake{'s are' if n > 1 else ' is'} the river, {r['title']} ({r['id']}) "
                f"{rd:.0f} km away, which is not the place named after it.")
    elif rejected:
        r, rd, n, _ = rejected
        tail = (f" Pleiades has {n} place{'s' if n > 1 else ''} of this name, the nearest {r['title']} "
                f"({r['id']}) {rd:.0f} km away, beyond the {allowed_km(place)} km allowed for a match.")
    else:
        tail = " No Pleiades place carries this name or its variants."
    if conf == "region":
        method, reason = "centroid", f"A representative centroid for the region or people, not a site.{tail}"
    elif conf == "low" and on_route:
        sp = stage_phrase(place)
        method = "stage_count"
        reason = (f"Reconstructed from Xenophon's stage counts ({sp}).{tail}" if sp else
                  f"Reconstructed from Xenophon's stage counts and the line of march.{tail}")
    elif conf == "low":
        method, reason = "unsourced", f"Placed from general knowledge as {place['modern']}; nothing citable behind the point.{tail}"
    else:
        method, reason = "modern_site", f"Placed at the modern site, {place['modern']}, from general knowledge.{tail}"
    return {"method": method, "pleiades": None, "references": [], "reasoning": reason, "checked": TODAY}


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--cache", type=pathlib.Path, help="directory to keep the downloads in")
    ap.add_argument("--offline", action="store_true", help="no network: seed from the SOURCES.md categories only")
    ap.add_argument("--out", type=pathlib.Path, default=OUT)
    args = ap.parse_args()

    doc = json.loads(PLACES.read_text(encoding="utf-8"))
    places = doc["places"]
    attempts = []
    table = source = None
    if not args.offline:
        table, source = load_table(args.cache, attempts)
        if table is None:
            for a in attempts:
                print(a["source"], a["result"], file=sys.stderr)
            print("no Pleiades source reachable; use --offline to seed without it", file=sys.stderr)
            return 2
        probe_site(attempts, args.cache)

    idx = index_names(table) if table else {}
    entries, matched = {}, 0
    for p in places:
        rec = d = form = rejected = None
        if table:
            rec, d, form, rejected = match(p, table, idx)
        if rec:
            matched += 1
        entries[p["id"]] = entry(p, rec, d, form, rejected)

    out = {
        "meta": {
            "compiled": TODAY,
            "pleiades_source": source,
            "pleiades_snapshot": ({"dump": f"daily dump as of {TODAY}",
                                   "mirror": f"isawnyu/pleiades-datasets, main branch, as fetched {TODAY}"}.get(source)),
            "attempts": attempts,
            "license": "Pleiades data: Copyright the Pleiades contributors, Ancient World Mapping Center and "
                       "Institute for the Study of the Ancient World; CC-BY 3.0.",
            "notes": [
                "Coordinates in places.json are not changed to match Pleiades; distance_km records the discrepancy. "
                "A point moves only by a sourced correction the owner approved, recorded in its reasoning.",
                "A match is the nearest Pleiades place of the same name within the distance allowed for the "
                "feature type (settlements 100 km, 200 km for low-confidence points; peoples 150 km; regions 400 km; "
                "rivers 600 km). A Pleiades river is never matched to a plain, city or region named after it, "
                "a region only to a Pleiades title, and a title match outranks a match on a listed name.",
                "Seeded by scripts/fetch_pleiades.py; hand edits are expected and survive only until it is re-run.",
            ],
            "counts": {"places": len(places), "pleiades_matches": matched},
        },
        "places": entries,
    }
    args.out.write_text(json.dumps(out, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"wrote {args.out}  {matched} of {len(places)} places matched via {source or 'no source'}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
