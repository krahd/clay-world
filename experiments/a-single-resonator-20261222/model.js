'use strict';
const Voices = (()=>{
  const TAU=Math.PI*2;
  const clamp=(x,a,b)=>Math.max(a,Math.min(b,x));
  function ringRadius(ring,phase){const t=phase*TAU;return ring.r+.005*Math.sin(3*t+ring.phase)+.003*Math.sin(7*t+ring.phase)}
  function weights(score,r,phase){
    return score.rings.map(ring=>{const d=Math.abs(r-ringRadius(ring,phase))/.15;return d>=1?0:Math.cos(d*Math.PI/2)**2});
  }
  function crossings(score,a,b){
    if(a===b)return [];
    const lo=Math.min(a,b),hi=Math.max(a,b),forward=b>a,out=[];
    for(let k=Math.floor(lo)-1;k<=Math.floor(hi)+1;k++)score.rings.forEach((ring,i)=>ring.events.forEach(([phase,amp],j)=>{
      const at=k+phase;
      if(forward?(at>a&&at<=b):(at<a&&at>=b))out.push({at,i,j,amp});
    }));
    return out.sort((x,y)=>forward?(x.at-y.at||x.i-y.i||x.j-y.j):(y.at-x.at||y.i-x.i||y.j-x.j));
  }
  // A single authored modal body; location changes signed excitation, not eigenfrequencies.
  // Not a calibrated physical ceramic model.
  const modes=[
    [112,1.20,0,1,.30], [181,1.06,2,1,.32], [182.7,1.02,2,0,.29],
    [273,.81,3,1,.22], [337,.62,1,0,.18], [476,.42,4,1,.14],
    [632,.31,3,0,.09], [817,.22,5,1,.06], [1093,.13,6,0,.035]
  ];
  function excitation(ring,phase){
    const r=ringRadius(ring,phase),t=phase*TAU;
    return modes.map(([f,d,m,c,a],k)=>{
      const radial=m===0?Math.cos(Math.PI*r*.78):Math.sin(Math.PI*r*(k%3===0?1.5:.88));
      const angular=m===0?1:(c?Math.cos(m*t+.39*k):Math.sin(m*t+.39*k));
      return a*radial*angular;
    });
  }
  function voice(ring,i,sr,phase){
    const len=Math.ceil(sr*3.7),a=new Float32Array(len),coeff=excitation(ring,phase);
    let state=(67183+i*1739)>>>0,lp=0;
    for(let n=0;n<len;n++){
      const t=n/sr,attack=1-Math.exp(-t/.0025);let s=0;
      for(let k=0;k<modes.length;k++){
        const [f,d]=modes[k];if(f<sr*.45)s+=coeff[k]*Math.sin(TAU*f*t)*Math.exp(-t/d);
      }
      state=(Math.imul(state,1664525)+1013904223)>>>0;const white=state/2147483648-1;lp=.77*lp+.23*white;
      s+=.045*(white-lp)*Math.exp(-t/.013);
      const tail=clamp((len-n)/(sr*.08),0,1);a[n]=s*attack*tail;
    }
    return a;
  }
  return {TAU,clamp,ringRadius,weights,crossings,voice,modes,excitation};
})();
if(typeof module!=='undefined')module.exports=Voices;
