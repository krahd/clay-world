#!/usr/bin/env python3
from pathlib import Path
import sys,base64,re,hashlib
root=Path(__file__).resolve().parents[1]
v=(root/'vendor/three.module.min.js').read_bytes()
assert hashlib.sha256(v).hexdigest()=='08fd7545d13d2c7fb65ab691530a802dafefd638596501854f267d0fb13c39e7'
html=(root/'src/index.html').read_text()
code=[]
for name in ('model','visual','app'):
    s=(root/'src'/f'{name}.mjs').read_text();s=re.sub(r'^import .*?;\n','',s,flags=re.M).replace('export ','')
    assert '</script' not in s.lower();code.append(s)
html=html.replace('__VENDOR__','data:text/javascript;base64,'+base64.b64encode(v).decode()).replace('__LICENSE__',(root/'vendor/LICENSE').read_text()).replace('__CODE__','\n'.join(code))
Path(sys.argv[1]).write_text(html,encoding='utf-8')
