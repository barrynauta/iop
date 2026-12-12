#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.10"
# dependencies = ["mcp>=1.2"]
# ///
"""EIRA look-up server (MCP, local, read-only): step 1 of the EIRA MCP idea (iop/EIRA/ideas.md, 12 Dec 2026).

Gives an AI client the official EIRA model instead of what it half remembers: search building blocks,
get one by name or PURI, list a view, compare versions. It reads the model/EIRA_v*.archimate files of
this folder when first asked, needs no network and holds no AI model.

Run by the AI client over stdio:
    claude mcp add --scope user eira -- uv run --script ~/src/eira-catalog/eira_mcp.py
Try it without a client:
    uv run --script eira_mcp.py --selftest

EIRA content: Copyright (c) European Union. ISA Product licensed under the ISA Product License v1.4.
"""
from __future__ import annotations

import json
import re
import sys
import xml.etree.ElementTree as ET
from functools import lru_cache
from pathlib import Path

HERE = Path(__file__).resolve().parent
MODELS = HERE / "model"
LINEAGE = HERE / "lineage.json"
XSI = "{http://www.w3.org/2001/XMLSchema-instance}type"
NOTICE = "EIRA content: (c) European Union, ISA Product License v1.4."

SHOWN = [  # properties worth showing, in this order, with a readable label
    ("skos:definition", "definition"), ("eira:view", "view"), ("eira:viewpoint", "viewpoint"),
    ("eira:eifLayer", "EIF layer"), ("eira:iopDimension", "interoperability dimension"),
    ("eira:iopSaliency", "interoperability saliency"), ("skos:example", "example"), ("skos:note", "note"),
    ("eira:synonym", "synonyms"), ("eira:definitionSource", "definition source"),
    ("eira:definitionSourceReference", "source reference"), ("skos:broader", "broader"),
    ("dct:modified", "modified"),
]


def norm(s: str | None) -> str:
    return re.sub(r"\s+", " ", s or "").strip()


def vkey(v: str) -> tuple[int, ...]:
    return tuple(int(x) for x in v.split("."))


def versions() -> list[str]:
    vs = [re.search(r"v(\d+\.\d+\.\d+)", p.name).group(1) for p in MODELS.glob("EIRA_v*.archimate")]
    return sorted(vs, key=vkey)


def pick_version(v: str) -> str:
    vs = versions()
    if not v or v == "latest":
        return vs[-1]
    v = v.lstrip("vV")
    if v.count(".") == 1:
        v += ".0"
    if v not in vs:
        raise ValueError(f"No EIRA {v} here. Available: {', '.join(vs)}")
    return v


@lru_cache(maxsize=None)
def load(version: str) -> dict:
    """Elements, relations and views of one EIRA version, read once."""
    root = ET.parse(MODELS / f"EIRA_v{version}.archimate").getroot()
    els, rels, diagrams = {}, [], {}
    for e in root.iter("element"):
        kind = (e.get(XSI) or "").split(":")[-1]
        if kind.endswith("Relationship"):
            rels.append({"source": e.get("source"), "target": e.get("target"),
                         "type": kind.replace("Relationship", "")})
        elif kind == "ArchimateDiagramModel":
            diagrams[norm(e.get("name"))] = {c.get("archimateElement") for c in e.iter("child")
                                             if c.get("archimateElement")}
        elif e.get("name"):
            props: dict[str, str] = {}
            for p in e.findall("property"):
                if p.get("key") and norm(p.get("value")):
                    props.setdefault(p.get("key"), norm(p.get("value")))
            puri = (props.get("eira:PURI") or props.get("dct:identifier") or props.get("eira:ABB_ID") or "").rstrip("/")
            els[e.get("id")] = {"id": e.get("id"), "type": kind, "name": norm(e.get("name")), "puri": puri,
                                "definition": props.get("skos:definition") or norm(e.findtext("documentation")),
                                "props": props}
    for name, members in diagrams.items():
        for m in members:
            if m in els:
                els[m].setdefault("diagrams", []).append(name)
    return {"elements": els, "relations": rels, "diagrams": {k: {m for m in v if m in els} for k, v in diagrams.items()}}


@lru_cache(maxsize=1)
def lineage() -> dict:
    return json.loads(LINEAGE.read_text()) if LINEAGE.exists() else {}


def is_abb(e: dict) -> bool:
    return e["props"].get("eira:concept") == "eira:ArchitectureBuildingBlock" or bool(e["puri"])


def find(m: dict, key: str) -> dict | None:
    """By PURI (full or its last part), id, dct:type (eira:...), exact name, then name ignoring case and punctuation."""
    key = key.strip().rstrip("/")
    els = m["elements"].values()
    simple = lambda s: re.sub(r"[^a-z0-9]", "", s.lower())
    for test in (lambda e: e["puri"] == key, lambda e: e["id"] == key, lambda e: e["props"].get("dct:type") == key,
                 lambda e: e["puri"] and e["puri"].rsplit("/", 1)[-1] == key,
                 lambda e: e["name"] == key, lambda e: simple(e["name"]) == simple(key)):
        hits = [e for e in els if test(e)]
        if hits:
            return sorted(hits, key=lambda e: not is_abb(e))[0]
    return None


def brief(e: dict, n: int = 220) -> dict:
    d = e["definition"]
    return {"name": e["name"], "type": e["type"], "puri": e["puri"] or None,
            "view": e["props"].get("eira:view"), "definition": d if len(d) <= n else d[:n].rsplit(" ", 1)[0] + " ..."}


# ------------------------------------------------------------------ tools (plain functions, wrapped below)

def search_building_blocks(query: str, version: str = "latest", limit: int = 10) -> dict:
    """Search EIRA building blocks by name, synonym or words in the definition."""
    v = pick_version(version)
    m = load(v)
    q = query.lower().strip()
    words = [w for w in re.findall(r"[a-z0-9]+", q) if len(w) > 2]
    scored = []
    for e in m["elements"].values():
        name, syn = e["name"].lower(), e["props"].get("eira:synonym", "").lower()
        text = f"{e['definition']} {e['props'].get('skos:example', '')}".lower()
        s = 0.0
        if q == name:
            s += 100
        elif q in name:
            s += 40
        if q and q in syn:
            s += 25
        s += sum(8 for w in words if w in name) + sum(4 for w in words if w in syn)
        s += sum(1 for w in words if w in text)
        if words and all(w in name for w in words):
            s += 15
        if s > 0:
            scored.append((s + (3 if is_abb(e) else 0), e))
    scored.sort(key=lambda t: (-t[0], t[1]["name"]))
    return {"version": v, "query": query, "results": [brief(e) for _, e in scored[:max(1, min(limit, 50))]],
            "notice": NOTICE}


def get_building_block(name_or_puri: str, version: str = "latest") -> dict:
    """Everything EIRA says about one building block: properties, relations, views, history."""
    v = pick_version(version)
    m = load(v)
    e = find(m, name_or_puri)
    if not e:
        hint = search_building_blocks(name_or_puri, v, 5)["results"]
        return {"version": v, "found": False, "did_you_mean": [h["name"] for h in hint]}
    els = m["elements"]
    out_rel, in_rel = [], []
    for r in m["relations"]:
        if r["source"] == e["id"] and r["target"] in els:
            out_rel.append({"relation": r["type"], "to": els[r["target"]]["name"], "to_type": els[r["target"]]["type"]})
        elif r["target"] == e["id"] and r["source"] in els:
            in_rel.append({"relation": r["type"], "from": els[r["source"]]["name"], "from_type": els[r["source"]]["type"]})
    props = {label: e["props"][k] for k, label in SHOWN if e["props"].get(k)}
    res = {"version": v, "found": True, "name": e["name"], "type": e["type"], "puri": e["puri"] or None,
           **props, "in_diagrams": sorted(e.get("diagrams", [])),
           "relations_out": out_rel[:60], "relations_in": in_rel[:60]}
    lin = lineage()
    if v == lin.get("latest") and e["id"] in lin.get("elements", {}):
        res["history"] = lin["elements"][e["id"]]
    res["notice"] = NOTICE
    return res


def list_view(view: str = "", version: str = "latest") -> dict:
    """The building blocks in one EIRA view (or the list of views when no view is given)."""
    v = pick_version(version)
    m = load(v)
    names = sorted({e["props"]["eira:view"] for e in m["elements"].values() if e["props"].get("eira:view")}
                   | set(m["diagrams"]))
    if not view:
        return {"version": v, "views": names}
    want = view.lower().strip()
    match = [n for n in names if n.lower() == want] or [n for n in names if want in n.lower()]
    if not match:
        return {"version": v, "found": False, "views": names}
    name = match[0]
    members = [e for e in m["elements"].values()
               if e["props"].get("eira:view") == name or e["id"] in m["diagrams"].get(name, set())]
    members.sort(key=lambda e: (e["type"], e["name"]))
    return {"version": v, "view": name, "count": len(members),
            "building_blocks": [{"name": e["name"], "type": e["type"], "puri": e["puri"] or None} for e in members],
            "notice": NOTICE}


def _match(a: dict, b: dict) -> dict:
    """Pair elements of two versions: same id, same PURI, same type and name, same name (as diff.py does)."""
    A, B = a["elements"], b["elements"]
    m: dict[str, str] = {i: i for i, e in A.items() if i in B and B[i]["type"] == e["type"]}
    used = set(m.values())
    for keyf in (lambda e: e["puri"], lambda e: (e["type"], e["name"].lower()), lambda e: e["name"].lower()):
        bidx: dict = {}
        for i, e in B.items():
            if i not in used and keyf(e):
                bidx.setdefault(keyf(e), []).append(i)
        aidx: dict = {}
        for i, e in A.items():
            if i not in m and keyf(e):
                aidx.setdefault(keyf(e), []).append(i)
        for k, ais in aidx.items():
            bis = bidx.get(k, [])
            if len(ais) == 1 and len(bis) == 1:
                m[ais[0]] = bis[0]
                used.add(bis[0])
    return m


def compare_versions(from_version: str, to_version: str = "latest", name_or_puri: str = "", view: str = "") -> dict:
    """What changed between two EIRA versions: for one building block, one view, or the whole model."""
    va, vb = pick_version(from_version), pick_version(to_version)
    a, b = load(va), load(vb)
    m = _match(a, b)
    A, B = a["elements"], b["elements"]
    if name_or_puri:
        eb = find(b, name_or_puri)
        ea = find(a, name_or_puri)
        if eb and not ea:
            ea = next((A[i] for i, j in m.items() if j == eb["id"]), None)
        if ea and not eb and ea["id"] in m:
            eb = B[m[ea["id"]]]
        side = lambda e: None if not e else {"name": e["name"], "type": e["type"], "puri": e["puri"] or None,
                                             "view": e["props"].get("eira:view"), "definition": e["definition"]}
        return {"from": va, "to": vb, "before": side(ea), "after": side(eb),
                "definition_changed": bool(ea and eb and ea["definition"] != eb["definition"]), "notice": NOTICE}
    in_view = lambda e: not view or view.lower() in (e["props"].get("eira:view") or "").lower()
    matched_b = set(m.values())
    # all elements, as diff.py does: older versions lack PURIs, so a building-block filter would hide removals
    added = [brief(e, 120) for i, e in B.items() if i not in matched_b and in_view(e)]
    removed = [brief(e, 120) for i, e in A.items() if i not in m and in_view(e)]
    renamed, retyped, redefined = [], [], []
    for i, j in m.items():
        ea, eb = A[i], B[j]
        if not in_view(eb):
            continue
        if ea["name"] != eb["name"]:
            renamed.append({"from": ea["name"], "to": eb["name"]})
        if ea["type"] != eb["type"]:
            retyped.append({"name": eb["name"], "from": ea["type"], "to": eb["type"]})
        if ea["definition"] != eb["definition"] and (ea["definition"] or eb["definition"]):
            redefined.append(eb["name"])
    cap = lambda xs: xs[:80]
    return {"from": va, "to": vb, "view": view or "all",
            "counts": {"added": len(added), "removed": len(removed), "renamed": len(renamed),
                       "type_changed": len(retyped), "definition_changed": len(redefined)},
            "added": cap(added), "removed": cap(removed), "renamed": cap(renamed),
            "type_changed": cap(retyped), "definition_changed": cap(sorted(redefined)), "notice": NOTICE}


def list_versions() -> dict:
    """The EIRA versions this server can answer about."""
    return {"versions": versions(), "latest": versions()[-1]}


# ------------------------------------------------------------------ MCP wiring

def serve() -> None:
    try:  # mcp 2.x renamed FastMCP to MCPServer, same decorators
        from mcp.server.mcpserver import MCPServer as Server
    except ImportError:
        from mcp.server.fastmcp import FastMCP as Server

    mcp = Server("eira", instructions=(
        "Official EIRA (European Interoperability Reference Architecture) model, versions 1.0.0 to the latest, "
        "read-only. Use these tools instead of memory for any EIRA building block, view, PURI or version question, "
        "and quote PURIs from the results. 'version' takes '7.0.0', '7.0' or 'latest'. " + NOTICE))

    @mcp.tool()
    def eira_search(query: str, version: str = "latest", limit: int = 10) -> dict:
        """Search EIRA building blocks (ABBs) by name, synonym or words in their definition, e.g. 'API catalogue'
        or 'base registry'. Returns name, ArchiMate type, PURI, view and the start of the definition."""
        return search_building_blocks(query, version, limit)

    @mcp.tool()
    def eira_get(name_or_puri: str, version: str = "latest") -> dict:
        """Everything EIRA says about one building block, by exact name, PURI or dct:type (eira:...): definition, example, view,
        viewpoint, EIF layer, interoperability saliency, synonyms, source, relations, diagrams and (for the latest
        version) since when it exists and how it changed."""
        return get_building_block(name_or_puri, version)

    @mcp.tool()
    def eira_view(view: str = "", version: str = "latest") -> dict:
        """List the building blocks of one EIRA view, e.g. 'Semantic view' or 'Technical view - application'.
        Without a view, returns the names of all views and viewpoints."""
        return list_view(view, version)

    @mcp.tool()
    def eira_compare(from_version: str, to_version: str = "latest", name_or_puri: str = "", view: str = "") -> dict:
        """What changed between two EIRA versions: one building block (name_or_puri), one view, or the whole model
        (added, removed, renamed, type changed, definition changed)."""
        return compare_versions(from_version, to_version, name_or_puri, view)

    @mcp.tool()
    def eira_versions() -> dict:
        """The EIRA versions available."""
        return list_versions()

    mcp.run()


def selftest() -> None:
    show = lambda x: print(json.dumps(x, ensure_ascii=False, indent=1)[:1500], "\n")
    show(list_versions())
    show(search_building_blocks("API catalogue", limit=3))
    show(get_building_block("API Discovery and Catalogue"))
    show(list_view("Semantic view"))
    show(compare_versions("6.0.0", "7.0.0"))
    show(compare_versions("6.0", "7.0", name_or_puri="Interoperability Specification"))


if __name__ == "__main__":
    selftest() if "--selftest" in sys.argv else serve()
