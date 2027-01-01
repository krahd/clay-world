"""Instrument the exact reviewed Artist renderer; isolate original voices, not remixes."""
import hashlib, sys, tempfile, subprocess, csv, json
from pathlib import Path
import numpy as np
from scipy.io import wavfile

base=Path(sys.argv[1]).resolve()
out=Path(sys.argv[2]).resolve() if len(sys.argv)>2 else Path(__file__).resolve().parent
out.mkdir(parents=True,exist_ok=True)
src=(base/'build.py').read_text()
assert hashlib.sha256(src.encode()).hexdigest()== '72b72f92bbc971e02b631a8734c820a2d6c659edddd2a3583802d255de310cbe'
def replace_once(a,b):
    global src
    assert src.count(a)==1,a
    src=src.replace(a,b)
replace_once('events=[]','events=[]\nvoices={v:np.zeros_like(y) for v in ("wood","metal")}')
replace_once('def put(s,start,amp,pan):','def put(s,start,amp,pan,voice):')
replace_once('    y[k:k+n,1]+=s[:n]*amp*np.sin(theta)','    y[k:k+n,1]+=s[:n]*amp*np.sin(theta)\n    voices[voice][k:k+n,0]+=s[:n]*amp*np.cos(theta)\n    voices[voice][k:k+n,1]+=s[:n]*amp*np.sin(theta)')
for v in ('wood','metal'):
    replace_once(f"put(s,start,amp,pan);events.append((start,'{v}'",f"put(s,start,amp,pan,'{v}');events.append((start,'{v}'")
# Use the unchanged renderer through original normalization. No random-number changes.
src=src.split('with tempfile.TemporaryDirectory() as tmp:')[0]
ns={'__file__':str(base/'build.py')}
exec(compile(src,str(base/'build.py'),'exec'),ns)
sr=ns['SR']; y=ns['y']; voices=ns['voices']; peak=ns['peak']
# Apply exact linear reflection/fade operations independently, with shared master gain.
for v,s in voices.items():
    dry=s.copy()
    for delay,gain,cross in [(.023,.105,True),(.041,.07,False),(.079,.045,True),(.131,.022,False)]:
        n=round(delay*sr); s[n:]+=gain*(dry[:-n,::-1] if cross else dry[:-n])
    s[:round(.02*sr)]*=np.linspace(0,1,round(.02*sr))[:,None]
    s[-round(.35*sr):]*=np.linspace(1,0,round(.35*sr))[:,None]
    s*=.80/peak
    del dry
err=float(np.max(np.abs(voices['wood']+voices['metal']-y)))
assert err<1e-12,err
# Exact same master PCM and encode as Artist, to verify instrumented render.
def encode(x,path):
    with tempfile.TemporaryDirectory() as tmp:
        wav=Path(tmp)/'pcm.wav'; wavfile.write(wav,sr,np.round(x*32767).astype(np.int16))
        subprocess.run(['ffmpeg','-hide_banner','-loglevel','error','-y','-i',str(wav),'-map_metadata','-1','-c:a','libmp3lame','-b:a','160k','-write_xing','1',str(path)],check=True)
with tempfile.TemporaryDirectory() as tmp:
    master=Path(tmp)/'master.mp3'; encode(y,master)
    identical=master.read_bytes()==(base/'entre-dos-golpes.mp3').read_bytes()
assert identical,'encoded original mismatch'
# Seven cycles, beginning at b=14 through b=20 (inclusive); common 20 ms edge taper
# solely to avoid a cut click. Keep original pan and gain, no solo normalization.
start=1.1+14*3.01; end=1.1+21*3.01; k=round(start*sr); l=round(end*sr)
for name,s in [('mix',y),*voices.items()]:
    x=s[k:l].copy(); n=round(.02*sr); x[:n]*=np.linspace(0,1,n)[:,None]; x[-n:]*=np.linspace(1,0,n)[:,None]
    encode(x,out/f'{name}.mp3')
# A short-window signal measure, not loudness or perception. Per-subdivision
# peak and 80-ms RMS capture attacks including existing decay and reflections.
def db(x): return 20*np.log10(max(float(x),1e-15))
rows=[]
for b in range(6,34):
    for q in range(7):
        t=1.1+b*3.01+q*.43; k=round(t*sr); l=k+round(.08*sr)
        row={'cycle':b,'subdivision':q,'time_s':round(t,3)}
        for name,s in voices.items():
            x=s[k:l];row[name+'_rms_dbfs']=round(db(np.sqrt(np.mean(x*x))),2);row[name+'_peak_dbfs']=round(db(np.max(np.abs(x))),2)
        rows.append(row)
with (out/'attack-windows.tsv').open('w') as f:
    w=csv.DictWriter(f,fieldnames=list(rows[0]),delimiter='\t');w.writeheader();w.writerows(rows)
summary={'max_reconstruction_error':err,'original_mp3_identical':identical,'excerpt_start_s':start,'excerpt_end_s':end,'excerpt_duration_s':end-start,'notes':'80 ms RMS (both channels), not perceived loudness. Same master gain and pan; no solo normalization. 20 ms excerpt edge fades.'}
for q in range(7):
    a=[r for r in rows if 14<=r['cycle']<=20 and r['subdivision']==q]
    summary[str(q)]={v:round(float(np.median([r[v] for r in a])),2) for v in ('wood_rms_dbfs','metal_rms_dbfs','wood_peak_dbfs','metal_peak_dbfs')}
(out/'validation.json').write_text(json.dumps(summary,indent=2)+'\n'); print(json.dumps(summary,indent=2))
