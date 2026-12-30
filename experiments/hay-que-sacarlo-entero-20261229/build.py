from pathlib import Path
from html import escape
root=Path(__file__).resolve().parent
paragraphs=[x.strip() for x in (root/'story.txt').read_text().strip().split('\n\n')]
body='\n'.join(f'<p>{escape(p)}</p>' for p in paragraphs)
html='''<!doctype html><html lang="es"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="color-scheme" content="light"><title>Hay que sacarlo entero</title><style>
*{box-sizing:border-box}html{background:#eeeae1;color:#24231f}body{margin:0}main{max-width:42rem;margin:auto;padding:clamp(36px,9vw,112px) clamp(22px,6vw,50px) 90px}header{margin-bottom:clamp(40px,7vw,75px)}h1{font:normal clamp(2.3rem,7.5vw,4.15rem)/1.07 Georgia,serif;letter-spacing:-.046em;margin:0;max-width:11ch}article{font:clamp(1.12rem,2vw,1.23rem)/1.65 Georgia,'Times New Roman',serif;hyphens:auto}p{margin:0 0 .78em}p:last-child{margin-bottom:0}footer{margin-top:5rem;border-top:1px solid #bbb5a9;padding-top:1.1rem;color:#665f53;font:12px/1.5 system-ui;letter-spacing:.02em}@media print{html{background:white}main{padding:0;max-width:none}article{font-size:11pt}header{margin-bottom:24pt}footer{display:none}p{orphans:3;widows:3}}
</style><main><header><h1>Hay que sacarlo entero</h1></header><article>'''+body+'''</article><footer>Clay World · 29 de diciembre de 2026</footer></main></html>'''
(root/'index.html').write_text(html)
