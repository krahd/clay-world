from pathlib import Path
import json,sys
root=Path(__file__).resolve().parent.parent
score=json.loads((root/'score.json').read_text())
encoded=json.dumps(score,ensure_ascii=False,separators=(',',':')).replace('<','\\u003c')
Path(sys.argv[1]).write_text((root/'template.html').read_text().replace('__SCORE__',encoded),encoding='utf-8')
