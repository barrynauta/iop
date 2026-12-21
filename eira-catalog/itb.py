#!/usr/bin/env python3
"""Interoperability Test Bed (ITB) into the KB.

Sources: itb/docs/<set>/*.rst.txt (Sphinx sources from www.itb.ec.europa.eu/docs,
fetched by itb/crawl.py) and repos/itb (github.com/ISAITB clones).
Usage: python3 itb.py <kb-out-dir>   (e.g. ~/knowledge-base/iop/ITB)
"""
import configparser
import re
import subprocess
import sys
from collections import defaultdict
from pathlib import Path

HERE = Path(__file__).parent
DOCS = HERE / "itb/docs"
REPOS = HERE / "repos/itb"
SETS = {"itb-ta": "ITB test bed user guide (itb-ta)", "tdl": "GITB Test Description Language (TDL) reference",
        "guides": "ITB developer guides", "services": "GITB test services specification"}
NOTICE = "Source: Interoperability Test Bed, European Commission DG DIGIT (www.itb.ec.europa.eu, github.com/ISAITB). Code under EUPL 1.2."


def q(s):
    return '"' + str(s).replace('"', '\\"').replace("\n", " ") + '"'


def clean(t):
    t = t.replace("\u2014", ", ").replace("\u2013", "-")
    t = re.sub(r"!\[[^\]]*\]\([^)]*\)", "", t)
    t = re.sub(r"<img[^>]*>", "", t)
    return re.sub(r"\n{3,}", "\n\n", t).strip()


def rst2md(text):
    r = subprocess.run(["pandoc", "-f", "rst", "-t", "gfm", "--wrap=none"], input=text, capture_output=True, text=True)
    return r.stdout if r.returncode == 0 and r.stdout.strip() else text


def docs(out):
    rows = defaultdict(list)
    for s, label in SETS.items():
        d = out / "docs" / s
        d.mkdir(parents=True, exist_ok=True)
        for f in d.glob("*.md"):
            f.unlink()
        for src in sorted((DOCS / s).rglob("*.rst.txt")):
            rel = str(src.relative_to(DOCS / s)).replace(".rst.txt", "")
            raw = src.read_text()
            m = re.search(r"^(.+)\n[=#*\-~^]{3,}\s*$", raw, re.M)
            title = (m.group(1).strip() if m else rel).strip("*")
            name = re.sub(r"[^A-Za-z0-9]+", "-", rel).strip("-").lower()
            url = f"https://www.itb.ec.europa.eu/docs/{s}/latest/{rel}.html"
            L = ["---", f"title: {q(f'ITB {s}: {title}')}",
                 f"description: {q(f'{label}, page: {title}. Converted from the Sphinx source for search.')}",
                 "type: reference", "class: kb:Document", "documentKind: reference", "project: iop", f"tags: [itb, itb-docs, itb-{s}]", f"source_url: {q(url)}",
                 "generated: true", "---", "", f"# {title}", "", f"Part of: {label}. Online: {url}", "",
                 clean(rst2md(raw)), "", "---", "", NOTICE, ""]
            (d / f"{name}.md").write_text("\n".join(L))
            rows[s].append((title, f"iop/ITB/docs/{s}/{name}"))
    return rows


def validator_rules(out):
    res = REPOS / "validator-resources-eira/resources"
    props = (res / "application-eira.properties").read_text(errors="replace")
    labels = dict(re.findall(r"^validator\.typeLabel\.(\S+)\s*=\s*(.+)$", props, re.M))
    groups = {}
    for g, types in re.findall(r"^validator\.typeGroup\.(\S+)\s*=\s*(.+)$", props, re.M):
        glabel = re.search(rf"^validator\.typeGroupLabel\.{g}\s*=\s*(.+)$", props, re.M)
        for t in [x.strip() for x in types.split(",") if x.strip()]:
            groups[t] = glabel.group(1).strip() if glabel else g
    # rules per folder: assert/report messages in Schematron, svrl:text messages in compiled XSLT
    by_folder = defaultdict(list)
    for xs in list(res.rglob("*.xslt")) + list(res.rglob("*.xsl")):
        top = xs.relative_to(res).parts
        for m in re.findall(r"<svrl:text>\s*(\[[A-Z]+-[0-9A-Z-]+\][^<]*)</svrl:text>", xs.read_text(errors="replace")):
            m = re.sub(r"\s+", " ", m).strip()
            by_folder["/".join(top[:3])].append((m.split("]")[0].strip("["), "", m))
    for sch in res.rglob("*.sch"):
        txt = sch.read_text(errors="replace")
        for tag, attrs, msg in re.findall(r"<(assert|report)\b([^>]*)>(.*?)</\1>", txt, re.S):
            rid = re.search(r'id="([^"]+)"', attrs)
            flag = re.search(r'flag="([^"]+)"', attrs)
            m = re.sub(r"<[^>]+>", "", re.sub(r"\s+", " ", msg)).strip()
            top = sch.relative_to(res).parts
            by_folder["/".join(top[:3])].append((rid.group(1) if rid else "", flag.group(1) if flag else "", m))
    L = ["---", 'title: "ITB EIRA validator: what it checks"',
         'description: "Rules of the EIRA validator on the Interoperability Test Bed: completeness and conformance checks for EIRA, eGovERA, ELAP and SAT models, per check type and version."',
         "type: reference", "class: kb:Document", "documentKind: reference", "project: iop", "tags: [itb, eira, egovera, elap, validator, schematron]", "generated: true", "---", "",
         "# ITB EIRA validator: what it checks", "",
         "Online: https://www.itb.ec.europa.eu/eira/upload (API https://www.itb.ec.europa.eu/eira/api). Input: an ArchiMate Model Exchange File (XML export from Archi). "
         "Configuration and rules: github.com/ISAITB/validator-resources-eira (Schematron).", "", "## Check types", ""]
    for t, lab in labels.items():
        opts = re.search(rf"^validator\.typeOptions\.{t}\s*=\s*(.+)$", props, re.M)
        L.append(f"- **{lab}** ({groups.get(t, '')}, type `{t}`): versions {opts.group(1).strip() if opts else '?'}")
    L += ["", "## Rules (latest version of each rule set)", ""]
    latest = {}
    for folder in by_folder:
        fam, ver = folder.split("/")[0], folder.split("/")[1]
        key = (fam, "/".join(folder.split("/")[2:]))
        if re.fullmatch(r"\d+_\d+_\d+", ver):
            vt = tuple(int(x) for x in re.findall(r"\d+", ver)[:3])
            if key not in latest or vt > latest[key][0]:
                latest[key] = (vt, folder)
    for (fam, sub), (vt, folder) in sorted(latest.items()):
        rules, seen = [], set()
        for r in by_folder[folder]:
            if r[2] and r[2] not in seen:
                seen.add(r[2])
                rules.append(r)
        if not rules:
            continue
        L += [f"### {fam} {'.'.join(map(str, vt))}, {sub or 'rules'} ({len(rules)} rules)", ""]
        L += [f"- {rid} [{flag}] {msg}" for rid, flag, msg in rules]
        L.append("")
    L += ["Note: 'SAT conformance for solutions' (solution_dlsat) has no fixed rules: it turns the uploaded SAT into Schematron (sat_to_sch_transformation.xsl) and checks the solution against it.", "",
          "---", "", NOTICE, ""]
    (out / "eira-validator.md").write_text("\n".join(L))
    return sum(len(by_folder[f]) for _, f in latest.values())


def readmes(out):
    items = [("gitb/README.md", "itb-gitb-readme", "ITB platform (gitb) repository README"),
             ("validator-resources-iop-assessments/README.md", "itb-iop-assessments-validator-readme", "Interoperability assessment report validator (Interoperable Europe Act) README"),
             ("sample-test-suites/README.md", "itb-sample-test-suites-readme", "ITB sample test suites README"),
             ("release-reports/README.md", "itb-release-reports-readme", "ITB release reports README")]
    n = 0
    for rel, name, title in items:
        f = REPOS / rel
        if not f.exists():
            continue
        L = ["---", f"title: {q(title)}", f"description: {q(title + ', from github.com/ISAITB, converted for search.')}",
             "type: reference", "class: kb:Document", "documentKind: reference", "project: iop", "tags: [itb, itb-repo]", "generated: true", "---", "",
             f"# {title}", "", clean(f.read_text()), "", "---", "", NOTICE, ""]
        (out / f"{name}.md").write_text("\n".join(L))
        n += 1
    return n


if __name__ == "__main__":
    out = Path(sys.argv[1])
    out.mkdir(parents=True, exist_ok=True)
    rows = docs(out)
    print("docs", {k: len(v) for k, v in rows.items()})
    print("validator rules", validator_rules(out))
    print("readmes", readmes(out))
    lines = []
    for s, label in SETS.items():
        lines += [f"### {label}", ""] + [f"- [[{p}]] {t}" for t, p in rows[s]] + [""]
    (HERE / "itb/docs-index.md.part").write_text("\n".join(lines))
