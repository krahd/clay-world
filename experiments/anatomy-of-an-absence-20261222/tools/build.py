import base64,json,sys
from pathlib import Path
root=Path(__file__).resolve().parents[1];src=root/'src'
frames=sorted((src/'frames').glob('*.jpg'))
assert [p.name for p in frames]==[f'{i:03d}.jpg' for i in range(81)]
urls=['data:image/jpeg;base64,'+base64.b64encode(p.read_bytes()).decode() for p in frames]
text=(src/'index.html').read_text().replace('/*FRAMES*/[]',json.dumps(urls,separators=(',',':'))).replace('/*APP*/',(src/'app.js').read_text())
Path(sys.argv[1]).write_text(text)
