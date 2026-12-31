#!/usr/bin/env python3
"""Build dist/index.html, the landing page: data/places.json with the episodes of
data/episodes.json, data/geo.json, the relief of data/terrain.json (as a data URI)
and the line of march of data/route.json inlined into src/map.template.html.

The page is deliberately a single self-contained file: no bundler, no runtime fetch,
no network at view time.
Importable (build(ctx) returns the page) and runnable on its own:

    python3 scripts/build_map.py
"""

import copy
import json
import sys

import common


def build(ctx):
    # The inlined copy carries the citation -> anchor table for the detail panel's links
    # to the text; the resolution happens here, in the build, never in the page.
    doc = copy.deepcopy(ctx.places)
    # the episodes (Wave 10, Phase 3): each with its book, its point where it is drawn,
    # the stage the slider shows it from and whether it is a highlight; and each book's
    # box for the book menu. Derived here, so the page derives nothing.
    doc["episodes"] = common.episodes_for_drawing(ctx) if ctx.episodes else []
    doc["meta"]["books"] = common.book_extents(ctx) if ctx.episodes else []
    refs = sorted({r for p in doc["places"] for m in p["mentions"] for r in m.get("refs", [])}
                  | {r for e in doc["episodes"] for r in e["refs"]})
    doc["meta"]["ref_anchors"] = {r: ctx.text_index.resolve(r) for r in refs}
    # peoples and nations: prominence, the map label and the argued extent are derived
    # here, in the build, so the page derives nothing
    raids = common.sortie_places(ctx)
    for p in doc["places"]:
        if p.get("alt_names"):
            p["alt_names"] = common.also_names(p)
        # Wave 9: a stage is a point or a region; the page gets the kind and, for a
        # region, the sidebar's wording ("through Lycaonia")
        if p.get("route_sequence"):
            p["stage_kind"] = common.stage_kind(p)
            if p["stage_kind"] == "region":
                p["through_label"] = through_label(p["name"])
        if p["id"] in raids:
            br = raids[p["id"]]
            p["raid"] = {"branch": br["id"], "seq": br["from_seq"], "order": br["via"].index(p["id"])}
        if common.is_people(p):
            p["people"] = True
            p["prominence"] = common.prominence(p)
            p["label"] = common.people_label(p["name"])
            a = ctx.areas["areas"].get(p["id"]) if ctx.areas else None
            if a:
                p["area"] = {"polygon": a["polygon"], "confidence": a["confidence"], "source": a["source"], "note": a["note"]}
                # Wave 6: a sourced polygon says which map, under what licence, how well it fits,
                # and keeps the earlier argued outline as an alternative, lit with the place
                for k in ("map", "licence", "fit"):
                    if a.get(k):
                        p["area"][k] = a[k]
                if a.get("alternatives"):
                    p["area"]["alternatives"] = [{"polygon": x["polygon"], "confidence": x["confidence"], "source": x["source"], "note": x["note"]}
                                                 for x in a["alternatives"]]
    doc["meta"]["lakes"] = common.lake_labels(ctx)
    drawn = common.drawn_ids(ctx)
    doc["meta"]["outside"] = sorted(p["id"] for p in doc["places"] if p["id"] not in drawn)
    raw = json.dumps(doc, ensure_ascii=False, indent=2)
    # the basemap is inlined compactly: it is bulk, not something anyone reads in the page
    geo_raw = json.dumps(common.geo_with_sea(ctx), ensure_ascii=False, separators=(",", ":"))
    terrain_raw = json.dumps(terrain_payload(ctx), ensure_ascii=False, separators=(",", ":"))
    # the line of march (Wave 8): the legs of data/route.json, or the chords with --chords;
    # the page draws them and derives nothing
    legs, marks, legend = common.route_for_drawing(ctx)
    for l in legs:
        l["sentence"] = next((r.get("sentence") for r in (ctx.route["legs"] if ctx.route and not ctx.chords else []) if r["n"] == l["n"]), None)
    route_raw = json.dumps({"legend": legend, "chords": bool(ctx.chords), "legs": legs, "stages": marks,
                            "branches": common.branches_for_drawing(ctx)}, ensure_ascii=False, separators=(",", ":"))

    tpl = common.TEMPLATE.read_text(encoding="utf-8")
    for slot in ("__FONTS__", "__DATA__", "__GEO__", "__TERRAIN__", "__ROUTE__"):
        if tpl.count(slot) != 1:
            raise ValueError(f"template must contain exactly one {slot} placeholder")
    for name, text in ((common.PLACES.name, raw), (common.GEO.name, geo_raw), (common.TERRAIN.name, terrain_raw), (common.ROUTE.name, route_raw)):
        if "</script" in text.lower():
            raise ValueError(f"{name} contains a </script sequence and cannot be inlined safely")
    return (tpl.replace("__FONTS__", common.font_css()).replace("__DATA__", raw).replace("__GEO__", geo_raw).replace("__TERRAIN__", terrain_raw)
            .replace("__ROUTE__", route_raw))


def through_label(name):
    """The sidebar's wording for a region stage: 'through Lycaonia', 'through the
    Carduchi', 'through the Delta of Thrace'."""
    for pre in ("Country of the ", "Territory of the "):
        if name.startswith(pre):
            return "through the " + name[len(pre):]
    if name.startswith("The "):
        return "through the " + name[4:]
    return "through " + name


def terrain_payload(ctx):
    """What the page needs of data/terrain.json (Wave 7): the relief image as a data
    URI, placed by the bbox, and the credit line. Nothing else is inlined."""
    if not ctx.terrain:
        return {}
    t = ctx.terrain
    img = t["images"]["html"]
    return {
        "bbox": t["meta"]["bbox"],
        "image": common.data_uri(common.DATA_DIR / img["file"]),
        "width": img["width"], "height": img["height"], "arcsec": img["arcsec"], "flat": t["images"]["flat"],
        "source": t["meta"]["dem"]["source"],
        "credit": t["credit"],
    }


def main():
    ctx = common.load_context()
    out = common.DIST / common.OUTPUTS["map"]
    out.parent.mkdir(exist_ok=True)
    out.write_text(build(ctx), encoding="utf-8")
    print(f"built {out.relative_to(common.ROOT)}  {out.stat().st_size // 1024} KB")
    return 0


if __name__ == "__main__":
    sys.exit(main())
