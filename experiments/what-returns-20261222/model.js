(function(root){
  'use strict';
  const tones=Object.freeze([50,53,57,60]);
  const capture=4.2, gap=1.6, stretch=1.23, maxNotes=8, minInterval=.12, masterGain=.55;
  function add(notes,pitch,t){
    if(!tones.includes(pitch)||!Number.isFinite(t)||t<0||t>=capture||notes.length>=maxNotes)return false;
    if(notes.length&&t-notes.at(-1).t<minInterval)return false;
    notes.push({pitch,t});return true;
  }
  function reply(notes){
    if(!notes.length)return [];
    const last=notes.at(-1).t;
    return notes.slice().reverse().map(n=>({pitch:124-n.pitch,t:capture+gap+stretch*(last-n.t),side:1}));
  }
  function hz(p){return 440*2**((p-69)/12)}
  // Near and far materials are deliberately different, not an acoustic model.
  function sound(pitch,side,sampleRate){
    const f=hz(pitch),dur=side?2.1:1.45, a=new Float32Array(Math.ceil(dur*sampleRate));
    const modes=side?[[1,1,.62],[2.005,.32,.31],[3.013,.18,.20],[4.42,.11,.12]]:[[1,1,.46],[1.997,.25,.21],[2.74,.17,.15],[4.07,.09,.09]];
    for(let i=0;i<a.length;i++){
      const t=i/sampleRate, env=(1-Math.exp(-t/(side?.016:.006)))*Math.min(1,(dur-t)/.055);
      let v=0;for(const [r,g,d] of modes)v+=g*Math.sin(2*Math.PI*f*r*t)*Math.exp(-t/d);
      a[i]=.13*v*env;
    }
    return a;
  }
  const api={tones,capture,gap,stretch,maxNotes,minInterval,masterGain,add,reply,hz,sound};
  if(typeof module!=='undefined'&&module.exports)module.exports=api;else root.Phrase=api;
})(typeof globalThis!=='undefined'?globalThis:this);
