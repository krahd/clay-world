from pathlib import Path
from html import escape
p=Path(__file__).parent
lines=(p/'obra.txt').read_text().splitlines()
parts=[]
for line in lines[3:]:
    if not line.strip(): continue
    if line.startswith('* '): parts.append('<p class="direction">'+escape(line[2:])+'</p>'); continue
    name,utterance=line.split(': ',1)
    lang='en' if name=='DECLARANTE' or (name=='INTÉRPRETE' and last=='PRESIDENTA' and not utterance.startswith('Habla la intérprete.')) else 'es'
    parts.append(f'<div class="turn"><span class="who">{escape(name)}</span><p lang="{lang}">{escape(utterance)}</p></div>')
    last=name
html='''<!doctype html><html lang="es"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Disponible</title><style>
*{box-sizing:border-box}html{background:#f4f1e8;color:#24221e}body{margin:0;font-family:Georgia,'Times New Roman',serif}main{width:min(760px,100%);padding:clamp(24px,6vw,64px) clamp(20px,5vw,56px);margin:auto}header{margin-bottom:4rem}h1{font-size:clamp(42px,8vw,72px);letter-spacing:-.045em;font-weight:400;margin:0 0 .35em}header p,footer{font:13px system-ui;letter-spacing:.035em;color:#6a6257}.turn{display:grid;grid-template-columns:8.4rem 1fr;gap:16px;margin:.7rem 0;align-items:baseline;break-inside:avoid}.who{font:10px system-ui;letter-spacing:.055em;font-weight:600;color:#6a6257}.turn p{margin:0;font-size:19px;line-height:1.48}.direction{font-size:17px;font-style:italic;line-height:1.55;margin:2.1rem 0 2.1rem 9.4rem;color:#635b50}footer{border-top:1px solid #c8c1b1;margin-top:4rem;padding-top:1rem}@media(max-width:540px){header{margin-bottom:2.6rem}.turn{display:block;margin:1rem 0}.who{display:block;margin-bottom:.15rem}.turn p{font-size:18px}.direction{margin:2rem 0}}@media print{html{background:#fff}main{max-width:none;padding:0}.turn p{font-size:12pt}.direction{font-size:11pt}header{margin-bottom:1.5rem}footer{margin-top:2rem}}
</style></head><body><main><header><h1>Disponible</h1><p>Pieza para tres voces · 2026</p></header><article aria-label="Texto de la pieza">'''+ '\n'.join(parts)+'''</article><footer>Fin.</footer></main></body></html>'''
(p/'index.html').write_text(html)
