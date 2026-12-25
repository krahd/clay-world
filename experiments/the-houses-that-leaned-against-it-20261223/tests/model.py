from pathlib import Path
import subprocess,sys,tempfile,hashlib,base64,re,io
from PIL import Image
root=Path(__file__).resolve().parents[1]
with tempfile.TemporaryDirectory() as td:
    a,b=[Path(td)/f'{x}.html' for x in ('a','b')]
    for f in (a,b): subprocess.run([sys.executable,str(root/'tools/build.py'),str(f)],check=True)
    assert a.read_bytes()==b.read_bytes()
    plate=re.search(rb'data:image/png;base64,([A-Za-z0-9+/=]+)',a.read_bytes()).group(1)
    im=Image.open(io.BytesIO(base64.b64decode(plate))); im.load()
    assert im.size==(1060,1010) and im.mode=='RGB'
    print('PASS deterministic standalone builds; PNG 1060x1010 RGB; SHA256',hashlib.sha256(a.read_bytes()).hexdigest())
