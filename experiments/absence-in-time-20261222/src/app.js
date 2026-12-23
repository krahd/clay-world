'use strict';
const img=document.querySelector('#object'),button=document.querySelector('#play'),status=document.querySelector('#status');
const duration=18;let elapsed=0,running=false,last=null,raf=0,frame=-1;
function show(t){let lo=0,hi=times.length;while(lo+1<hi){const mid=(lo+hi)>>1;if(times[mid]<=t)lo=mid;else hi=mid;}if(lo!==frame){frame=lo;img.src=frames[lo];}}
function pause(message='Paused.'){running=false;last=null;cancelAnimationFrame(raf);button.textContent='Resume';status.textContent=message;}
function tick(now){if(!running)return;if(last!==null)elapsed=Math.min(duration,elapsed+(now-last)/1000);last=now;show(elapsed);if(elapsed>=duration){running=false;last=null;button.textContent='Again';status.textContent='Cast. Finished.';return;}raf=requestAnimationFrame(tick);}
button.addEventListener('click',()=>{if(running){pause();return;}if(elapsed>=duration){elapsed=0;show(0);}running=true;last=null;button.textContent='Pause';status.textContent='Playing.';raf=requestAnimationFrame(tick);});
document.addEventListener('visibilitychange',()=>{if(document.hidden&&running)pause('Paused while hidden.');});
show(0);
// Decode look-ahead opportunistically. The sequence is entirely local.
const preloaded=[];for(let i=0;i<frames.length;i++){const p=new Image();p.src=frames[i];preloaded.push(p);}
