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
  function voice(ring,i,sr){
    const len=Math.ceil(sr*ring.decay*3.1),a=new Float32Array(len);let state=(67183+i*1739)>>>0,lp=0;
    const ratios=[1,1.497+i*.008,2.115-i*.012,2.766+i*.018,4.079,5.361];
    const amps=[.55,.17,.105,.069,.033,.018];
    for(let n=0;n<len;n++){
      const t=n/sr,attack=1-Math.exp(-t/.0032);let s=0;
      for(let k=0;k<ratios.length;k++){
        const f=ring.f*ratios[k],d=ring.decay/(1.7+k*.82);if(f<sr*.45)s+=amps[k]*Math.sin(TAU*f*t+.17*k)*Math.exp(-t/d);
      }
      state=(Math.imul(state,1664525)+1013904223)>>>0;const white=state/2147483648-1;lp=.77*lp+.23*white;
      s+=.09*(white-lp)*Math.exp(-t/.018);
      const tail=clamp((len-n)/(sr*.05),0,1);a[n]=s*attack*tail;
    }
    return a;
  }
  return {TAU,clamp,ringRadius,weights,crossings,voice};
})();
if(typeof module!=='undefined')module.exports=Voices;
