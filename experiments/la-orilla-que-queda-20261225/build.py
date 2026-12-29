from pathlib import Path
import sys, html, base64
W,H=297,210
INK='#263c3d'; RED='#ae523a'; PAPER='#f7f3e9'
def path(d,stroke=INK,w=.35,fill='none',extra=''):
    return f'<path d="{d}" stroke="{stroke}" stroke-width="{w}" fill="{fill}" stroke-linejoin="round" stroke-linecap="round" {extra}/>'
def poly(pts,fill,stroke='none',w=.3):
    return f'<polygon points="{" ".join(f"{x:.2f},{y:.2f}" for x,y in pts)}" fill="{fill}" stroke="{stroke}" stroke-width="{w}"/>'
def txt(x,y,s,size=3,fill=INK):
    return f'<text x="{x}" y="{y}" font-family="Georgia,serif" font-size="{size}" fill="{fill}">{html.escape(s)}</text>'
def scene():
    a=['<rect x="7" y="12" width="283" height="186" fill="#f7f3e9"/>']
    # Banks of a narrow estuary, drawn from above; the cut lies in the water.
    north=[(7,12),(290,12),(290,65),(265,74),(246,78),(224,87),(204,82),(183,87),(161,84),(140,92),(122,86),(101,91),(79,82),(58,85),(31,76),(7,80)]
    south=[(7,133),(31,128),(53,135),(77,127),(98,132),(120,123),(142,130),(163,119),(184,125),(205,118),(226,125),(247,118),(270,126),(290,119),(290,198),(7,198)]
    for name,pts in [('north',north),('south',south)]:
        a.append(f'<defs><clipPath id="{name}">{poly(pts,"black")}</clipPath></defs>')
        a.append(poly(pts,'#dce1d8',INK,.5))
        a.append(f'<g clip-path="url(#{name})">')
        # Two different masonry fields, deliberately not a repeating texture.
        for k in range(95):
            x=k*3.45-20
            if name=='north':
                a.append(path(f'M {x:.2f} 5 L {x+38:.2f} 101',INK,.16))
            else:
                a.append(path(f'M {x:.2f} 113 L {x-30:.2f} 205',INK,.16))
        a.append('</g>')
    # Long, offset seawalls interrupt the hatch fields.
    a.append(poly([(7,65),(51,61),(84,72),(126,74),(165,67),(208,72),(247,59),(290,55),(290,63),(246,67),(209,80),(165,75),(126,82),(83,80),(50,69),(7,73)],INK))
    a.append(poly([(7,144),(49,146),(80,139),(121,143),(162,132),(199,138),(243,130),(290,138),(290,147),(243,139),(199,147),(163,141),(121,152),(81,148),(49,155),(7,153)],INK))
    # Structures: pitched roofs in plan, with individual internal linework.
    buildings=[(14,18,33,28,0),(61,26,20,31,0),(88,17,41,34,0),(151,18,31,35,0),(197,17,22,40,0),(237,18,43,27,0), (13,163,44,28,1),(79,159,28,30,1),(124,161,30,30,1),(174,155,47,34,1),(247,156,32,35,1)]
    for x,y,w,h,side in buildings:
        a.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{PAPER}" stroke="{INK}" stroke-width=".65"/>')
        a.append(path(f'M {x+1} {y+h/2} H {x+w-1}',INK,.45))
        for j in range(1,int(w/2)):
            xx=x+2*j
            a.append(path(f'M {xx} {y+1} v {h/2-1} M {xx+.6} {y+h/2+.6} v {h/2-1.6}',INK,.19))
        a.append(poly([(x,y),(x+5,y),(x+5,y+h),(x,y+h)],INK))
    # Two landing staircases, neither crosses the physical slit.
    for x,y,sgn in [(56,72,1),(231,135,-1)]:
        a.append(poly([(x-8,y),(x+8,y),(x+8,y+sgn*29),(x-8,y+sgn*29)],PAPER,INK,.6))
        for k in range(1,12): a.append(path(f'M {x-8} {y+sgn*k*2.4:.2f} h 16',INK,.38))
    # A boat and wake, not a bridge. The shape is broken across the cut.
    a.append(path('M 144 103 Q 150 96 167 102 L 171 105 L 166 108 Q 150 113 144 107 Z',INK,.55,PAPER))
    a.append(path('M 149 105 H 166',INK,.35))
    for k in range(3):
        a.append(path(f'M {142-k*3} {104-k*1.4} Q {126-k*4} {100-k*2} {111-k*5} {103-k*2}',INK,.19))
        a.append(path(f'M {142-k*3} {107+k*1.4} Q {126-k*4} {111+k*2} {111-k*5} {108+k*2}',INK,.19))
    # A single red route returns around the left edge rather than crossing the water.
    a.append(path('M 269 40 L 250 49 L 211 60 L 166 57 L 125 64 L 83 61 L 52 51 L 20 55 Q 11 56 11 70 L 11 114 Q 11 131 28 135 L 80 130 L 122 135 L 161 122 L 199 129 L 242 121 L 268 133 L 268 171',RED,.85))
    # Actual cutting endpoints, not a printed cut line. No grid in the picture.
    for x in (74.25,222.75):
        a.append(path(f'M {x} 103.8 v 2.4',RED,.55))
    # Title on the cover, upright in folded orientation.
    a.append(f'<rect x="225" y="181" width="64" height="17" fill="{PAPER}"/>')
    a.append(txt(229,188,'La orilla que queda',4.1))
    return ''.join(a)
def svg(body,view='0 0 297 210',dims='width="297mm" height="210mm"'):
    return f'<svg xmlns="http://www.w3.org/2000/svg" {dims} viewBox="{view}" role="img" aria-label="Two banks of an estuary, with a red route and a boat.">{body}</svg>'
def build(out):
    out=Path(out); out.parent.mkdir(parents=True,exist_ok=True)
    art=scene(); sheet=svg(art)
    # Mini-zine imposition: top 5,4,3,2 inverted; bottom 6,7,8,1 upright.
    layout=[(3,1),(3,0),(2,0),(1,0),(0,0),(0,1),(1,1),(2,1)]
    plates=[]
    for i,(c,row) in enumerate(layout):
        x=c*74.25;y=row*105
        transform=f'translate({-x} {-y})' if row else f'translate(74.25 105) rotate(180) translate({-x} {-y})'
        local=art.replace('id="north"',f'id="north-{i}"').replace('url(#north)',f'url(#north-{i})').replace('id="south"',f'id="south-{i}"').replace('url(#south)',f'url(#south-{i})')
        plates.append(svg(f'<g transform="{transform}">{local}</g>','0 0 74.25 105','width="74.25mm" height="105mm"'))
    # Print sheet in physical A4 at 100%; visual artwork independent of guides.
    b64=base64.b64encode(sheet.encode()).decode()
    pages=''.join(f'<div class="plate" data-page="{i+1}" {"hidden" if i else ""}>{p}</div>' for i,p in enumerate(plates))
    doc=f'''<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>La orilla que queda</title><style>
    *{{box-sizing:border-box}}body{{margin:0;background:#e9e5da;color:#263c3d;font:16px Georgia,serif}}main{{max-width:920px;margin:auto;padding:24px 14px}}h1{{font-size:1.2rem;font-weight:normal;margin:0 0 20px}}.plate{{width:min(100%,340px);margin:auto;background:{PAPER};box-shadow:0 4px 24px #0002}}svg{{display:block;width:100%;height:auto;overflow:hidden}}nav{{display:flex;flex-wrap:wrap;gap:12px;justify-content:center;align-items:center;margin:20px 0}}button,a{{font:inherit;color:inherit;background:transparent;border:1px solid #8b9993;padding:9px 13px;text-decoration:none;cursor:pointer}}button:disabled{{opacity:.35}}#sheet{{background:{PAPER}}}details{{max-width:550px;margin:28px auto;line-height:1.55}}summary{{cursor:pointer}}[hidden]{{display:none!important}}@media print{{@page{{size:A4 landscape;margin:0}}body,main{{background:white;margin:0;padding:0;max-width:none}}main>*{{display:none!important}}#sheet{{display:block!important;width:297mm;height:210mm}}#sheet svg{{width:297mm;height:210mm}}}}
    </style><main><h1>La orilla que queda</h1><div id="book">{pages}</div><div id="sheet" hidden>{sheet}</div><nav><button id="prev">Previous</button><span id="count" aria-live="polite">1 / 8</span><button id="next">Next</button><button id="unfold">Unfold</button></nav><details><summary>Make the paper edition</summary><p>Print the A4 landscape sheet at 100%, one side only. Fold and reopen along the three quarter-width lines and the horizontal centre. Cut only between the two small red marks on the horizontal centre crease (74.25 to 222.75 mm from the left). Fold along the horizontal centre, push the two short ends together until the slit opens into a diamond, then flatten and wrap the four wings into a booklet with the title as the cover. No glue. The line through the boat is a real cut.</p><p><a download="la-orilla-que-queda.svg" href="data:image/svg+xml;base64,{b64}">A4 SVG</a> <button onclick="print()">Print sheet</button></p></details></main><script>
    let page=0,open=false;const plates=[...document.querySelectorAll('.plate')],book=document.querySelector('#book'),sheet=document.querySelector('#sheet'),prev=document.querySelector('#prev'),next=document.querySelector('#next'),unfold=document.querySelector('#unfold'),count=document.querySelector('#count');function update(){{plates.forEach((p,i)=>p.hidden=i!==page);book.hidden=open;sheet.hidden=!open;prev.disabled=open||page===0;next.disabled=open||page===7;count.textContent=open?'One sheet':`${{page+1}} / 8`;unfold.textContent=open?'Fold':'Unfold';}}prev.onclick=()=>{{page=Math.max(0,page-1);update()}};next.onclick=()=>{{page=Math.min(7,page+1);update()}};unfold.onclick=()=>{{open=!open;update()}};update();</script></html>'''
    out.write_text(doc,encoding='utf8');out.with_suffix('.svg').write_text(sheet,encoding='utf8')
if __name__=='__main__':build(sys.argv[1])
