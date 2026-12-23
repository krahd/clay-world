'use strict';
const M=Present,canvas=document.querySelector('#work'),ctx=canvas.getContext('2d',{alpha:false}),pause=document.querySelector('#pause'),reset=document.querySelector('#reset'),instruction=document.querySelector('#instruction');
let state=M.create(),frames=[],playing=false,ready=false,prev=null,active=null,keyHeld=false,kx=.68,ky=.5,anchor={x:.32,y:.5};
const im=ctx.createImageData(M.W,M.H);
function draw(){M.composite(state,frames,im.data);ctx.putImageData(im,0,0);}
function frame(now){if(ready){if(playing){const dt=prev===null?0:Math.min(.1,Math.max(0,(now-prev)/1000));M.advance(state,dt,active|| (keyHeld?{from:anchor,to:{x:kx,y:ky}}:null));draw();}prev=now;}requestAnimationFrame(frame);}
function status(){pause.textContent=playing?'Pause':'Continue';}
function clearContact(){active=null;keyHeld=false;}
function locate(e){const r=canvas.getBoundingClientRect();return {x:Math.max(0,Math.min(1,(e.clientX-r.left)/r.width)),y:Math.max(0,Math.min(1,(e.clientY-r.top)/r.height))};}
canvas.addEventListener('pointerdown',e=>{if(!ready||!playing||active)return;const from=locate(e);active={from,to:from,id:e.pointerId};canvas.setPointerCapture(e.pointerId);e.preventDefault();});
canvas.addEventListener('pointermove',e=>{if(active?.id===e.pointerId)active.to=locate(e);});
for(const event of ['pointerup','pointercancel','lostpointercapture'])canvas.addEventListener(event,e=>{if(active?.id===e.pointerId)active=null;});
canvas.addEventListener('keydown',e=>{if(!ready)return;const d=.045;switch(e.key){case 'ArrowLeft':kx-=d;break;case 'ArrowRight':kx+=d;break;case 'ArrowUp':ky-=d;break;case 'ArrowDown':ky+=d;break;case 'Enter':anchor={x:kx,y:ky};break;case ' ':if(playing)keyHeld=true;break;default:return;}kx=Math.max(.02,Math.min(.98,kx));ky=Math.max(.02,Math.min(.98,ky));e.preventDefault();});
canvas.addEventListener('keyup',e=>{if(e.key===' '){keyHeld=false;e.preventDefault();}});canvas.addEventListener('blur',clearContact);window.addEventListener('blur',clearContact);document.addEventListener('visibilitychange',()=>{clearContact();prev=null;});
pause.onclick=()=>{playing=!playing;clearContact();prev=null;status();};reset.onclick=()=>{state=M.create();clearContact();prev=null;draw();};
async function load(){try{const scratch=document.createElement('canvas');scratch.width=M.W;scratch.height=M.H;const decode=scratch.getContext('2d',{willReadFrequently:true});for(const encoded of FRAME_DATA){const img=new Image();img.src=encoded;await img.decode();decode.drawImage(img,0,0);frames.push(decode.getImageData(0,0,M.W,M.H).data);}ready=true;playing=!matchMedia('(prefers-reduced-motion: reduce)').matches;pause.disabled=reset.disabled=false;instruction.textContent='Draw time from one place to another. Hold the destination.';status();draw();}catch(e){instruction.textContent='The image could not be prepared.';console.error(e);}}
requestAnimationFrame(frame);load();
