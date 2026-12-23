# iop

[![License](https://img.shields.io/github/license/barrynauta/iop)](LICENSE) ![Python](https://img.shields.io/badge/Python-3-3776AB?logo=python&logoColor=white)

Barry's own tooling for the European interoperability landscape (EIRA, eGovERA, CAMSS, EIF, ITB, Interoperable Europe Act).

- `eira-catalog/`: scripts that turn the EIRA models and related sources into knowledge base notes (catalogue, version history, CAMSS, EIF, ITB, IEA), and `eira_mcp.py`, a local, read-only MCP server that gives an AI client the official EIRA model (search, get by PURI, views, version comparison). See `eira-catalog/README.md`.

Only own code and the version-history files (`lineage.json`, element ids and change labels, no EIRA text) are tracked. The EIRA models and other downloaded third-party material (repository clones, release zips, PDFs, crawled pages) are not in this repository.

## Getting the EIRA models

The scripts and the MCP server read `eira-catalog/model/EIRA_v<version>.archimate`. Download the EIRA releases from Interoperable Europe (https://interoperable-europe.ec.europa.eu/collection/european-interoperability-reference-architecture-eira) and put the Archi model of each release in that folder, named for example `EIRA_v7.0.0.archimate`.

EIRA is Copyright (c) European Union, licensed under the ISA Product License v1.4 (https://interoperable-europe.ec.europa.eu/licence/isa-product-license-v14), which is not an open source licence: read it before you use the models. The models are left out of this repository for that reason.

## Licence and affiliation

The code in this repository is released under the MIT License (see `LICENSE`). That covers the code only, not EIRA or any other content it reads. The repository is not affiliated with or endorsed by the European Commission.
