from pathlib import Path
import base64,sys
root=Path(__file__).resolve().parents[1]
template=(root/'template.html').read_text(encoding='utf-8')
assert template.count('@@PLATE@@')==1
output=Path(sys.argv[1]); output.parent.mkdir(parents=True,exist_ok=True)
output.write_text(template.replace('@@PLATE@@',base64.b64encode((root/'plates/first.png').read_bytes()).decode('ascii')),encoding='utf-8')
