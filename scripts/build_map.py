#!/usr/bin/env python3
"""Build dist/anabasis_map.html: data/places.json and data/geo.json inlined into
src/map.template.html.

The page is deliberately a single self-contained file: no bundler, no runtime fetch,
no network at view time (the only external request is the Google Fonts stylesheet).
Importable (build(ctx) returns the page) and runnable on its own:

    python3 scripts/build_map.py
"""

import copy
import json
import sys

import build_svg
import common


def build(ctx):
    # The inlined copy carries the citation -> anchor table for the detail panel's links
    # to the text; the resolution happens here, in the build, never in the page.
    doc = copy.deepcopy(ctx.places)
    refs = sorted({r for p in doc["places"] for m in p["mentions"] for r in m.get("refs", [])})
    doc["meta"]["ref_anchors"] = {r: ctx.text_index.resolve(r) for r in refs}
    # peoples and nations: prominence, the map label and the argued extent are derived
    # here, in the build, so the page derives nothing
    for p in doc["places"]:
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
    drawn = build_svg.drawn_ids(ctx)
    doc["meta"]["svg_outside"] = sorted(p["id"] for p in doc["places"] if p["id"] not in drawn)
    raw = json.dumps(doc, ensure_ascii=False, indent=2)
    # the basemap is inlined compactly: it is bulk, not something anyone reads in the page
    geo_raw = json.dumps(ctx.geo, ensure_ascii=False, separators=(",", ":"))

    tpl = common.TEMPLATE.read_text(encoding="utf-8")
    for slot in ("__DATA__", "__GEO__"):
        if tpl.count(slot) != 1:
            raise ValueError(f"template must contain exactly one {slot} placeholder")
    for name, text in ((common.PLACES.name, raw), (common.GEO.name, geo_raw)):
        if "</script" in text.lower():
            raise ValueError(f"{name} contains a </script sequence and cannot be inlined safely")
    return tpl.replace("__DATA__", raw).replace("__GEO__", geo_raw)


def main():
    ctx = common.load_context()
    out = common.DIST / common.OUTPUTS["map"]
    out.parent.mkdir(exist_ok=True)
    out.write_text(build(ctx), encoding="utf-8")
    print(f"built {out.relative_to(common.ROOT)}  {out.stat().st_size // 1024} KB")
    return 0


if __name__ == "__main__":
    sys.exit(main())
