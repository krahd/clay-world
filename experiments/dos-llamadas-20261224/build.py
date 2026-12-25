from pathlib import Path
import json, html, sys
base=Path(__file__).resolve().parent
score=json.loads((base/'score.json').read_text(encoding='utf-8'))
def fmt(t): return f'{t//60}:{t%60:02d}'
columns=[]
for key,title in [('left','Primera llamada'),('right','Segunda llamada')]:
    lines=''.join(f'<p><time>{fmt(start)}–{fmt(end)}</time>{html.escape(text)}</p>' for start,end,text in score[key])
    columns.append(f'<section><h2>{title}</h2>{lines}</section>')
page=(base/'template.html').read_text(encoding='utf-8').replace('@@TRANSCRIPT@@',''.join(columns)).replace('@@SCORE@@',json.dumps(score,ensure_ascii=False,separators=(',',':')).replace('<','\\u003c'))
Path(sys.argv[1]).write_text(page,encoding='utf-8')
