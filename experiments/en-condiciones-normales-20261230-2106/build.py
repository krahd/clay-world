from pathlib import Path
from html import escape
p=Path(__file__).resolve().parent
source=(p/'story.txt').read_text(encoding='utf-8').strip().split('\n\n')
title=escape(source[0]); paras='\n'.join('<p>'+escape(x)+'</p>' for x in source[1:])
(p/'index.html').write_text(f'''<!DOCTYPE html>
<html lang="es"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><meta name="color-scheme" content="light"><title>{title}</title><style>
*{{box-sizing:border-box}}html{{background:#f8f6f1;color:#282722}}body{{margin:0}}main{{max-width:42rem;margin:auto;padding:clamp(2.5rem,8vw,6rem) clamp(1.25rem,5vw,2.5rem) 4.5rem}}h1{{font:normal clamp(1.8rem,5vw,2.6rem)/1.15 Georgia,serif;letter-spacing:-.028em;margin:0 0 2.8rem}}p{{font:normal 1.12rem/1.72 Georgia,serif;margin:0 0 1.05em;hyphens:auto;overflow-wrap:break-word}}p:last-child{{margin-bottom:0}}footer{{font:normal .72rem/1.4 system-ui,sans-serif;color:#777168;margin-top:4.5rem;letter-spacing:.045em}}@media print{{html{{background:white;color:black}}main{{padding:0;max-width:none}}h1{{font-size:25pt}}p{{font-size:11pt;line-height:1.45;orphans:3;widows:3}}footer{{margin-top:2rem}}}}
</style></head><body><main><article><h1>{title}</h1>{paras}</article><footer>Clay World · 30.12.2026 · Ficción</footer></main></body></html>''',encoding='utf-8')
