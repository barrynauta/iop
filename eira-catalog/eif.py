#!/usr/bin/env python3
"""EIF versions and the ongoing EIF review into the KB.

docs/v1-2004, v2-2010, v3-2017, v4-revision hold the source files; the
review folder also holds hys.json (Have Your Say initiative 18412) and
feedback.json (call-for-evidence feedback), feedback-att/ the attachments.

Usage: python3 eif.py <kb-out-dir>   (e.g. ~/knowledge-base/iop/EIF)
"""
import json
import re
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).parent / "eif"
NOTICE = "Source: European Commission (EUR-Lex / Publications Office, Interoperable Europe, Have Your Say). Downloaded 29 Nov 2026."
DOCS = [  # (file, note, title, version label, description)
    ("v1-2004/EIF-v1.0-IDABC-2004.pdf", "eif-v1-2004", "EIF 1.0 (2004): European Interoperability Framework for pan-European eGovernment Services", "1.0",
     "First EIF, published by IDABC in November 2004 for pan-European eGovernment services."),
    ("v2-2010/COM(2010)744-Annex2-EIF.pdf", "eif-v2-2010", "EIF 2.0 (2010): COM(2010) 744 Annex 2, European Interoperability Framework for European public services", "2.0",
     "Second EIF, Annex 2 of the 2010 Communication 'Towards interoperability for European public services'."),
    ("v2-2010/COM(2010)744-Annex1-EIS.pdf", "eis-2010", "European Interoperability Strategy (2010): COM(2010) 744 Annex 1", "2.0",
     "European Interoperability Strategy, Annex 1 of the 2010 Communication that also adopted EIF 2.0."),
    ("v3-2017/COM(2017)134-Annex2-EIF.pdf", "eif-v3-2017", "EIF 3.0 (2017): COM(2017) 134 Annex 2, the new European Interoperability Framework", "3.0",
     "Current EIF (2017): 12 underlying principles, 47 recommendations, interoperability layers and conceptual model."),
    ("v3-2017/COM(2017)134-Communication.pdf", "eif-v3-2017-communication", "COM(2017) 134: European Interoperability Framework, Implementation Strategy (Communication)", "3.0",
     "The 2017 Communication adopting the new EIF and its implementation strategy."),
    ("v3-2017/COM(2017)134-Annex1-ActionPlan.pdf", "eif-v3-2017-action-plan", "COM(2017) 134 Annex 1: Interoperability Action Plan", "3.0",
     "Interoperability Action Plan accompanying EIF 3.0 (2017)."),
    ("v3-2017/The-new-EIF-ISA2-presentation-2017.pdf", "eif-v3-2017-presentation", "The new EIF in a nutshell (ISA2 presentation, 2017)", "3.0",
     "ISA2 slide presentation introducing the new EIF of 2017."),
    ("v4-revision/EIF-review-call-for-evidence-Ares2026-6130856.pdf", "eif-review-call-for-evidence-2026", "EIF review: call for evidence (Ares(2026)6130856, June 2026)", "review",
     "Commission call for evidence for the review of the EIF: problem, objectives, timing (Communication planned Q2 2027)."),
    ("v4-revision/EIF-revision-public-consultation-questionnaire-public-administrations.pdf", "eif-review-consultation-questionnaire", "EIF revision: open public consultation questionnaire (public administrations)", "review",
     "Questionnaire of the open public consultation on the revision of the EIF, version for public administrations."),
]


def to_text(f):
    if f.suffix.lower() == ".pdf" or "PDF document" in subprocess.run(["file", str(f)], capture_output=True, text=True).stdout:
        return subprocess.run(["pdftotext", "-enc", "UTF-8", str(f), "-"], capture_output=True, text=True).stdout
    return subprocess.run(["pandoc", "-f", "docx", "-t", "gfm", "--wrap=none", str(f)], capture_output=True, text=True).stdout


def clean(t):
    t = t.replace("\f", "\n").replace("\u2014", ", ").replace("\u2013", "-")
    t = re.sub(r"<img[^>]*>", "", t)
    return re.sub(r"\n{3,}", "\n\n", t).strip()


def q(s):
    return '"' + str(s).replace('"', '\\"').replace("\n", " ") + '"'


def head(title, desc, tags, extra=()):
    return ["---", f"title: {q(title)}", f"description: {q(desc)}", "type: reference", "class: kb:Document", "documentKind: reference", "project: iop",
            f"tags: [{tags}]", *extra, "generated: true", "---", "", f"# {title}", ""]


def main(out):
    out = Path(out)
    (out / "review").mkdir(parents=True, exist_ok=True)
    rows = []
    for rel, name, title, ver, desc in DOCS:
        sub = out / ("review" if ver == "review" else "")
        L = head(title, desc, "eif, interoperability, eu-policy" + (", eif-review" if ver == "review" else f", eif-{ver.replace('.', '-')}"),
                 [f'eif_version: "{ver}"', f'source_file: "src/eira-catalog/eif/docs/{rel}"'])
        L += [clean(to_text(HERE / "docs" / rel)), "", "---", "", NOTICE, ""]
        (sub / f"{name}.md").write_text("\n".join(L))
        rows.append((ver, title, ("review/" if ver == "review" else "") + name))

    # feedback to the call for evidence
    fb = json.loads((HERE / "docs/v4-revision/feedback.json").read_text())["content"]
    att = {p.name.split("_", 1)[0]: p for p in (HERE / "feedback-att").iterdir()}
    L = head("EIF review: feedback to the call for evidence (June-July 2026)",
             f"All {len(fb)} responses to the call for evidence on the EIF review (17 Jun to 15 Jul 2026), with organisation, type, country, text and attached position papers.",
             "eif, eif-review, consultation, feedback")
    L += [f"{len(fb)} responses on Have Your Say (initiative 18412, publication 24719). Names of individual citizens are left out.", ""]
    for f in sorted(fb, key=lambda x: x["dateFeedback"]):
        who = f.get("organization") or "EU citizen"
        L += [f"## {who.strip()} ({f.get('userType', '').replace('_', ' ').lower()}, {f.get('country')}, {f['dateFeedback'][:10]})", "",
              clean(f.get("feedback") or "(no text, see attachment)"), ""]
        a = att.get(str(f["id"]))
        if a:
            L += [f"### Attachment: {a.name.split('_', 1)[1]}", "", clean(to_text(a)), ""]
    L += ["---", "", NOTICE, ""]
    (out / "review" / "eif-review-feedback-2026.md").write_text("\n".join(L))

    # status note
    hys = json.loads((HERE / "docs/v4-revision/hys.json").read_text())
    pubs = {p["type"]: p for p in hys["publications"]}
    cfe, com = pubs.get("CALL_FOR_EVIDENCE", {}), pubs.get("COMMUNIC", {})
    L = head("EIF review (next EIF): status and timeline",
             "Status of the review of the European Interoperability Framework as of 29 Nov 2026: consultations, call for evidence, feedback and the planned Commission Communication in Q2 2027.",
             "eif, eif-review, status")
    L += [f"Have Your Say initiative 18412, \"{hys['shortTitle']}\", lead DG {hys['dg']} (unit B.2 Interoperability and Digital Government), reference {hys['reference']}.", "",
          f"Summary (Commission): {hys['dossierSummary']}", "",
          "## Timeline", "",
          "- 2017: EIF 3.0 adopted with COM(2017) 134.",
          "- 2024: Interoperable Europe Act (Regulation (EU) 2024/903) mandates the revision of the EIF.",
          "- Sep 2025: 'Next Generation EIF' survey (EUSurvey NextGenerationEIFConsultation2025) by DG DIGIT with an informal expert group; target then: submit to the Interoperable Europe Board end 2025 / Q1 2026.",
          "- 21 May 2026: Living-in.EU webinar where DG DIGIT presented the draft new framework (no public draft found).",
          f"- {cfe.get('publishedDate', '')[:10]} to {cfe.get('endDate', '')[:10]}: call for evidence on Have Your Say, {len(fb)} responses: [[iop/EIF/review/eif-review-call-for-evidence-2026]], [[iop/EIF/review/eif-review-feedback-2026]].",
          f"- Planned: Commission Communication, {com.get('plannedStartDate', '')[:10]} to {com.get('plannedEndDate', '')[:10]} (Q2 2027), status {com.get('initiativeStatus')}.",
          "- 30 Nov 2026: SEMIC 2026 conference, Dublin (possible update).", "",
          "Not found: a public draft text, a consultation results summary, a Board decision. Check Have Your Say initiative 18412 and the Interoperable Europe Board pages again.", "",
          "Sources: https://ec.europa.eu/info/law/better-regulation/have-your-say/initiatives/18412-European-interoperability-framework-review_en ; https://interoperable-europe.ec.europa.eu/collection/community/news/next-generation-eif-survey ; https://living-in.eu/events/webinar-have-your-say-next-european-interoperability-framework ; https://ec.europa.eu/newsroom/informatics/newsletter-archives/77247", "",
          "---", "", NOTICE, ""]
    (out / "review" / "eif-review-status.md").write_text("\n".join(L))

    idx = head("European Interoperability Framework (EIF): all versions",
               "Index of all EIF versions (1.0 2004, 2.0 2010, 3.0 2017) and the ongoing review towards the next EIF (Commission Communication planned Q2 2027).",
               "eif, interoperability, eu-policy")
    idx += ["| Version | Document | Note |", "|---|---|---|"] + [f"| {v} | {t} | [[iop/EIF/{n}]] |" for v, t, n in rows]
    idx += ["| review | Feedback to the call for evidence (29 responses) | [[iop/EIF/review/eif-review-feedback-2026]] |",
            "| review | Status and timeline | [[iop/EIF/review/eif-review-status]] |", "",
            "Also: the EIF 3.0 brochure (same text as Annex 2) in [[eu/eif_brochure_final]]. Not included: the main text of COM(2010) 744 (EUR-Lex blocks scripted downloads).",
            "", "Refresh the review: rerun the Have Your Say API calls in ~/src/eira-catalog/README.md, then `python3 eif.py ~/knowledge-base/iop/EIF`.",
            "", "---", "", NOTICE, ""]
    (out / "index.md").write_text("\n".join(idx))
    print(len(rows), "docs,", len(fb), "feedback,", len(att), "attachments")


if __name__ == "__main__":
    main(sys.argv[1])
