#!/usr/bin/env python3
"""Make the recovered SAT and TES material (Trasys ISA archive) searchable.

Converts the final deliverable documents and summarises each SAT/TES model
(one note per model: elements by type with their documentation, relations).
Usage: python3 extras.py <raw-dir> <kb-out-dir>
"""
import re
import subprocess
import sys
import xml.etree.ElementTree as ET
from collections import defaultdict
from pathlib import Path

XSI = "{http://www.w3.org/2001/XMLSchema-instance}type"
NOTICE = "Source: ISA programme material (European Commission), recovered from the Trasys ISA archive on 29 Nov 2026. SATs were published under the ISA Product License."

DOCS = [  # (relative path, note name, title)
    ("SATs/EIRA_selected_solution_architecture_template.pdf", "sat-eira-selected-solution-architecture-template", "EIRA selected Solution Architecture Template"),
    ("SATs/eID/SC54-D02.02 – Implement up to 10 architectural solution templates in the Cartography tool - v1.00.docx", "sat-sc54-d02-02-implement-sats-in-cartool", "SC54 D02.02 Implement up to 10 SATs in the Cartography Tool"),
    ("SATs/eDelivery/release/1.0.0 Beta/SAT_eDelivery_v1_0_0_Beta.pdf", "sat-edelivery-v1-0-0-beta", "SAT eDelivery v1.0.0 Beta"),
    ("SATs/eDelivery/delivrable/1.0.1 Beta/SAT_eDelivery_v1_0_1_Beta_Release_Notes.docx", "sat-edelivery-v1-0-1-release-notes", "SAT eDelivery v1.0.1 Beta release notes"),
    ("SATs/eID/releases/1.0.1 Beta/SAT_eID_v1_0_0_Beta.pdf", "sat-eid-v1-0-0-beta", "SAT eID v1.0.0 Beta"),
    ("SATs/eID/releases/1.0.1 Beta/SAT_eID_v1_0_1_Beta_Release_Notes.pdf", "sat-eid-v1-0-1-release-notes", "SAT eID v1.0.1 Beta release notes"),
    ("SATs/eHI/SAT_eHI_v1_0_0_Beta.docx", "sat-ehi-v1-0-0-beta", "SAT eHealth Insurance (eHI) v1.0.0 Beta"),
    ("SATs/eHI/SAT_eHI_v1_0_1_Beta_Release_Notes.docx", "sat-ehi-v1-0-1-release-notes", "SAT eHI v1.0.1 Beta release notes"),
    ("SATs/Open Data/SAT_Open_Data_v1_0_0_Beta.docx", "sat-open-data-v1-0-0-beta", "SAT Open Data v1.0.0 Beta"),
    ("SATs/Open Data/SAT_Open_Data_v1_0_1_Beta_Release_Notes.docx", "sat-open-data-v1-0-1-release-notes", "SAT Open Data v1.0.1 Beta release notes"),
    ("SATs/eProcurement/SAT e-procurement v1.0.docx", "sat-eprocurement-v1-0", "SAT eProcurement v1.0"),
    ("tes/SC278_TES T2_Approach for IoP assessment criteria definition_v2.00.pptx", "tes-sc278-iop-assessment-criteria-approach", "TES: approach for interoperability assessment criteria (SC278 T2)"),
    ("tes/TES_questionnaire.docx", "tes-questionnaire", "TES questionnaire"),
    ("tes/Technical Annex I - TES 2016v8_BN.docx", "tes-technical-annex-2016", "TES Technical Annex I (2016)"),
    ("tes/ISA_Lot 2_Offer_TES_2017_v0.08.docx", "tes-offer-2017-draft", "TES offer 2017 (Trasys draft v0.08)"),
    ("EIRA Support Series/Interoperability/How_does_EIRA_support_interoperability_v1_1_0.docx", "support-how-eira-supports-interoperability-v1-1-0", "EIRA Support Series: How does EIRA support interoperability v1.1.0"),
    ("EIRA Support Series/Privacy and security/SC289-D02_03-How_does_EIRA_support_privacy_and_security_v1.0.0.docx", "support-how-eira-supports-privacy-security-v1-0-0", "EIRA Support Series: How does EIRA support privacy and security v1.0.0"),
    ("EIRA Support Series/SAT Design Guidelines/SAT_Design_guidelines.pdf", "support-sat-design-guidelines", "EIRA Support Series: SAT Design Guidelines"),
    ("EIRA Support Series/SAT Design Guidelines/SAT_Template.docx", "support-sat-template", "EIRA Support Series: SAT document template"),
    ("EIRA Support Series/Change_and_Configuration_Management/SC289-D02_01-D02_02-D02_08_-_EIRA_change_management_v1.1.0.docx", "support-eira-change-management-v1-1-0", "EIRA Support Series: EIRA change management v1.1.0"),
    ("EIRA Support Series/Change_and_Configuration_Management/SC54-D02 01-D02 03-D02 04 - EIRA and CarTool change management process and release roadmap_v0.16.docx", "support-eira-cartool-change-management-roadmap-v0-16", "EIRA and CarTool change management process and release roadmap v0.16"),
    ("EIRA Support Series/IT portfolio/SC278-D03_05-The_value_of_a_solution_cartography_in_IT_portfolio_management_v1_0_0.docx", "support-solution-cartography-it-portfolio-management-v1-0-0", "EIRA Support Series: The value of a solution cartography in IT portfolio management v1.0.0"),
    ("EIRA Support Series/TOGAF ADM IoP Cycle guided by the EIRA/SC442_D02_03_EIRA_and_architecture_frameworks.docx", "support-eira-and-architecture-frameworks", "EIRA and architecture frameworks (TOGAF ADM interoperability cycle, SC442 D02.03)"),
    ("MSs/BE/SC289-D05_01_BE_MemberState_Workshop.docx", "ms-workshop-be", "EIRA Member State workshop report: Belgium (Fedict)"),
    ("MSs/CZ/SC289-D05_01_CZ_MemberState_Workshop.docx", "ms-workshop-cz", "EIRA Member State workshop report: Czech Republic"),
    ("MSs/CZ/MSs workshop findings - CZ.pptx", "ms-workshop-cz-findings", "EIRA Member State workshop findings: Czech Republic"),
    ("MSs/DK/Introduction to and status for FDA.DOCX", "ms-dk-fda-introduction", "Denmark: introduction to and status of the FDA (common public-sector digital architecture)"),
    ("MSs/DK/EIRA workshop ISA2 & Digitaliseringsstyrelsen.pptx", "ms-workshop-dk", "EIRA workshop ISA2 and Digitaliseringsstyrelsen (Denmark)"),
    ("CoRA/Observations_on_the_CoRA_and_EIRA_alignment.pptx", "cora-eira-alignment-observations", "Observations on the CoRA and EIRA alignment"),
]
MODELS = [
    ("SATs/eDelivery/release/1.0.0 Beta/SAT_eDelivery_v1_0_0_Beta.archimate", "sat-model-edelivery", "SAT eDelivery v1.0.0 Beta model"),
    ("SATs/eID/releases/1.0.1 Beta/SAT_eID_v1_0_0_Beta.archimate", "sat-model-eid", "SAT eID v1.0.0 Beta model"),
    ("SATs/eHI/SAT eHI v1_0_0 Beta.archimate", "sat-model-ehi", "SAT eHI v1.0.0 Beta model"),
    ("SATs/Open Data/SAT Open Data v1_0_0 Beta.archimate", "sat-model-open-data", "SAT Open Data v1.0.0 Beta model"),
    ("SATs/eProcurement/SAT e-procurement v1.0.archimate", "sat-model-eprocurement", "SAT eProcurement v1.0 model"),
    ("SATs/eInvoicing/SAT eInvoicing v0_0_1.archimate", "sat-model-einvoicing", "SAT eInvoicing v0.0.1 model (draft)"),
    ("tes/cartoolplugin/eu.europa.ec.eira.cartool.test/resources/archimate/SATs/SAT_DK_ePrescription_v0.4.archimate", "sat-model-dk-eprescription", "SAT DK ePrescription v0.4 model (CarTool test data)"),
    ("tes/cartoolplugin/eu.europa.ec.eira.cartool.test/resources/archimate/TES/TES_NL - Common Intake.archimate", "tes-model-nl-common-intake", "TES NL Common Intake model (CarTool test data)"),
    ("EIRA Support Series/Interoperability/EIRA supports IOP.archimate", "support-model-eira-supports-iop", "EIRA Support Series model: EIRA supports interoperability"),
    ("EIRA Support Series/Privacy and security/EIRA vs privacy and security.archimate", "support-model-eira-privacy-security", "EIRA Support Series model: EIRA vs privacy and security"),
    ("MSs/BE/FedICT - Ecosystem.archimate", "ms-model-be-fedict-ecosystem", "Belgium: Fedict ecosystem model"),
    ("MSs/BE/Fedict IWF.archimate", "ms-model-be-fedict-iwf", "Belgium: Fedict IWF model"),
    ("MSs/CZ/CzechPOINT.archimate", "ms-model-cz-czechpoint", "Czech Republic: CzechPOINT model"),
    ("MSs/CZ/vize egov.archimate2_translated_EN.archimate", "ms-model-cz-egov-vision-en", "Czech Republic: eGov vision model (English translation)"),
    ("MSs/DK/FDA-Archi.archimate", "ms-model-dk-fda", "Denmark: FDA architecture model"),
    ("MSs/DK/Background information/DataSharingReferenceArchitecture_v_0_1_0.archimate", "ms-model-dk-data-sharing-ra", "Denmark: Data Sharing Reference Architecture v0.1.0 model"),
    ("MSs/ES/Carpeta Ciudadana.archimate", "ms-model-es-carpeta-ciudadana", "Spain: Carpeta Ciudadana model"),
    ("MSs/ES/M.I.C.C.archimate", "ms-model-es-micc", "Spain: M.I.C.C model"),
    ("MSs/PL/Polish EIRA Workshop.archimate", "ms-model-pl-workshop", "Poland: EIRA workshop model"),
    ("CoRA/CoRA.archimate", "cora-model", "CoRA model"),
]


def clean(t):
    t = t.replace("\f", "\n").replace("—", ", ").replace("–", "-")
    t = re.sub(r"<img[^>]*>", "", t)
    t = re.sub(r"!\[[^\]]*\]\([^)]*\)", "", t)
    return re.sub(r"\n{3,}", "\n\n", t).strip()


def to_text(f):
    if f.suffix == ".pdf":
        return subprocess.run(["pdftotext", "-enc", "UTF-8", str(f), "-"], capture_output=True, text=True).stdout
    return subprocess.run(["pandoc", "-f", f.suffix[1:], "-t", "gfm", "--wrap=none", str(f)],
                          capture_output=True, text=True).stdout


def head(title, desc, src, tags):
    return ["---", f'title: "{title}"', f'description: "{desc}"', "type: reference", "class: kb:Document", "documentKind: reference", "project: iop",
            f"tags: [{tags}]", f'source_file: "_raw/eira/trasys-isa/{src}"', "generated: true", "---", "",
            f"# {title}", ""]


def model_note(f):
    root = ET.parse(f).getroot()
    els, rels = {}, []
    for e in root.iter("element"):
        k = (e.get(XSI) or "").split(":")[-1]
        if k.endswith("Relationship"):
            rels.append((e.get("source"), e.get("target"), k.replace("Relationship", "")))
        elif k != "ArchimateDiagramModel":
            els[e.get("id")] = (k, (e.get("name") or "").strip(), re.sub(r"\s+", " ", e.findtext("documentation") or "").strip())
    views = [e.get("name") for e in root.iter("element") if (e.get(XSI) or "").endswith("DiagramModel")]
    by = defaultdict(list)
    for k, n, d in els.values():
        by[k].append((n, d))
    L = [f"Model name: {root.get('name')}. {len(els)} elements, {len(rels)} relations, {len(views)} views.", "",
         "## Views", ""] + [f"- {v}" for v in views] + [""]
    for k in sorted(by):
        L += [f"## {k} ({len(by[k])})", ""]
        for n, d in sorted(by[k]):
            L.append(f"- **{n}**" + (f": {d[:400]}" if d else ""))
        L.append("")
    L += ["## Relations", ""]
    L += sorted({f"- {els[s][1]} ({els[s][0]}) {k} {els[t][1]} ({els[t][0]})" for s, t, k in rels if s in els and t in els})
    return L, len(els)


def main(raw, out):
    raw, out = Path(raw), Path(out)
    out.mkdir(parents=True, exist_ok=True)
    rows = []
    for rel, name, title in DOCS:
        text = clean(to_text(raw / rel))
        tags = {"SATs": "eira, sat, solution-architecture-template", "tes": "tes, trans-european-solutions, eira", "MSs": "eira, member-state-workshop", "CoRA": "eira, cora"}.get(rel.split("/")[0], "eira, eira-support-series")
        L = head(title, f"Text of '{title}' from the ISA programme archive, converted for search; a Solution Architecture Template or TES document.", rel, tags)
        (out / f"{name}.md").write_text("\n".join(L + [text, "", "---", "", NOTICE, ""]))
        rows.append((title, name, len(text)))
    for rel, name, title in MODELS:
        body, n = model_note(raw / rel)
        tags = "tes, archimate, eira" if "TES" in title else ("eira, sat, sat-model, archimate" if rel.startswith("SATs") else "eira, archimate, " + {"MSs": "member-state-workshop", "CoRA": "cora"}.get(rel.split("/")[0], "eira-support-series"))
        L = head(title, f"Elements, views and relations of the ArchiMate model '{title}', from the ISA programme archive, for search and comparison with EIRA.", rel, tags)
        (out / f"{name}.md").write_text("\n".join(L + body + ["", "---", "", NOTICE, ""]))
        rows.append((title, name, n))
    idx = ["---", 'title: "Solution Architecture Templates (SATs) and TES material"',
           'description: "Index of recovered ISA material: EIRA Solution Architecture Templates (eID, eDelivery, eHI, Open Data, eProcurement, eInvoicing) and Trans-European Solutions documents and models."',
           "type: reference", "class: kb:Document", "documentKind: reference", "project: iop", "tags: [eira, sat, tes]", "generated: true", "---", "",
           "# Solution Architecture Templates (SATs) and TES material", "", "Also: the EIRA Support Series (interoperability, privacy and security, SAT design guidelines, change management, IT portfolio, TOGAF ADM), the Member State workshops (BE, CZ, DK, ES, LUX, PL) and the CoRA alignment.", "",
           "Recovered 29 Nov 2026 from the Trasys ISA archive (2015 to 2017). Originals, including kick-off decks, drafts, background information and the CarTool plugin sources, in `_raw/eira/trasys-isa/` (not indexed). Regenerate with `python3 ~/src/eira-catalog/extras.py ~/knowledge-base/_raw/eira/trasys-isa ~/knowledge-base/iop/EIRA/sats`.", "",
           "The SATs are old (EIRA v1.x era, ArchiMate 2.1); the TES offer and annex are Trasys commercial documents, keep them private.", ""]
    idx += [f"- [[{n}]] {t}" for t, n, _ in rows]
    (out / "_index.md").write_text("\n".join(idx + ["", "---", "", NOTICE, ""]))
    for r in rows:
        print(r)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
