const assert=require('node:assert/strict'),{create,step}=require('../model.js');
const source={x:470,y:370},a=create(),b=create(),c=create(),d=create(),start=create(),samples=[];
const angle=(a,b)=>Math.abs(Math.atan2(Math.sin(a-b),Math.cos(a-b)));
for(let t=1;t<=1440;t++){
 step(a,source,1/60);step(b,null,1/60);step(c,source,1/60,0);step(d,null,1/60,0);
 if([360,720,1440].includes(t)){
  const far=a.map((p,i)=>({p,i})).filter(({p})=>Math.hypot(p.x-source.x,p.y-source.y)>150);
  const near=a.filter(p=>Math.hypot(p.x-source.x,p.y-source.y)<100);
  const mean=(x,y)=>far.reduce((s,{i})=>s+angle(x[i].a,y[i].a),0)/far.length*180/Math.PI;
  const nearError=near.reduce((s,p)=>s+angle(p.a,Math.atan2(source.y-p.y,source.x-p.x)),0)/near.length*180/Math.PI;
  const coupled=mean(a,b),uncoupled=mean(c,d);assert(coupled>0);assert.equal(uncoupled,0);assert(nearError<60);
  samples.push({seconds:t/60,farCount:far.length,meanFarEffectDegrees:coupled,uncoupledFarEffectDegrees:uncoupled,nearCount:near.length,meanNearBearingErrorDegrees:nearError});
 }
}
for(const group of [a,b,c,d])for(let i=0;i<group.length;i++){assert.equal(group[i].x,start[i].x);assert.equal(group[i].y,start[i].y);assert(Number.isFinite(group[i].a));}
console.log(JSON.stringify({figures:a.length,samples},null,2));
