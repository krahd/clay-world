import pathlib,sys,base64
from render import render
root=pathlib.Path(__file__).resolve().parents[1]
wav,*_=render()
output=pathlib.Path(sys.argv[1]);output.write_text((root/'template.html').read_text().replace('{{WAV}}',base64.b64encode(wav).decode('ascii')),encoding='utf-8')
if len(sys.argv)>2:pathlib.Path(sys.argv[2]).write_bytes(wav)
