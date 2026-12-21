#!/usr/bin/env python3
"""Convert the EIRA release documentation in docs/<version>/ to markdown notes.

Usage: python3 docs.py <docs-dir> <kb-output-dir>
PDF via pdftotext, DOCX/HTML/RST via pandoc. One note per source file.
"""
import os
import re
import subprocess
import sys
from pathlib import Path

RA = os.environ.get("RA", "EIRA")
RA_TAG = os.environ.get("RA_TAG", "eira")
NOTICE = ("Documentation: Copyright (c) European Union. ISA Product licensed under "
          "the ISA Product License v1.4. Provided as is, without warranty.")
KIND = {"Overview": "overview", "ReleaseNotes": "release notes", "README": "repository README",
        "OnlineDocumentation": "online documentation (Joinup page)"}
NOTE = {("v2.1.0", "Overview.docx"): "Working copy from the old Trasys archive, not checked against the published PDF.",
        ("v1.1.1", "ReleaseNotes.docx"): "Word source of the v1.1.1 release notes (Trasys archive)."}


def to_text(f):
    if f.suffix == ".pdf":
        return subprocess.run(["pdftotext", "-enc", "UTF-8", str(f), "-"], capture_output=True, text=True).stdout
    fmt = {".docx": "docx", ".html": "html", ".md": "gfm"}.get(f.suffix)
    if f.name.endswith(".rst.txt"):
        fmt = "rst"
    return subprocess.run(["pandoc", "-f", fmt, "-t", "gfm", "--wrap=none", str(f)],
                          capture_output=True, text=True).stdout


def clean(t):
    t = t.replace("\f", "\n")
    t = t.replace("—", ", ").replace("–", "-")
    t = re.sub(r"<img[^>]*>", "", t)
    t = re.sub(r"!\[[^\]]*\]\([^)]*\)", "", t)
    return re.sub(r"\n{3,}", "\n\n", t).strip()


def main(src, out):
    src, out = Path(src), Path(out)
    out.mkdir(parents=True, exist_ok=True)
    for f in out.glob("*.md"):
        if f.name != "_index.md":
            f.unlink()
    rows = []
    for vdir in sorted(src.glob("v*"), key=lambda p: tuple(int(x) for x in p.name[1:].split("."))):
        v = vdir.name
        for f in sorted(p for p in vdir.rglob("*") if p.is_file()):
            if f.parent.name == "online-documentation":
                page = f.name.replace(".rst.txt", "")
                kind = f"online documentation: {page.replace('-', ' ')}"
                name = f"{v}-online-documentation-{page}"
            else:
                stem = f.stem
                kind = KIND.get(stem, stem)
                name = f"{v}-{stem.lower()}"
            text = clean(to_text(f))
            if not text:
                print("EMPTY", f)
                continue
            title = f"{RA} {v} {kind}"
            desc = f"Text of the {RA} {v} {kind}, converted from the release file {f.name} for search and comparison across {RA} versions."
            note = NOTE.get((v, f.name), "")
            body = ["---", f'title: "{title}"', f'description: "{desc}"', "type: reference", "class: kb:Document", "documentKind: reference",
                    "project: iop", f"tags: [{RA_TAG}, {RA_TAG}-docs, {RA_TAG}-{v.replace('.', '-')}]",
                    f'eira_version: "{v[1:]}"', f'source_file: "{f.relative_to(src)}"',
                    "generated: true", "---", "", f"# {title}", ""]
            if note:
                body += [f"Note: {note}", ""]
            body += [text, "", "---", "", NOTICE, ""]
            (out / f"{name}.md").write_text("\n".join(body))
            rows.append((v, kind, name, len(text)))
    idx = ["---", f'title: "{RA} documentation per version"',
           f'description: "Index of {RA} release documentation converted to markdown: release notes, overviews and online documentation, per {RA} version."',
           "type: reference", "class: kb:Document", "documentKind: reference", "project: iop", f"tags: [{RA_TAG}, {RA_TAG}-docs]", "generated: true", "---", "",
           f"# {RA} documentation per version", "",
           "Originals in `~/src/eira-catalog/docs/<version>/`. Regenerate with `python3 docs.py docs ~/knowledge-base/iop/EIRA/docs`.", "",
           "| Version | Document | Note |", "|---|---|---|"]
    idx += [f"| {v} | {k} | [[{n}]] |" for v, k, n, _ in rows]
    if RA == "EIRA":
        idx += ["", "Missing: v3.0.0 and v4.0.0 (only on legacy Joinup pages, rate-limited on 29 Nov 2026); overviews after v2.1.0 (replaced by online documentation). The v7.0.0 value proposition is in [[20260829_eira-c-value-proposition]].",
            ]
    idx += ["", "---", "", NOTICE, ""]
    (out / "_index.md").write_text("\n".join(idx))
    for r in rows:
        print(r[0], r[1], r[3])


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
