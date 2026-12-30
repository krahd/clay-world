from pathlib import Path
import json
p=Path(__file__).resolve().parent
score=json.loads((p/'score.json').read_text())
assert len(score['cues'])==16 and score['secondsPerCue']==15
assert all(len(c['voices'])==3 for c in score['cues'])
assert all(len(line)==2 for c in score['cues'] for v in c['voices'] for line in v)
text=json.dumps(score,ensure_ascii=False,separators=(',',':')).replace('<','\\u003c')
(p/'index.html').write_text((p/'template.html').read_text().replace('__SCORE__',text),encoding='utf-8')
