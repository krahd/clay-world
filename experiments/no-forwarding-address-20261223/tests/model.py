from pathlib import Path
import subprocess,sys,tempfile,hashlib
root=Path(__file__).resolve().parents[1]
with tempfile.TemporaryDirectory() as d:
 a,b=Path(d)/'a.html',Path(d)/'b.html'
 for p in (a,b): subprocess.run([sys.executable,str(root/'tools/build.py'),str(p)],check=True)
 assert a.read_bytes()==b.read_bytes()
 s=a.read_text();assert s.count('<text x=')>=25 and s.count('<li>')==48 and '@@' not in s
 print('48 source records; deterministic HTML',hashlib.sha256(a.read_bytes()).hexdigest())
