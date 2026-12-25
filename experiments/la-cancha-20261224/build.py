from pathlib import Path
from html import escape
import sys
ROOT=Path(__file__).resolve().parent

def render():
    blocks=(ROOT/'story.txt').read_text(encoding='utf-8').strip().split('\n\n')
    parts=[]; opened=False
    for block in blocks:
        if block.startswith('# '):
            if opened: parts.append('</section>')
            parts.append('<section><h2>'+escape(block[2:])+'</h2>'); opened=True
        else:
            assert opened
            parts.append('<p>'+escape(block)+'</p>')
    parts.append('</section>')
    template=(ROOT/'template.html').read_text(encoding='utf-8')
    assert template.count('@@STORY@@')==1
    return template.replace('@@STORY@@','\n'.join(parts))
if __name__=='__main__':
    Path(sys.argv[1]).write_text(render(),encoding='utf-8')
