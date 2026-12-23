from pathlib import Path
import base64,sys
p=Path(__file__).resolve().parents[1]
s=(p/'template.html').read_text().replace('/*MODEL*/',(p/'model.js').read_text()).replace('/*MARKS*/',(p/'assets/marks.json').read_text()).replace('/*PAPER*/',base64.b64encode((p/'assets/paper.jpg').read_bytes()).decode())
assert all(x not in s for x in ['/*MODEL*/','/*MARKS*/','/*PAPER*/'])
Path(sys.argv[1] if len(sys.argv)>1 else p/'index.html').write_bytes(s.encode())
