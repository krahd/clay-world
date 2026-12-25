from pathlib import Path
import json,sys
from profiles import data
from geometry import connect
HERE=Path(__file__).resolve().parent
rows,stats=connect(data());template=(HERE/'template.html').read_text();assert template.count('__SECTIONS__')==1
Path(sys.argv[1]).write_text(template.replace('__SECTIONS__',json.dumps(rows,separators=(',',':'))),encoding='utf-8')
if len(sys.argv)>2:Path(sys.argv[2]).write_text(json.dumps(stats,indent=2)+'\n')
