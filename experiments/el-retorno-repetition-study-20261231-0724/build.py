"""Controlled audio cue comparison; not a performance. Python 3, numpy/scipy, espeak, ffmpeg."""
import json, subprocess, tempfile, pathlib
import numpy as np
from scipy.io import wavfile
from scipy.signal import butter, sosfilt
P=pathlib.Path(__file__).resolve().parent
SR=22050; D=34

def speech(text,voice,pitch):
    with tempfile.TemporaryDirectory() as td:
        f=pathlib.Path(td)/'voice.wav'
        subprocess.run(['espeak','-v',voice,'-s','150','-p',str(pitch),'-w',str(f),text],check=True)
        rate,x=wavfile.read(f); assert rate==SR
        x=x.astype(float)/32768
        nz=np.flatnonzero(abs(x)>.004)
        x=x[max(0,nz[0]-110):min(len(x),nz[-1]+221)]
        x=x/max(abs(x))*.32
        return x

def pa(x):
    y=sosfilt(butter(2,[280,3400],btype='bandpass',fs=SR,output='sos'),x)
    # Same exact signal for each replay, including a quiet fixed reflection.
    d=int(.053*SR); out=np.pad(y,(0,d));out[d:]+=y*.17
    return out*.83

def insert(track,t,x):
    n=round(t*SR); assert n+len(x)<=len(track); track[n:n+len(x)]+=x

def cut(x,seconds):
    n=round(seconds*SR); y=x[:n].copy();y[-88:]*=np.linspace(1,0,88);return y

rng=np.random.default_rng(2724); t=np.arange(SR*D)/SR
# An unresolved mechanical sound, not a simulation of the stated room.
bed=.012*np.sin(2*np.pi*59.7*t)+.006*np.sin(2*np.pi*119.4*t+.8)+.007*sosfilt(butter(2,190,fs=SR,output='sos'),rng.normal(0,1,len(t)))
q=pa(speech('¿Hasta qué hora precisás que me quede?','es-la',43))
assert len(q)/SR<4
common=bed.copy()
lines=[(0,'IRENE','Cinco minutos más. Ahora podés hacer lo tuyo.','es-la+f3',53),(9.1,'NÉSTOR','¿Qué?','es-la',43),(24.3,'IRENE','¿Y ahora?','es-la+f3',53),(29.1,'IRENE','Néstor.','es-la+f3',53)]
for onset,_,text,voice,pitch in lines:insert(common,onset,speech(text,voice,pitch))
for onset in [5.1,11.0]:insert(common,onset,q)
insert(common,26.4,cut(q,len(q)/SR*.5))
a=common.copy();insert(a,16,q);b=common.copy()
scale=.82/max(np.max(abs(a)),np.max(abs(b)))
a=np.rint(a*scale*32767).astype(np.int16);b=np.rint(b*scale*32767).astype(np.int16)
mask=np.flatnonzero(a!=b); start=int(mask.min());end=int(mask.max())+1
assert start>=16*SR and end<=16*SR+len(q)
assert np.array_equal(a[:16*SR],b[:16*SR]) and np.array_equal(a[16*SR+len(q):],b[16*SR+len(q):])
with tempfile.TemporaryDirectory() as td:
    for name,samples in [('a-score',a),('b-subtraction',b)]:
        wav=pathlib.Path(td)/(name+'.wav');wavfile.write(wav,SR,samples)
        subprocess.run(['ffmpeg','-v','error','-y','-i',str(wav),'-codec:a','libmp3lame','-b:a','96k',str(P/(name+'.mp3'))],check=True)
        subprocess.run(['ffmpeg','-v','error','-i',str(P/(name+'.mp3')),'-f','null','-'],check=True)
metadata={'sample_rate':SR,'duration_seconds':D,'question_seconds':len(q)/SR,'cut_seconds':len(q)/SR*.5,'full_replay_onsets_a':[5.1,11,16],'full_replay_onsets_b':[5.1,11],'cut_replay_onset_both':26.4,'difference_sample_range_half_open':[start,end],'different_samples':len(mask),'pcm_identical_outside_removed_replay':True,'note':'PCM comparison before independent MP3 encoding; no listening or spatial simulation.'}
(P/'evidence.json').write_text(json.dumps(metadata,indent=2)+'\n')
print(json.dumps(metadata,indent=2))
