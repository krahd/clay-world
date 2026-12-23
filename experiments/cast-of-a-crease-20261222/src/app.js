'use strict';
const image=document.getElementById('object'),status=document.getElementById('status'),buttons=[...document.querySelectorAll('[data-mode]')];
const names={clay:'Clay body',section:'Section through the fold',fold:'Cast of the fold',channels:'Reference channel cast'};
let mode='clay',index=0,drag=null;const count=24;
function draw(){image.src=FRAMES[mode][index];image.alt=names[mode]+'. Rotate with left and right arrow keys.';image.dataset.mode=mode;image.dataset.index=String(index);status.textContent=names[mode]+' · view '+(index+1)+' of '+count;buttons.forEach(b=>b.setAttribute('aria-pressed',String(b.dataset.mode===mode)));}
function turn(n){index=((index+n)%count+count)%count;draw();}
function select(m){if(Object.hasOwn(FRAMES,m)){mode=m;draw();}}
buttons.forEach(b=>b.addEventListener('click',()=>select(b.dataset.mode)));
document.getElementById('left').addEventListener('click',()=>turn(-1));document.getElementById('right').addEventListener('click',()=>turn(1));document.getElementById('reset').addEventListener('click',()=>{drag=null;mode='clay';index=0;draw();});
image.addEventListener('keydown',e=>{if(e.key==='ArrowRight'||e.key==='ArrowLeft'){e.preventDefault();turn(e.key==='ArrowRight'?1:-1);}else if(e.key==='Home'){e.preventDefault();index=0;draw();}});
image.addEventListener('pointerdown',e=>{if(drag!==null||e.button!==0)return;drag={id:e.pointerId,start:e.clientX,index,width:image.clientWidth};image.setPointerCapture(e.pointerId);});
image.addEventListener('pointermove',e=>{if(drag===null||drag.id!==e.pointerId)return;const n=Math.round((e.clientX-drag.start)/drag.width*count);const next=((drag.index+n)%count+count)%count;if(next!==index){index=next;draw();}});
function finish(e){if(drag?.id===e.pointerId)drag=null;}
image.addEventListener('pointerup',finish);image.addEventListener('pointercancel',finish);image.addEventListener('lostpointercapture',finish);window.addEventListener('blur',()=>{drag=null;});draw();
