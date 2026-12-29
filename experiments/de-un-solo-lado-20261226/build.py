"""Build the self-contained approved reading/viewing edition from the master."""
from pathlib import Path
import base64,sys
root=Path(__file__).resolve().parent
s=(root/'template.html').read_text(encoding='utf-8')
Path(sys.argv[1]).write_text(s.replace('@@FILM@@',base64.b64encode((root/'master.mp4').read_bytes()).decode('ascii')),encoding='utf-8')
