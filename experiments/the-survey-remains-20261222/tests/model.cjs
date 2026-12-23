'use strict';
const assert=require('node:assert/strict'),{W,H,make,at,deposit}=require('../model.js');
const s=make(),sum=a=>a.reduce((v,x)=>v+x,0);let maxError=0,minMargin=Infinity,maxHeight=0;const initial=deposit(s,0).slice();
for(let k=0;k<=100;k++){let t=k/100;for(let p of s.particles){const [x,y]=at(p,t);minMargin=Math.min(minMargin,x,y,W-1-x,H-1-y);assert(x>10&&x<W-11&&y>10&&y<H-11);}
 const h=deposit(s,t);for(let v of h){assert(Number.isFinite(v)&&v>=0);maxHeight=Math.max(maxHeight,v);}
 const err=Math.abs(sum(h)-s.total)/s.total;maxError=Math.max(maxError,err);assert(err<1e-6,`${t}: ${err}`);
}
const last=deposit(s,1).slice();let intersection=0,union=0,initialArea=0,finalArea=0;for(let i=0;i<last.length;i++){let a=initial[i]>.65,b=last[i]>.65;initialArea+=a;finalArea+=b;intersection+=a&&b;union+=a||b;}
function components(field){const seen=new Uint8Array(field.length);let sizes=[];for(let i=0;i<field.length;i++){if(seen[i]||field[i]<=.65)continue;seen[i]=1;let q=[i];for(let j=0;j<q.length;j++){let k=q[j];for(let n of [k%W?k-1:-1,k%W<W-1?k+1:-1,k-W,k+W])if(n>=0&&n<field.length&&!seen[n]&&field[n]>.65){seen[n]=1;q.push(n);}}sizes.push(q.length);}return sizes.sort((a,b)=>b-a);}
let a=components(initial),b=components(last);assert.equal(a.filter(x=>x>100).length,1);assert.equal(b.filter(x=>x>100).length,2);assert(intersection/initialArea<.30);assert.deepEqual(deposit(s,0),initial);assert.deepEqual(deposit(s,1),last);
console.log(JSON.stringify({particles:s.particles.length,total:s.total,sampledStates:101,maxError,minMargin,maxHeight,initialArea,finalArea,intersection,initialAreaStillOccupied:intersection/initialArea,maskIoU:intersection/union,initialComponents:a,finalComponents:b},null,2));
