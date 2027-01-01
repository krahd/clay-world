from pathlib import Path
import json, re, math, html, base64, wave, subprocess, xml.etree.ElementTree as ET
import numpy as np
import mido

root=Path(__file__).resolve().parent
s=json.loads((root/'score.json').read_text())
beat=60/s['tempo']; unit=beat/2
notes=[]; pedals=[]
def pitch(p):
    m=re.fullmatch(r'([A-G])([b#]?)([0-8])',p); assert m,p
    a,b,c=m.groups(); return 12*(int(c)+1)+dict(C=0,D=2,E=4,F=5,G=7,A=9,B=11)[a]+dict(b=-1,**{'#':1,'':0})[b]
def events(st):
    t=0
    for q in st.split():
        p,d=q.split(':'); d=int(d); yield t,p.split('+'),d; t+=d
    assert t==6,st
for i,b in enumerate(s['bars']):
    for voice in ('a','b'):
        for t,ps,d in events(b[voice]):
            if ps==['r']:continue
            nums=[pitch(p) for p in ps]; assert max(nums)-min(nums)<=12
            for p,n in zip(ps,nums):
                # phrase emphasis is slight; no algorithmic composition of notes
                vel=b['v'+voice]+(2 if t==0 else -1 if t==5 else 0)
                notes.append((i*6+t,i*6+t+d,n,vel,voice,p))
    for lo,hi in b['pedal']:
        assert 0<=lo<hi<=6; pedals.append((i*6+lo,i*6+hi))
for a in notes:
    for b in notes:
        if a[4]!=b[4] and a[2]==b[2]: assert not (a[0]<b[1] and b[0]<a[1]),(a,b)

# One part, two staves, independent hands. All pedal directions belong to B.
score=ET.Element('score-partwise',version='4.0'); ET.SubElement(score,'work'); ET.SubElement(score.find('work'),'work-title').text=s['title']
pl=ET.SubElement(score,'part-list'); sp=ET.SubElement(pl,'score-part',id='P1'); ET.SubElement(sp,'part-name').text='Piano — dos personas'; part=ET.SubElement(score,'part',id='P1')
def node(parent,tag,value=None,**attrs):
    n=ET.SubElement(parent,tag,attrs); n.text=None if value is None else str(value); return n
for i,b in enumerate(s['bars']):
    me=node(part,'measure',number=str(i+1))
    if i==0:
        at=node(me,'attributes'); node(at,'divisions',2); k=node(at,'key'); node(k,'fifths',0); ti=node(at,'time');node(ti,'beats',3);node(ti,'beat-type',4);node(at,'staves',2)
        for j,sg,ln in [(1,'G',2),(2,'F',4)]: c=node(at,'clef',number=str(j));node(c,'sign',sg);node(c,'line',ln)
        di=node(me,'direction',placement='above');dt=node(di,'direction-type');met=node(dt,'metronome');node(met,'beat-unit','quarter');node(met,'per-minute',s['tempo']);node(di,'staff',1);node(di,'sound',tempo=str(s['tempo']))
    for j,v in [(1,'a'),(2,'b')]:
        if j==2:
            bk=node(me,'backup');node(bk,'duration',6)
            for lo,hi in b['pedal']:
                for typ,off in [('start',lo),('stop',hi)]:
                    di=node(me,'direction',placement='below'); dt=node(di,'direction-type'); node(dt,'pedal',type=typ,line='yes');node(di,'offset',off);node(di,'staff',2)
        if i in (0,4,8,12,16,20,22):
            di=node(me,'direction',placement='above' if j==1 else 'below');dt=node(di,'direction-type');d=node(dt,'dynamics');node(d, ('mp','mp','p','mp','mf','mp','p')[(0,4,8,12,16,20,22).index(i)] if j==1 else ('p','p','mp','mf','mp','p','pp')[(0,4,8,12,16,20,22).index(i)]);node(di,'staff',j)
        for t,ps,d in events(b[v]):
            for ix,p in enumerate(ps):
                no=node(me,'note');
                if ix:node(no,'chord')
                if p=='r':node(no,'rest')
                else:
                    mt=re.fullmatch(r'([A-G])([b#]?)([0-8])',p); st,al,octv=mt.groups(); pi=node(no,'pitch');node(pi,'step',st)
                    if al:node(pi,'alter',-1 if al=='b' else 1)
                    node(pi,'octave',octv)
                node(no,'duration',d);node(no,'voice',j);node(no,'type',{1:'eighth',2:'quarter',3:'quarter',4:'half',6:'half'}[d]);
                if d in (3,6):node(no,'dot')
                node(no,'staff',j)
    if i==len(s['bars'])-1: ba=node(me,'barline',location='right');node(ba,'bar-style','light-heavy')
ET.indent(score); (root/'score.musicxml').write_bytes(b'<?xml version="1.0" encoding="UTF-8"?>\n'+ET.tostring(score,encoding='utf-8'))

# MIDI: all notes on the same instrument/channel, same global damper.
mid=mido.MidiFile(ticks_per_beat=480);tr=mido.MidiTrack();mid.tracks.append(tr)
tr.append(mido.MetaMessage('set_tempo',tempo=mido.bpm2tempo(s['tempo'])));tr.append(mido.MetaMessage('time_signature',numerator=3,denominator=4));tr.append(mido.Message('program_change',program=0))
seq=[]
for st,en,n,vel,v,p in notes:
    seq += [(st,2,mido.Message('note_on',note=n,velocity=vel)),(en,0,mido.Message('note_off',note=n,velocity=0))]
for st,en in pedals:seq += [(st,1,mido.Message('control_change',control=64,value=127)),(en,0,mido.Message('control_change',control=64,value=0))]
prev=0
for t,order,msg in sorted(seq,key=lambda x:(x[0],x[1])):
    tick=t*240;tr.append(msg.copy(time=tick-prev));prev=tick
mid.save(root/'score.mid')

# Original additive reference rendering, not a recording or a physical piano model.
fs=24000; duration=len(s['bars'])*6*unit+3; audio=np.zeros((int(fs*duration),2),dtype=np.float32)
for ix,(st,en,n,vel,v,p) in enumerate(notes):
    effective=en
    for a,b in pedals:
        if a<en<b:effective=max(effective,b);break
    # A repeated pitch on the same key terminates the previous held key envelope.
    later=[q[0] for q in notes if q[2]==n and q[0]>=en and q[0]>st]
    if later:effective=min(effective,min(later))
    hold=(effective-st)*unit; start=round(st*unit*fs); N=min(len(audio)-start,round((hold+1.1)*fs));t=np.arange(N,dtype=np.float64)/fs
    f=440*2**((n-69)/12); y=np.zeros(N)
    for h,amp in enumerate([1,.51,.29,.14,.095,.055,.028],1):
        freq=f*h*math.sqrt(1+0.00021*h*h)
        if freq>fs*.47:continue
        decay=(1.8+.28*(60/n))/(h**.67)
        y+=amp*np.sin(2*np.pi*freq*t+.13*h)*np.exp(-t/decay)
    y*=np.minimum(1,t/.008)*np.exp(-np.maximum(0,t-hold)/.18)*(vel/100)**1.5
    pan=.42+.14*(n-48)/36;pan=np.clip(pan,.29,.71)
    audio[start:start+N,0]+=y*np.sqrt(1-pan);audio[start:start+N,1]+=y*np.sqrt(pan)
audio*=.85/np.max(np.abs(audio))
with wave.open(str(root/'reference.wav'),'wb') as w:w.setnchannels(2);w.setsampwidth(2);w.setframerate(fs);w.writeframes((audio*32767).astype('<i2').tobytes())
subprocess.run(['ffmpeg','-hide_banner','-loglevel','error','-y','-i',str(root/'reference.wav'),'-map_metadata','-1','-c:a','libmp3lame','-b:a','128k',str(root/'reference.mp3')],check=True)
(root/'reference.wav').unlink()

# Graphic reading score: each cell is one eighth note; no visualisation during playback.
# Native MusicXML supplies normal notation for musicians who prefer it.
def esc(x):return html.escape(str(x))
def data(name,mime):return 'data:'+mime+';base64,'+base64.b64encode((root/name).read_bytes()).decode()
rows=[]
for k in range(0,len(s['bars']),4):
    bsvg=[]
    for j,b in enumerate(s['bars'][k:k+4]):
        x=42+j*218; cw=34
        bsvg.append(f'<text x="{x}" y="19" font-size="11" fill="#777">{k+j+1:02}</text>')
        for u in range(7):
            xx=x+u*cw; bsvg.append(f'<path d="M{xx},27 V137" stroke="{ "#a39e95" if u in (0,6) else "#ddd8d0" if u%2 else "#bcb6ab"}" stroke-width="{1 if u%2 else 1.2}"/>')
        for v,yy in [('a',40),('b',90)]:
            for st,ps,d in events(b[v]):
                if ps==['r']:continue
                xx=x+st*cw+2;ww=d*cw-4;col='#302e2b' if v=='a' else '#766e60'
                bsvg.append(f'<rect x="{xx}" y="{yy}" width="{ww}" height="32" rx="1" fill="{col}"/>')
                for z,p in enumerate(ps):
                    bsvg.append(f'<text x="{xx+5}" y="{yy+(20 if len(ps)==1 else 12+13*z)}" font-size="12" fill="#fff">{esc(p.replace("b","♭"))}</text>')
        for a,c in b['pedal']:
            bsvg.append(f'<path d="M{x+a*cw+2},149 v7 H{x+c*cw-2} v-7" fill="none" stroke="#69512e" stroke-width="2"/>')
    labels='<text x="8" y="61">A</text><text x="8" y="111">B</text><text x="8" y="155" font-size="10">Ped.</text>'
    rows.append('<svg class="system" role="img" aria-label="Compases '+str(k+1)+' a '+str(k+4)+'" viewBox="0 0 925 170" xmlns="http://www.w3.org/2000/svg" font-family="system-ui,sans-serif" font-size="13" fill="#302e2b">'+labels+''.join(bsvg)+'</svg>')
# A complete text equivalent for each system, no JavaScript or network.
textrows=[]
for i,b in enumerate(s['bars']):
    def line(v):return ' · '.join(('silencio' if p==['r'] else '+'.join(p))+f' ({d})' for t,p,d in events(b[v]))
    textrows.append(f'<tr><th>{i+1}</th><td>{esc(line("a"))}</td><td>{esc(line("b"))}</td><td>{esc(", ".join(str(a)+"–"+str(z) for a,z in b["pedal"]))}</td></tr>')
page='''<!doctype html><html lang="es"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>Un solo pedal</title><style>
*{box-sizing:border-box}body{margin:0;background:#f7f5ef;color:#302e2b;font-family:Georgia,serif}main{max-width:1050px;margin:auto;padding:48px 30px 60px}h1{font-size:clamp(32px,5vw,56px);font-weight:400;letter-spacing:-.025em;margin:0 0 6px}p{line-height:1.55;max-width:720px}h2{font-size:22px;font-weight:400}small,summary,nav,.key{font-family:system-ui,sans-serif}a{color:inherit;text-underline-offset:3px}audio{width:min(100%,480px);display:block;margin:12px 0}nav{display:flex;gap:20px;flex-wrap:wrap;font-size:14px}.sheet{margin-top:32px;border-top:1px solid #bcb6ab;padding-top:10px}.system{display:block;width:100%;min-width:710px;margin:10px 0}.scroll{overflow-x:auto}.key{font-size:13px;color:#615b51}table{border-collapse:collapse;width:100%;font-size:14px}th,td{padding:8px;text-align:left;border-bottom:1px solid #ddd5c9}details{margin-top:30px}@media(max-width:600px){main{padding:24px 16px}}@media print{body{background:white}main{max-width:none;margin:0;padding:0}.system{min-width:0;break-inside:avoid;margin:4px 0}.sheet{margin-top:8px}.screen,details{display:none}h1{font-size:34px}p{font-size:11pt}h2{font-size:14pt} .scroll{overflow:visible}@page{size:A4 landscape;margin:12mm}}
</style></head><body><main><header><small>1 de enero de 2027</small><h1>Un solo pedal</h1><p>Para dos personas en un piano, una mano cada una.<br>3/4 · negra = 68</p></header><p>A se sienta a la derecha y toca con la mano derecha. B se sienta a la izquierda y toca con la izquierda y acciona el pedal de resonancia. No es necesario que se miren. A no indica los cambios de pedal. Soltar las teclas a su valor escrito, aunque sigan resonando. En el último compás, dejar morir el sonido después de levantar el pedal.</p><section class="screen"><h2>Referencia sonora</h2><audio controls preload="none" src="@@AUDIO@@"></audio><small>Síntesis de referencia; no es una grabación de piano.</small><nav><a href="@@XML@@" download="un-solo-pedal.musicxml">Partitura MusicXML</a><a href="@@MIDI@@" download="un-solo-pedal.mid">MIDI</a><a href="@@AUDIO@@" download="un-solo-pedal.mp3">MP3</a></nav></section><section class="sheet"><h2>Partitura de lectura</h2><p class="key">Cada columna = corchea. C4 = do central. Una nota sobre otra: simultáneas. Un espacio vacío: silencio. La línea inferior indica el pedal. Compases 1–8: A mp, B p; 9–16: A p–mp, B mp–mf; 17–20: A mf, B mp; 21–24: disminuir hasta pp.</p><div class="scroll">@@SYSTEMS@@</div></section><details><summary>Partitura textual completa</summary><p>Cada número entre paréntesis es la duración en corcheas. Pedal: posición inicial y final, contadas desde cero en cada compás.</p><div class="scroll"><table><thead><tr><th>Compás</th><th>A</th><th>B</th><th>Pedal</th></tr></thead><tbody>@@TEXTROWS@@</tbody></table></div></details></main></body></html>'''
values=dict([('AUDIO',data('reference.mp3','audio/mpeg')),('XML',data('score.musicxml','application/vnd.recordare.musicxml+xml')),('MIDI',data('score.mid','audio/midi')),('SYSTEMS',''.join(rows)),('TEXTROWS',''.join(textrows))]);page=re.sub(r'@@([A-Z]+)@@',lambda m:values[m.group(1)],page)
(root/'preview.html').write_text(page,encoding='utf-8')
print(f'{len(notes)} notes; {len(pedals)} pedal intervals; {duration:.2f} s; peak {np.max(np.abs(audio)):.3f}')
