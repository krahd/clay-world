from pathlib import Path
import json,base64,sys
p=Path(__file__).resolve().parents[1]/'src';frames={}
for mode in ('clay','section','fold','channels'):
    frames[mode]=['data:image/jpeg;base64,'+base64.b64encode((p/'frames'/f'{mode}-{i:02d}.jpg').read_bytes()).decode() for i in range(24)]
text=(p/'index.html').read_text().replace('/*FRAMES*/{}',json.dumps(frames,separators=(',',':'))).replace('/*APP*/',(p/'app.js').read_text());Path(sys.argv[1]).write_text(text)
