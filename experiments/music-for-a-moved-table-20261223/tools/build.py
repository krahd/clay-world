import base64,sys,tempfile
from pathlib import Path
from synth import render
ROOT=Path(__file__).resolve().parents[1]
if len(sys.argv)!=2:raise SystemExit('usage: python3 tools/build.py OUTPUT.html')
out=Path(sys.argv[1]);out.parent.mkdir(parents=True,exist_ok=True)
with tempfile.TemporaryDirectory() as d:
    wav=Path(d)/'score.wav';render(wav)
    template=(ROOT/'template.html').read_text(encoding='utf-8');assert template.count('@@AUDIO@@')==1
    out.write_text(template.replace('@@AUDIO@@',base64.b64encode(wav.read_bytes()).decode('ascii')),encoding='utf-8')
