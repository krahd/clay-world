from pathlib import Path
import base64, html, json, sys
p=Path(__file__).resolve().parents[1]; score=json.loads((p/'score.json').read_text()); esc=html.escape
plates=[]
for i,plate in enumerate(score['plates'],1):
    data=base64.b64encode((p/'assets'/plate['file']).read_bytes()).decode('ascii')
    plates.append(f'<figure id="plate-{i}"><img width="840" height="560" src="data:image/jpeg;base64,{data}" alt="{esc(plate["alt"],quote=True)}"><figcaption><span class="num">{i:02}</span><p>{esc(plate["text"])}</p></figcaption></figure>')
result=(p/'template.html').read_text().replace('__TITLE__',esc(score['title'])).replace('__SUBTITLE__',esc(score['subtitle'])).replace('__PLATES__','\n'.join(plates))
Path(sys.argv[1]).write_bytes(result.encode('utf-8'))
