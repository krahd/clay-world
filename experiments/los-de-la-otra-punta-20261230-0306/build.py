from pathlib import Path
from html import escape
p=Path(__file__).resolve().parent
blocks=(p/'obra.txt').read_text(encoding='utf-8').strip().split('\n\n')
title=escape(blocks.pop(0))
body='\n'.join(f'<p>{escape(x)}</p>' for x in blocks)
page='''<!doctype html>
<html lang="es"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>__TITLE__</title>
<style>
:root{color-scheme:light dark;--paper:#f4f2eb;--ink:#252621;--quiet:#66665c}*{box-sizing:border-box}html{background:var(--paper);color:var(--ink)}body{margin:0;font:clamp(18px,2.1vw,21px)/1.66 Georgia,'Times New Roman',serif}main{max-width:39em;margin:auto;padding:clamp(38px,8vw,104px) clamp(20px,5vw,60px) 96px}h1{font-size:clamp(29px,5vw,42px);font-weight:400;line-height:1.13;letter-spacing:-.035em;margin:0 0 1.7em}p{margin:0 0 .95em;orphans:2;widows:2}article p:last-child{margin-bottom:0}footer{margin-top:4rem;font:12px/1.5 system-ui,sans-serif;color:var(--quiet)}@media(prefers-color-scheme:dark){:root{--paper:#242621;--ink:#e5e3db;--quiet:#aaa99e}}@media print{:root{--paper:white;--ink:black}main{padding:0;max-width:none}body{font-size:11pt;line-height:1.5}h1{font-size:24pt}footer{display:none}}
</style></head><body><main><article><h1>__TITLE__</h1>__BODY__</article><footer>Clay World · 30 de diciembre de 2026</footer></main></body></html>
'''
(p/'index.html').write_text(page.replace('__TITLE__',title).replace('__BODY__',body),encoding='utf-8')
