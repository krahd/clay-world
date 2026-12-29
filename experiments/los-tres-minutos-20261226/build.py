from pathlib import Path
from html import escape
import sys
root=Path(__file__).resolve().parent
paragraphs=(root/'story.txt').read_text(encoding='utf-8').strip().split('\n\n')
body='\n'.join('<p>'+escape(p).replace('\n','<br>')+'</p>' for p in paragraphs)
html='''<!doctype html><html lang="es"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Los tres minutos</title><style>
:root{color-scheme:light;background:#eeeae0;color:#26231e;font-family:Georgia,"Times New Roman",serif}*{box-sizing:border-box}body{margin:0}main{max-width:42rem;margin:auto;padding:clamp(2rem,8vw,6rem) clamp(1.25rem,5vw,3rem) 6rem}header{margin:0 0 3.5rem}h1{font-size:clamp(2.1rem,6vw,3.5rem);font-weight:400;line-height:1.05;letter-spacing:-.035em;margin:0}article{font-size:clamp(1.06rem,2.6vw,1.2rem);line-height:1.73}p{margin:0 0 .95em}footer{height:1px;background:#847d6d;width:2rem;margin:3.5rem 0 0}@media print{:root{background:white;color:black}main{max-width:unset;padding:0}header{margin-bottom:1.5rem}article{font-size:11pt;line-height:1.45}p{orphans:3;widows:3}footer{display:none}}
</style></head><body><main><header><h1>Los tres minutos</h1></header><article>'''+body+'''</article><footer aria-hidden="true"></footer></main></body></html>'''
Path(sys.argv[1]).write_text(html,encoding='utf-8')
