from pathlib import Path
import base64, hashlib, sys
root=Path(__file__).resolve().parents[1]
plate=(root/'plates/slit.png').read_bytes()
assert hashlib.sha256(plate).hexdigest()==(root/'plate.sha256').read_text().strip()
html=(root/'template.html').read_text(encoding='utf-8')
assert html.count('@@PLATE@@')==1
Path(sys.argv[1]).write_bytes(html.replace('@@PLATE@@',base64.b64encode(plate).decode('ascii')).encode('utf-8'))
