import base64, io, sys
from pathlib import Path
from render import render
root=Path(__file__).resolve().parents[1]
b=io.BytesIO(); render().save(b,format='PNG',compress_level=7)
s=(root/'template.html').read_text(encoding='utf-8')
assert s.count('{{PLATE}}')==1
out=Path(sys.argv[1]); out.write_bytes(s.replace('{{PLATE}}',base64.b64encode(b.getvalue()).decode('ascii')).encode('utf-8'))
