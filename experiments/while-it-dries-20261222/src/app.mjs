import {N,DT,create,inside,segment,incision,tick,relief} from './model.mjs';
import {colour,makeNative} from './visual.mjs';
let state=create(), still=matchMedia('(prefers-reduced-motion: reduce)').matches;
const host=document.querySelector('#surface'),flat=document.querySelector('#flat'),ctx=flat.getContext('2d'),pixels=ctx.createImageData(N,N),cursor=document.querySelector('#cursor'),pause=document.querySelector('#still'),status=document.querySelector('#status');
let native=makeNative(THREE,host,flat);if(native)flat.style.visibility='hidden';
host.dataset.renderer=native?'native':'software';
if(native){native.canvas.addEventListener('webglcontextlost',e=>{e.preventDefault();native.dispose();native=null;flat.style.visibility='visible';host.dataset.renderer='software';draw();});new ResizeObserver(()=>native?.resize()).observe(host);}
function draw(){const h=relief(state);colour(state,h,pixels.data);ctx.putImageData(pixels,0,0);native?.draw(h);host.dataset.marks=state.marks;host.dataset.time=state.time.toFixed(3);host.dataset.broken=state.broken;}
function step(n){for(let i=0;i<n;i++)tick(state,DT);}
function setStill(value){still=value;pause.setAttribute('aria-pressed',String(still));pause.textContent=still?'Let dry':'Still';}
setStill(still);pause.addEventListener('click',()=>setStill(!still));
let p=null,id=null,keys={x:0,y:0};function point(e){const r=host.getBoundingClientRect();return {x:Math.max(-1.5,Math.min(1.5,(e.clientX-r.left)*2/r.width-1)),y:Math.max(-1.5,Math.min(1.5,(e.clientY-r.top)*2/r.height-1))};}
function finish(){if(id===null)return;const old=id;id=null;p=null;if(host.hasPointerCapture(old))host.releasePointerCapture(old);draw();status.textContent='Water on the clay.';}
host.addEventListener('pointerdown',e=>{if(id!==null||e.button!==0)return;const q=point(e);if(!inside(q.x,q.y,.012))return;host.setPointerCapture(e.pointerId);id=e.pointerId;p=q;incision(state,q.x,q.y);draw();e.preventDefault();});
host.addEventListener('pointermove',e=>{if(e.pointerId!==id)return;const q=point(e);segment(state,p,q);p=q;if(still)draw();});
for(const event of ['pointerup','pointercancel','lostpointercapture'])host.addEventListener(event,e=>{if(e.pointerId===id)finish();});
function moveCursor(){cursor.style.left=`${(keys.x+1)*50}%`;cursor.style.top=`${(keys.y+1)*50}%`;}
moveCursor();host.addEventListener('keydown',e=>{const moves={ArrowLeft:[-.045,0],ArrowRight:[.045,0],ArrowUp:[0,-.045],ArrowDown:[0,.045]};if(moves[e.key]){e.preventDefault();const [x,y]=moves[e.key],q={x:keys.x+x,y:keys.y+y};if(inside(q.x,q.y,.012)){if(e.shiftKey)segment(state,keys,q);keys=q;moveCursor();draw();}}else if(e.key==='Enter'||e.key===' '){e.preventDefault();incision(state,keys.x,keys.y);draw();status.textContent='Water on the clay.';}});
document.querySelector('#renew').addEventListener('click',()=>{finish();state=create();keys={x:0,y:0};moveCursor();draw();status.textContent='A fresh piece of clay.';});
let prev=performance.now(),acc=0,rendered=0;function loop(now){const elapsed=Math.min(.12,(now-prev)/1000);prev=now;if(!still){acc+=elapsed;while(acc>=DT){if(id!==null&&p)incision(state,p.x,p.y);tick(state,DT);acc-=DT;}if(now-rendered>=55){draw();rendered=now;}}else acc=0;requestAnimationFrame(loop);}draw();requestAnimationFrame(loop);
