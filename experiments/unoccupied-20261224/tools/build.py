from pathlib import Path
import html, sys
root=Path(__file__).resolve().parents[1]
paragraphs=root.joinpath('story.txt').read_text(encoding='utf-8').strip().split('\n\n')
assert all('\n' not in p and p for p in paragraphs)
output=root.joinpath('template.html').read_text(encoding='utf-8').replace('__STORY__','\n'.join('<p>'+html.escape(p)+'</p>' for p in paragraphs))
Path(sys.argv[1]).write_text(output,encoding='utf-8')
