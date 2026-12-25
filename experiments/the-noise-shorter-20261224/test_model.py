from html.parser import HTMLParser
from pathlib import Path
from tempfile import TemporaryDirectory
import subprocess,sys
root=Path(__file__).resolve().parent
class Extract(HTMLParser):
    def __init__(self): super().__init__(); self.paras=[]; self.on=False
    def handle_starttag(self,t,a):
        if t=='p': self.on=True; self.paras.append('')
    def handle_endtag(self,t):
        if t=='p': self.on=False
    def handle_data(self,t):
        if self.on: self.paras[-1]+=t
with TemporaryDirectory() as d:
    a=Path(d)/'a.html'; b=Path(d)/'b.html'
    for f in (a,b): subprocess.run([sys.executable,str(root/'build.py'),str(f)],check=True)
    assert a.read_bytes()==b.read_bytes()
    parser=Extract(); parser.feed(a.read_text(encoding='utf-8'))
    paras=(root/'story.txt').read_text(encoding='utf-8').strip().split('\n\n')
    assert parser.paras==paras
    print(f'{len(paras)} paragraphs, {len(" ".join(paras).split())} words; exact text and deterministic builds passed')
    assert paras[-1]=='“Una señora, en la computadora.”'
    assert '<span lang="es">“No se lo pude mostrar.”</span>' in a.read_text(encoding='utf-8')
    assert '<span lang="es">“Disculpe,”</span>' in a.read_text(encoding='utf-8')
