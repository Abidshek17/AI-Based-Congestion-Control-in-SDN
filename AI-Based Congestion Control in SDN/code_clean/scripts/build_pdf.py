
import os, subprocess, shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
tex_main = ROOT/'overleaf'/'main.tex'
build_dir = ROOT/'overleaf'/'build'
build_dir.mkdir(parents=True, exist_ok=True)

def run(cmd):
    print("+", " ".join(cmd))
    return subprocess.run(cmd, cwd=tex_main.parent)

def compile_tex():
    # Prefer latexmk if available
    for tool in [['latexmk','-pdf','-interaction=nonstopmode','-halt-on-error','main.tex'],
                 ['pdflatex','-interaction=nonstopmode','main.tex'],
                 ['xelatex','-interaction=nonstopmode','main.tex']]:
        try:
            r = run(tool)
            if r.returncode == 0:
                break
        except FileNotFoundError:
            continue
    # move PDF if created
    out_pdf = tex_main.parent/'main.pdf'
    if out_pdf.exists():
        shutil.copy2(out_pdf, build_dir/'AI_Congestion_Report.pdf')
        print('✅ PDF saved to', build_dir/'AI_Congestion_Report.pdf')
    else:
        print('⚠️ PDF not generated. Ensure LaTeX tools are installed.')

if __name__=='__main__':
    compile_tex()
