from pathlib import Path
import html,json,sys
p=Path(__file__).resolve().parents[1]
s=json.loads((p/'score.json').read_text())
readings=[]
for side in ('a','b'):
    parts=[]
    for i,movement in enumerate(s['movements'],1):
        rows=[]
        for who,line,wait in movement:
            if side==who:
                rows.append(f'<p class="utterance wait-{wait}">{html.escape(line)}</p>')
            else:
                rows.append(f'<div class="silence wait-{wait}"><span class="sr-only">Other voice unheard.</span></div>')
        parts.append(f'<section class="part" aria-label="Part {i}">'+''.join(rows)+'</section>')
    readings.append(f'<article id="reading-{side}" aria-label="{html.escape(s["speakers"][side])}"'+(' hidden' if side=='b' else '')+'>'+''.join(parts)+'</article>')
Path(sys.argv[1]).write_bytes((p/'template.html').read_text().replace('__READINGS__','\n'.join(readings)).encode())
