// Executes the actual shipped Canvas2D pixel-generation code in Node with minimal DOM adapters.
// This is a renderer-output test, not a native browser screenshot or input test.
const fs=require('fs'),path=require('path'),assert=require('assert');
const dir=process.argv[2];fs.mkdirSync(dir,{recursive:true});
const nodes={};const make=(id)=>({dataset:{},style:{},textContent:'',listeners:{},getContext(){return {createImageData(w,h){return {data:new Uint8ClampedArray(w*h*4)}},putImageData(data){nodes[id].pixels=Buffer.from(data.data)}}},addEventListener(name,fn){this.listeners[name]=fn},getBoundingClientRect(){return {left:0,top:0,width:420,height:420}},setPointerCapture(){}});
const document={querySelector(id){return nodes[id]??(nodes[id]=make(id))}};let queue=[]; const requestAnimationFrame=fn=>queue.push(fn);const flush=()=>{const q=queue;queue=[];q.forEach(fn=>fn());};
const root=path.resolve(__dirname,'../src');const state=new Function('document','requestAnimationFrame',fs.readFileSync(root+'/model.js','utf8')+'\n'+fs.readFileSync(root+'/app.js','utf8')+'\nreturn m;')(document,requestAnimationFrame);
function save(name){for(const id of ['clay','paper'])fs.writeFileSync(path.join(dir,`${name}-${id}.rgba`),nodes['#'+id].pixels)}
save('initial');
const e=(x,y)=>({pointerId:1,button:0,clientX:(x+1)*210,clientY:(y+1)*210,preventDefault(){}});
// Dispatch real shipped handler code through the DOM adapter; actual browser events unqualified.
for(let j=0;j<7;j++){const start=e(-.64,-.34+j*.105),end=e(.59,-.28+j*.105);nodes['#clay'].listeners.pointerdown(start);nodes['#clay'].listeners.pointermove(end);nodes['#clay'].listeners.pointerup(end);}
flush();const transfer=Number(nodes['#clay'].dataset.transfer);assert(transfer>0);save('rubbed');
const ratio=state.transferred/state.initial;console.log({ratio,transfer});
nodes['#clay'].listeners.keydown({key:' ',preventDefault(){}});flush();assert(Number(nodes['#clay'].dataset.transfer)>transfer);
nodes['#renew'].listeners.click();assert.equal(Number(nodes['#clay'].dataset.transfer),0);save('reset');assert(fs.readFileSync(path.join(dir,'initial-clay.rgba')).equals(fs.readFileSync(path.join(dir,'reset-clay.rgba'))));assert(fs.readFileSync(path.join(dir,'initial-paper.rgba')).equals(fs.readFileSync(path.join(dir,'reset-paper.rgba'))));
