'use strict';
// A fixed, binary interlacement. One warp and one weft pass each crossing.
// Texture, face and reverse are generated from the same physical-coordinate draft.
const NX=168, NY=228, P=6, W=NX*P, H=NY*P;
const clamp=(v,a=0,b=1)=>Math.min(b,Math.max(a,v));
const smooth=(a,b,v)=>{let q=clamp((v-a)/(b-a));return q*q*(3-2*q)};
function noise(a,b,c=0){let n=Math.imul(a+173,374761393)^Math.imul(b+67,668265263)^Math.imul(c+2,1274126177);n=Math.imul(n^(n>>>13),1274126177);return ((n^(n>>>16))>>>0)/4294967295;}
function rgb(c){return c.match(/../g).map(x=>parseInt(x,16));}
const mix=(a,b,t)=>a.map((x,i)=>x+(b[i]-x)*t);
const ink=(c,k)=>`rgb(${c.map(v=>Math.round(clamp(v*k,0,255))).join(',')})`;
function warpColour(i){
  let x=i/NX;
  let c=rgb(x<.58?'263c48':'713c35');
  if(x>.565&&x<.595)c=rgb('b28c66');
  if(x>.10&&x<.13)c=rgb('54686a');
  if(x>.85&&x<.88)c=rgb('ad7f58');
  if(i<2||i>=NX-2)c=rgb('263338');
  return mix(c,rgb('d7c8a4'),noise(i,0,1)*.075);
}
function weftColour(j){
  let y=j/NY,c=rgb('b99a71');
  if(y>.26&&y<.285)c=rgb('994d3a');
  if(y>.49&&y<.66)c=rgb('6a8583');
  if(y>.77&&y<.80)c=rgb('8f4639');
  if(y>.92)c=rgb('a78c64');
  if(j<2||j>=NY-2)c=rgb('746044');
  return mix(c,rgb('e4d8b7'),noise(0,j,2)*.095);
}
// Two paths, not symmetric: the broad band breaks at the middle; the narrower
// band returns through it, with a staggered offset. The pattern is encoded
// as regions of warp- and weft-faced twill, not as a painted overlay.
function motif(i,j){
  let x=(i+.5)/NX,y=(j+.5)/NY;
  let bend=.25+.60*smooth(.06,.94,y)-.20*Math.sin(2*Math.PI*(y-.10));
  let width=.075+.075*Math.sin(Math.PI*y);
  let band=Math.abs(x-bend)<width && !(y>.445&&y<.505);
  let thin=Math.abs(x-(bend-.18))<.017 && y>.08&&y<.76;
  let other=.83-.60*smooth(.18,.95,y)+.095*Math.sin(2*Math.PI*(y+.03));
  let returnBand=Math.abs(x-other)<.068 && y>.18 && y<.91;
  let cross=band!==returnBand;
  // Short diagonal ladder in the lower opening; density changes with the weave.
  if(y>.72&&y<.83&&x>.18&&x<.49){let p=(x-.18)*7+(y-.72)*6; if(Math.floor(p*5)%3===0)cross=!cross;}
  if(thin)cross=!cross;
  // plain border makes the structural change legible at the selvedge
  if(i<3||i>=NX-3||j<3||j>=NY-3)return 0;
  return cross?1:2;
}
const draft=Array.from({length:NY},(_,j)=>Uint8Array.from({length:NX},(_,i)=>{
  let mode=motif(i,j),phase=(i+j)%4;
  if(mode===0)return (i+j)%2;
  return mode===1?+(phase!==0):+(phase===2);
}));
const wc=Array.from({length:NX},(_,i)=>warpColour(i));
const fc=Array.from({length:NY},(_,j)=>weftColour(j));
function texture(back){
  let c=document.createElement('canvas');c.width=W;c.height=H;let g=c.getContext('2d');
  g.fillStyle='#201b16';g.fillRect(0,0,W,H);
  // First continuous yarns. A second, crossing-local pass restores the upper yarn.
  for(let i=0;i<NX;i++){g.fillStyle=ink(wc[i],.64);g.fillRect(i*P+.48,0,P-.96,H);}
  for(let j=0;j<NY;j++){g.fillStyle=ink(fc[j],.60);g.fillRect(0,j*P+.48,W,P-.96);}
  for(let j=0;j<NY;j++)for(let i=0;i<NX;i++){
    let x=i*P,y=j*P,up=!!(draft[j][i]^(back?1:0)),colour=up?wc[i]:fc[j];
    let k=.88+.16*noise(i,j,back?4:3);
    // Thin shadow, rounded fibre bundle, and two fine highlights. The grain is
    // fixed per crossing so the physical coordinate survives a turn.
    if(up){
      g.fillStyle='rgba(10,8,6,.48)';g.fillRect(x+.35,y,P-.2,P);
      g.fillStyle=ink(colour,k*.80);g.fillRect(x+.65,y,P-1.3,P);
      g.fillStyle=ink(colour,k*1.12);g.fillRect(x+1.25,y,P-2.65,P);
      g.fillStyle=ink(colour,k*1.30);g.fillRect(x+1.55,y,.62,P);
      g.fillStyle=ink(colour,k*.69);g.fillRect(x+P-1.15,y,.45,P);
      g.fillStyle=ink(colour,k*.90);g.fillRect(x+2.25,y+noise(i,j,7)*3,1.5,.45);
    }else{
      g.fillStyle='rgba(10,8,6,.5)';g.fillRect(x,y+.3,P,P-.1);
      g.fillStyle=ink(colour,k*.81);g.fillRect(x,y+.65,P,P-1.3);
      g.fillStyle=ink(colour,k*1.10);g.fillRect(x,y+1.25,P,P-2.65);
      g.fillStyle=ink(colour,k*1.27);g.fillRect(x,y+1.65,P,.60);
      g.fillStyle=ink(colour,k*.68);g.fillRect(x,y+P-1.12,P,.45);
      g.fillStyle=ink(colour,k*.91);g.fillRect(x+noise(i,j,8)*3,y+2.2,.45,1.6);
    }
  }
  return c;
}
const face=texture(false), reverse=texture(true);
const stage=document.querySelector('#stage'), ctx=stage.getContext('2d');
const slider=document.querySelector('#fold'),turn=document.querySelector('#turn');
let value=0, anim=0, direction=1, down=null;
const reduce=matchMedia('(prefers-reduced-motion: reduce)');
// Orthographic fold: the tangent rotates smoothly through pi over a finite
// interval. Integration of cos(theta) and sin(theta) gives one continuous cloth.
function geometry(t){
  const R=.087*W, center=W+R-(W+2*R)*t;
  const begin=center-R, end=center+R;
  let xs=new Float64Array(NX+1),zs=new Float64Array(NX+1),cs=new Float64Array(NX);
  function at(x){
    let theta=clamp((x-begin)/(2*R))*Math.PI;
    if(x<=begin)return [x,0,0];
    if(x>=end)return [begin-(x-end),4*R/Math.PI,Math.PI];
    return [begin+(2*R/Math.PI)*Math.sin(theta),(2*R/Math.PI)*(1-Math.cos(theta)),theta];
  }
  for(let i=0;i<=NX;i++){let [x,z]=at(i*P);xs[i]=x;zs[i]=z;}
  for(let i=0;i<NX;i++)cs[i]=Math.cos(at((i+.5)*P)[2]);
  let a=Math.min(...xs),b=Math.max(...xs);return {xs,zs,cs,mid:(a+b)/2};
}
function render(){
  const dpr=2,r=stage.getBoundingClientRect();
  const cw=Math.max(1,Math.round(r.width*dpr)),ch=Math.max(1,Math.round(r.height*dpr));
  if(stage.width!==cw||stage.height!==ch){stage.width=cw;stage.height=ch;}
  const scale=Math.min((cw-36*dpr)/W,(ch-34*dpr)/(H+W*.035)),ox=cw/2,oy=(ch-H*scale)/2;
  const {xs,zs,cs,mid}=geometry(value);
  ctx.clearRect(0,0,cw,ch);
  // Soft wall shadow, then strips painted back-to-front by depth.
  let x1=(Math.min(...xs)-mid)*scale+ox,x2=(Math.max(...xs)-mid)*scale+ox;
  ctx.save();ctx.shadowColor='rgba(0,0,0,.62)';ctx.shadowBlur=18*dpr;ctx.shadowOffsetX=7*dpr;ctx.shadowOffsetY=10*dpr;
  ctx.fillStyle='#111111';ctx.fillRect(x1,oy,x2-x1,H*scale);ctx.restore();
  const order=Array.from({length:NX},(_,i)=>i).sort((a,b)=>zs[a]+zs[a+1]-zs[b]-zs[b+1]||a-b);
  for(let i of order){
    let left=(xs[i]-mid)*scale+ox,right=(xs[i+1]-mid)*scale+ox;
    let dx=right-left, z=(zs[i]+zs[i+1])/2, top=oy-z*scale*.25;
    if(Math.abs(dx)<.16*dpr)continue;
    let tex=cs[i]>=0?face:reverse;
    ctx.save();ctx.translate(left,top);ctx.scale(dx/P,scale);ctx.drawImage(tex,i*P,0,P,H,0,0,P+Math.min(.9,.6*dpr/Math.abs(dx)*P),H);
    // Light travels with surface normal, not with the motif. The bend is darker
    // near its edge; the reverse receives a little more light from the left.
    let shade=.30*(1-Math.abs(cs[i]))+(cs[i]<0?.025:0);
    if(shade>0){ctx.fillStyle=`rgba(12,10,8,${shade})`;ctx.fillRect(0,0,P+.5,H);}
    ctx.restore();
  }
}
function setValue(t){value=clamp(t);slider.value=Math.round(value*1000);render();}
function stop(){cancelAnimationFrame(anim);anim=0;}
slider.addEventListener('input',()=>{stop();setValue(+slider.value/1000)});
turn.addEventListener('click',()=>{
  stop();let from=value,to=from<.5?1:0;direction=to>from?1:-1;
  if(reduce.matches){setValue(to);return;}let start=performance.now();
  function tick(now){let p=clamp((now-start)/1800);setValue(from+(to-from)*(p*p*(3-2*p)));if(p<1)anim=requestAnimationFrame(tick);else anim=0;}
  anim=requestAnimationFrame(tick);
});
stage.addEventListener('pointerdown',e=>{if(e.button!==0)return;stop();down={x:e.clientX,v:value,id:e.pointerId};stage.setPointerCapture(e.pointerId)});
stage.addEventListener('pointermove',e=>{if(down&&e.pointerId===down.id)setValue(down.v+(down.x-e.clientX)/Math.max(140,stage.clientWidth*.72));});
for(let ev of ['pointerup','pointercancel','lostpointercapture'])stage.addEventListener(ev,e=>{if(down&&e.pointerId===down.id)down=null;});
const detail=document.querySelector('#detail'),inspect=document.querySelector('#inspect'),close=document.querySelector('#closeDetail');
inspect.addEventListener('click',()=>{
  const c=document.querySelector('#closeup'),g=c.getContext('2d');g.fillStyle='#1b1c1d';g.fillRect(0,0,720,720);
  // Match physical coordinates exactly; mirror the back as seen after turning.
  let sx=91*P,sy=112*P,s=27*P;g.imageSmoothingEnabled=false;
  g.drawImage(face,sx,sy,s,s,0,0,354,354);g.save();g.translate(720,0);g.scale(-1,1);g.drawImage(reverse,sx,sy,s,s,0,0,354,354);g.restore();
  // A second sample crosses the boundary between the two principal twills.
  sx=50*P;sy=163*P;g.drawImage(face,sx,sy,s,s,0,366,354,354);g.save();g.translate(720,0);g.scale(-1,1);g.drawImage(reverse,sx,sy,s,s,0,366,354,354);g.restore();
  detail.hidden=false;close.focus();
});
function closeDialog(){detail.hidden=true;inspect.focus();}close.addEventListener('click',closeDialog);detail.addEventListener('keydown',e=>{if(e.key==='Escape'){e.preventDefault();closeDialog();}if(e.key==='Tab'){e.preventDefault();close.focus();}});
document.querySelector('#draft').addEventListener('click',()=>{
  // A human-readable draft: 1 is warp above, 0 is weft above, viewed from haz.
  let t='A contrahilo\n168 warp ends x 228 weft picks\n1 = warp above weft; 0 = weft above warp\nTop row first; left end first.\n\n'+draft.map(row=>Array.from(row).join('')).join('\n')+'\n\nWARP COLOURS (left to right, RGB)\n'+wc.map((c,i)=>`${i+1} ${c.map(Math.round).join(',')}`).join('\n')+'\n\nWEFT COLOURS (top to bottom, RGB)\n'+fc.map((c,j)=>`${j+1} ${c.map(Math.round).join(',')}`).join('\n')+'\n';
  let url=URL.createObjectURL(new Blob([t],{type:'text/plain;charset=utf-8'})),a=document.createElement('a');a.href=url;a.download='a-contrahilo-trama.txt';a.click();setTimeout(()=>URL.revokeObjectURL(url),1000);
});
new ResizeObserver(render).observe(stage);render();
