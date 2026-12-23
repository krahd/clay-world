'use strict';
const q=id=>document.getElementById(id), canvas=q('view'), ctx=canvas.getContext('2d',{alpha:false}), depth=q('depth'), play=q('play'), position=q('position');
const N=FRAMES.length, images=FRAMES.map(src=>{const im=new Image();im.src=src;return im});
let index=0,pan=0,playing=false,last=0,request=0,drag=null,drawID=0,sourceIndex=-1,sourcePixels=null;
const source=document.createElement('canvas'),sourceContext=source.getContext('2d',{willReadFrequently:true});
const clamp=(n,min,max)=>Math.max(min,Math.min(max,n));
const reduced=matchMedia('(prefers-reduced-motion: reduce)').matches;
function draw(){
 const id=++drawID, im=images[index];
 function paint(){if(id!==drawID)return;const W=canvas.width,H=canvas.height;
  if(!im.naturalWidth){q('error').textContent='A view could not be decoded.';return}
  const iw=im.naturalWidth,ih=im.naturalHeight,ratio=W/H;
  // Invert the cylindrical capture into a perspective view. Each output
  // pixel samples the same ray direction from the fixed camera station.
  if(sourceIndex!==index){source.width=iw;source.height=ih;sourceContext.drawImage(im,0,0);sourcePixels=sourceContext.getImageData(0,0,iw,ih).data;sourceIndex=index;}
  const z=-19+39*index/(N-1),t=clamp((z-13)/6.5,0,1),turn=t*t*(3-2*t);
  const bell=(c,w)=>Math.exp(-(((z-c)/w)**2));
  const lift=(.13+.24*bell(-5.5,1.8)+.27*bell(-.2,1.8)+.18*bell(6.5,1.8))*(1-turn);
  const pitch=Math.atan(lift),sn=Math.sin(pitch),cs=Math.cos(pitch);
  const maxY=Math.min(Math.tan(Math.atan(lift+.825)-pitch),Math.tan(pitch-Math.atan(lift-.825)))*.96;
  const ty=Math.min(Math.tan(.86)/ratio,maxY),tx=ty*ratio;
  const maxTheta=Math.atan2(tx,cs-ty*sn),yaw=pan*Math.max(0,1.225-maxTheta-.012);
  const frame=ctx.createImageData(W,H),dest=frame.data,src=sourcePixels;
  const us=new Float64Array(W);for(let i=0;i<W;i++)us[i]=((i+.5)/W*2-1)*tx;
  for(let j=0;j<H;j++){
   const v=(1-2*(j+.5)/H)*ty,ry=sn+v*cs,rz=cs-v*sn;
   for(let i=0;i<W;i++){
    const u=us[i],angle=Math.atan2(u,rz)+yaw,vertical=ry/Math.sqrt(u*u+rz*rz);
    const sx=clamp((.5+angle/2.45)*(iw-1),0,iw-1.001),sy=clamp((.5-(vertical-lift)/1.65)*(ih-1),0,ih-1.001);
    const ix=Math.floor(sx),iy=Math.floor(sy),fx=sx-ix,fy=sy-iy;
    const k=(iy*iw+ix)*4,l=k+iw*4,d=(j*W+i)*4;
    for(let c=0;c<3;c++)dest[d+c]=(1-fy)*((1-fx)*src[k+c]+fx*src[k+4+c])+fy*((1-fx)*src[l+c]+fx*src[l+4+c]);
    dest[d+3]=255;
   }
  }
  ctx.putImageData(frame,0,0);
  canvas.dataset.rendered=String(index);canvas.dataset.pan=String(pan);
 }
 if(im.complete)paint();else im.addEventListener('load',paint,{once:true});
}
function resize(){const r=canvas.getBoundingClientRect(),dpr=Math.min(1.5,devicePixelRatio||1,1160/r.width,850/r.height);canvas.width=Math.max(1,Math.round(r.width*dpr));canvas.height=Math.max(1,Math.round(r.height*dpr));draw()}
function sync(){depth.value=String(index);position.value=`${String(index+1).padStart(2,'0')} / ${N}`;play.textContent=playing?'Pause':index===0?'Enter':index===N-1?'Return':'Continue';q('back').disabled=index===0;q('next').disabled=index===N-1;draw()}
function stop(){playing=false;cancelAnimationFrame(request);request=0;last=0;sync()}
function seek(n,manual=true){if(manual&&playing)stop();index=clamp(Math.round(n),0,N-1);sync()}
function tick(t){if(!playing)return;if(!last)last=t;if(t-last>=150){if(!images[index+1]?.complete){last=t;request=requestAnimationFrame(tick);return}last=t;seek(index+1,false);if(index===N-1){stop();return}}request=requestAnimationFrame(tick)}
function toggle(){if(playing){stop();return}if(reduced){seek(index===N-1?0:index+1);return}if(index===N-1){seek(0,false);pan=0}playing=true;last=0;sync();request=requestAnimationFrame(tick)}
play.onclick=toggle;depth.addEventListener('input',()=>seek(+depth.value));q('back').onclick=()=>seek(index-1);q('next').onclick=()=>seek(index+1);
canvas.addEventListener('pointerdown',e=>{if(!e.isPrimary)return;drag={x:e.clientX,pan,id:e.pointerId};canvas.setPointerCapture(e.pointerId);canvas.focus({preventScroll:true})});
canvas.addEventListener('pointermove',e=>{if(drag?.id!==e.pointerId)return;pan=clamp(drag.pan-(e.clientX-drag.x)/Math.max(60,canvas.clientWidth*.44),-1,1);draw()});
for(const evt of ['pointerup','pointercancel','lostpointercapture'])canvas.addEventListener(evt,()=>drag=null);
canvas.addEventListener('keydown',e=>{if(['ArrowRight','ArrowLeft','ArrowUp','ArrowDown','Home','End','a','d','A','D',' '].includes(e.key))e.preventDefault();switch(e.key){case'ArrowRight':case'ArrowUp':seek(index+1);break;case'ArrowLeft':case'ArrowDown':seek(index-1);break;case'Home':seek(0);break;case'End':seek(N-1);break;case'a':case'A':pan=clamp(pan-.15,-1,1);draw();break;case'd':case'D':pan=clamp(pan+.15,-1,1);draw();break;case' ':toggle();break}});
// No autoplay. Reduced-motion users have explicit next-view controls instead of a film.
if(reduced){q('hint').textContent='Drag to look. Enter advances one still view.';}
document.addEventListener('visibilitychange',()=>{if(document.hidden&&playing)stop()});
new ResizeObserver(resize).observe(canvas);resize();sync();
