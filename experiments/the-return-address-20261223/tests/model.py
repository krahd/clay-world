import json
from pathlib import Path
p=Path(__file__).resolve().parents[1]
a=json.loads((p/'letter.json').read_text()); expected=['I have no address.','I am still at the window.','Do not close the door.']
assert len(a['paragraphs'])==len(a['retained'])==3
for text,idx,e in zip(a['paragraphs'],a['retained'],expected,strict=True):
    tokens=text.split(); assert idx==sorted(set(idx)); assert ' '.join(tokens[i] for i in idx)==e
print('Exact subsequence, order and punctuation verified; 15 retained words.')
