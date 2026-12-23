from pathlib import Path
import re,sys
p=Path(__file__).resolve().parents[1]
code='\n'.join(re.sub(r'^import .*?;\n','',(p/'src'/f'{n}.mjs').read_text(),flags=re.M).replace('export ','') for n in ['model','render','app'])
assert '</script' not in code.lower()
Path(sys.argv[1]).write_text((p/'src/index.html').read_text().replace('__CODE__',code))
