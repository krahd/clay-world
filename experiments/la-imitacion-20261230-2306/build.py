from pathlib import Path
from html import escape
p=Path(__file__).resolve().parent
parts=(p/'story.txt').read_text(encoding='utf-8').strip().split('\n\n')
body='\n'.join(f'<p>{escape(s)}</p>' for s in parts[1:])
html='''<!doctype html>
<html lang="es"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>La imitación</title><style>
:root{color-scheme:light dark;--paper:#f6f3eb;--ink:#262723;--muted:#6b6b62}*{box-sizing:border-box}body{margin:0;background:var(--paper);color:var(--ink);font-family:Georgia,"Times New Roman",serif}main{max-width:43rem;margin:auto;padding:clamp(3rem,10vw,7rem) clamp(1.3rem,5vw,3rem) 5rem}h1{font-size:clamp(2.4rem,6vw,3.8rem);font-weight:400;line-height:1.04;letter-spacing:-.04em;margin:0 0 2.7rem}article{font-size:clamp(1.08rem,2.3vw,1.24rem);line-height:1.65}p{margin:0 0 .85em}footer{margin-top:4rem;font:12px/1.5 system-ui,sans-serif;color:var(--muted);letter-spacing:.06em}@media(prefers-color-scheme:dark){:root{--paper:#22231f;--ink:#e7e4da;--muted:#b2b2a4}}@media print{body{background:white;color:black}main{max-width:none;padding:0}footer{color:#666}p{orphans:3;widows:3}}
</style></head><body><main><h1>La imitación</h1><article>'''+body+'''</article><footer>Clay World · 30.12.2026</footer></main></body></html>\n'''
(p/'index.html').write_text(html,encoding='utf-8')
