from pathlib import Path
import sys
root=Path(__file__).resolve().parents[1]
html=(root/'index.template.html').read_text().replace('/*MODEL*/',(root/'model.js').read_text()).replace('/*VIEW*/',(root/'view.js').read_text())
Path(sys.argv[1]).write_text(html,encoding='utf-8')
