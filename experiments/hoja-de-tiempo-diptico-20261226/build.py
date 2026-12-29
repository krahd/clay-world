from pathlib import Path
import base64,sys
p=Path(__file__).resolve().parent
s=(p/'template.html').read_text()
for name in ('I','II'):
    s=s.replace('__MASTER_'+name+'__','data:image/png;base64,'+base64.b64encode((p/(name+'.png')).read_bytes()).decode('ascii'))
Path(sys.argv[1]).write_text(s)
