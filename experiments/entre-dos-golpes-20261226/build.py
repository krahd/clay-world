"""Build standalone listening edition from the approved compressed master."""
from pathlib import Path
import base64, sys
root=Path(__file__).resolve().parent
encoded=base64.b64encode((root/'master.mp3').read_bytes()).decode('ascii')
Path(sys.argv[1]).write_text((root/'template.html').read_text(encoding='utf-8').replace('{{AUDIO}}',encoded),encoding='utf-8')
