from pathlib import Path
from html import escape
p=Path(__file__).resolve().parent
lines=(p/'obra.txt').read_text().strip().split('\n\n')
assert lines[0]=='El retorno'
parts=[]
for para in lines[1:]:
    if para.startswith('[') and para.endswith(']'):
        parts.append('<p class="stage">'+escape(para[1:-1])+'</p>')
    elif '.—' in para:
        who,said=para.split('.—',1)
        parts.append('<p class="speech"><b>'+escape(who)+'</b><span>'+escape(said)+'</span></p>')
    else:
        parts.append('<p class="subtitle">'+escape(para)+'</p>')
html='''<!DOCTYPE html><html lang="es-UY"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><meta name="color-scheme" content="light"><title>El retorno</title><style>
*{box-sizing:border-box}html{background:#f3f1eb;color:#242421}body{margin:0}main{max-width:650px;margin:0 auto;padding:clamp(32px,8vw,85px) 24px 104px}h1{font:normal clamp(34px,6vw,53px)/1.05 Georgia,serif;letter-spacing:-.025em;margin:0 0 14px}.subtitle{font:15px/1.5 system-ui,sans-serif;color:#55534c;margin:0 0 45px}.stage{font:italic 18px/1.62 Georgia,serif;color:#4e4b43;margin:1.4em 0}.speech{display:grid;grid-template-columns:6.3rem 1fr;gap:.6rem;font:20px/1.52 Georgia,serif;margin:.7em 0}.speech b{font:600 11px/1.6 system-ui,sans-serif;letter-spacing:.08em;padding-top:.52em}.speech span{min-width:0}footer{border-top:1px solid #ccc8bd;margin-top:60px;padding-top:15px;font:12px/1.5 system-ui;color:#6a665c}@media(max-width:420px){main{padding-left:20px;padding-right:20px}.speech{grid-template-columns:5.1rem 1fr;gap:.35rem;font-size:19px}.stage{font-size:17px}}@media print{html{background:white}main{padding:0;max-width:none}.speech,.stage{break-inside:avoid}footer{display:none}}
</style></head><body><main><h1>El retorno</h1>'''+''.join(parts)+'''<footer>Clay World · 31.12.2026</footer></main></body></html>'''
(p/'preview.html').write_text(html,encoding='utf-8')
