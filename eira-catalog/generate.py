#!/usr/bin/env python3
"""Project an EIRA .archimate model into markdown notes for qmd.

One note per building block (element) and one per view, so a search hit
lands on a single ABB with its definition, EIRA properties and relations.

Usage: python3 generate.py <model.archimate> <output-dir> [lineage.json from diff.py]
The output dir is wiped of *.md under elements/ and views/ first.
Licence: EIRA is under the ISA Product License v1.4 (internal, non-commercial
use by EU administrations, organisations and citizens). Notes keep the
required copyright notice and no-warranty pointer in every file.
"""
import os
import re
import sys
import xml.etree.ElementTree as ET
from collections import defaultdict
from pathlib import Path

XSI = "{http://www.w3.org/2001/XMLSchema-instance}type"
NOTICE = ("Copyright (c) European Union. ISA Product licensed under the "
          "ISA Product License v1.4. Provided as is, without warranty (Article 5). "
          "Source: https://interoperable-europe.ec.europa.eu/collection/"
          "interoperability-architecture-solutions")
RA = os.environ.get("RA", "EIRA")
RA_TAG = os.environ.get("RA_TAG", "eira")
RA_HISTORY = os.environ.get("RA_HISTORY", "iop/EIRA/history/_index")
ELIS_XLSX = os.environ.get("ELIS_XLSX", "")
PROP_ORDER = ["dct:type", "eira:concept", "eira:PURI", "eira:view", "eira:viewpoint",
              "eira:eifLayer", "eira:iopDimension", "eira:synonym",
              "eira:definitionSource", "eira:definitionSourceReference", "dct:modified"]


def kind(el):
    return (el.get(XSI) or "").split(":")[-1]


def slug(name, ident):
    s = re.sub(r"[^A-Za-z0-9]+", "-", name or "unnamed").strip("-").lower()
    return f"{s[:80]}-{ident[-6:]}"


def yaml_str(s):
    return '"' + (s or "").replace("\\", "\\\\").replace('"', '\\"').replace("\n", " ") + '"'


def props(el):
    out = defaultdict(list)
    for p in el.findall("property"):
        v = (p.get("value") or "").strip()
        if v:
            out[p.get("key")].append(v)
    return out


def main(model, outdir, lineage_path=None):
    lineage = {}
    if lineage_path and Path(lineage_path).exists():
        import json
        lineage = json.loads(Path(lineage_path).read_text())["elements"]
    elis = defaultdict(list)
    if ELIS_XLSX:
        import openpyxl
        ws = openpyxl.load_workbook(ELIS_XLSX, read_only=True).worksheets[0]
        rows = ws.iter_rows(values_only=True)
        hdr = next(rows)
        for r in rows:
            d = dict(zip(hdr, r))
            if d.get("ABB URI"):
                elis[str(d["ABB URI"]).strip().rstrip("/")].append(d)
    root = ET.parse(model).getroot()
    model_name = root.get("name")
    outdir = Path(outdir)
    for sub in ("elements", "views"):
        d = outdir / sub
        d.mkdir(parents=True, exist_ok=True)
        for f in d.glob("*.md"):
            f.unlink()

    elements, rels, views = {}, [], []
    folder_of = {}

    def walk(node, path):
        for child in node:
            if child.tag == "folder":
                walk(child, path + [child.get("name")])
            elif child.tag == "element":
                k = kind(child)
                folder_of[child.get("id")] = " / ".join(path)
                if k.endswith("Relationship"):
                    rels.append(child)
                elif k == "ArchimateDiagramModel":
                    views.append(child)
                else:
                    elements[child.get("id")] = child
    walk(root, [])

    out_rel, in_rel = defaultdict(list), defaultdict(list)
    for r in rels:
        out_rel[r.get("source")].append(r)
        in_rel[r.get("target")].append(r)

    def name_of(i):
        e = elements.get(i)
        return e.get("name") if e is not None else i

    def label(i):
        e = elements.get(i)
        return f"{e.get('name')} ({kind(e)})" if e is not None else i

    # which views show which element
    in_views = defaultdict(set)
    view_members = {}
    for v in views:
        members = []
        for c in v.iter("child"):
            ref = c.get("archimateElement")
            if ref in elements:
                members.append(ref)
                in_views[ref].add(v.get("name"))
        view_members[v.get("id")] = members

    names = {}
    for i, e in elements.items():
        names[i] = slug(e.get("name"), i)

    # Shared building blocks: when BASES is set ("model.archimate|kb/notes/dir;..."),
    # elements that already exist in a base architecture get no note of their own;
    # links point to the base note instead. Bases are checked in order.
    shared = {}
    earlier = []  # lookups of the bases already read

    def match(e, lookups):
        ep = (props(e).get("eira:PURI") or [""])[0].strip().rstrip("/")
        key = (kind(e), (e.get("name") or "").strip().lower())
        for b_id, b_puri, b_key in lookups:
            hit = b_id.get(e.get("id")) or (b_puri.get(ep) if ep else None) or b_key.get(key)
            if hit:
                return hit
        return None

    for spec in filter(None, os.environ.get("BASES", "").split(";")):
        bmodel, bnotes = spec.split("|")
        by_id, by_puri, by_key = {}, {}, {}
        for be in ET.parse(bmodel).getroot().iter("element"):
            bk = kind(be)
            if bk.endswith("Relationship") or bk == "ArchimateDiagramModel":
                continue
            # A base block that is itself shared with an earlier base has no note
            # of its own in bnotes: point to the earlier base's note instead.
            target = match(be, earlier) or f"{bnotes}/{slug(be.get('name'), be.get('id'))}"
            by_id[be.get("id")] = target
            bp = (props(be).get("eira:PURI") or [""])[0].strip().rstrip("/")
            if bp:
                by_puri.setdefault(bp, target)
            by_key.setdefault((bk, (be.get("name") or "").strip().lower()), target)
        for i, e in elements.items():
            if i in shared:
                continue
            ep = (props(e).get("eira:PURI") or [""])[0].strip().rstrip("/")
            hit = by_id.get(i) or (by_puri.get(ep) if ep else None) or by_key.get((kind(e), (e.get("name") or "").strip().lower()))
            if hit:
                shared[i] = hit
        earlier.append((by_id, by_puri, by_key))
    names.update(shared)

    for i, e in elements.items():
        if i in shared:
            continue
        p = props(e)
        name = e.get("name") or "(unnamed)"
        doc = (e.findtext("documentation") or "").strip()
        definition = (p.get("skos:definition") or [""])[0]
        doc_lines = [l.strip() for l in doc.split("\n") if l.strip() and l.strip().rstrip(":").upper() != "DESCRIPTION"]
        desc = definition or (doc_lines[0] if doc_lines else f"{kind(e)} in the {RA} model ({folder_of.get(i, '') or 'no folder'}).")
        lines = ["---",
                 f"title: {yaml_str(name + ' (' + RA + ' ' + kind(e) + ')')}",
                 f"description: {yaml_str(desc[:240])}",
                 "type: reference", "class: kb:Document", "documentKind: reference", "project: iop",
                 f"tags: [{RA_TAG}, {RA_TAG}-model, " + kind(e).lower() + "]",
                 f"source: {yaml_str(model_name)}", "generated: true", "---", "",
                 f"# {name}", "",
                 f"ArchiMate type: **{kind(e)}**. Model folder: {folder_of.get(i, '')}.", ""]
        if definition:
            lines += ["## Definition", "", definition, ""]
        rest = [(k, p[k]) for k in PROP_ORDER if k in p]
        if rest:
            lines += ["## EIRA properties", ""]
            lines += [f"- {k}: {'; '.join(v)}" for k, v in rest]
            lines.append("")
        for key, head in (("eira:iopSaliency", "Interoperability saliency"),
                          ("skos:example", "Example"), ("skos:note", "Note")):
            if key in p:
                lines += [f"## {head}", "", "\n\n".join(p[key]), ""]
        if doc and not definition:
            lines += ["## Documentation", "", doc, ""]
        if in_views[i]:
            lines += ["## Shown in views", ""] + [f"- {v}" for v in sorted(in_views[i])] + [""]
        if out_rel[i] or in_rel[i]:
            lines += ["## Relations", ""]
            for r in out_rel[i]:
                t = r.get("target")
                link = f"[[{names[t]}]]" if t in names else name_of(t)
                lines.append(f"- {kind(r).replace('Relationship','')} to {label(t)} {link}")
            for r in in_rel[i]:
                s = r.get("source")
                link = f"[[{names[s]}]]" if s in names else name_of(s)
                lines.append(f"- {kind(r).replace('Relationship','')} from {label(s)} {link}")
            lines.append("")
        puri = (p.get("eira:PURI") or [""])[0].strip().rstrip("/")
        if puri and elis.get(puri):
            specs = sorted(elis[puri], key=lambda d: str(d.get("Specification title") or "").lower())
            lines += [f"## Interoperability specifications (ELIS, {len(specs)})", "",
                      "From the EIRA Library of Interoperability Specifications (CAMSS). Score = CAMSS automated score where assessed.", ""]
            for d in specs:
                t = d.get("Specification title") or ""
                ac = d.get("Specification acronym")
                ver = d.get("Specification version")
                sc = d.get("Automated score")
                bits = [f"**{t}**" + (f" ({ac})" if ac and ac != t else "")]
                if ver:
                    bits.append(f"version {ver}")
                if sc not in (None, ""):
                    bits.append(f"score {sc}")
                desc = re.sub(r"\s+", " ", str(d.get("Specification description") or "")).strip()
                lines.append("- " + ", ".join(bits) + (f": {desc[:300]}" if desc else ""))
            lines.append("")
        if i in lineage:
            h = lineage[i]
            lines += ["## Version history", "", f"In {RA} since v{h['since']}."]
            lines += [f"- {c}" for c in h["changes"]]
            lines += ["", f"Changelogs: [[{RA_HISTORY}]].", ""]
        lines += ["---", "", NOTICE, ""]
        (outdir / "elements" / f"{names[i]}.md").write_text("\n".join(lines))

    for v in views:
        p = props(v)
        name = v.get("name")
        title = (p.get("dct:title") or [name])[0]
        members = sorted(set(view_members[v.get("id")]), key=lambda x: name_of(x).lower())
        by_type = defaultdict(list)
        for m in members:
            by_type[kind(elements[m])].append(m)
        lines = ["---",
                 f"title: {yaml_str(RA + ' view: ' + name)}",
                 f"description: {yaml_str(f'{RA} {model_name} view {title} with its {len(members)} building blocks, grouped by ArchiMate type.')}",
                 "type: reference", "class: kb:Document", "documentKind: reference", "project: iop",
                 f"tags: [{RA_TAG}, {RA_TAG}-model, {RA_TAG}-view]",
                 f"source: {yaml_str(model_name)}", "generated: true", "---", "",
                 f"# {name}", ""]
        if title != name:
            lines += [f"Title in the model: {title}.", ""]
        doc = (v.findtext("documentation") or "").strip()
        if doc:
            lines += [doc, ""]
        for k in sorted(by_type):
            lines += [f"## {k}", ""] + [f"- {name_of(m)} [[{names[m]}]]" for m in by_type[k]] + [""]
        lines += ["---", "", NOTICE, ""]
        (outdir / "views" / f"{slug(name, v.get('id'))}.md").write_text("\n".join(lines))

    counts = defaultdict(int)
    for e in elements.values():
        counts[kind(e)] += 1
    idx = ["---", f"title: {yaml_str(RA + ' model catalogue (' + model_name + ')')}",
           f"description: {yaml_str(f'Generated markdown projection of the {model_name} ArchiMate model: one note per building block and per view, for search and doc-to-model checks.')}",
           "type: reference", "class: kb:Document", "documentKind: reference", "project: iop", f"tags: [{RA_TAG}, {RA_TAG}-model]",
           "generated: true", "---", "",
           f"# {RA} model catalogue ({model_name})", "",
           f"Generated by `~/src/eira-catalog/generate.py` from `{Path(model).name}`. "
           "Do not edit by hand: re-run the generator.", "",
           f"{len(elements)} elements, {len(rels)} relationships, {len(views)} views."
           + (f" {len(elements) - len(shared)} building blocks are specific to this architecture and have their own note; "
              f"{len(shared)} are shared with a base architecture and link to its note." if shared else ""), "",
           "## Views", ""]
    idx += [f"- [[{slug(v.get('name'), v.get('id'))}]] {v.get('name')}" for v in views]
    idx += ["", "## Elements by type", ""]
    idx += [f"- {k}: {n}" for k, n in sorted(counts.items(), key=lambda x: -x[1])]
    idx += ["", "---", "", NOTICE, ""]
    (outdir / "_index.md").write_text("\n".join(idx))
    print(f"{len(elements)} elements, {len(rels)} relationships, {len(views)} views -> {outdir}")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2], sys.argv[3] if len(sys.argv) > 3 else None)
