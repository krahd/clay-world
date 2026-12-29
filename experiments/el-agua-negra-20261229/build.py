from pathlib import Path
from html import escape
p = Path(__file__).resolve().parent
parts = (p/'story.txt').read_text(encoding='utf-8').strip().split('\n\n')
title, *paragraphs = parts
html = '''<!doctype html><html lang="es"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>El agua negra</title><style>
:root{color-scheme:light;background:#f5f2e9;color:#262925;font-family:Georgia,"Times New Roman",serif}body{margin:0}main{max-width:37rem;margin:0 auto;padding:clamp(2.8rem,10vw,7rem) clamp(1.25rem,5vw,2.5rem) 6rem}h1{font-size:clamp(2rem,6vw,3.2rem);font-weight:normal;line-height:1.15;margin:0 0 2.7rem;letter-spacing:-.035em}p{font-size:clamp(1.08rem,2.3vw,1.22rem);line-height:1.69;margin:0 0 .95em}footer{margin-top:3.6rem;width:2.4rem;border-top:1px solid #7b7d72}::selection{background:#d4dcca;color:#202720}@media print{:root{background:white;color:black}main{padding:0;max-width:none}p{orphans:3;widows:3;font-size:11pt;line-height:1.5}h1{font-size:24pt}}
</style><main><h1>''' + escape(title) + '</h1>\n' + '\n'.join('<p>'+escape(x)+'</p>' for x in paragraphs) + '\n<footer aria-hidden="true"></footer></main></html>\n'
(p/'index.html').write_text(html,encoding='utf-8')
