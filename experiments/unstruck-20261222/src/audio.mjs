import {frequencies} from './model.mjs';
// Quadrature carrier pairs produce the real-valued modal signal from the
// complex envelopes. The same topology is used for interactive and offline audio.
export function audioGraph(ctx){const output=ctx.createGain();output.gain.value=.16;output.connect(ctx.destination);const controls=[];const sine=ctx.createPeriodicWave(new Float32Array([0,0]),new Float32Array([0,1])),cos=ctx.createPeriodicWave(new Float32Array([0,1]),new Float32Array([0,0]));
 for(let side=0;side<2;side++){const p=ctx.createStereoPanner();p.pan.value=side===0?-.64:.64;p.connect(output);const g=[];for(let m=0;m<4;m++)for(let q=0;q<2;q++){const o=ctx.createOscillator(),v=ctx.createGain();o.frequency.value=frequencies[m];o.setPeriodicWave(q===0?cos:sine);v.gain.value=0;o.connect(v).connect(p);o.start(0);g.push(v.gain);}controls.push(g);}
 return {set(s,time=ctx.currentTime,offline=false){for(let side=0;side<2;side++){const a=side===0?s.a:s.b;for(let k=0;k<a.length;k++){const v=a[k]*(k%2?-1:1),param=controls[side][k];if(offline)param.linearRampToValueAtTime(v,time);else param.setTargetAtTime(v,time,.018);}}},mute(){output.gain.setTargetAtTime(0,ctx.currentTime,.03);},unmute(){output.gain.setTargetAtTime(.16,ctx.currentTime,.03);}};
}
