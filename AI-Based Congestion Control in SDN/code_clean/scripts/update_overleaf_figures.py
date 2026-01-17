
import os, glob
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
FIG = ROOT/'overleaf'/'figures'
CH = ROOT/'overleaf'/'chapters'/'16_experiments_setup.tex'
marker = "% AUTO-FIG-LIST"

files = sorted([p for p in FIG.glob("*.png")])
lines = [f"- {p.name}" for p in files]

text = CH.read_text(encoding='utf-8') if CH.exists() else ""
if marker not in text:
    text += "\n\n" + marker + "\n"
text = text.split(marker)[0] + marker + "\n" + "\n".join(lines) + "\n"
CH.write_text(text, encoding="utf-8")
print(f"Updated figure list in {CH}")
