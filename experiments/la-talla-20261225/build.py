from pathlib import Path
import html,sys
here=Path(__file__).resolve().parent
parts=(here/'story.txt').read_text(encoding='utf-8').strip().split('\n\n')
body='<h1>'+html.escape(parts[0])+'</h1>\n'+'\n'.join(('<p class="dialogue">' if p.startswith('—') else '<p>')+html.escape(p)+'</p>' for p in parts[1:])
Path(sys.argv[1]).write_text((here/'template.html').read_text(encoding='utf-8').replace('__TEXT__',body),encoding='utf-8')
