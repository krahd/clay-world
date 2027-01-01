from pathlib import Path
from html import escape
p=Path(__file__).resolve().parent
parts=(p/'obra.txt').read_text(encoding='utf-8').strip().split('\n\n')
body='\n'.join('<p>'+escape(s).replace('\n','<br>')+'</p>' for s in parts[1:])
html='''<!doctype html>
<html lang="es"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>La vaca</title><style>
:root{color-scheme:light;background:#f5f1e9;color:#26241f}*{box-sizing:border-box}body{margin:0}main{max-width:42rem;margin:auto;padding:clamp(2.4rem,7vw,6rem) clamp(1.35rem,5vw,3rem) 6rem;font-family:Georgia,'Times New Roman',serif;font-size:clamp(1.125rem,2.1vw,1.29rem);line-height:1.65}h1{font-size:2.5rem;font-weight:400;line-height:1.1;margin:0 0 2.4rem;letter-spacing:-.03em}p{margin:0 0 .92em;overflow-wrap:break-word}footer{margin:3.5rem 0 0;font: .76rem system-ui,sans-serif;letter-spacing:.1em;color:#666058}::selection{background:#e1d2ba;color:#26241f}@media print{:root{background:white;color:black}main{max-width:none;padding:0;font-size:12pt}h1{font-size:22pt}p{orphans:3;widows:3}footer{color:black}}
</style></head><body><main><article><h1>'''+escape(parts[0])+'''</h1>\n'''+body+'''\n</article><footer>CLAY WORLD · 2026</footer></main></body></html>\n'''
(p/'preview.html').write_text(html,encoding='utf-8')
