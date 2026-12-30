from pathlib import Path
from html import escape
p=Path(__file__).resolve().parent
parts=p.joinpath('story.txt').read_text().strip().split('\n\n')
title=escape(parts[0]); body='\n'.join('<p>'+escape(x).replace('\n','<br>')+'</p>' for x in parts[1:])
html='''<!doctype html><html lang="es"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>'''+title+'''</title><style>
*{box-sizing:border-box}body{margin:0;background:#f4f0e8;color:#262521;font:19px/1.67 Georgia,"Times New Roman",serif}main{max-width:39rem;margin:0 auto;padding:clamp(3rem,11vw,7rem) 1.6rem 5rem}h1{font-size:clamp(2rem,6vw,3rem);font-weight:400;line-height:1.12;letter-spacing:-.035em;margin:0 0 2.4rem}p{margin:0 0 .92em}p:first-of-type:first-letter{font-size:1.35em}footer{margin-top:3rem;border-top:1px solid #a8a095;width:2rem;padding-top:1rem}::selection{background:#d8c9b2;color:#171614}@media(max-width:420px){body{font-size:17px;line-height:1.65}main{padding-left:1.25rem;padding-right:1.25rem}}@media print{body{background:white;font-size:12pt}main{padding:0;max-width:none}h1{font-size:26pt}}</style></head><body><main><article><h1>'''+title+'''</h1>\n'''+body+'''</article><footer aria-label="Fin"></footer></main></body></html>\n'''
p.joinpath('index.html').write_text(html)
