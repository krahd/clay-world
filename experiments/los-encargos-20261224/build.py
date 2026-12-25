from pathlib import Path
from html import escape
import sys
ROOT=Path(__file__).resolve().parent

def render():
    blocks=(ROOT/'story.txt').read_text(encoding='utf-8').strip().split('\n\n')
    assert all(block.strip() for block in blocks)
    html='\n'.join(('<p class="dialogue">' if b.startswith('—') else '<p>')+escape(b)+'</p>' for b in blocks)
    template=(ROOT/'template.html').read_text(encoding='utf-8')
    assert template.count('@@STORY@@')==1
    return template.replace('@@STORY@@',html)
if __name__=='__main__':
    Path(sys.argv[1]).write_text(render(),encoding='utf-8')
