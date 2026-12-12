#!/usr/bin/env python3
"""Download Sphinx sources of the ITB documentation sets (follows toctrees)."""
import re, subprocess, sys, time
from pathlib import Path
BASE = "https://www.itb.ec.europa.eu/docs/{s}/latest/_sources/{d}.rst.txt"
for s in ["itb-ta", "tdl", "guides", "services"]:
    out = Path("docs") / s
    todo, seen = ["index"], set()
    while todo:
        d = todo.pop(0)
        if d in seen:
            continue
        seen.add(d)
        r = subprocess.run(["curl", "-sS", "-f", BASE.format(s=s, d=d)], capture_output=True, text=True)
        if r.returncode:
            print("MISS", s, d); continue
        f = out / f"{d}.rst.txt"; f.parent.mkdir(parents=True, exist_ok=True); f.write_text(r.stdout)
        base = d.rsplit("/", 1)[0] + "/" if "/" in d else ""
        for block in re.findall(r"\.\. toctree::\n((?:[ \t]+.*\n|\n)+)", r.stdout):
            for line in block.splitlines():
                e = line.strip()
                if not e or e.startswith(":"):
                    continue
                e = re.sub(r".*<(.+)>$", r"\1", e)
                if e.startswith("http"):
                    continue
                e = e[1:] if e.startswith("/") else base + e
                todo.append(re.sub(r"\.rst$", "", e))
        time.sleep(0.2)
    print(s, len(seen))
