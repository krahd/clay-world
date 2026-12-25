from pathlib import Path
import sys
p=Path(__file__).resolve().parents[1]
out=Path(sys.argv[1]); out.parent.mkdir(parents=True,exist_ok=True)
s=(p/'template.html').read_text(); assert s.count('/* MODEL */')==1
out.write_text(s.replace('/* MODEL */',(p/'model.js').read_text()),encoding='utf-8')
