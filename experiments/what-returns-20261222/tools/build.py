from pathlib import Path
import sys
r=Path(__file__).resolve().parents[1]
s=(r/'template.html').read_text().replace('@@MODEL@@',(r/'model.js').read_text()).replace('@@RUNTIME@@',(r/'runtime.js').read_text())
assert '@@' not in s
Path(sys.argv[1]).write_text(s)
