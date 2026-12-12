# eira-catalog

Projects an EIRA `.archimate` model into markdown notes for qmd: one note per building block (definition, EIRA properties, saliency, example, views, relations) and one per view.

    python3 generate.py model/EIRA_v7.0.0.archimate ~/knowledge-base/iop/EIRA/model-catalog
    qmd update && qmd embed

The model is under the ISA Product License v1.4 (internal, non-commercial use within the EU). Every note keeps the required copyright and no-warranty notice. Do not publish the generated notes. See `~/knowledge-base/iop/EIRA/licence.md`.

New EIRA release: drop the new `.archimate` in `model/`, re-run, then qmd update and embed.

## EIRA look-up server (MCP, local)

`eira_mcp.py` gives an AI client the official EIRA model instead of what it half remembers. Read-only, local, no network, no AI model inside. It reads `model/EIRA_v*.archimate` (1.0.0 to 7.0.0, not in this repository: see the top-level README) and `lineage.json` on first use. Step 1 of the idea in `iop/EIRA/ideas.md` ("An MCP server for EIRA, local first").

Tools: `eira_search` (name, synonym, definition words), `eira_get` (one block by name or PURI: definition, example, view, viewpoint, EIF layer, saliency, relations, diagrams, history), `eira_view` (blocks of a view, or all view names), `eira_compare` (one block, one view or the whole model between two versions; counts match `diff.py`), `eira_versions`.

    claude mcp add --scope user eira -- uv run -q --script ~/src/eira-catalog/eira_mcp.py   # registered 12 Dec 2026
    uv run --script eira_mcp.py --selftest                                                  # without a client

Needs `uv` (it installs the `mcp` library itself; works with mcp 1.x and 2.x). First test, 12 Dec 2026, Sonnet, three questions: 3 of 3 right with PURIs with the server, 0 of 3 right without.

## Version history

`model/` holds all 13 release models (v1.0.0 to v7.0.0; sources: old Trasys archive, ~/src, Interoperable Europe downloads on 29 Nov 2026).

    python3 diff.py model ~/knowledge-base/iop/EIRA/history     # changelogs + lineage.json
    python3 generate.py model/EIRA_v7.0.0.archimate ~/knowledge-base/iop/EIRA/model-catalog lineage.json

Matching between versions: Archi id, then PURI, then type + name, then unique name. A rename plus a type change shows as one removal and one addition (for example Logging Component in 6.1 vs Observability in 7.0).

## Documentation

`docs/<version>/` holds the release documentation (overviews, release notes, v7 online documentation sources from cartool-ec.github.io/online-documentation).

    python3 docs.py docs ~/knowledge-base/iop/EIRA/docs

Missing: v3.0.0 and v4.0.0 documents (legacy Joinup pages, rate-limited).

## SATs and TES

Recovered from the Trasys ISA archive to `~/knowledge-base/_raw/eira/trasys-isa/` (29 Nov 2026).

    python3 extras.py ~/knowledge-base/_raw/eira/trasys-isa ~/knowledge-base/iop/EIRA/sats

## eGovERA

Repos cloned from code.europa.eu/eira into `repos/` (egovera-ba, -health, -tax, -custom, eira). Models per architecture and version in `egovera/models/<ra>/`, release notes in `egovera/docs/<ra>/<version>/`.

    .venv/bin/python egovera.py

Builds `~/knowledge-base/iop/eGovERA/<ra>/{model-catalog,history,docs}`. Building blocks shared with EIRA (and, for the domains, with BA) get no own note: env `BASES` in generate.py links them to the base note.

## CAMSS

Repos cloned from github.com/isa-camss into `repos/camss/`. Training material in `camss-docs/`.

    .venv/bin/python camss.py ~/knowledge-base/iop/CAMSS

ELIS goes into the building-block notes: generate.py with env `ELIS_XLSX=repos/camss/ELIS/doc/ELIS_Catalogue_7.1.0.xlsx` (use .venv/bin/python, it needs openpyxl).

Refresh: `git -C repos/<repo> pull` for each repo, then rerun the scripts and `qmd update && qmd embed`.

## EIF

Source files in `eif/docs/<version>/` (v1-2004, v2-2010, v3-2017, v4-revision). EUR-Lex blocks scripts; the Publications Office works: `curl -L -H "Accept: application/pdf" http://publications.europa.eu/resource/cellar/<cellar-id>/DOC_n`.

Review refresh (Have Your Say initiative 18412):

    curl -sS -A "Mozilla/5.0" -o eif/docs/v4-revision/hys.json https://ec.europa.eu/info/law/better-regulation/brpapi/groupInitiatives/18412
    curl -sS -A "Mozilla/5.0" -H "Accept: application/json" -o eif/docs/v4-revision/feedback.json "https://ec.europa.eu/info/law/better-regulation/api/allFeedback?publicationId=24719&size=100"
    python3 eif.py ~/knowledge-base/iop/EIF

## ITB

Docs: `python3 itb/crawl.py` (run inside `itb/`) fetches the Sphinx sources of itb-ta, tdl, guides and services from www.itb.ec.europa.eu/docs. Repos in `repos/itb` (github.com/ISAITB).

    python3 itb.py ~/knowledge-base/iop/ITB

## Interoperable Europe Act (iop/IEA)

Sources in `iea/docs/`: `act.pdf` from `curl -L -H "Accept: application/pdf" -H "Accept-Language: eng" http://publications.europa.eu/resource/celex/32024R0903`; the assessment guidelines, tool manual and Agenda PDFs from interoperable-europe.ec.europa.eu (rate-limited, pause between calls); COM(2025) 860 and SWD(2025) 975 via the Council register (ST-16907-2025-INIT / ADD-1); news pages converted with pandoc into `iea/docs/news/*.md`. Then `python3 iea.py ~/knowledge-base/iop/IEA`. Index and status notes in iop/IEA are hand-written (status.md, index.md: rerun the snippet or edit by hand).
