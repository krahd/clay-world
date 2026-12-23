'use strict';
const M=Present,canvas=document.querySelector('#work'),ctx=canvas.getContext('2d',{alpha:false}),pause=document.querySelector('#pause'),reset=document.querySelector('#reset'),instruction=document.querySelector('#instruction');
let state=M.create(),frames=[],playing=false,ready=false,prev=null,active=null,keyHeld=false,kx=.5,ky=.5;
const im=ctx.createImageData(M.W,M.H);
function draw(){M.composite(state,frames,im.data);ctx.putImageData(im,0,0);}
function frame(now){if(ready){if(playing){const dt=prev===null?0:Math.min(.1,Math.max(0,(now-prev)/1000));M.advance(state,dt,active?[active]:keyHeld?[{x:kx,y:ky}]:[]);draw();}prev=now;}requestAnimationFrame(frame);}
function status(){pause.textContent=playing?'Pause':'Continue';}
function clearContact(){active=null;keyHeld=false;}
function locate(e){const r=canvas.getBoundingClientRect();return {x:Math.max(0,Math.min(1,(e.clientX-r.left)/r.width)),y:Math.max(0,Math.min(1,(e.clientY-r.top)/r.height)),id:e.pointerId};}
canvas.addEventListener('pointerdown',e=>{if(!ready||!playing||active)return;active=locate(e);canvas.setPointerCapture(e.pointerId);e.preventDefault();});
canvas.addEventListener('pointermove',e=>{if(active?.id===e.pointerId)active=locate(e);});
for(const event of ['pointerup','pointercancel','lostpointercapture'])canvas.addEventListener(event,e=>{if(active?.id===e.pointerId)active=null;});
canvas.addEventListener('keydown',e=>{if(!ready)return;const delta=.045;switch(e.key){case 'ArrowLeft':kx-=delta;break;case 'ArrowRight':kx+=delta;break;case 'ArrowUp':ky-=delta;break;case 'ArrowDown':ky+=delta;break;case ' ':if(playing)keyHeld=true;break;default:return;}kx=Math.max(.02,Math.min(.98,kx));ky=Math.max(.02,Math.min(.98,ky));e.preventDefault();});
canvas.addEventListener('keyup',e=>{if(e.key===' '){keyHeld=false;e.preventDefault();}});canvas.addEventListener('blur',clearContact);window.addEventListener('blur',clearContact);document.addEventListener('visibilitychange',()=>{clearContact();prev=null;});
pause.onclick=()=>{playing=!playing;clearContact();prev=null;status();};reset.onclick=()=>{state=M.create();clearContact();prev=null;draw();};
async function load(){try{const scratch=document.createElement('canvas');scratch.width=M.W;scratch.height=M.H;const decode=scratch.getContext('2d',{willReadFrequently:true});for(const encoded of FRAME_DATA){const img=new Image();img.src=encoded;await img.decode();decode.drawImage(img,0,0);frames.push(decode.getImageData(0,0,M.W,M.H).data);}ready=true;playing=!matchMedia('(prefers-reduced-motion: reduce)').matches;pause.disabled=reset.disabled=false;instruction.textContent='Hold a place in the image. Its time stays behind.';status();draw();}catch(e){instruction.textContent='The image could not be prepared.';console.error(e);}}
requestAnimationFrame(frame);load();
