'use strict';
// Original animated drawing. Coordinates are in a fixed 1200 x 675 film frame.
const DURATION=52;
const W=1200,H=675;
const clamp=(x,a=0,b=1)=>Math.max(a,Math.min(b,x));
const ease=x=>{x=clamp(x);return x*x*(3-2*x)};
const lerp=(a,b,x)=>a+(b-a)*x;
// Relative position: approach, almost match, then separate. Continuous at boundaries.
function offset(t){
 t=clamp(t,0,DURATION);
 if(t<18) return lerp(-1000,-12,ease(t/18));
 if(t<32) return lerp(-12,12,ease((t-18)/14));
 return lerp(12,1360,ease((t-32)/20));
}
function rand(seed){return ()=>{seed=(Math.imul(seed,1664525)+1013904223)>>>0;return seed/4294967296}}
function film(c){
 const rng=rand(17421), texture=document.createElement('canvas');texture.width=W;texture.height=H;
 const g=texture.getContext('2d');
 for(let i=0;i<48000;i++){const x=rng()*W,y=rng()*H;g.fillStyle=rng()<.52?'rgba(239,223,194,.055)':'rgba(0,0,0,.10)';g.fillRect(x,y,.6+rng()*1.7,.55+rng()*1.5)}
 const scratches=Array.from({length:47},()=>[rng()*W,rng()*H,rng()*18+3]);
 function rect(x,y,w,h,color){c.fillStyle=color;c.fillRect(x,y,w,h)}
 function path(p,color,stroke,width=1){c.beginPath();c.moveTo(...p[0]);for(const v of p.slice(1))c.lineTo(...v);c.closePath();if(color){c.fillStyle=color;c.fill()}if(stroke){c.strokeStyle=stroke;c.lineWidth=width;c.stroke()}}
 function line(p,color,width=1){c.beginPath();c.moveTo(...p[0]);for(const v of p.slice(1))c.lineTo(...v);c.strokeStyle=color;c.lineWidth=width;c.stroke()}
 function ellipse(x,y,rx,ry,color){c.beginPath();c.ellipse(x,y,rx,ry,0,0,Math.PI*2);c.fillStyle=color;c.fill()}
 function round(x,y,w,h,r,fill){c.beginPath();c.roundRect(x,y,w,h,r);c.fillStyle=fill;c.fill()}
 function gradient(x,y,xx,yy,stops){const p=c.createLinearGradient(x,y,xx,yy);for(const [a,b] of stops)p.addColorStop(a,b);return p}
 function person(x,y,s,kind,t){
  c.save();c.translate(x,y);c.scale(s,s);
  const coat=['#374a48','#635848','#4c3937','#354348'][kind%4];
  // A seated figure, modelled as cut paper. Face turned towards carriage interior.
  path([[-39,85],[-35,36],[-22,17],[3,10],[26,24],[39,83]],coat);
  path([[-36,38],[-18,20],[-12,51],[-24,81],[-39,85]],'#263b3b');
  rect(-8,2,16,20,'#b28d69');
  ellipse(-1,-15,19,24,'#bfa17a');
  path([[-20,-11],[-20,-29],[-9,-39],[8,-38],[19,-25],[18,-11],[10,-26],[-6,-27],[-13,-12],[-17,2]],'#3b3431');
  path([[11,-12],[20,-4],[11,-2],[9,8],[-1,9]],'#c6a77e');
  line([[6,-13],[11,-13]],'#5e4c42',1.4);
  if(kind===0){
   const u=ease((t-22)/5),v=ease((t-27)/3),release=ease((t-30)/2),fold=lerp(1,.32,u);
   const px=lerp(10,80,v),py=lerp(42,77,v);
   const left=[lerp(px-12,1,release),lerp(py+8,72,release)],right=[lerp(px+20*fold,22,release),lerp(py+6,73,release)];
   line([[-23,40],[-13,55],left],'#af9170',9);
   line([[22,39],[31,54],right],'#bfa17a',8);
   c.save();c.translate(px,py);c.scale(1,lerp(1,.24,v));c.rotate(-v*1.27);
   path([[-28*fold,-26],[27*fold,-23],[29*fold,12],[-26*fold,15]],'#d3c6a3','#8f866d',1);
   for(let i=0;i<5;i++)line([[-21*fold,-16+i*5],[17*fold,-16+i*5]],'#8d856e',1);
   if(u>.05)line([[0,-25],[0,13]],'#ada287',1);
   c.restore();
  }else{line([[-22,38],[-12,68],[18,73]],'#b09778',8);line([[21,36],[30,62],[18,73]],'#a58b70',8)}
  c.restore();
 }
 function windowScene(x,y,w,h,i,t){
  c.save();c.beginPath();c.roundRect(x,y,w,h,14);c.clip();
  rect(x,y,w,h,gradient(x,y,x,y+h,[[0,'#cbb98d'],[.36,'#ad9871'],[1,'#696e5c']]));
  rect(x,y+11,w,7,'#e4d2a8');rect(x,y+18,w,3,'#978d71');
  // Far-side window and passing night, behind the occupants.
  round(x+21,y+39,w-42,83,6,'#706d5d');round(x+27,y+45,w-54,71,4,'#263b45');
  rect(x+27,y+97,w-54,19,'#42535a');
  for(let k=0;k<6;k++){const xx=x+27+((k*91-t*76+10000)%(w-54));rect(xx,y+71+(k%3)*10,2+(k%2)*3,3,'#9c9473')}
  rect(x+w/2-2,y+45,4,71,'#8b8066');
  // Carriage luggage rack, straps and upholstered seats.
  line([[x+3,y+27],[x+w-3,y+27]],'#7d745f',3);
  for(let k=0;k<8;k++)line([[x+9+k*(w-18)/7,y+21],[x+9+k*(w-18)/7,y+28]],'#a29677',1);
  if(i%3===1){round(x+28,y+9,53,15,3,'#665f51');rect(x+46,y+8,17,3,'#b0a17e')}
  round(x+15,y+115,66,107,13,'#65776d');round(x+20,y+118,55,91,10,'#718077');
  round(x+w-81,y+115,66,107,13,'#62736a');round(x+w-75,y+118,55,91,10,'#718077');
  if(i===0){
   rect(x+w*.64,y+197,5,24,'#595d51');
   path([[x+w*.49,y+195],[x+w*.78,y+195],[x+w*.81,y+202],[x+w*.46,y+202]],'#8b8068');
   rect(x+w*.46,y+202,w*.35,3,'#605c4e');
   person(x+w*.37,y+114,1.05,0,t)
  }
  else if(i===-1){round(x+w*.60,y+201,72,13,3,'#4e665e');round(x+w*.60,y+164,48,38,5,'#54483c');line([[x+w*.63,y+164],[x+w*.63,y+156],[x+w*.72,y+156],[x+w*.72,y+164]],'#b0a084',3)}
  else if(i===1){c.save();c.translate(x+w*.54,y+118);c.scale(-1,1);person(0,0,.94,2,t);c.restore();rect(x+w*.65,y+182,44,16,'#b8a17d')}
  else if(i%5===1){person(x+w*.68,y+118,.97,1,t)}
  else if(i%5===2){person(x+w*.32,y+113,1.04,2,t);person(x+w*.74,y+122,.94,3,t)}
  else if(i%5===-1){person(x+w*.62,y+122,.97,3,t)}
  else if(i%5===-2){round(x+w*.57,y+166,57,47,6,'#494b43');line([[x+w*.64,y+166],[x+w*.64,y+157],[x+w*.77,y+157],[x+w*.77,y+166]],'#817864',3)}
  rect(x,y+h-17,w,17,'#6a6b58');
  // Reflections belong to glass, not the scene inside.
  path([[x+6,y],[x+22,y],[x+w*.49,y+h],[x+w*.41,y+h]],'rgba(239,222,181,.065)');
  path([[x+w*.65,y],[x+w*.72,y],[x+w-1,y+h],[x+w-13,y+h]],'rgba(236,228,202,.055)');
  c.restore();
 }
 function render(t){
  t=clamp(t,0,DURATION);c.clearRect(0,0,W,H);
  rect(0,0,W,H,gradient(0,0,0,H,[[0,'#111f2b'],[.53,'#2d4148'],[1,'#0e1c23']]));
  // Distant city lights and passing landscape. Long horizontal planes.
  for(let k=0;k<23;k++){
   let xx=((k*159-t*19+12000)%1800)-250;const ht=18+(k*37%110);
   rect(xx,280-ht,55+(k*13%56),ht,'#273a41');
   if(k%3===0)rect(xx+8,270-ht,4,3,'#a58a65');
  }
  rect(0,282,W,12,'#35454a');rect(0,518,W,157,'#12252b');
  // The opposite train fills the view. Window zero is aligned during the still interval.
  const ox=600-142+offset(t),step=354;
  rect(0,116,W,444,gradient(0,116,0,560,[[0,'#4c5550'],[.05,'#72766a'],[.13,'#354747'],[.78,'#273b3d'],[.88,'#55635c'],[1,'#16292f']]));
  rect(0,153,W,4,'#8a8b72');rect(0,476,W,4,'#7a7b65');rect(0,491,W,13,'#152b30');rect(0,516,W,2,'#43504a');
  for(let i=-10;i<=10;i++){
   const x=ox+i*step;if(x>W+50||x+284<-50)continue;
   round(x-9,173,302,252,20,'#172b2e');round(x-3,179,290,240,17,'#848779');
   windowScene(x,182,284,234,i,t);
   line([[x+1,422],[x+281,422]],'#56655e',2);
   rect(x+316,159,2,319,'#273a3c');rect(x+319,159,1,319,'#59665c');
   for(let k=0;k<3;k++)ellipse(x+318,444+k*9,1.3,1.3,'#8a8871');
  }
  // Occasional foreground catenary posts. None interrupts the held window.
  for(let p of [1.5,8.4,14.6,38.6,45.4,50.3]){const xx=(t-p)*1900+W/2;if(xx>-80&&xx<W+80){rect(xx-11,0,23,H,'#17282d');rect(xx+11,0,5,H,'#42504b')}}
  // Foreground window frame, subtle carriage interior reflection.
  rect(0,0,W,67,gradient(0,0,0,67,[[0,'#11191d'],[.8,'#262f30'],[1,'#0b151a']]));
  rect(0,588,W,87,gradient(0,588,0,675,[[0,'#0c171b'],[.16,'#313937'],[.24,'#222c2c'],[1,'#111d22']]));
  rect(0,63,W,5,'#4e5147');rect(0,584,W,5,'#52554b');rect(0,0,32,H,'#111c20');rect(W-32,0,32,H,'#111c20');
  path([[34,68],[58,68],[255,584],[199,584]],'rgba(166,183,174,.035)');
  path([[1010,68],[1050,68],[1160,323],[1160,432]],'rgba(177,182,163,.045)');
  for(const [x,y,l] of scratches)line([[x,y],[x+l,y+1]],'rgba(205,212,188,.035)',.6);
  c.drawImage(texture,0,0);
  const vignette=c.createRadialGradient(600,310,240,600,310,680);vignette.addColorStop(0,'rgba(4,12,16,0)');vignette.addColorStop(1,'rgba(4,12,16,.33)');rect(0,0,W,H,vignette);
  // The film opens and closes to darkness, rather than a looping demonstration.
  const fade=Math.max(1-ease(t/1.6),ease((t-49)/3));if(fade>0)rect(0,0,W,H,`rgba(9,15,18,${fade})`);
 }
 return render;
}
if(typeof module!=='undefined')module.exports={offset,DURATION};
