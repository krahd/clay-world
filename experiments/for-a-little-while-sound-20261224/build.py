from pathlib import Path
import sys, tempfile, base64
from sound import write
root=Path(__file__).resolve().parent
with tempfile.TemporaryDirectory() as d:
    wav=Path(d)/'rail.wav'; write(wav)
    template=(root/'template.html').read_text(encoding='utf-8')
    assert template.count('/*FILM*/')==template.count('AUDIO_BASE64')==1
    Path(sys.argv[1]).write_text(template.replace('/*FILM*/',(root/'film.js').read_text(encoding='utf-8')).replace('AUDIO_BASE64',base64.b64encode(wav.read_bytes()).decode('ascii')),encoding='utf-8')
