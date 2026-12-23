from pathlib import Path
import sys
root=Path(__file__).resolve().parents[1]/'src'
s=(root/'index.html').read_text().replace('/*MODEL*/',(root/'model.js').read_text()).replace('/*APP*/',(root/'app.js').read_text())
Path(sys.argv[1]).write_text(s)
