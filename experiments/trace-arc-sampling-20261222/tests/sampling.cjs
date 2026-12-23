// Actual shipped handler code under DOM adapters, fixed path geometry, event-density sweep.
const fs=require('fs'),path=require('path'),assert=require('assert');
function trial(root,events,corner=false){
 const nodes={},make=id=>({dataset:{},style:{},textContent:'',listeners:{},getContext(){return {createImageData(w,h){return {data:new Uint8ClampedArray(w*h*4)}},putImageData(){}}},addEventListener(name,fn){this.listeners[name]=fn},getBoundingClientRect(){return {left:0,top:0,width:420,height:420}},setPointerCapture(){}});
 const document={querySelector(id){return nodes[id]??(nodes[id]=make(id))}};
 let queue=[];const state=new Function('document','requestAnimationFrame',fs.readFileSync(root+'/model.js','utf8')+'\n'+fs.readFileSync(root+'/app.js','utf8')+'\nreturn m;')(document,fn=>queue.push(fn));
 const e=(x,y)=>({pointerId:1,button:0,clientX:(x+1)*210,clientY:(y+1)*210,preventDefault(){}}),l=nodes['#clay'].listeners;
 let vertices=corner?[[-.60,-.22],[0,.26],[.60,-.22]]:[[-.60,.08],[.60,.08]];
 l.pointerdown(e(...vertices[0]));
 for(let j=1;j<vertices.length;j++){let a=vertices[j-1],b=vertices[j];for(let i=1;i<=events;i++)l.pointermove(e(a[0]+(b[0]-a[0])*i/events,a[1]+(b[1]-a[1])*i/events));}
 l.pointerup(e(...vertices.at(-1)));let q=queue;queue=[];q.forEach(fn=>fn());
 const ratio=state.transferred/state.initial;const strokes=state.strokes;const clay=Buffer.from(new Uint8Array(state.clay.buffer)),paper=Buffer.from(new Uint8Array(state.paper.buffer));
 const total=state.clay.reduce((a,b)=>a+b,0)+state.paper.reduce((a,b)=>a+b,0);assert(Math.abs(total-state.initial)<1e-6);
 nodes['#renew'].listeners.click();assert.equal(state.transferred,0);
 return {events,ratio,strokes,clay:Buffer.from(clay),paper:Buffer.from(paper)};
}
const rows=[];for(const corner of [false,true]){for(const policy of ['original','arc']){const root=policy==='original'?process.argv[2]:path.resolve(__dirname,'../src');const cases=[1,8,48,96,240].map(n=>trial(root,n,corner));const baseline=cases[0];for(const c of cases){let max=0;const a=new Float32Array(baseline.clay.buffer,baseline.clay.byteOffset,baseline.clay.length/4),b=new Float32Array(c.clay.buffer,c.clay.byteOffset,c.clay.length/4);for(let i=0;i<a.length;i++)max=Math.max(max,Math.abs(a[i]-b[i]));rows.push({corner,policy,eventsPerSegment:c.events,strokes:c.strokes,percent:100*c.ratio,maxCellDifference:max});if(policy==='arc'){assert.equal(c.strokes,baseline.strokes);assert(Math.abs(c.ratio-baseline.ratio)<1e-8);assert(max<1e-6);}}}}
console.log(JSON.stringify(rows,null,2));
