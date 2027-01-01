from pathlib import Path
from html import escape
p=Path(__file__).resolve().parent
blocks=p.joinpath('obra.txt').read_text(encoding='utf-8').strip().split('\n\n')
title=escape(blocks[0]); body='\n'.join('<p>'+escape(b).replace('\n','<br>')+'</p>' for b in blocks[1:])
html='''<!doctype html>
<html lang="es"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta http-equiv="Content-Security-Policy" content="default-src 'none'; style-src 'unsafe-inline'; base-uri 'none'; form-action 'none'"><title>'''+title+'''</title><style>
*{box-sizing:border-box}html{background:#f5f1e9;color:#292723}body{margin:0}main{max-width:42rem;margin:0 auto;padding:clamp(2.5rem,8vw,5rem) clamp(1.15rem,5vw,2.5rem) 5rem}h1{font:normal 2rem/1.2 Georgia,serif;letter-spacing:-.025em;margin:0 0 2.8rem}p{font:normal 1.125rem/1.67 Georgia,'Times New Roman',serif;margin:0 0 .95em;overflow-wrap:break-word}::selection{background:#ddd2be;color:#292723}@media print{html{background:white;color:black}main{max-width:none;padding:0}p{font-size:11pt;orphans:3;widows:3}h1{font-size:22pt;margin-bottom:1.5rem}}
</style></head><body><main><article><h1>'''+title+'''</h1>\n'''+body+'''\n</article></main></body></html>\n'''
p.joinpath('preview.html').write_text(html,encoding='utf-8')
