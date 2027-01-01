import json, html, base64
from pathlib import Path
p=Path(__file__).resolve().parent
s=json.loads((p/'poem.json').read_text())
e=html.escape
# A3 portrait, opposite short edges. 1 SVG unit = 1 mm.
parts=['<svg xmlns="http://www.w3.org/2000/svg" width="297mm" height="420mm" viewBox="0 0 297 420" role="img" aria-labelledby="name"><title id="name">Aguas separadas</title>','<rect width="297" height="420" fill="#f7f5ef"/>']
for i,lines in enumerate(s['voices']):
    tr='translate(297 420) rotate(180)' if i==0 else 'translate(0 0)'
    parts.append(f'<g transform="{tr}" fill="#21211e" font-family="Georgia, Times New Roman, serif" font-size="5.2">')
    # Both start from their reader's left; different baseline and lateral placement.
    x,y=(36,45) if i==0 else (57,37)
    for line in lines:
        if line: parts.append(f'<text x="{x}" y="{y:.1f}">{e(line)}</text>')
        y+=8.2 if line else 5.0
    parts.append('</g>')
parts.append('</svg>')
svg='\n'.join(parts)+'\n'
(p/'print.svg').write_text(svg)
linear=''.join('<section aria-label="'+label+'"><p>'+'<br>\n'.join(e(t) for t in lines)+'</p></section>' for label,lines in zip(['En el barco','En la orilla'],s['voices']))
page='''<!doctype html><html lang="es"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>Aguas separadas</title><style>
*{box-sizing:border-box}html{background:#d4d2ca;color:#262621}body{margin:0;font-family:system-ui,sans-serif}main{max-width:740px;margin:auto;padding:16px 12px 36px}header{display:flex;align-items:center;justify-content:space-between;flex-wrap:wrap;gap:12px;margin-bottom:12px}h1{font-weight:400;font-size:18px;margin:0}button,a,summary{font:inherit;color:inherit;font-size:13px}button{background:transparent;border:1px solid #88877e;padding:10px 14px;min-height:44px;cursor:pointer}button:focus-visible,a:focus-visible,summary:focus-visible{outline:2px solid #222;outline-offset:4px}figure{margin:0;max-width:650px;margin-inline:auto;background:#f7f5ef}figure svg{display:block;width:100%;height:auto}figure.turned svg{transform:rotate(180deg)}footer{font-size:12px;line-height:1.5;margin-top:16px}details{border-top:1px solid #96948a;margin-top:22px;padding-top:10px}summary{cursor:pointer;min-height:44px;padding-top:8px}.reading{font-family:Georgia,'Times New Roman',serif;font-size:clamp(19px,4vw,24px);line-height:1.55;background:#f7f5ef;padding:24px}.reading section+section{margin-top:60px}.reading p{margin:0}@page{size:A3 portrait;margin:0}@media print{html,body,main{margin:0;padding:0;max-width:none;background:white}header,footer,details{display:none}figure{width:297mm;height:420mm;max-width:none}figure.turned svg{transform:none}figure svg{width:297mm;height:420mm}}
</style></head><body><main><header><h1>Aguas separadas</h1><button id="turn" aria-pressed="false">Girar la hoja</button></header><figure id="sheet" aria-label="Poema impreso en dos orientaciones opuestas">__SVG__</figure><footer>Una hoja, dos posiciones de lectura. <a href="__PRINT__" download="aguas-separadas.svg">Hoja A3 (SVG)</a></footer><details><summary>Lectura lineal</summary><div class="reading">__LINEAR__</div></details></main><script>const b=document.getElementById('turn'),f=document.getElementById('sheet');b.addEventListener('click',()=>{const on=f.classList.toggle('turned');b.setAttribute('aria-pressed',String(on))})</script></body></html>'''
(p/'index.html').write_text(page.replace('__SVG__',svg).replace('__LINEAR__',linear).replace('__PRINT__','data:image/svg+xml;base64,'+base64.b64encode(svg.encode()).decode()))

# Accepted near-reading edition (Laboratory control; Artist 30 Dec).
s=(p/"index.html").read_text()
s=s.replace('</style>', '''
#near[hidden]{display:none}#near{background:#f7f5ef;color:#21211e;padding:clamp(15px,5vw,44px);min-height:240px;font-family:Georgia,'Times New Roman',serif;font-size:clamp(19px,5.5vw,20px);line-height:1.55}#near p{margin:0}#sheet[hidden]{display:none}@media print{#near,#near-toggle{display:none!important}#sheet[hidden]{display:block!important}}
</style>''')
s=s.replace('</header>', '<button id="near-toggle" aria-pressed="false">Acercar el extremo</button></header>')
s=s.replace('</figure><footer>', '</figure><section id="near" aria-label="Extremo de lectura" hidden><p></p></section><footer>')
s=s.replace('</script>', '''
const near=document.querySelector('#near'),toggle=document.querySelector('#near-toggle');
function updateNear(){const turned=f.classList.contains('turned');const p=document.querySelectorAll('.reading p')[turned?0:1];near.querySelector('p').innerHTML=p.innerHTML;}
toggle.addEventListener('click',()=>{const active=near.hidden;near.hidden=!active;f.hidden=active;toggle.setAttribute('aria-pressed',String(active));toggle.textContent=active?'Ver la hoja entera':'Acercar el extremo';updateNear()});b.addEventListener('click',updateNear);
</script>''')
(p/"index.html").write_text(s)
