from pathlib import Path
import sys
root=Path(__file__).resolve().parent
code='\n'.join((root/'src'/p).read_text() for p in ['model.js','app.js'])
assert '</script' not in code.lower()
cast='--cast' in sys.argv[2:]
code=code.replace('__CAST__',str(cast).lower())
html=(root/'src/index.html').read_text().replace('__CODE__',code)
if cast:html=html.replace('Turning Clay','Countercast').replace('a vessel in time','the other side of a mark').replace('Leave a trace. Wait for it to return.','Make a hollow. Its other side rises.')
Path(sys.argv[1]).write_text(html,encoding='utf-8')
