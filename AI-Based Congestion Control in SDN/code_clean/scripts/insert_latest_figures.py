import os, glob
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
fig_dir = ROOT / 'overleaf' / 'figures'
chapter = ROOT / 'overleaf' / 'chapters' / '15_observability.tex'

def latest(pattern):
    files = sorted(glob.glob(str(fig_dir / pattern)))
    return files[-1] if files else ''

dash = latest('grafana_dashboard_*.png')
util = latest('grafana_util_*.png')
queue = latest('grafana_queue_*.png')
pred = latest('grafana_predictions_*.png')

inserts = []
for label, path in [('Dashboard', dash), ('Utilization', util), ('Queue', queue), ('Predictions', pred)]:
    if not path:
        continue
    rel = os.path.relpath(path, start=ROOT / 'overleaf')
    block = '\n'
    block += '\\begin{figure}[h]\n'
    block += '  \\centering\n'
    block += '  \\includegraphics[width=\\linewidth]{' + rel.replace('\\\\','/').replace('\\','/') + '}\n'
    block += '  \\caption{Automated Grafana Snapshot: ' + label + '.}\n'
    block += '\\end{figure}\n'
    inserts.append(block)

if inserts:
    text = chapter.read_text(encoding='utf-8') if chapter.exists() else ''
    marker = '% AUTO-FIGURES-INSERT-HERE'
    if marker not in text:
        text += '\n\n' + marker + '\n'
    text = text.split(marker)[0] + marker + '\n' + '\n'.join(inserts) + '\n'
    chapter.write_text(text, encoding='utf-8')
    print('Inserted figures into', chapter)
else:
    print('No figures found to insert.')
