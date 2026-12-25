from pathlib import Path
from html import escape
import sys
ROOT=Path(__file__).resolve().parent

def render():
    story=(ROOT/'story.txt').read_text(encoding='utf-8').strip().split('\n\n')
    return (ROOT/'template.html').read_text(encoding='utf-8').replace('{{STORY}}','\n'.join('<p>'+escape(p)+'</p>' for p in story))

if __name__=='__main__':
    Path(sys.argv[1]).write_bytes(render().encode('utf-8'))
