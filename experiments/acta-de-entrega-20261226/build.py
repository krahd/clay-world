from pathlib import Path
import html,sys
p=Path(__file__).parent
lines=(p/'work.txt').read_text().splitlines()
out=[]
for line in lines:
    if not line: continue
    if line.startswith('# '): out.append('<h1>'+html.escape(line[2:])+'</h1>')
    elif line.startswith('## '): out.append('<p class="subtitle">'+html.escape(line[3:])+'</p>')
    elif line.startswith('['): out.append('<p class="direction">'+html.escape(line[1:-1])+'</p>')
    elif ' | ' in line:
        name,words=line.split(' | ',1)
        out.append('<p class="speech"><b>'+html.escape(name)+'</b> <span>'+html.escape(words)+'</span></p>')
    else: out.append('<p>'+html.escape(line)+'</p>')
page='''<!doctype html><html lang="es"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>Acta de entrega</title><style>
:root{color-scheme:light dark;background:#f4f1e8;color:#24231f}*{box-sizing:border-box}body{margin:0;font:19px/1.55 Georgia,serif}main{max-width:800px;margin:0 auto;padding:clamp(22px,6vw,70px)}h1{font-weight:400;font-size:clamp(2.2rem,7vw,4rem);line-height:1.12;margin:0 0 .4em;letter-spacing:-.035em}.subtitle{font:13px/1.4 system-ui,sans-serif;letter-spacing:.09em;text-transform:uppercase;margin:0 0 3rem}p{margin:.7em 0}.speech{display:grid;grid-template-columns:6.3rem minmax(0,1fr);gap:1rem;margin:.65em 0}.speech b{font:600 .67em/2.3 system-ui,sans-serif;letter-spacing:.04em}.direction{font-style:italic;margin:1.45em 0 1.45em 7.3rem;color:#655f53}.direction:last-child{margin:3rem 0;text-align:center} @media(max-width:520px){body{font-size:18px}.speech{display:block}.speech b{margin-right:.45rem}.direction{margin-left:1.1rem}}@media(prefers-color-scheme:dark){:root{background:#201f1c;color:#efebe1}.direction{color:#c2b9a8}}@media print{:root{background:white;color:black}.direction{color:#444}main{padding:0;max-width:none}.speech{break-inside:avoid}}
</style></head><body><main>'''+ '\n'.join(out)+'</main></body></html>\n'
Path(sys.argv[1]).write_text(page,encoding='utf-8')
