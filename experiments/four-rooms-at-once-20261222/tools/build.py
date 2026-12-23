from pathlib import Path
import json,sys
root=Path(__file__).resolve().parents[1]
html=(root/'template.html').read_text().replace('/*MODEL*/',(root/'model.cjs').read_text()).replace('/*SCORE*/',json.dumps(json.loads((root/'score.json').read_text()),ensure_ascii=False,separators=(',',':')).replace('</','<\\/'))
Path(sys.argv[1]).write_text(html,encoding='utf-8')
