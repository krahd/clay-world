from pathlib import Path
import json
root=Path(__file__).resolve().parents[1]
w=json.loads((root/'work.json').read_text())
assert len(w['openings'])==6
for o in w['openings']:
    assert o['spoken'] and len(o['prose'])==2
    for s,t in o['spoken']:
        assert s in {'CHAIR','WITNESS','INTERPRETER','RECORD'} and t.strip()
    assert all(p.strip() for p in o['prose'])
assert w['openings'][-1]['spoken']==[['RECORD','End of recording.']]
assert sum(1 for o in w['openings'] for s,t in o['spoken'] if s=='WITNESS')==sum(1 for o in w['openings'] for s,t in o['spoken'] if s=='INTERPRETER') # translation and silent indication remain distinct
print('Six openings, twelve narrative paragraphs, paired witness/interpreter utterances, final record verified.')
