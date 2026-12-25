const W=640,H=800,PAD=40;
// Two independently defined ink plates. No rendered low-frequency envelope.
function phase(x,y,plate){
 const u=(x-W*.5)/W,v=(y-H*.5)/H;
 const common=x/8.8+2.4*Math.sin(v*2.8+u*1.6)+1.3*Math.sin(v*5.0-u*2.1);
 if(plate===0)return common;
 const lens=(a,b,sx,sy)=>Math.exp(-(((u-a)/sx)**2+((v-b)/sy)**2));
 return common+3.8*lens(-.20,-.19,.25,.29)-3.0*lens(.20,.19,.22,.32)+1.4*Math.sin(v*5.4+u*2.7)+.24*u;
}
function coverage(p){ const d=Math.abs(p-Math.round(p)); return Math.max(0,Math.min(1,(.43-d)/.13)); }
function makePlate(plate){ const a=new Uint8Array((W+2*PAD)*H); for(let y=0;y<H;y++)for(let x=-PAD;x<W+PAD;x++) a[y*(W+2*PAD)+x+PAD]=Math.round(255*coverage(phase(x,y,plate)));return a; }
function render(a,b,shift,mode='both'){
 if(!Number.isInteger(shift)||Math.abs(shift)>PAD||!['both','first','second'].includes(mode))throw new RangeError('plate state');
 const out=new Uint8ClampedArray(W*H*4),paper=[235,227,208],inkA=[88,106,115],inkB=[157,104,80];
 for(let y=0,i=0;y<H;y++)for(let x=0;x<W;x++,i+=4){
  const off=y*(W+2*PAD)+x+PAD;
  const k=mode==='second'?0:a[off]/255*.67,l=mode==='first'?0:b[off-shift]/255*.65;
  for(let c=0;c<3;c++){const base=paper[c]*(1-k)+inkA[c]*k;out[i+c]=Math.round(base*(1-l)+inkB[c]*l);}
  out[i+3]=255;
 }
 return out;
}
