from pathlib import Path
import json, html
p=Path(__file__).resolve().parent
rows=json.loads((p/'letter.json').read_text())
def sheet(copy=False):
    lines=[]
    for row in rows:
        spans=[]
        for word, transfer in row:
            s=html.escape(word)
            if copy and not transfer:
                spans.append(f'<span class="missing" aria-hidden="true">{s}</span>')
            else:
                spans.append(f'<span>{s}</span>')
        lines.append('<div class="line">'+''.join(spans)+'</div>')
    return '\n'.join(lines)
page='''<!doctype html>
<html lang="es"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>La hoja de abajo</title>
<style>
*{box-sizing:border-box}html{background:#d9d6d0;color:#262723}body{margin:0;padding:36px 24px 50px;font-family:Georgia,serif}header{max-width:1180px;margin:0 auto 24px;display:flex;align-items:baseline;justify-content:space-between;gap:16px}h1{font-weight:400;font-size:19px;letter-spacing:.005em;margin:0}header small{font:11px/1.4 system-ui,sans-serif;color:#696963;letter-spacing:.06em}main{max-width:1180px;margin:auto;display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:22px}.sheet{position:relative;min-width:0;aspect-ratio:0.77;background:#f6f3eb;box-shadow:0 1px 2px #25241926,0 8px 18px #25241914;container-type:inline-size;overflow:hidden}.sheet.copy{background:#eeeae0;box-shadow:0 1px 2px #25241924,0 8px 18px #25241913}.sheet:after{content:"";position:absolute;inset:0;pointer-events:none;opacity:.16;background-image:url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='220' height='220'%3E%3Cfilter id='n'%3E%3CfeTurbulence type='fractalNoise' baseFrequency='.85' numOctaves='3' stitchTiles='stitch'/%3E%3C/filter%3E%3Crect width='100%25' height='100%25' opacity='.25' filter='url(%23n)'/%3E%3C/svg%3E");mix-blend-mode:multiply}.paper{position:absolute;inset:16% 7.5% 10% 7.5%;font-family:'Courier New',Courier,monospace;font-size:3.08cqw;font-weight:400;line-height:1.48;color:#383733;white-space:pre;letter-spacing:-.035em}.copy .paper{color:#465775;text-shadow:.25px .2px .3px #46577560}.line{height:1.48em}.missing{visibility:hidden}.folio{position:absolute;bottom:4%;right:7.5%;font:10px/1.2 Georgia,serif;color:#77736a}.copy .folio{color:#807e77}@media(max-width:800px){body{padding:22px 12px 32px}header{max-width:560px;margin-bottom:17px}main{grid-template-columns:1fr;max-width:560px;gap:18px}}@media print{html{background:white}body{padding:0}header{display:none}main{display:block;max-width:none}.sheet{width:100%;box-shadow:none;break-after:page}.sheet:last-child{break-after:auto}.sheet:after{display:none}}
</style></head><body><header><h1>La hoja de abajo</h1><small>2026</small></header><main><section class="sheet" aria-label="Primera hoja"><div class="paper">'''+sheet()+'''</div><span class="folio" aria-hidden="true">1</span></section><section class="sheet copy" aria-label="Segunda hoja"><div class="paper">'''+sheet(True)+'''</div><span class="folio" aria-hidden="true">2</span></section></main></body></html>'''
# Avoid source-code line breaks introducing anonymous preformatted lines.
page=page.replace('</div>\n<div class="line">','</div><div class="line">')
(p/'preview.html').write_text(page,encoding='utf-8')
