from pathlib import Path
from html import escape
p=Path(__file__).resolve().parent
s=p.joinpath('obra.txt').read_text(encoding='utf-8').strip().split('\n\n')
assert len(s)>2
body='\n'.join('<p>'+escape(x)+'</p>' for x in s[1:])
html='''<!doctype html>
<html lang="es"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>La vuelta</title>
<style>
:root{color-scheme:light;background:#f7f4ed;color:#292720}*{box-sizing:border-box}body{margin:0}main{width:min(100% - 48px,39rem);margin:clamp(3rem,12vw,8rem) auto 4rem;font:clamp(18px,2.6vw,21px)/1.65 Georgia,"Times New Roman",serif}h1{font-size:clamp(2.5rem,7vw,4rem);font-weight:400;line-height:1.1;letter-spacing:-.035em;margin:0 0 2.5rem}p{margin:0 0 1em}footer{margin-top:3rem;padding-top:1rem;border-top:1px solid #b6b0a5;font:12px/1.5 system-ui,sans-serif;letter-spacing:.04em;color:#635e55} @media(max-width:360px){main{width:calc(100% - 32px)}} @media print{:root{background:white;color:black}main{margin:0 auto;width:100%;font:12pt/1.45 Georgia,serif}h1{font-size:28pt;margin-bottom:18pt}p{widows:3;orphans:3}footer{display:none}}
</style></head><body><main><article><h1>La vuelta</h1>\n'''+body+'''\n</article><footer>Clay World · 29.12.2026 · Ficción</footer></main></body></html>\n'''
p.joinpath('index.html').write_text(html,encoding='utf-8')
