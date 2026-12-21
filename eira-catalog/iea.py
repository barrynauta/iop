#!/usr/bin/env python3
"""Interoperable Europe Act (Regulation (EU) 2024/903) and its implementation into the KB.

Sources in iea/docs/: act.pdf (Publications Office, CELEX 32024R0903), the assessment
guidelines, the assessment tool manual, the Interoperable Europe Agenda, the first annual
report (COM(2025) 860 + SWD(2025) 975, via the Council register) and news/*.md.

Usage: python3 iea.py <kb-out-dir>   (e.g. ~/knowledge-base/iop/IEA)
"""
import re
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).parent / "iea/docs"
NOTICE = ("Source: Regulation (EU) 2024/903 (OJ L, 22.3.2024, ELI http://data.europa.eu/eli/reg/2024/903/oj) and "
          "Interoperable Europe (interoperable-europe.ec.europa.eu). Downloaded 29 Nov 2026. (c) European Union.")
DOCS = [  # (file, note, title, description)
    ("guidelines-iop-assessments-v1-dec2024.pdf", "guidelines-interoperability-assessments-v1-0",
     "Guidelines for interoperability assessments v1.0 (Board, 5 Dec 2024)",
     "Board guidelines on when an interoperability assessment under Article 3 is mandatory, how to carry it out and how to report."),
    ("assessment-tool-user-manual-2025.pdf", "interoperability-assessment-tool-user-manual",
     "Interoperability Assessment Tool: user manual (2025)",
     "User manual of the online tool on the Interoperable Europe Portal for drafting and publishing interoperability assessment reports."),
    ("interoperable-europe-agenda-dec2025.pdf", "interoperable-europe-agenda-2025",
     "Interoperable Europe Agenda 2026 (first Agenda, adopted by the Board 4 Dec 2025)",
     "First Interoperable Europe Agenda (the 2026 Agenda, first annual cycle) under Article 19: priorities, support measures and innovation actions for cross-border interoperability."),
    ("guidelines-sharing-solutions-extended.pdf", "guidelines-sharing-interoperability-solutions-extended",
     "Guidelines on the sharing of interoperability solutions, extended version (Board, 19 May 2026)",
     "Board guidelines under Article 4(7) on sharing and reuse of interoperability solutions (Articles 4 and 8): pathways, licensing, publishing on the portal, sharing on request."),
    ("guidelines-sharing-solutions-short.pdf", "guidelines-sharing-interoperability-solutions-short",
     "Guidelines on the sharing of interoperability solutions, short version (Board, 19 May 2026)",
     "Short version of the Board guidelines on sharing and reuse of interoperability solutions: the six pathways for applying Articles 4 and 8 of the Act."),
    ("council-st-16907-2025-init.pdf", "annual-report-interoperability-2025",
     "COM(2025) 860: first annual report on interoperability in the Union (15 Dec 2025)",
     "First Commission annual report on the implementation of the Interoperable Europe Act, from entry into force to July 2025."),
    ("council-st-16907-2025-add1.pdf", "annual-report-interoperability-2025-swd",
     "SWD(2025) 975: staff working document with the annual report on interoperability (Dec 2025)",
     "Commission staff working document accompanying the first annual report on interoperability in the Union."),
    ("sandbox-reg-2025-1420.pdf", "implementing-regulation-2025-1420-sandboxes",
     "Implementing Regulation (EU) 2025/1420: interoperability regulatory sandboxes (17 Jul 2025)",
     "Commission rules for the establishment and operation of interoperability regulatory sandboxes under Articles 11 and 12 of the Interoperable Europe Act."),
    ("news/two-years-interoperable-europe-act.md", "news-two-years-interoperable-europe-act",
     "Two years on, the Interoperable Europe Act moves from law to delivery (13 Apr 2026)",
     "Interoperable Europe news item reviewing the second year of the Act: Community, Board, sandboxes, Agenda, labels, assessments toolbox."),
    ("news/interoperability-assessments-are-now-mandatory.md", "news-interoperability-assessments-mandatory",
     "Interoperability assessments are now mandatory (Jan 2025)",
     "Interoperable Europe news item: interoperability assessments mandatory from 12 January 2025."),
]


def q(s):
    return '"' + str(s).replace('"', '\\"').replace("\n", " ") + '"'


def clean(t):
    t = t.replace("\f", "\n").replace("\u2014", ", ").replace("\u2013", "-")
    t = re.sub(r"^\s*(\d+/26|EN|OJ L, 22\.3\.2024|ELI: http://data\.europa\.eu/eli/reg/2024/903/oj)\s*$", "", t, flags=re.M)
    return re.sub(r"\n{3,}", "\n\n", t).strip()


def head(title, desc, tags, extra=()):
    return ["---", f"title: {q(title)}", f"description: {q(desc)}", "type: reference", "class: kb:Document", "documentKind: reference", "project: iop",
            f"tags: [{tags}]", *extra, "generated: true", "---", "", f"# {title}", ""]


def act(out):
    txt = subprocess.run(["pdftotext", "-enc", "UTF-8", str(HERE / "act.pdf"), "-"], capture_output=True, text=True).stdout
    body_start = txt.index("HAVE ADOPTED THIS REGULATION")
    recitals, body = txt[:body_start], txt[body_start:]
    annex_at = body.index("\nANNEX\n")
    body, annex = body[:annex_at], body[annex_at:]
    d = out / "act"
    d.mkdir(parents=True, exist_ok=True)
    for f in d.glob("*.md"):
        f.unlink()
    rows, chapter = [], ""
    parts = re.split(r"\n(Article \d+)\n", body)
    pre = parts[0]
    for i in range(1, len(parts), 2):
        num = int(parts[i].split()[1])
        text = parts[i + 1]
        # chapter headings sit at the end of the previous article's text
        chap = re.findall(r"\nChapter (\d+)\n(.+)\n", "\n" + (parts[i - 1] if i > 1 else pre))
        if chap:
            chapter = f"Chapter {chap[-1][0]}: {chap[-1][1].strip()}"
        text = re.sub(r"\nChapter \d+\n.+\n?\s*$", "\n", text)
        lines = text.strip().split("\n")
        atitle = lines[0].strip()
        title = f"Interoperable Europe Act, Article {num}: {atitle}"
        L = head(title, f"Article {num} ({atitle}) of Regulation (EU) 2024/903, the Interoperable Europe Act; {chapter}.",
                 "iea, interoperable-europe-act, eu-law, interoperability", [f"article: {num}", q(chapter).join(["chapter: ", ""])])
        L += [f"{chapter}. Regulation (EU) 2024/903 of 13 March 2024.", "", clean("\n".join(lines[1:])), "", "---", "", NOTICE, ""]
        name = f"article-{num:02d}"
        (d / f"{name}.md").write_text("\n".join(L))
        rows.append((num, atitle, chapter, f"iop/IEA/act/{name}"))
    L = head("Interoperable Europe Act: recitals (1) to (57)",
             "The 57 recitals of Regulation (EU) 2024/903, explaining the purpose and intent of each provision of the Interoperable Europe Act.",
             "iea, interoperable-europe-act, eu-law, recitals")
    L += [clean(recitals), "", "---", "", NOTICE, ""]
    (d / "recitals.md").write_text("\n".join(L))
    L = head("Interoperable Europe Act, Annex: common checklist for interoperability assessment reports",
             "Annex of Regulation (EU) 2024/903: items every interoperability assessment report under Article 3(2) must include.",
             "iea, interoperable-europe-act, interoperability-assessment, checklist")
    L += [clean(annex.replace("\nANNEX\n", "", 1)), "", "---", "", NOTICE, ""]
    (d / "annex-assessment-checklist.md").write_text("\n".join(L))
    return rows


def docs(out):
    d = out / "docs"
    d.mkdir(parents=True, exist_ok=True)
    rows = []
    for rel, name, title, desc in DOCS:
        f = HERE / rel
        text = f.read_text() if f.suffix == ".md" else subprocess.run(
            ["pdftotext", "-enc", "UTF-8", str(f), "-"], capture_output=True, text=True).stdout
        L = head(title, desc, "iea, interoperable-europe-act, iea-docs", [f'source_file: "src/eira-catalog/iea/docs/{rel}"'])
        L += [clean(text), "", "---", "", NOTICE, ""]
        (d / f"{name}.md").write_text("\n".join(L))
        rows.append((title, f"iop/IEA/docs/{name}"))
    return rows


if __name__ == "__main__":
    out = Path(sys.argv[1])
    arts = act(out)
    dr = docs(out)
    print(len(arts), "articles,", len(dr), "docs")
    lines = [f"| {n} | {t} | {c} | [[{p}]] |" for n, t, c, p in arts]
    (HERE.parent / "articles-index.md.part").write_text("\n".join(lines) + "\n\n" + "\n".join(f"- [[{p}]] {t}" for t, p in dr) + "\n")
