from pathlib import Path
from html.parser import HTMLParser
import sys
class Paragraphs(HTMLParser):
    def __init__(self): super().__init__();self.active=False;self.text=[];self.rows=[]
    def handle_starttag(self,tag,attrs):
        if tag=='p': assert not self.active;self.active=True;self.text=[]
        if tag=='html': assert dict(attrs)['lang']=='es-UY'
        assert tag not in ('script','iframe','form','img','audio','video','link')
    def handle_data(self,data):
        if self.active:self.text.append(data)
    def handle_endtag(self,tag):
        if tag=='p': self.rows.append(''.join(self.text));self.active=False
root=Path(__file__).resolve().parent
source=[l for l in (root/'script.txt').read_text().splitlines() if l.strip()]
expected=[l[1:] if l.startswith('@') else l[1:-1] if l.startswith('[') else l.replace('|',' ',1) for l in source]
p=Paragraphs();p.feed(Path(sys.argv[1]).read_text());assert p.rows==expected
print(f'Exact text: {len(expected)} blocks; {sum("|" in l for l in source)} dialogue turns; {sum(l.startswith("[") for l in source)} stage directions.')
