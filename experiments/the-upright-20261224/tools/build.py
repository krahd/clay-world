from pathlib import Path
from html import escape
import sys

ROOT = Path(__file__).resolve().parents[1]
NAMES = {'LEONOR', 'MARTA', 'JULIÁN', 'PAULA'}

def render(text):
    out = []
    for line in text.splitlines():
        if not line.strip():
            continue
        if line.startswith('@stage '):
            instruction = line[7:]
            style = 'end' if instruction == 'End.' else 'stage'
            out.append(f'<p class="{style}">{escape(instruction)}</p>')
        else:
            name, words = line.split(': ', 1)
            if name not in NAMES or not words:
                raise ValueError(line)
            out.append(f'<p class="speech"><span class="name">{escape(name)}:</span> <span class="words">{escape(words)}</span></p>')
    return '\n'.join(out)

if __name__ == '__main__':
    template = (ROOT / 'template.html').read_text(encoding='utf-8')
    assert template.count('<!--PLAY-->') == 1
    result = template.replace('<!--PLAY-->', render((ROOT / 'play.txt').read_text(encoding='utf-8')))
    Path(sys.argv[1]).write_bytes(result.encode('utf-8'))
