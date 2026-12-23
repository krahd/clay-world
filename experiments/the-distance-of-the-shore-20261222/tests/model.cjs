const assert=require('node:assert/strict'),fs=require('node:fs'),path=require('node:path');
const S=require('../model.js'),rows=JSON.parse(fs.readFileSync(path.join(__dirname,'../assets/marks.json')));
assert.equal(rows.length,S.count);
let bounds=[Infinity,Infinity,-Infinity,-Infinity],last=new Float64Array(rows.length),samples=0;
for(let i=0;i<rows.length;i++){const r=rows[i];assert.equal(r.length,12);assert(r.every(Number.isFinite));assert.equal(S.state(0,i),0);assert.equal(S.state(78,i),1);const a=S.mark(0,i,r),b=S.mark(78,i,r);assert(Math.abs(a[0]-68-r[0])<1e-9&&Math.abs(b[0]-724-r[5])<1e-9&&Math.abs(a[1]-110-r[1])<1e-9&&Math.abs(b[1]-110-r[6])<1e-9);}
for(let t=0;t<=78;t+=.25){let count=0;for(let i=0;i<rows.length;i++){let [x,y,a,l,w,q]=S.mark(t,i,rows[i]);assert([x,y,a,l,w,q].every(Number.isFinite));assert(q>=last[i]&&q<=1&&l>0&&w>0);last[i]=q;count++;const m=l*.6+w;bounds=[Math.min(bounds[0],x-m),Math.min(bounds[1],y-m),Math.max(bounds[2],x+m),Math.max(bounds[3],y+m)];}assert.equal(count,S.count);samples++;}
assert(bounds[0]>=0&&bounds[1]>=0&&bounds[2]<=1320&&bounds[3]<=860);console.log(JSON.stringify({samples,marks:S.count,markStates:samples*S.count,conservativeSampledBounds:bounds,passed:true}));
