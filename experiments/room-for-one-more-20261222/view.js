(()=>{
'use strict';
const canvas=document.querySelector('canvas'),ctx=canvas.getContext('2d',{alpha:false});
const toggle=document.querySelector('#toggle'),seek=document.querySelector('#seek'),time=document.querySelector('#time'),restart=document.querySelector('#restart'),status=document.querySelector('#status');
const cache=new Map();let shown=-1,wanted=0,elapsed=0,playing=false,ready=false,last=0,raf=0;
function image(i){
 if(cache.has(i))return cache.get(i);
 const im=new Image();const p=new Promise((resolve,reject)=>{im.onload=()=>resolve(im);im.onerror=()=>reject(new Error('Image '+i+' failed'));im.src=ASSET_DATA[i]});cache.set(i,p);return p;
}
function fail(err){playing=false;cancelAnimationFrame(raf);status.textContent='The image could not be displayed.';toggle.textContent='Play';console.error(err);}
function draw(i){
 wanted=i;
 image(i).then(im=>{if(wanted===i&&shown!==i){ctx.drawImage(im,0,0);shown=i;canvas.dataset.frame=String(i);}}).catch(fail);
 for(let j=i+1;j<=Math.min(FRAME_COUNT-1,i+4);j++)image(j).catch(fail);
 for(const k of cache.keys())if(k<i-2||k>i+4)cache.delete(k);
}
function update(){draw(frameAt(elapsed));seek.value=String(elapsed);const s=Math.floor(elapsed);time.value=Math.floor(s/60)+':'+String(s%60).padStart(2,'0');toggle.textContent=playing?'Pause':elapsed>=DURATION?'Replay':'Play';canvas.dataset.time=elapsed.toFixed(3);}
function tick(now){if(!playing)return;elapsed=Math.min(DURATION,elapsed+Math.max(0,(now-last)/1000));last=now;if(elapsed>=DURATION)playing=false;update();if(playing)raf=requestAnimationFrame(tick);}
function play(){if(!ready||playing)return;if(elapsed>=DURATION)elapsed=0;playing=true;last=performance.now();update();raf=requestAnimationFrame(tick);}
function pause(){playing=false;cancelAnimationFrame(raf);update();}
function togglePlay(){playing?pause():play();}
toggle.addEventListener('click',togglePlay);restart.addEventListener('click',()=>{elapsed=0;last=performance.now();update();play();});
seek.addEventListener('input',()=>{const target=Number(seek.value);pause();elapsed=target;update();});
document.addEventListener('keydown',e=>{if(e.code==='Space'&&e.target===document.body){e.preventDefault();togglePlay();}});
// Avoid jumping a long interval if a browser suspends the tab.
document.addEventListener('visibilitychange',()=>{if(document.hidden&&playing)pause();});
ctx.fillStyle='#211f1d';ctx.fillRect(0,0,960,680);
image(0).then(()=>{ready=true;status.textContent='';update();if(!matchMedia('(prefers-reduced-motion: reduce)').matches)play();}).catch(fail);
})();
