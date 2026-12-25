from pathlib import Path
from html.parser import HTMLParser
from tempfile import TemporaryDirectory
from subprocess import run
import sys

root=Path(__file__).resolve().parents[1]
lines=[s for s in (root/'play.txt').read_text(encoding='utf-8').splitlines() if s.strip()]
expected=[s.removeprefix('@stage ') for s in lines]
assert expected[-1]=='End.'
assert {s.split(': ',1)[0] for s in lines if not s.startswith('@stage ')} == {'LEONOR','MARTA','JULIÁN','PAULA'}
class Reader(HTMLParser):
    def __init__(self):
        super().__init__(); self.article=False; self.paragraph=False; self.text=''; self.values=[]
    def handle_starttag(self,tag,attrs):
        if tag=='article': self.article=True
        if self.article and tag=='p': self.paragraph=True; self.text=''
    def handle_endtag(self,tag):
        if tag=='p' and self.paragraph: self.values.append(self.text); self.paragraph=False
        if tag=='article': self.article=False
    def handle_data(self,data):
        if self.paragraph: self.text+=data
with TemporaryDirectory() as td:
    a,b=Path(td)/'a.html',Path(td)/'b.html'
    for p in [a,b]: run([sys.executable,str(root/'tools/build.py'),str(p)],check=True)
    assert a.read_bytes()==b.read_bytes()
    reader=Reader(); reader.feed(a.read_text(encoding='utf-8')); assert reader.values==expected
    assert '<script' not in a.read_text(encoding='utf-8')
print(f'{len(lines)} script units; exact dialogue/direction round-trip; two byte-identical builds; four speakers')
