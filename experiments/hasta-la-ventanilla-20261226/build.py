from pathlib import Path
import sys,json
root=Path(__file__).resolve().parent
score=json.loads((root/'score.json').read_text())
text=(root/'template.html').read_text().replace('__SCORE__',json.dumps(score,ensure_ascii=False,separators=(',',':')).replace('<','\\u003c'))
Path(sys.argv[1]).write_text(text,encoding='utf-8')
