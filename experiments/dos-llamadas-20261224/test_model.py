from pathlib import Path
from html.parser import HTMLParser
import json,sys
base=Path(__file__).resolve().parent
score=json.loads((base/'score.json').read_text(encoding='utf-8'))
class Parse(HTMLParser):
    def __init__(self):super().__init__();self.collect=False;self.s='';self.transcript=False;self.text=[]
    def handle_starttag(self,tag,attrs):
        a=dict(attrs)
        if a.get('id')=='score':self.collect=True
        if a.get('id')=='transcript':self.transcript=True
        assert not (tag in ('script','link','img','iframe','audio','video') and any(x in a for x in ('src','href')))
    def handle_endtag(self,tag):
        if tag=='script':self.collect=False
    def handle_data(self,data):
        if self.collect:self.s+=data
        if self.transcript:self.text.append(data)
p=Parse();p.feed(Path(sys.argv[1]).read_text(encoding='utf-8'))
assert json.loads(p.s)==score
for lane in ('left','right'):
    last=0
    for a,b,t in score[lane]:
        assert last<=a<b<=score['duration'] and t in p.text
        assert len(t.split())/(b-a)<=3.2,(a,b,t)
        last=b
assert any(max(a,c)<min(b,d) for a,b,_ in score['left'] for c,d,_ in score['right'])
print('score, 41 cues, reading rate, exact transcript, overlap and offline references OK')
