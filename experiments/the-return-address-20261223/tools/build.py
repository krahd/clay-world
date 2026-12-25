from pathlib import Path
import json, html, sys
root=Path(__file__).resolve().parents[1]
data=json.loads((root/'letter.json').read_text())
paragraphs=[]; residual=[]
for p,keep in zip(data['paragraphs'],data['retained'],strict=True):
    words=p.split(); assert keep==sorted(set(keep)) and all(0<=i<len(words) for i in keep)
    paragraphs.append('<p>'+' '.join(f'<span class="word{" keep" if i in keep else ""}">{html.escape(w)}</span>' for i,w in enumerate(words))+'</p>')
    residual.append(' '.join(words[i] for i in keep))
page=(root/'template.html').read_text().replace('__PARAGRAPHS__','\n'.join(paragraphs)).replace('__FULL__',html.escape('\n\n'.join(data['paragraphs']))).replace('__RESIDUAL_JSON__',json.dumps('\n\n'.join(residual),ensure_ascii=True).replace('<','\\u003c'))
Path(sys.argv[1]).write_text(page,encoding='utf-8')
