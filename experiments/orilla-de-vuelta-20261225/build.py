import json,sys,html,base64,csv,io,itertools
from pathlib import Path
root=Path(__file__).resolve().parent
D=json.loads((root/'draft.json').read_text()); w,h=D['ends'],D['picks']
assert len(D['threading'])==len(D['warp'])==w and len(D['liftplan'])==len(D['weft'])==h
assert set(D['threading'])=={1,2,3,4} and all(len(set(l))==2 and set(l)<={1,2,3,4} for l in D['liftplan'])
m=[[t in l for t in D['threading']] for l in D['liftplan']]
assert max(len(list(g)) for row in m for _,g in itertools.groupby(row))<=3
assert max(len(list(g)) for col in zip(*m) for _,g in itertools.groupby(col))<=3

def face(reverse=False):
    # A vertical-axis turn mirrors the order of warp ends as well as exchanging the visible yarn.
    paths={}
    for y,row in enumerate(m):
        cols=range(w-1,-1,-1) if reverse else range(w)
        colors=[D['warp'][x] if row[x]!=reverse else D['weft'][y] for x in cols]
        pos=0
        for c,g in itertools.groupby(colors):
            n=len(list(g)); paths.setdefault(c,[]).append(f'M{pos} {y}h{n}v1h-{n}z');pos+=n
    return ''.join(f'<path fill="{c}" d="{"".join(p)}"/>' for c,p in paths.items())

# A loom-neutral plan: exact shaft/thread assignments and exact lifts. No machine settings.
s=io.StringIO();out=csv.writer(s,lineterminator='\n');out.writerow(['end','shaft','warp_color']);out.writerows((i+1,t,D['warp'][i]) for i,t in enumerate(D['threading']));out.writerow([]);out.writerow(['pick','lift_shaft_a','lift_shaft_b','weft_color']);out.writerows((i+1,*l,D['weft'][i]) for i,l in enumerate(D['liftplan']))
plan=s.getvalue(); uri='data:text/csv;base64,'+base64.b64encode(plan.encode()).decode()
template=(root/'template.html').read_text(); result=template.replace('@@FRONT@@',face()).replace('@@BACK@@',face(True)).replace('@@PLAN@@',uri)
assert '@@' not in result
Path(sys.argv[1]).write_text(result)
