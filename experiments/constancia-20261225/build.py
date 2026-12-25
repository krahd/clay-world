from pathlib import Path
import html,sys
ROOT=Path(__file__).resolve().parent

def render():
    paragraphs=(ROOT/'statement.txt').read_text(encoding='utf-8').strip().split('\n\n')
    full=[]; residue=[]; readings=[]
    for paragraph in paragraphs:
        chunks=paragraph.split('|')
        assert len(chunks)%2==1 and len(chunks)>1
        def spans(hidden=False):
            return ''.join('<span class="'+('kept' if i%2 else 'omitted')+'"'+(' aria-hidden="true"' if hidden and not i%2 else '')+'>'+html.escape(c)+'</span>' for i,c in enumerate(chunks))
        full.append('<p>'+spans()+'</p>')
        residue.append('<p>'+spans(True)+'</p>')
        readings.append('<p>'+html.escape(' '.join(c.strip() for c in chunks[1::2]))+'</p>')
    template=(ROOT/'template.html').read_text(encoding='utf-8')
    return template.replace('@@FULL@@','\n'.join(full)).replace('@@RESIDUE@@','\n'.join(residue)).replace('@@READING@@','\n'.join(readings))
if __name__=='__main__':
    Path(sys.argv[1]).write_text(render(),encoding='utf-8')
