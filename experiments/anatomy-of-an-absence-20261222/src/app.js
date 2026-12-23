'use strict';
const object=document.querySelector('#object'),depth=document.querySelector('#depth'),status=document.querySelector('#status');
let frame=0,drag=null;
function setFrame(n){frame=Math.max(0,Math.min(frames.length-1,Math.round(n)));depth.value=String(frame);object.src=frames[frame];const label=frame===0?'Body':frame===frames.length-1?'Cast':`${Math.round(frame*100/(frames.length-1))}% depth`;status.textContent=label;depth.setAttribute('aria-valuetext',label);}
function key(e){const delta={ArrowLeft:-1,ArrowDown:-1,ArrowRight:1,ArrowUp:1,PageDown:-8,PageUp:8}[e.key];if(delta!==undefined){e.preventDefault();setFrame(frame+delta);}else if(e.key==='Home'||e.key==='End'){e.preventDefault();setFrame(e.key==='Home'?0:frames.length-1);}}
depth.addEventListener('input',()=>setFrame(+depth.value));object.addEventListener('keydown',key);document.querySelector('#return').addEventListener('click',()=>setFrame(0));
object.addEventListener('pointerdown',e=>{if(drag!==null||e.button!==0)return;drag={id:e.pointerId,x:e.clientX,frame};object.setPointerCapture(e.pointerId);});
object.addEventListener('pointermove',e=>{if(drag?.id===e.pointerId)setFrame(drag.frame+(e.clientX-drag.x)/object.getBoundingClientRect().width*100);});
for(const type of ['pointerup','pointercancel','lostpointercapture'])object.addEventListener(type,e=>{if(drag?.id===e.pointerId)drag=null;});
setFrame(0);
