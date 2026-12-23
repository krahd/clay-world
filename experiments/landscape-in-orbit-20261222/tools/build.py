from pathlib import Path
import base64,sys
p=Path(__file__).resolve().parents[1]
s=(p/'template.html').read_text().replace('/*MODEL*/',(p/'model.js').read_text())
for marker,name in [('/*INK*/','ink.png'),('/*PAPER*/','paper.jpg')]: s=s.replace(marker,base64.b64encode((p/'assets'/name).read_bytes()).decode())
assert '/*INK*/' not in s and '/*MODEL*/' not in s
Path(sys.argv[1] if len(sys.argv)>1 else p/'index.html').write_bytes(s.encode())
