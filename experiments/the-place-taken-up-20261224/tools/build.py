from pathlib import Path
import base64,sys
from sound import render
root=Path(__file__).resolve().parents[1]
Path(sys.argv[1]).write_text((root/'template.html').read_text(encoding='utf-8').replace('%%AUDIO%%',base64.b64encode(render()).decode('ascii')),encoding='utf-8')
