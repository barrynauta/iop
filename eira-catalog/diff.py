#!/usr/bin/env python3
"""Trace changes between EIRA releases.

Reads every model/EIRA_v*.archimate, matches building blocks between
consecutive versions and writes:
  <out>/vA-to-vB.md     one changelog note per release step
  <out>/_index.md       overview table
  <out>/lineage.json    per element of the newest version: its history,
                        read by generate.py for the "Version history" section

Matching between two versions, in order: same Archi id with the same
type, same PURI / identifier, same type + name, same name if unique on
both sides (type changed). Archi ids are not stable across all releases
(none shared from 3.1 to 4.0), so names carry the older steps.

Usage: python3 diff.py <model-dir> <output-dir>
"""
import json
import os
import re
import sys
import xml.etree.ElementTree as ET
from collections import Counter, defaultdict
from pathlib import Path

RA = os.environ.get("RA", "EIRA")
RA_TAG = os.environ.get("RA_TAG", "eira")
LINEAGE = os.environ.get("LINEAGE", "")
XSI = "{http://www.w3.org/2001/XMLSchema-instance}type"
NOTICE = ("Copyright (c) European Union, 2016. ISA Product licensed under the "
          "ISA Product License v1.4. Provided as is, without warranty (Article 5).")


def vkey(path):
    return tuple(int(x) for x in re.search(r"v(\d+)\.(\d+)\.(\d+)", path.name).groups())


def norm(s):
    return re.sub(r"\s+", " ", (s or "")).strip()


def load(path):
    root = ET.parse(path).getroot()
    els, rels, views = {}, [], {}
    for e in root.iter("element"):
        k = (e.get(XSI) or "").split(":")[-1]
        if k.endswith("Relationship"):
            rels.append((e.get("source"), e.get("target"), k.replace("Relationship", "")))
        elif k == "ArchimateDiagramModel":
            members = {c.get("archimateElement") for c in e.iter("child") if c.get("archimateElement")}
            views[e.get("name")] = members
        else:
            props = {}
            for p in e.findall("property"):
                if p.get("value"):
                    props.setdefault(p.get("key"), p.get("value"))
            doc = norm(e.findtext("documentation"))
            definition = norm(props.get("skos:definition")) or doc
            puri = props.get("eira:PURI") or props.get("dct:identifier") or props.get("eira:ABB_ID") or ""
            els[e.get("id")] = {"id": e.get("id"), "type": k, "name": norm(e.get("name")),
                                "def": definition, "puri": puri.strip().rstrip("/")}
    views = {v: {m for m in ms if m in els} for v, ms in views.items()}
    return els, rels, views


def label(e):
    return f"{e['name']} ({e['type']})"


def match(A, B):
    """Return dict a_id -> b_id."""
    m, used = {}, set()

    def take(keyf):
        bidx = defaultdict(list)
        for i, e in B.items():
            if i not in used and keyf(e):
                bidx[keyf(e)].append(i)
        aidx = defaultdict(list)
        for i, e in A.items():
            if i not in m and keyf(e):
                aidx[keyf(e)].append(i)
        for k, ais in aidx.items():
            bis = bidx.get(k, [])
            if len(ais) == 1 and len(bis) == 1:
                m[ais[0]] = bis[0]
                used.add(bis[0])

    for i, e in A.items():
        if i in B and B[i]["type"] == e["type"]:
            m[i] = i
            used.add(i)
    take(lambda e: e["puri"])
    take(lambda e: (e["type"], e["name"].lower()))
    take(lambda e: e["name"].lower())
    return m


def short(s, n=500):
    return s if len(s) <= n else s[:n].rsplit(" ", 1)[0] + " ..."


def diff(va, A, Ar, Av, vb, B, Br, Bv, m):
    inv = {b: a for a, b in m.items()}
    added = sorted((B[i] for i in B if i not in inv), key=lambda e: (e["type"], e["name"]))
    removed = sorted((A[i] for i in A if i not in m), key=lambda e: (e["type"], e["name"]))
    renamed, retyped, redefined = [], [], []
    for a, b in m.items():
        ea, eb = A[a], B[b]
        if ea["name"] != eb["name"]:
            renamed.append((ea, eb))
        if ea["type"] != eb["type"]:
            retyped.append((ea, eb))
        if ea["def"] != eb["def"] and (ea["def"] or eb["def"]):
            redefined.append((ea, eb))

    # relations compared on matched identities
    def rel_set(rels, els, idmap):
        out = set()
        for s, t, k in rels:
            if s in els and t in els:
                out.add((idmap(s), idmap(t), k))
        return out
    ra = rel_set(Ar, A, lambda i: ("B", m[i]) if i in m else ("A", i))
    rb = rel_set(Br, B, lambda i: ("B", i))

    def rlabel(x):
        side, i = x
        return label(B[i] if side == "B" else A[i])
    rel_added = sorted(f"{rlabel(s)} {k} {rlabel(t)}" for s, t, k in rb - ra)
    rel_removed = sorted(f"{rlabel(s)} {k} {rlabel(t)}" for s, t, k in ra - rb)

    view_lines = []
    for v in sorted(set(Av) | set(Bv)):
        if v not in Bv:
            view_lines.append(f"- View removed: {v}")
        elif v not in Av:
            view_lines.append(f"- View added: {v} ({len(Bv[v])} elements)")
        else:
            before = {m.get(i) for i in Av[v]}
            plus = [B[i]["name"] for i in Bv[v] - before]
            minus = [A[i]["name"] for i in Av[v] if m.get(i) not in Bv[v]]
            if plus or minus:
                parts = []
                if plus:
                    parts.append("added " + ", ".join(sorted(plus)))
                if minus:
                    parts.append("removed " + ", ".join(sorted(minus)))
                view_lines.append(f"- {v}: " + "; ".join(parts))

    stats = {"elements_before": len(A), "elements_after": len(B), "added": len(added),
             "removed": len(removed), "renamed": len(renamed), "type_changed": len(retyped),
             "definition_changed": len(redefined), "relations_added": len(rel_added),
             "relations_removed": len(rel_removed),
             "views_before": len(Av), "views_after": len(Bv)}

    L = ["---",
         f'title: "{RA} changes v{va} to v{vb}"',
         f'description: "What changed in the {RA} model from v{va} to v{vb}: {len(added)} building blocks added, {len(removed)} removed, {len(renamed)} renamed, {len(redefined)} definitions changed."',
         "type: reference", "class: kb:Document", "documentKind: reference", "project: iop", f"tags: [{RA_TAG}, {RA_TAG}-model, {RA_TAG}-history, changelog]",
         "generated: true", "---", "",
         f"# {RA} changes v{va} to v{vb}", "",
         f"Elements {len(A)} to {len(B)}; views {len(Av)} to {len(Bv)}. "
         f"Generated by `~/src/eira-catalog/diff.py` from the two release models. "
         "Matching is by id, PURI, type and name; a rename together with a type change "
         "shows up as one removal and one addition.", ""]

    def section(title, rows):
        L.extend([f"## {title} ({len(rows)})", ""])
        L.extend(rows if rows else ["None."])
        L.append("")

    by_type = Counter(e["type"] for e in added)
    section("Added building blocks", [f"- {label(e)}" for e in added])
    if added:
        L.insert(len(L) - 1, "By type: " + ", ".join(f"{k} {n}" for k, n in by_type.most_common()) + ".")
        L.insert(len(L) - 1, "")
    section("Removed building blocks", [f"- {label(e)}" for e in removed])
    section("Renamed", [f"- {label(a)} became {b['name']}" for a, b in sorted(renamed, key=lambda x: x[0]['name'])])
    section("Type changed", [f"- {a['name']}: {a['type']} to {b['type']}" for a, b in sorted(retyped, key=lambda x: x[0]['name'])])
    rows = []
    for a, b in sorted(redefined, key=lambda x: x[1]["name"]):
        rows += [f"### {label(b)}", "", f"Before: {short(a['def']) or '(empty)'}", "",
                 f"After: {short(b['def']) or '(empty)'}", ""]
    L.extend([f"## Definition changed ({len(redefined)})", ""] + (rows or ["None.", ""]))
    section("Views", view_lines)
    section("Relations added", [f"- {r}" for r in rel_added])
    section("Relations removed", [f"- {r}" for r in rel_removed])
    L += ["---", "", NOTICE, ""]
    return "\n".join(L), stats, renamed, retyped, redefined


def main(model_dir, out_dir):
    out = Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)
    for f in out.glob("v*-to-v*.md"):
        f.unlink()
    files = sorted(Path(model_dir).glob("*.archimate"), key=vkey)
    versions = [".".join(map(str, vkey(f))) for f in files]
    models = [load(f) for f in files]

    # lineage of every element, carried forward version by version
    hist = {i: [] for i in models[0][0]}
    first = {i: versions[0] for i in models[0][0]}
    rows = []
    for idx in range(1, len(models)):
        va, vb = versions[idx - 1], versions[idx]
        A, Ar, Av = models[idx - 1]
        B, Br, Bv = models[idx]
        m = match(A, B)
        text, st, renamed, retyped, redefined = diff(va, A, Ar, Av, vb, B, Br, Bv, m)
        (out / f"v{va}-to-v{vb}.md").write_text(text)
        rows.append((va, vb, st))
        new_hist, new_first = {}, {}
        changes = defaultdict(list)
        for a, b in renamed:
            changes[b["id"]].append(f"v{vb}: renamed from {a['name']}")
        for a, b in retyped:
            changes[b["id"]].append(f"v{vb}: type {a['type']} to {b['type']}")
        for a, b in redefined:
            changes[b["id"]].append(f"v{vb}: definition changed")
        for a, b in m.items():
            new_hist[b] = hist.get(a, []) + changes.get(b, [])
            new_first[b] = first.get(a, va)
        for i in B:
            if i not in new_first:
                new_first[i] = vb
                new_hist[i] = []
        hist, first = new_hist, new_first

    latest = versions[-1]
    lineage = {i: {"since": first[i], "changes": hist[i]} for i in models[-1][0]}
    Path(LINEAGE or (Path(__file__).parent / "lineage.json")).write_text(json.dumps({"latest": latest, "versions": versions,
                                                  "elements": lineage}, indent=1))

    since = Counter(v["since"] for v in lineage.values())
    L = ["---", f'title: "{RA} version history"',
         f'description: "Changes in the {RA} model across {len(versions)} releases, v{versions[0]} to v{latest}: one changelog per release step, with counts of added, removed, renamed and redefined building blocks."',
         "type: reference", "class: kb:Document", "documentKind: reference", "project: iop", f"tags: [{RA_TAG}, {RA_TAG}-model, {RA_TAG}-history]",
         "generated: true", "---", "", f"# {RA} version history", "",
         f"Release models in `{model_dir}`. Regenerate with `diff.py` (see ~/src/eira-catalog/README.md), then `generate.py`.", "",
         "| Step | Elements | Added | Removed | Renamed | Type changed | Definition changed | Relations +/- | Views |",
         "|---|---|---|---|---|---|---|---|---|"]
    for va, vb, s in rows:
        L.append(f"| [[v{va}-to-v{vb}]] | {s['elements_before']} to {s['elements_after']} | {s['added']} | "
                 f"{s['removed']} | {s['renamed']} | {s['type_changed']} | {s['definition_changed']} | "
                 f"+{s['relations_added']} / -{s['relations_removed']} | {s['views_before']} to {s['views_after']} |")
    L += ["", f"## Building blocks in v{latest} by first version", ""]
    L += [f"- since v{v}: {since[v]}" for v in versions if since[v]]
    L += ["", ("Releases not covered: betas 0.8.x and 0.9.0, and v1.1.1 (a repackaging of the v1.1.0 model)." if RA == "EIRA" else ""),
          "", "---", "", NOTICE, ""]
    (out / "_index.md").write_text("\n".join(L))
    for va, vb, s in rows:
        print(f"v{va} -> v{vb}: {s}")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
