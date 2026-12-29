from pathlib import Path
from html import escape
import sys
root=Path(__file__).resolve().parent
lines=(root/'score.txt').read_text(encoding='utf-8').strip().splitlines()
parts=[]
for line in lines:
    if not line.strip(): continue
    if line.startswith(('BEATRIZ: ','LIDIA: ')):
        role, speech=line.split(': ',1)
        parts.append(f'<p class="speech"><span class="role {role.lower()}">{role.title()}</span><span>{escape(speech)}</span></p>')
    else:
        parts.append(f'<p class="direction">{escape(line)}</p>')
html='''<!doctype html><html lang="es"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><meta name="color-scheme" content="light dark"><title>La suplente</title><style>
:root{color-scheme:light dark;--paper:#f1ede3;--ink:#26241e;--muted:#625b50;--rule:#b9ad9c;--accent:#943c2c}*{box-sizing:border-box}body{background:var(--paper);color:var(--ink);margin:0;font-family:Georgia,'Times New Roman',serif;font-size:clamp(1.05rem,1.1vw + .75rem,1.25rem);line-height:1.55}main{width:min(100% - 2.5rem,42rem);margin:0 auto;padding:4.5rem 0 6rem}header{border-top:1px solid var(--rule);padding:2rem 0 2.5rem;margin-bottom:1.5rem;border-bottom:1px solid var(--rule)}h1{font-weight:400;line-height:1.06;font-size:clamp(2.9rem,8vw,5rem);letter-spacing:-.055em;margin:0 0 .5rem}.subtitle{color:var(--muted);font-size:.82em;letter-spacing:.06em;font-style:italic}.speech{display:grid;grid-template-columns:5.2rem minmax(0,1fr);gap:.65rem;margin:.5em 0}.role{font:600 .66em/1.65 system-ui,sans-serif;text-transform:uppercase;letter-spacing:.075em;padding-top:.24em;color:var(--muted)}.role.beatriz{color:var(--accent)}.direction{font-size:.91em;font-style:italic;color:var(--muted);margin:1.45em 0 1.45em 5.85rem}.direction:first-child{margin-left:0;margin-bottom:2.5em}.direction:last-child{margin-top:3em}.end{border-top:1px solid var(--rule);margin-top:3rem;padding-top:1rem;color:var(--muted);font: .68em system-ui,sans-serif;letter-spacing:.1em}@media(max-width:460px){main{width:calc(100% - 2rem);padding-top:2rem}.speech{grid-template-columns:4.3rem minmax(0,1fr);gap:.45rem}.direction{margin-left:4.75rem}}@media(prefers-color-scheme:dark){:root{--paper:#211f1a;--ink:#e8e0d0;--muted:#b9b0a1;--rule:#5f5547;--accent:#e29b83}}@media print{body{background:#fff;color:#000;font-size:11pt}main{width:100%;padding:0}header{padding:1rem 0}.speech,.direction{break-inside:avoid}.role,.direction,.subtitle,.end{color:#333}}
</style></head><body><main><header><h1>La suplente</h1><div class="subtitle">Pieza en un acto, para dos intérpretes</div></header><article aria-label="Texto de la obra">'''+ '\n'.join(parts)+'''</article><footer class="end">FIN</footer></main></body></html>'''
Path(sys.argv[1]).write_text(html,encoding='utf-8')
