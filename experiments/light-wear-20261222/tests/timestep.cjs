const old=require('../../night-work-20261222/src/model.js'),hard=require('../src/model.js'),soft=require('../../light-wear-soft-20261222/src/model.js');
const assert=require('node:assert/strict');
function run(model,n,dt,order){let m=model.create(n);for(let x of order){model.move(m,x,x*.45);for(let t=0;t<30/dt;t++)model.tick(m,dt);}return m}
let result=[];for(const [name,model] of Object.entries({old,hard,soft}))for(const dt of [1,.1]){let a=run(model,160,dt,[-.22,.22]),b=run(model,160,dt,[.22,-.22]);let n=0,sum=0,max=0;for(let k=0;k<a.dose.length;k++)if(a.mask[k]>.99){let d=Math.abs(a.dose[k]-b.dose[k]);sum+=d;max=Math.max(max,d);n++}assert(Number.isFinite(sum));result.push({name,dt,mean:sum/n,max})}console.log(JSON.stringify(result,null,2));
