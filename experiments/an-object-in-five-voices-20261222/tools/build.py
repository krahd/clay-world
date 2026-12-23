from pathlib import Path
import sys,base64
p=Path(__file__).resolve().parents[1]
s=(p/'index.template.html').read_text().replace('PLATE_DATA',base64.b64encode((p/'assets/plate.png').read_bytes()).decode()).replace('SCORE_DATA',(p/'score.json').read_text().strip()).replace('/* MODEL */',(p/'model.js').read_text()).replace('/* VIEW */',(p/'view.js').read_text())
Path(sys.argv[1]).write_text(s)
