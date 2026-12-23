from pathlib import Path
import base64,json,sys
root=Path(__file__).resolve().parents[1]
frames=[root/'frames'/f'{i:03}.jpg' for i in range(180)]
assert all(f.is_file() for f in frames)
encoded=json.dumps([base64.b64encode(f.read_bytes()).decode('ascii') for f in frames],separators=(',',':'))
html=(root/'index.template.html').read_text().replace('/* FRAME_DATA */',encoded)
Path(sys.argv[1]).write_text(html)
