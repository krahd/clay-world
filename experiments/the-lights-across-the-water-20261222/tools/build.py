from pathlib import Path
import base64,sys
r=Path(__file__).resolve().parents[1]
s=(r/'template.html').read_text()
for tag,name in [('AUDIO','score.mp3'),('IMAGE','night.jpg')]:s=s.replace('@@'+tag+'@@',base64.b64encode((r/'assets'/name).read_bytes()).decode())
s=s.replace('@@SCORE@@',(r/'assets/score.json').read_text().strip())
Path(sys.argv[1]).write_text(s)
