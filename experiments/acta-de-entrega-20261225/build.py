#!/usr/bin/env python3
"""Build Acta de entrega, two-sheet text work; Python 3.10+ stdlib."""
from pathlib import Path
from html import escape
import sys, json

# Each phrase is a literal contiguous span in a fictional handover record.
ROWS = [
 ('La persona que recibe firma al pie de las dos copias.', 'La persona'),
 ('El manojo que entrega el inquilino consta de tres llaves.', 'que entrega'),
 ('En el marco queda un tornillo que no ha podido retirarse.', 'queda'),
 ('El sobre con el mando se entrega en la mano del encargado.', 'en la mano'),
 ('Se toma nota de la lectura del contador de agua.', 'de la'),
 ('Cada persona se lleva una copia de la presente acta.', 'persona'),
 ('El ejemplar que recibe el propietario incluye el inventario.', 'que recibe'),
]
W,H=297,210
X,Y,STEP,PITCH=24,55,19,3.85
FONT='font-family="DejaVu Sans Mono, Liberation Mono, Courier New, monospace" font-size="5.5"'

def sheet(body, label, id_):
 return f'<svg xmlns="http://www.w3.org/2000/svg" id="{id_}" role="img" aria-label="{escape(label)}" width="297mm" height="210mm" viewBox="0 0 297 210">{body}</svg>'

def line(s,x,y,size=3.5,extra=''):
 return f'<text x="{x}" y="{y}" font-family="DejaVu Sans Mono, Liberation Mono, Courier New, monospace" font-size="{size}" fill="#252421" {extra}>{escape(s)}</text>'

# Fixed cell centres ensure the mask is registered even if font fallback changes.
rects=[]; record=['<rect width="297" height="210" fill="#fff"/>',line('ACTA DE ENTREGA',X,27,5.8),line('INMUEBLE',X,34,2.8),'<path d="M24 38H273" stroke="#777" stroke-width=".24"/>']
for i,(s,phrase) in enumerate(ROWS):
 y=Y+i*STEP
 start=s.index(phrase)
 assert s.count(phrase)==1
 assert (start==0 or s[start-1]==" ") and (start+len(phrase)==len(s) or s[start+len(phrase)]==" ")
 rects.append((X+start*PITCH-3.4,y-6.4,(len(phrase)-1)*PITCH+6.8,9.4))
 for j,ch in enumerate(s):
  if ch!=' ':
   record.append(f'<text x="{X+j*PITCH:.3f}" y="{y}" text-anchor="middle" {FONT} fill="#252421">{escape(ch)}</text>')
record += ['<path d="M24 192H100 M194 192H273" stroke="#777" stroke-width=".25"/>',line('ENTREGA',24,197,2.8),line('RECIBE',194,197,2.8)]
record_body=''.join(record)
# Registration crosses are safely inside margins; match on both printed sheets.
marks=''.join(f'<path d="M{x-2} {y}h4 M{x} {y-2}v4" stroke="#999" stroke-width=".22"/>' for x,y in [(12,12),(285,12),(12,198),(285,198)])
base=sheet(record_body+marks,'Acta de entrega: texto completo','acta')
mask_print=sheet('<rect width="297" height="210" fill="#fff"/>'+marks+''.join(f'<rect x="{x:.3f}" y="{y:.3f}" width="{w:.3f}" height="{h:.3f}" fill="none" stroke="#777" stroke-width=".25" stroke-dasharray="1 .6"/>' for x,y,w,h in rects),'Plantilla de corte','plantilla')
# Opposite winding is unnecessary with evenodd; holes expose exactly the selected spans.
cut_path='M0 0H297V210H0Z '+ ' '.join(f'M{x:.3f} {y:.3f}h{w:.3f}v{h:.3f}h{-w:.3f}Z' for x,y,w,h in rects)
mask_screen=f'<path d="{cut_path}" fill="#eae8e0" fill-rule="evenodd" stroke="#b4b0a5" stroke-width=".18"/>'
masked=sheet(record_body+mask_screen,'Acta con la plantilla: La persona que entrega queda en la mano de la persona que recibe','cubierta')
# In the page, only the cover moves; the underlying record does not change.
interactive=sheet(record_body+marks+f'<g id="cover">{mask_screen}</g>','Acta de entrega','artwork')

def main():
 target=Path(sys.argv[1]); target.parent.mkdir(parents=True,exist_ok=True)
 a=target.with_name(target.stem+'-acta.svg'); b=target.with_name(target.stem+'-plantilla.svg')
 a.write_text(base,encoding='utf-8'); b.write_text(mask_print,encoding='utf-8')
 full=' '.join(s for s,_ in ROWS); poem=' / '.join(p for _,p in ROWS)
 html='''<!doctype html><html lang="es"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>Acta de entrega</title><style>
*{box-sizing:border-box}body{margin:0;background:#d6d2c9;color:#272622;font:15px/1.6 system-ui,sans-serif}main{max-width:1120px;margin:auto;padding:clamp(12px,3vw,36px)}header{display:flex;align-items:center;justify-content:space-between;gap:16px;flex-wrap:wrap;margin:0 0 16px}h1{font:400 19px Georgia,serif;margin:0}button{font:inherit;color:inherit;border:1px solid #8e8b83;background:#f3f1eb;padding:8px 14px;cursor:pointer}button:focus-visible{outline:2px solid #252421;outline-offset:3px}figure{margin:0;background:white;box-shadow:0 5px 25px #25242124;overflow:hidden}figure svg{display:block;width:100%;height:auto}#cover{transition:transform 700ms cubic-bezier(.3,.7,.4,1);transform:translateY(-212px)}.covered #cover{transform:translateY(0)}@media(prefers-reduced-motion:reduce){#cover{transition:none}}details{margin-top:22px;font-size:13px;max-width:740px}summary{cursor:pointer}p{margin:.6em 0}.actions{display:flex;flex-wrap:wrap;gap:8px}.sr{position:absolute;width:1px;height:1px;overflow:hidden;clip-path:inset(50%)}.print{display:none}@page{size:A4 landscape;margin:0}@media print{body{background:white}main{display:none}.print{display:block}.print svg{display:block;width:297mm;height:210mm;break-after:page}.print svg:last-child{break-after:auto}}
</style><main><header><h1>Acta de entrega</h1><button id="toggle" aria-pressed="false">Colocar la plantilla</button></header><figure id="paper">INTERACTIVE</figure><p class="sr" id="reading" aria-live="polite">FULL</p><details><summary>Edición en papel</summary><p>Imprimir las dos hojas A4 apaisadas, a tamaño real, por separado. Recortar el interior de los siete rectángulos de la plantilla. Superponer las hojas haciendo coincidir sus bordes y las cuatro cruces. No recortar el acta.</p><div class="actions"><button id="print">Imprimir las dos hojas</button><button id="downloadA">Acta (SVG)</button><button id="downloadB">Plantilla (SVG)</button></div><p>Texto de ficción. No corresponde a un documento real.</p></details></main><div class="print">BASEMASK</div><script>
const paper=document.querySelector('#paper'),toggle=document.querySelector('#toggle'),reading=document.querySelector('#reading');let covered=false;toggle.onclick=()=>{covered=!covered;paper.classList.toggle('covered',covered);toggle.textContent=covered?'Retirar la plantilla':'Colocar la plantilla';toggle.setAttribute('aria-pressed',String(covered));reading.textContent=covered?POEMJSON:FULLJSON;};document.querySelector('#print').onclick=()=>window.print();function save(id,name){const svg=document.getElementById(id);const url=URL.createObjectURL(new Blob([new XMLSerializer().serializeToString(svg)],{type:'image/svg+xml'}));const a=document.createElement('a');a.href=url;a.download=name;a.click();setTimeout(()=>URL.revokeObjectURL(url),1000)}document.querySelector('#downloadA').onclick=()=>save('acta','acta.svg');document.querySelector('#downloadB').onclick=()=>save('plantilla','plantilla.svg');</script></html>'''
 for k,v in [('INTERACTIVE',interactive),('BASEMASK',base+mask_print),('POEMJSON',json.dumps(poem,ensure_ascii=False)),('FULLJSON',json.dumps(full,ensure_ascii=False)),('FULL',escape(full))]: html=html.replace(k,v)
 target.write_text(html,encoding='utf-8')

if __name__=='__main__': main()
