'use strict';
const {W,H,DURATION,rng,clamp,ease,make,pose}=Clay;
const canvas=document.getElementById('work'),ctx=canvas.getContext('2d',{alpha:false}),people=make();
const off=(w,h)=>Object.assign(document.createElement('canvas'),{width:w,height:h});
const bg=off(W,H),b=bg.getContext('2d'),r=rng(3445),im=b.createImageData(W,H);
for(let y=0;y<H;y++)for(let x=0;x<W;x++){
 const i=(y*W+x)*4,fall=Math.hypot((x-W*.49)/W,(y-H*.41)/H),light=Math.max(0,1-fall*1.14),m=1.8*Math.sin(x*.019+y*.011)+1.5*Math.sin(x*.041-y*.028)+2*(r()-.5);
 im.data[i]=18+light*30+m;im.data[i+1]=19+light*27+m;im.data[i+2]=19+light*23+m;im.data[i+3]=255;
}b.putImageData(im,0,0);
// Fine tool marks in a matte mineral ground, not a displayed floor grid.
b.lineWidth=.7;for(let i=0;i<14000;i++){const x=r()*W,y=r()*H;b.strokeStyle=r()<.6?'rgba(5,5,5,.08)':'rgba(189,174,142,.045)';b.beginPath();b.moveTo(x,y);b.lineTo(x+(r()-.5)*4,y+r()*3);b.stroke()}
const palettes=[[160,98,69],[179,124,86],[121,76,56],[181,143,107],[142,105,79],[109,87,70]];
function path(g,pts){g.beginPath();g.moveTo(pts[0][0],pts[0][1]);for(let i=0;i<pts.length;i++){let n=pts[(i+1)%pts.length];g.quadraticCurveTo(pts[i][0],pts[i][1],(pts[i][0]+n[0])/2,(pts[i][1]+n[1])/2)}g.closePath()}
function sprite(i,pal){
 const c=off(100,132),g=c.getContext('2d'),rr=rng(771+i*417),[R,G,B]=palettes[pal],color=(s)=>`rgb(${clamp(R*s,0,255)},${clamp(G*s,0,255)},${clamp(B*s,0,255)})`;
 g.translate(50,66);
 const broad=1+(rr()-.5)*.32,lean=(rr()-.5)*9,head=(rr()-.5)*5;
 const forms=[ // legs, bent arms, torso, head. Deliberately not anatomical models.
 [[-13,9],[-2,11],[-3,35],[-8,42],[-14,39],[-16,29]],
 [[1,10],[12,9],[14,29],[11,42],[4,43],[1,31]],
 [[-11,-16],[-20,-10],[-23,8],[-16,17],[-12,13],[-15,3],[-8,-8]],
 [[10,-17],[19,-10],[22,7],[15,16],[11,11],[15,0],[7,-9]],
 [[-10,-19],[-17,-10],[-15,5],[-10,18],[10,17],[15,4],[16,-11],[10,-19]],
 [[-9,-29],[-6,-38],[4,-40],[12,-34],[13,-24],[6,-17],[-4,-18],[-11,-23]]
 ];
 forms.forEach((raw,j)=>{
 const pts=raw.map(([x,y])=>[x*broad+lean*(-y/45)+(j===5?head:0)+(rr()-.5)*2.3,y+(rr()-.5)*3]);
 path(g,pts);const grad=g.createLinearGradient(-18,-32,18,22);grad.addColorStop(0,color(1.46));grad.addColorStop(.30,color(1.14));grad.addColorStop(.66,color(.83));grad.addColorStop(1,color(.49));g.fillStyle=grad;g.fill();g.strokeStyle=color(.52);g.lineWidth=.85;g.stroke();g.save();g.clip();
 for(let k=0;k<140;k++){const x=(rr()-.5)*48,y=(rr()-.5)*88;g.fillStyle=rr()<.52?'rgba(20,12,7,.14)':'rgba(255,226,187,.13)';g.fillRect(x,y,.6+rr()*1.4,.5+rr()*1.3)}g.restore();
 });
 // A separate small highlight on the cranium; body folds stay quiet.
 g.strokeStyle='rgba(255,221,180,.19)';g.lineWidth=1.2;g.beginPath();g.moveTo(-8+head,-31);g.quadraticCurveTo(-6+head,-37,3+head,-36);g.stroke();
 return c;
}
const sprites=Array.from({length:12},(_,i)=>palettes.map((_,j)=>sprite(i,j)));
function render(t){ctx.drawImage(bg,0,0);const poses=people.map(p=>({p,q:pose(p,t)}));
 // No trace is drawn. The final field is materially indistinguishable from its opening.
 // Long but very soft individual shadows. Do not draw any object in the vacancy.
 const ordered=poses.sort((a,b)=>a.q.y-b.q.y);for(const {p,q} of ordered){if(q.x<-55||q.x>W+55||q.y<-55||q.y>H+55)continue;const s=p.size*.31;ctx.save();ctx.translate(q.x+5,q.y+7);ctx.rotate(q.angle+.07);ctx.scale(s,s);let sh=ctx.createRadialGradient(0,0,4,0,7,43);sh.addColorStop(0,'rgba(0,0,0,.57)');sh.addColorStop(.55,'rgba(0,0,0,.34)');sh.addColorStop(1,'rgba(0,0,0,0)');ctx.scale(.68,1);ctx.fillStyle=sh;ctx.fillRect(-50,-50,100,110);ctx.restore()}
 for(const {p,q} of ordered){if(q.x<-55||q.x>W+55||q.y<-55||q.y>H+55)continue;const s=p.size*.31;ctx.save();ctx.translate(q.x,q.y);ctx.rotate(q.angle);ctx.scale(s,s);ctx.drawImage(sprites[p.shape][Math.min(5,Math.floor(p.shade*6))],-50,-66);ctx.restore()}
 canvas.dataset.progress=(t/DURATION).toFixed(5);
}
const btn=document.getElementById('play'),slider=document.getElementById('position'),clock=document.getElementById('clock');let t=0,playing=!matchMedia('(prefers-reduced-motion: reduce)').matches,last=null,raf=null;
function format(s){s=Math.floor(s);return Math.floor(s/60)+':'+String(s%60).padStart(2,'0')}
function draw(){render(t);slider.value=Math.round(t*100);clock.value=format(t)+' / 1:36';btn.textContent=playing?'Pause':t>=DURATION?'Replay':'Play'}
function frame(now){if(!playing){raf=null;return}if(last!==null)t=Math.min(DURATION,t+(now-last)/1000);last=now;if(t>=DURATION)playing=false;draw();raf=playing?requestAnimationFrame(frame):null}
function start(){last=null;if(raf===null)raf=requestAnimationFrame(frame)}
btn.addEventListener('click',()=>{if(playing){playing=false;last=null}else{if(t>=DURATION)t=0;playing=true;start()}draw()});
slider.addEventListener('input',()=>{t=Number(slider.value)/100;playing=false;last=null;draw()});
document.addEventListener('visibilitychange',()=>{last=null});draw();if(playing)start();
