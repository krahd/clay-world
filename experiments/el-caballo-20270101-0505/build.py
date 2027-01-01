from pathlib import Path
from html import escape
p=Path(__file__).resolve().parent
blocks=(p/'obra.txt').read_text().strip().split('\n\n')
body=[]
for b in blocks[2:]:
    if b.startswith('['): body.append('<p class="direction">'+escape(b)+'</p>')
    else:
        name, sep, line=b.partition('. ')
        body.append('<p class="speech"><strong>'+escape(name)+'</strong> '+escape(line)+'</p>' if sep else '<p>'+escape(b)+'</p>')
html='''<!doctype html><html lang="es"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>El caballo</title><style>
:root{color-scheme:light}body{margin:0;background:#faf8f3;color:#24221e;font-family:Georgia,serif;font-size:19px;line-height:1.6}main{max-width:37rem;margin:0 auto;padding:clamp(32px,8vw,100px) 24px 100px}h1{font-weight:normal;font-size:clamp(42px,8vw,68px);line-height:1.1;margin:0 0 15px}.sub{font-size:16px;margin:0 0 48px;color:#68625b}.speech{margin:0 0 .4em}.speech strong{font-family:system-ui,sans-serif;font-size:.64em;letter-spacing:.055em;font-weight:650;margin-right:.5em}.direction{font-style:italic;color:#615b52;margin:1.45em 0}@media print{body{background:white}main{padding:0;max-width:none}.speech,.direction{break-inside:avoid}}
</style><main><h1>El caballo</h1><p class="sub">Escena para dos intérpretes.</p>'''+ '\n'.join(body)+'</main></html>\n'
(p/'preview.html').write_text(html)
