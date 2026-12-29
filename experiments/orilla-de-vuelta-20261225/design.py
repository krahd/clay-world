import json
from pathlib import Path
# Four shaft point twill: direction changes at deliberately displaced boundaries.
W,H=96,144
# One continuous threading with several changes of direction, not independent image pixels.
def path(n, turns, initial=0):
    phase=initial; direction=1; seq=[]
    for i in range(n):
        if i in turns: direction*=-1
        seq.append(phase%4)
        phase+=direction
    return seq
thread=path(W,{13,31,46,71,83})
steps=path(H,{17,38,57,81,84,107,128},1)
lifts=[[s,(s+1)%4] for s in steps]
# Yarn bands; slightly different reds remain discrete yarn assignments.
ink='#172b38'; flax='#c9b98d'; dark='#1a2427'; rust='#a94832'; faded='#777e73'; straw='#ded1a9'
warp=[ink if x<43 or x>=77 else flax for x in range(W)]
for x in [0,1,94,95]:warp[x]=dark
for x in [29,30,76]:warp[x]=rust
weft=[flax if y<48 or y>=111 else ink for y in range(H)]
for y in range(48,57):weft[y]=rust
for y in range(81,84):weft[y]=faded
for y in [15,16,126]:weft[y]=straw
D={'title':'Orilla de vuelta','ends':W,'picks':H,'threading':[x+1 for x in thread],'liftplan':[[x+1 for x in l] for l in lifts],'warp':warp,'weft':weft}
Path('draft.json').write_text(json.dumps(D,ensure_ascii=False,separators=(',',':'))+'\n')
