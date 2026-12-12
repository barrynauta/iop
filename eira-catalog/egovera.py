#!/usr/bin/env python3
"""Build the eGovERA catalogues, histories and docs (all four reference architectures)."""
import os
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).parent
PY = str(HERE / ".venv/bin/python")
K = Path.home() / "knowledge-base/iop/eGovERA"
ELIS = str(HERE / "repos/camss/ELIS/doc/ELIS_Catalogue_7.1.0.xlsx")
RAS = [("ba", "eGovERA Business Agnostic", "egovera-ba"), ("health", "eGovERA Health", "egovera-health"),
       ("tax", "eGovERA Tax", "egovera-tax"), ("customs", "eGovERA Customs", "egovera-customs")]


def vkey(p):
    return tuple(int(x) for x in p.stem.split("_v")[-1].split("."))


for r, name, tag in RAS:
    models = sorted((HERE / "egovera/models" / r).glob("*.archimate"), key=vkey)
    bases = [f"{HERE / 'model/EIRA_v7.0.0.archimate'}|iop/EIRA/model-catalog/elements"]
    if r != "ba":
        bases.append(f"{HERE / 'egovera/models/ba/eGovERA-BA_v7.0.0.archimate'}|iop/eGovERA/ba/model-catalog/elements")
    env = dict(os.environ, RA=name, RA_TAG=tag, RA_HISTORY=f"iop/eGovERA/{r}/history/_index", ELIS_XLSX=ELIS,
               BASES=";".join(bases))
    lin = []
    if len(models) > 1:
        lj = HERE / "egovera/models" / f"{r}.lineage.json"
        subprocess.run([PY, str(HERE / "diff.py"), str(models[0].parent), str(K / r / "history")],
                       env=dict(env, LINEAGE=str(lj)), check=True, stdout=subprocess.DEVNULL)
        lin = [str(lj)]
    subprocess.run([PY, str(HERE / "generate.py"), str(models[-1]), str(K / r / "model-catalog")] + lin, env=env, check=True)
    subprocess.run([PY, str(HERE / "docs.py"), str(HERE / "egovera/docs" / r), str(K / r / "docs")], env=env,
                   check=True, stdout=subprocess.DEVNULL)
    n = sum(1 for f in (K / r / "model-catalog/elements").glob("*.md") if "## Interoperability specifications" in f.read_text())
    print(f"  {name}: {len(models)} versions, ELIS sections in {n} notes")
