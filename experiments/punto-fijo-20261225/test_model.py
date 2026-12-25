from pathlib import Path
from html.parser import HTMLParser
import sys
class Reader(HTMLParser):
    def __init__(self):
        super().__init__();self.current=None;self.text=[];self.lang=None
    def handle_starttag(self,tag,attrs):
        if tag=='html':self.lang=dict(attrs).get('lang')
        if tag in ('h1','p'):self.current=tag;self.text.append('')
    def handle_endtag(self,tag):
        if tag==self.current:self.current=None
    def handle_data(self,data):
        if self.current:self.text[-1]+=data
r=Reader();r.feed(Path(sys.argv[1]).read_text());expected=Path(__file__).with_name('story.txt').read_text().strip().split('\n\n');assert r.lang=='es' and r.text==expected
assert len(expected)>20 and 550<len(' '.join(expected[1:]).split())<750
print(f'{len(expected)-1} paragraphs; {len(" ".join(expected[1:]).split())} words; exact text match')
