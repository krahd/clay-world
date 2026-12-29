"""Original fixed electroacoustic score. Python 3 + NumPy + FFmpeg."""
from pathlib import Path
import numpy as np, subprocess, wave, base64, json, tempfile
ROOT=Path(__file__).resolve().parent
P=ROOT
SR=44100; D=82
out=np.zeros((SR*D,2),np.float64)
# start, end, underlying frequency at start/end, partial, amplitude, pan, phase
# Spectral lines initially belong to different pitch fields. Later they converge.
score=[
(0.6,11.8,43,43,9,.085,-.60,.1),(2.3,14.0,57,55,7,.067,.46,1.8),
(6.7,16.5,43,43,13,.045,.22,2.3),(9.1,21.2,51,48,5,.092,-.32,.6),
(13.0,23.0,58,48,11,.041,.55,1.2),(16.7,25.5,40,48,8,.071,-.1,2.7),
(20.0,33.0,48,48,5,.11,-.26,0.0),(20.8,32.8,48,48,6,.095,.20,.2),
(22.0,33.8,48,48,7,.073,-.12,.4),(23.4,33.2,48,48,8,.052,.1,.6),
(26.4,31.2,48,48,11,.026,.40,1.1),
(32.5,44.0,48,41,5,.085,-.50,.5),(33.0,44.5,48,54,6,.083,.38,1.4),
(34.0,41.5,48,48,7,.045,.05,2.1),(36.8,45.0,48,39,9,.042,-.1,2.8),
(45.0,50.0,53,53,13,.038,.54,2.4),
(49.0,60.0,39,39,6,.091,-.26,.4),(50.2,61.0,39,39,7,.080,.24,.5),
(51.4,61.8,39,39,8,.063,-.12,.7),(53.0,62.0,39,39,9,.046,.12,.9),
(55.4,62.0,39,39,11,.022,.27,1.4),
(61.0,72.0,39,46,6,.085,-.22,.1),(61.0,72.0,39,46,7,.078,.20,.2),
(61.0,72.0,39,46,8,.057,-.10,.3),(61.0,72.0,39,46,9,.043,.11,.4),
(61.0,72.0,39,46,10,.026,.25,.5),
(71.0,80.0,46,46,6,.062,-.22,.1),(71.0,80.6,46,46,7,.056,.20,.2),
(71.0,78.1,46,46,8,.04,-.10,.3),(71.0,76.3,46,46,9,.032,.11,.4),
(71.0,74.6,46,46,10,.021,.25,.5)]
# Long overlapping breath shapes, no hard attacks. Shared phase trajectories in coherent fields.
for j,(a,b,f0,f1,n,amp,pan,phase) in enumerate(score):
    start=round(a*SR); stop=round(b*SR); t=np.arange(stop-start)/SR; L=b-a
    # raised cosine fades; long body with slow slight independent motion
    attack=min(2.1,L*.32); release=min(3.4,L*.39)
    env=np.sin(np.pi/2*np.minimum(1,t/attack))**2*np.sin(np.pi/2*np.minimum(1,(L-t)/release))**2
    freq=f0+(f1-f0)*(t/L)
    cycles=n*(f0*t+(f1-f0)*t*t/(2*L))
    s=amp*env*(.94+.06*np.cos(2*np.pi*(.13+.017*(j%5))*t+phase))*np.sin(2*np.pi*cycles+phase)
    # equal power panning, deliberately narrow for pitch fusion at convergences
    out[start:stop,0]+=s*np.cos((pan+1)*np.pi/4)
    out[start:stop,1]+=s*np.sin((pan+1)*np.pi/4)
# Sparse linear early reflections, not a modulated effect that generates combination frequencies.
dry=out.copy()
for delay,gain,swap in [(0.031,.12,True),(.057,.09,False),(.091,.07,True),(.143,.045,False),(.227,.025,True)]:
    k=round(delay*SR);out[k:]+=gain*(dry[:-k,::-1] if swap else dry[:-k])
peak=float(np.max(np.abs(out)));out*=.77/peak
pcm=np.rint(out*32767).astype('<i2')
with tempfile.TemporaryDirectory() as td:
    master=Path(td)/'master.wav'
    with wave.open(str(master),'wb') as w:
        w.setnchannels(2);w.setsampwidth(2);w.setframerate(SR);w.writeframes(pcm.tobytes())
    subprocess.run(['ffmpeg','-hide_banner','-loglevel','error','-y','-i',str(master),'-map_metadata','-1','-c:a','libmp3lame','-b:a','192k',str(P/'audio.mp3')],check=True)
# Audio page is independent of hosting, no JS, network or analytics.
html='''<!doctype html><html lang="es"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>La frecuencia ausente</title><style>:root{color-scheme:dark;background:#191a19;color:#e1dfd7;font-family:Georgia,serif}body{margin:0;min-height:100svh;display:grid;place-items:center}main{box-sizing:border-box;width:min(100%,38rem);padding:3rem 2rem 4rem}h1{font-size:clamp(2rem,7vw,3.5rem);font-weight:400;letter-spacing:-.04em;line-height:1.08;margin:0 0 3rem}audio{display:block;width:100%;margin:0}p{font: .85rem system-ui,sans-serif;color:#a8a69d;letter-spacing:.04em;margin:1rem 0}</style><main><h1>La frecuencia ausente</h1><audio controls preload="metadata" aria-label="La frecuencia ausente, composición electroacústica" src="data:audio/mpeg;base64,DATA"></audio><p>1′22″</p></main></html>'''
(P/'index.html').write_text(html.replace('DATA',base64.b64encode((P/'audio.mp3').read_bytes()).decode()),encoding='utf-8')
(P/'README.md').write_text('# La frecuencia ausente\n\nOriginal 82-second electroacoustic composition, 28 December 2026. A fixed score of partials, moving between unrelated spectra and shared harmonic series. No samples or external assets. Open index.html or play audio.mp3. `python build.py` (Python 3, NumPy, FFmpeg/libmp3lame) rebuilds both.\n',encoding='utf-8')
# Verify that the intended low fundamentals are not explicitly synthesised; inspect band energy, not human perception.
x=np.fft.rfft(out[:,0]); hz=np.fft.rfftfreq(len(out),1/SR)
report={'duration':D,'sample_rate':SR,'events':len(score),'peak':float(np.max(np.abs(out))),'rms':float(np.sqrt(np.mean(out**2))), 'minimum_scored_frequency_hz':min(min(e[2],e[3])*e[4] for e in score),'below_150_hz_energy_ratio':float(np.sum(abs(x[hz<150])**2)/np.sum(abs(x)**2))}
print(report)
