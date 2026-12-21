#!/usr/bin/env python3
"""Make CAMSS material searchable: assessments, ELAP principles, documentation.

Sources (cloned from github.com/isa-camss into repos/camss, plus camss-docs/):
  camss-solutions/camss_assessments_dataset_*.ttl   CAMSS assessments (CAV)
  camss-solutions/camss_specifications_dataset_*.ttl specifications (CSSV)
  ELAP/doc/ELAP_*.xlsx                              architecture principles
  PDFs in ELIS/doc, ELAP/doc, CAV, CSSV, camss-docs
The ELIS catalogue goes into the EIRA/eGovERA building-block notes (generate.py).

Usage: .venv/bin/python camss.py <kb-out-dir>   (e.g. ~/knowledge-base/iop/CAMSS)
"""
import re
import subprocess
import sys
from collections import defaultdict
from pathlib import Path

import openpyxl
import rdflib

HERE = Path(__file__).parent
REPOS = HERE / "repos/camss"
CAV = rdflib.Namespace("http://data.europa.eu/2sa/cav#")
CCCEV = rdflib.Namespace("http://data.europa.eu/m8g/cccev#")
CSSV = rdflib.Namespace("http://data.europa.eu/2sa/cssv#")
DCT = rdflib.Namespace("http://purl.org/dc/terms/")
DCAT = rdflib.Namespace("http://www.w3.org/ns/dcat#")
SKOS = rdflib.Namespace("http://www.w3.org/2004/02/skos/core#")
OWL = rdflib.Namespace("http://www.w3.org/2002/07/owl#")
NOTICE = ("Source: CAMSS (Common Assessment Method for Standards and Specifications), European Commission DG DIGIT, "
          "https://github.com/isa-camss and Interoperable Europe. Licensed under the EUPL 1.2 where stated.")
DOCS = [  # (file, note name, title)
    ("ELIS/doc/CAMSS_info v9.0.0.pdf", "camss-info-v9-0-0", "CAMSS information and value proposition v9.0.0"),
    ("ELIS/doc/ELIS Overview v7.1.0.pdf", "elis-overview-v7-1-0", "ELIS overview v7.1.0 (EIRA Library of Interoperability Specifications)"),
    ("ELIS/doc/ELIS_Release_Notes_v7.1.0.pdf", "elis-release-notes-v7-1-0", "ELIS release notes v7.1.0"),
    ("ELAP/doc/ELAP Overview v3.1.0_v1.0.pdf", "elap-overview-v3-1-0", "ELAP overview v3.1.0 (European Library of Architecture Principles)"),
    ("ELAP/doc/ELAP v3.1.0 Release Notes v1.0.pdf", "elap-release-notes-v3-1-0", "ELAP release notes v3.1.0"),
    ("CAV/CAV Specification v1.4.0.pdf", "cav-specification-v1-4-0", "Core Assessment Vocabulary (CAV) specification v1.4.0"),
    ("CSSV/CSSV Specification v2.0.0.pdf", "cssv-specification-v2-0-0", "Core Standards and Specifications Vocabulary (CSSV) specification v2.0.0"),
    ("CAMSS-Incompatibility-Scenario/README.md", "camss-incompatibility-scenario-readme", "CAMSS Incompatibility Scenario (README)"),
    ("../../camss-docs/camss-eif-scenario-training-material.pdf", "camss-eif-scenario-training-material", "CAMSS Assessment EIF Scenario: training material (Aug 2026)"),
]


def clean(t):
    t = t.replace("\f", "\n").replace("\u2014", ", ").replace("\u2013", "-")
    return re.sub(r"\n{3,}", "\n\n", t).strip()


def slug(s):
    return re.sub(r"[^A-Za-z0-9]+", "-", s).strip("-").lower()[:80]


def q(s):
    return '"' + str(s).replace("\\", "\\\\").replace('"', '\\"').replace("\n", " ") + '"'


def first(g, s, p, default=""):
    for o in g.objects(s, p):
        return str(o)
    return default


def assessments(out):
    g = rdflib.Graph()
    for f in (REPOS / "camss-solutions").glob("*.ttl"):
        g.parse(f)
    out.mkdir(parents=True, exist_ok=True)
    for f in out.glob("*.md"):
        f.unlink()
    all_a = set(g.subjects(rdflib.RDF.type, CAV.Assessment))
    prev = set(g.objects(None, DCAT.previousVersion))
    latest = [a for a in all_a if a not in prev]
    # rdflib set order changes per run: sort so file names stay stable between runs
    def order(a):
        sp = next(g.objects(a, CAV.assesses), None)
        return (first(g, sp, DCT.title) if sp is not None else "", str(a))
    latest.sort(key=order)
    rows, used = [], set()
    for a in latest:
        spec = next(g.objects(a, CAV.assesses), None)
        st = first(g, spec, DCT.title) if spec else ""
        ac = first(g, spec, CSSV.acronym) if spec else ""
        title = first(g, a, DCT.title)
        sc = next(g.objects(a, CAV.contextualisedBy), None)
        scen = f"{first(g, sc, DCT.title)} scenario v{first(g, sc, OWL.versionInfo) or first(g, sc, rdflib.URIRef(str(OWL) + 'infoVersion'))}" if sc else ""
        scores = [str(v) for c in g.objects(a, CAV.considers) for v in g.objects(c, CAV.value)]
        avg = next((s.split("%")[0] + "%" for s in scores if s.endswith("%AssessmentScoreAverage")), "")
        strength = next((s.split("%")[0] + "%" for s in scores if "StrengthOfAssessment" in s), "")
        by = first(g, next(g.objects(a, CAV.performedBy), None), SKOS.prefLabel)
        issued, version = first(g, a, DCT.issued), first(g, a, DCAT.version)
        # previous versions chain
        chain, p = [], next(g.objects(a, DCAT.previousVersion), None)
        while p is not None and len(chain) < 10:
            chain.append(f"{first(g, p, DCAT.version) or '?'} ({first(g, p, DCT.issued) or 'no date'})")
            p = next(g.objects(p, DCAT.previousVersion), None)
        stmts = []
        for r in g.objects(a, CAV.resultsIn):
            j = first(g, r, CAV.judgement).strip().strip("'")
            score = next(g.objects(r, CAV.refersTo), None)
            val = first(g, score, CAV.value) if score is not None else ""
            crit = next(g.objects(score, CAV.assignedTo), None) if score is not None else None
            cdesc = ""
            if crit is not None:
                # the dataset links scores to "sc:c-<hash>", the criterion itself is "sc:<hash>"
                cdesc = first(g, crit, CCCEV.hasDescription) or first(g, rdflib.URIRef(str(crit).replace("#c-", "#")), CCCEV.hasDescription)
            stmts.append((cdesc, val, j))
        stmts.sort(key=lambda x: x[0])
        name = slug(ac or st or title) or slug(str(a)[-12:])
        while name in used:
            name += "-x"
        used.add(name)
        desc_spec = re.sub(r"\s+", " ", first(g, spec, DCT.description)) if spec else ""
        L = ["---", f"title: {q('CAMSS assessment: ' + (st or title) + (f' ({scen})' if scen else ''))}",
             f"description: {q(f'CAMSS {scen} assessment of {st or title}: average score {avg or chr(63)}, with the judgement per EIF criterion.')}",
             "type: reference", "class: kb:Document", "documentKind: reference", "project: iop", "tags: [camss, camss-assessment, eif]",
             f"spec_acronym: {q(ac)}", f"assessment_version: {q(version)}", f"issued: {q(issued)}",
             "generated: true", "---", "", f"# CAMSS assessment: {st or title}", "",
             f"- Assessment: {title}", f"- Specification: {st}" + (f" ({ac})" if ac else ""),
             f"- Scenario: {scen}", f"- Issued: {issued}, version {version}",
             f"- Average score: {avg}; strength of assessment: {strength}", f"- Performed by: {by}"]
        if chain:
            L.append("- Previous versions: " + "; ".join(chain))
        if desc_spec:
            L += ["", "## Specification", "", desc_spec]
        L += ["", f"## Criteria and judgements ({len(stmts)})", ""]
        for cdesc, val, j in stmts:
            L += [f"### {cdesc or '(criterion not defined in the CAMSS dataset)'}", "", f"Score: {val or 'n/a'}", "", j or "(no judgement)", ""]
        L += ["---", "", NOTICE, ""]
        (out / f"{name}.md").write_text("\n".join(L))
        rows.append((st or title, ac, name, avg, issued, version))
    rows.sort(key=lambda r: r[0].lower())
    idx = ["---", 'title: "CAMSS assessments library"',
           f'description: "Index of {len(rows)} current CAMSS assessments (EIF scenario) of standards and specifications, with average score, date and version, from the CAMSS assessments dataset."',
           "type: reference", "class: kb:Document", "documentKind: reference", "project: iop", "tags: [camss, camss-assessment]", "generated: true", "---", "",
           "# CAMSS assessments library", "",
           f"{len(rows)} current assessments ({len(all_a)} including earlier versions), from `camss_assessments_dataset` on github.com/isa-camss/camss-solutions.", "",
           "| Specification | Score | Issued | Version | Note |", "|---|---|---|---|---|"]
    idx += [f"| {t}{f' ({a})' if a and a != t else ''} | {s} | {i} | {v} | [[{n}]] |" for t, a, n, s, i, v in rows]
    idx += ["", "---", "", NOTICE, ""]
    (out / "_index.md").write_text("\n".join(idx))
    return len(rows)


def elap(out):
    wb = openpyxl.load_workbook(REPOS / "ELAP/doc/ELAP_v3.1.0_v1.0.0.xlsx", read_only=True)
    rows = list(wb["ELAP Library"].iter_rows(values_only=True))
    hi = next(i for i, r in enumerate(rows) if r and r[0] == "Category")
    hdr = [str(h).strip() if h else "" for h in rows[hi]]
    prins = [dict(zip(hdr, r)) for r in rows[hi + 1:] if r and r[3]]
    L = ["---", 'title: "ELAP v3.1.0: European Library of Architecture Principles"',
         f'description: "All {len(prins)} architecture principles of ELAP v3.1.0 with statement, rationale, implications, interoperability layers, source and associated EIRA building blocks."',
         "type: reference", "class: kb:Document", "documentKind: reference", "project: iop", "tags: [camss, elap, architecture-principles, eira]", "generated: true", "---", "",
         "# ELAP v3.1.0: European Library of Architecture Principles", ""]
    for p in sorted(prins, key=lambda d: str(d["Principle name"]).strip().lower()):
        L += [f"## {str(p['Principle name']).strip()}", ""]
        for k in ("Category", "Scope", "PA Governance", "Influence in DPS Implementation life-cycle",
                  "Influence in implemented DPS attribute", "IoP Layer", "PURI", "ABB association", "Principle Source", "URL"):
            if p.get(k):
                L.append(f"- {k}: {re.sub(r'\s+', ' ', str(p[k])).strip()}")
        for k in ("Statement", "Rationale", "Implications"):
            if p.get(k):
                L += ["", f"**{k}.** {re.sub(r'\s+', ' ', str(p[k])).strip()}"]
        L.append("")
    changes = list(wb["Change Log"].iter_rows(values_only=True))
    L += ["## Change log", ""] + [f"- {r[0]} {r[2]}: {re.sub(chr(10), ' ', str(r[3]))}" for r in changes[1:] if r and r[0]]
    L += ["", "---", "", NOTICE, ""]
    (out / "elap-v3-1-0.md").write_text("\n".join(L))
    return len(prins)


def docs(out):
    out.mkdir(parents=True, exist_ok=True)
    n = 0
    for rel, name, title in DOCS:
        f = (REPOS / rel).resolve()
        if f.suffix == ".pdf":
            text = subprocess.run(["pdftotext", "-enc", "UTF-8", str(f), "-"], capture_output=True, text=True).stdout
        else:
            text = f.read_text()
        L = ["---", f"title: {q(title)}", f"description: {q('Text of ' + title + ', converted for search alongside the EIRA and eGovERA notes.')}",
             "type: reference", "class: kb:Document", "documentKind: reference", "project: iop", "tags: [camss, camss-docs]", f"source_file: {q(rel)}",
             "generated: true", "---", "", f"# {title}", "", clean(text), "", "---", "", NOTICE, ""]
        (out / f"{name}.md").write_text("\n".join(L))
        n += 1
    return n


if __name__ == "__main__":
    out = Path(sys.argv[1])
    print("assessments", assessments(out / "assessments"))
    print("elap principles", elap(out))
    print("docs", docs(out / "docs"))
