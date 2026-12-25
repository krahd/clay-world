from pathlib import Path
import base64,sys
root=Path(__file__).resolve().parents[1]
s=(root/'template.html').read_text()
for name in ['first','second']:
    s=s.replace('@@'+name.upper()+'@@',base64.b64encode((root/'plates'/f'{name}.png').read_bytes()).decode('ascii'))
assert '@@' not in s
Path(sys.argv[1]).write_text(s,encoding='utf-8')
