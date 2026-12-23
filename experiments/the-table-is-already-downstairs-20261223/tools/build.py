from pathlib import Path
import html,json,sys
p=Path(__file__).resolve().parents[1]
s=json.loads((p/'score.json').read_text(encoding='utf-8'))
parts=[]
for i,m in enumerate(s['movements'],1):
    rows=[]
    for who,line,wait in m:
        rows.append(f'<div class="line {who} wait-{wait}"><p><span class="sr-only">{html.escape(s["speakers"][who])}: </span>{html.escape(line)}</p></div>')
    parts.append(f'<section class="movement" aria-label="Part {i}">'+''.join(rows)+'</section>')
out=(p/'template.html').read_text(encoding='utf-8').replace('__TITLE__',html.escape(s['title'])).replace('__MOVEMENTS__','\n'.join(parts))
Path(sys.argv[1]).write_bytes(out.encode('utf-8'))
