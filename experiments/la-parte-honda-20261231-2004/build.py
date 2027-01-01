from pathlib import Path
from html import escape
root = Path(__file__).resolve().parent
parts = root.joinpath('obra.txt').read_text(encoding='utf-8').strip().split('\n\n')
title, *paragraphs = parts
body = '\n'.join('<p>'+escape(p).replace('\n','<br>')+'</p>' for p in paragraphs)
root.joinpath('preview.html').write_text(f'''<!doctype html>
<html lang="es-UY"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>{escape(title)}</title><style>
:root {{color-scheme:light;background:#f6f3ed;color:#292724;font-family:Georgia,"Times New Roman",serif}} body{{margin:0}} main{{max-width:36rem;margin:0 auto;padding:clamp(2rem,8vw,6rem) clamp(1.25rem,5vw,3rem) 5rem}} h1{{font-size:clamp(2rem,5vw,3rem);font-weight:400;line-height:1.12;margin:0 0 2rem;letter-spacing:-.025em}} p{{font-size:1.125rem;line-height:1.72;margin:0 0 1.02em}} ::selection{{background:#d9e6e3;color:#292724}} @media print{{:root{{background:white;color:black}} main{{padding:0;max-width:none}} p{{font-size:11pt;line-height:1.5;orphans:3;widows:3}}}}
</style></head><body><main><article><h1>{escape(title)}</h1>{body}</article></main></body></html>\n''',encoding='utf-8')
