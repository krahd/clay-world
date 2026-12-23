from pathlib import Path
import sys
p=Path(__file__).resolve().parents[1]/'src'
Path(sys.argv[1]).write_text((p/'index.html').read_text().replace('/*MODEL*/',(p/'model.js').read_text()).replace('/*APP*/',(p/'app.js').read_text()))
