from pathlib import Path
from html import escape
import re, sys
ROOT=Path(__file__).resolve().parent
ANCHORS=("@stage He opens the bag and takes out a pair of black shoes.","@stage He begins. Leonor's phone rings.","@stage He takes the chair to the row and leaves through the street door.")
LABELS=('Opening','First three notes','Uninterrupted passage','Chairs')

def sources():
    one=(ROOT/'room-one.txt').read_text()
    two=(ROOT/'room-two.txt').read_text()
    positions=[0]+[one.index(a) for a in ANCHORS]+[len(one)]
    a=[one[x:y].strip() for x,y in zip(positions,positions[1:])]
    b=[x.strip() for x in two.split('\n@cue\n')]
    assert len(a)==len(b)==4
    return a,b

def render(s):
    out=[]
    for line in s.splitlines():
        if not line: continue
        if line.startswith('@stage '): out.append(f'<p class="stage">{escape(line[7:])}</p>')
        else:
            name, speech=line.split(': ',1)
            out.append(f'<p class="speech"><b>{escape(name)}</b><span>{escape(speech)}</span></p>')
    return '\n'.join(out)

def build():
    a,b=sources()
    notes='\n'.join(f'<p>{escape(p)}</p>' for p in (ROOT/'production.txt').read_text().strip().split('\n\n'))
    sections=[]
    for i,(x,y,label) in enumerate(zip(a,b,LABELS),1):
        sections.append(f'''<section class="phase" aria-labelledby="cue-{i}"><h2 id="cue-{i}"><span>{i:02d}</span> {label}</h2><div class="pair"><article class="one" aria-label="Room one, section {i}"><h3>Room one · The upright</h3>{render(x)}</article><article class="two" aria-label="Room two, section {i}"><h3>Room two</h3>{render(y)}</article></div></section>''')
    return (ROOT/'template.html').read_text().replace('<!--NOTES-->',notes).replace('<!--SCORE-->','\n'.join(sections))
if __name__=='__main__': Path(sys.argv[1]).write_text(build(),encoding='utf-8')
