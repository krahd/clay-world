from pathlib import Path
import sys,base64,html
from draw import PRINTS,ALTS
here=Path(__file__).resolve().parents[1]
plates=[]
for draw,alt in zip(PRINTS,ALTS):
 data=base64.b64encode(draw().encode()).decode()
 plates.append(f'<figure><img width="960" height="650" src="data:image/svg+xml;base64,{data}" alt="{html.escape(alt,quote=True)}"></figure>')
text=(here/'template.html').read_text().replace('<!--PLATES-->','\n'.join(plates))
Path(sys.argv[1]).write_text(text)
