from pathlib import Path
import hashlib
import sys
p=Path(__file__).resolve().parent
source=Path(sys.argv[1]) if len(sys.argv)>1 else p/'original.html'
b=source.read_bytes()
expected='8d5183f5178543e8bb0860501a9f8f76bf7b2502fe26e9307b69bf8fb7af6bee'
assert hashlib.sha256(b).hexdigest()==expected, 'Unexpected source edition'
s=b.decode('utf-8')
css='''
/* Laboratory reading mode. Only presentation is changed. */
main{max-width:min(579px,calc((100% - 22px)/2));display:block}header{max-width:min(579px,calc((100% - 22px)/2))}main .sheet[hidden]{display:none!important}
.reading-controls{max-width:min(579px,calc((100% - 22px)/2));margin:18px auto 0;display:flex;justify-content:space-between;align-items:center;gap:16px;font:13px/1.4 system-ui,sans-serif;color:#51514b}
.reading-controls button{font:inherit;color:inherit;background:transparent;border:1px solid #77736a;padding:9px 13px;cursor:pointer;min-height:44px}
.reading-controls button:focus-visible{outline:2px solid #465775;outline-offset:3px}
@media(max-width:800px){main,header,.reading-controls{max-width:560px}}
@media print{main{max-width:none}main .sheet[hidden]{display:block!important}.reading-controls{display:none}}
'''
# Preserve the original sheet contents and CSS exactly, adding a presentation layer.
s=s.replace('</style>',css+'</style>',1)
s=s.replace('<section class="sheet copy" aria-label="Segunda hoja">','<section class="sheet copy" aria-label="Segunda hoja" hidden>',1)
controls='''<nav class="reading-controls" aria-label="Hojas"><button type="button" id="turn" aria-controls="sheets">Levantar la hoja</button><span id="position" aria-live="polite">1 / 2</span></nav>
<script>
const sheets = [...document.querySelectorAll('main .sheet')];
const turn = document.getElementById('turn');
const position = document.getElementById('position');
let lower=false;
turn.addEventListener('click',()=>{
  lower=!lower; sheets[0].hidden=lower; sheets[1].hidden=!lower;
  turn.textContent=lower?'Volver a la primera hoja':'Levantar la hoja';
  position.textContent=lower?'2 / 2':'1 / 2';
  window.scrollTo({top:0,behavior:'instant'});
});
</script>'''
s=s.replace('<main>','<main id="sheets">',1).replace('</main></body>','</main>'+controls+'</body>',1)
(p/'candidate.html').write_text(s,encoding='utf-8')
