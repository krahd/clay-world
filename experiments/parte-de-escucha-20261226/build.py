import array, base64, html, json, math, pathlib, random, subprocess, sys, tempfile, wave
HERE=pathlib.Path(__file__).resolve().parent
RATE=22050
score=json.loads((HERE/'score.json').read_text())

def say(text, folder):
    if not text: return []
    p=folder/'voice.wav'
    subprocess.run(['espeak','-v','es-la','-s','136','-p','43','-a','74','-w',str(p),text],check=True,stdout=subprocess.DEVNULL)
    with wave.open(str(p),'rb') as w:
        assert (w.getframerate(),w.getnchannels(),w.getsampwidth())==(RATE,1,2)
        x=array.array('h',w.readframes(w.getnframes()))
    if sys.byteorder!='little': x.byteswap()
    return [round(v*.63) for v in x]

def pcm(samples):
    a=array.array('h',samples)
    if sys.byteorder!='little': a.byteswap()
    return a.tobytes()

def wav(path,ch,samples):
    with wave.open(str(path),'wb') as w:
        w.setparams((ch,2,RATE,0,'NONE','not compressed')); w.writeframes(pcm(samples))

def build(out):
    L=[]; R=[]; events=[]
    def span(a,b,tag):
        assert len(a)==len(b); t=len(L); L.extend(a); R.extend(b); events.append((tag,t,len(L)))
    def gap(seconds):
        n=round(seconds*RATE); span([0]*n,[0]*n,'silence')
    def exclusive(x,side):
        span(x,[0]*len(x),side) if side=='left' else span([0]*len(x),x,side)
    def knock(seed, metal=False):
        r=random.Random(seed); n=int(RATE*.22)
        return [round(6700*math.exp(-i/(RATE*(.043 if metal else .025)))*(0.30*r.uniform(-1,1)+.50*math.sin(2*math.pi*(1250 if metal else 340)*i/RATE)+.15*math.sin(2*math.pi*(2030 if metal else 710)*i/RATE))) for i in range(n)]
    gap(2.5)
    with tempfile.TemporaryDirectory() as t:
        d=pathlib.Path(t)
        for j,(common,left,right) in enumerate(score):
            c=say(common,d); span(c,[-v for v in c],'common'); gap(.65)
            if j==3:
                exclusive(knock(5),'left'); gap(.28); exclusive(knock(6),'left'); gap(.66); exclusive(knock(7,True),'right'); gap(.82)
            if left: exclusive(say(left,d),'left'); gap(.48)
            if right: exclusive(say(right,d),'right')
            gap(1.55 if j<6 else 4.5)
    assert all(max(abs(a),abs(b))<=32767 for a,b in zip(L,R))
    for tag,a,b in events:
        if tag=='common': assert all(L[i]+R[i]==0 for i in range(a,b))
        if tag=='left': assert not any(R[a:b])
        if tag=='right': assert not any(L[a:b])
    out.parent.mkdir(parents=True,exist_ok=True)
    master=out.with_suffix('.wav'); sumfile=out.with_name(out.stem+'-suma.wav')
    wav(master,2,(v for pair in zip(L,R) for v in pair)); wav(sumfile,1,((a+b)//2 for a,b in zip(L,R)))
    encoded=base64.b64encode(master.read_bytes()).decode()
    trans=''.join('<section><p class="common">'+html.escape(c)+'</p><p class="left">'+html.escape(l)+'</p><p class="right">'+html.escape(r)+'</p></section>' for c,l,r in score)
    template=(HERE/'player.html').read_text(); out.write_text(template.replace('@@MASTER@@',encoded).replace('@@TRANSCRIPT@@',trans),encoding='utf-8')
    print(json.dumps({'duration_s':len(L)/RATE,'sample_rate':RATE,'common_passages':sum(t=='common' for t,a,b in events),'common_samples':sum(b-a for t,a,b in events if t=='common'),'peak':max(max(map(abs,L)),max(map(abs,R))),'frames':len(L)}))
if __name__=='__main__':build(pathlib.Path(sys.argv[1]))
