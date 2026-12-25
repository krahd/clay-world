import base64,json,sys,tempfile,subprocess,os
from pathlib import Path
root=Path(__file__).resolve().parents[1]
with tempfile.TemporaryDirectory() as t:
    subprocess.run([sys.executable,str(root/'tools/render.py'),t],check=True,env={**os.environ,'OPENBLAS_NUM_THREADS':'1'})
    frames=['data:image/jpeg;base64,'+base64.b64encode((Path(t)/f'{i:02}.jpg').read_bytes()).decode() for i in range(41)]
    Path(sys.argv[1]).write_text((root/'template.html').read_text().replace('__FRAMES__',json.dumps(frames,separators=(',',':'))),encoding='utf-8')
