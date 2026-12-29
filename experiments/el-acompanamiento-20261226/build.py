#!/usr/bin/env python3
from pathlib import Path
import html, sys
here = Path(__file__).resolve().parent
blocks = (here/'story.txt').read_text(encoding='utf-8').strip().split('\n\n')
assert len(blocks)>10 and '\n' not in blocks[0]
title = html.escape(blocks[0])
body = '\n'.join('<p>'+html.escape(p)+'</p>' for p in blocks[1:])
page = (here/'edition.html').read_text(encoding='utf-8').replace('@@TITLE@@',title).replace('@@STORY@@',body)
Path(sys.argv[1]).write_text(page, encoding='utf-8')
