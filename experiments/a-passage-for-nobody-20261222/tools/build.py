from pathlib import Path
import sys,base64,json
root=Path(__file__).resolve().parents[1]
frames=root/'src/frames'; files=[frames/f'{n:03d}.jpg' for n in range(97)]
assert all(p.is_file() for p in files)
imgs=['data:image/jpeg;base64,'+base64.b64encode(p.read_bytes()).decode('ascii') for p in files]
html=(root/'src/index.html').read_text().replace('/*__FRAMES__*/','const FRAMES='+json.dumps(imgs,separators=(',',':'))+';').replace('/*__APP__*/',(root/'src/app.js').read_text())
output=Path(sys.argv[1]);output.parent.mkdir(parents=True,exist_ok=True);output.write_text(html)
