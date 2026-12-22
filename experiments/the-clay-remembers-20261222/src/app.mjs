import {initial,change,undo,roll,tick,advance,description,impressionDescription,STEP,NAMES,LIMIT,X,Z,height,slope,zone} from './model.mjs';
import {makeRoom} from './scene.mjs';
// A quiet top-down relief of the very same world, not a simplified second game.
// Canvas2D is only the no-WebGL presentation; Three remains the native scene.
function flatRelief(canvas,doc){
 const c=canvas?.getContext?.('2d');if(!c||!doc.createElement)return null;
 const texture=doc.createElement('canvas');texture.width=180;texture.height=105;
 const g=texture.getContext('2d');if(!g)return null;
 const W=canvas.width,H=canvas.height,L=15,R=W-15,U=14,D=H-14;
 const px=x=>L+(x/X+1)*(R-L)/2,py=z=>U+(z/Z+1)*(D-U)/2;
 const color=['#cf985c','#e0bd72','#9e79a3'];let previous='';
 function oval(x,y,rx,ry,fill){c.beginPath();c.ellipse(x,y,rx,ry,0,0,Math.PI*2);c.fillStyle=fill;c.fill();}
 function draw(s){
  const sig=JSON.stringify([s.land,s.prints]);if(sig!==previous){previous=sig;const image=g.createImageData(texture.width,texture.height);
   for(let y=0;y<texture.height;y++)for(let x=0;x<texture.width;x++){
    const xx=(x/(texture.width-1)*2-1)*X,zz=(y/(texture.height-1)*2-1)*Z,h=height(s.land,xx,zz,s.prints),[dx,dz]=slope(s.land,xx,zz,s.prints);
    const relief=Math.hypot(dx,dz),shade=(dx*.65+dz*.43)/Math.sqrt(1+relief*relief);
    const contour=Math.max(0,1-Math.abs(h/.18-Math.round(h/.18))*12)*Math.min(1,relief*2);
    const lit=Math.max(-65,Math.min(62,shade*75+h*39-contour*10)),grain=((x*73+y*151+x*y*19)%31-15)*.21;const k=(y*texture.width+x)*4;
    image.data[k]=194+lit+grain;image.data[k+1]=143+lit+grain;image.data[k+2]=100+lit+grain;image.data[k+3]=255;
   }g.putImageData(image,0,0);
  }
  c.fillStyle='#302a35';c.fillRect(0,0,W,H);c.save();c.beginPath();c.roundRect(L,U,R-L,D-U,22);c.clip();c.drawImage(texture,L,U,R-L,D-U);
  c.strokeStyle='#775149';c.lineWidth=1.8;c.setLineDash([3,4]);c.beginPath();for(let k=0;k<s.trail.length;k++){const [x,z]=s.trail[k];if(k)c.lineTo(px(x),py(z));else c.moveTo(px(x),py(z));}c.stroke();c.setLineDash([]);
  for(const p of s.prints){const x=px(p.x),y=py(p.z);c.strokeStyle='#6f4549';c.lineWidth=2.1;c.beginPath();c.ellipse(x,y,p.kind===2?11:19,p.kind===2?24:17,0,0,Math.PI*2);c.stroke();if(p.kind===0){oval(x,y,7,5,'#805749');for(let k=-1;k<=1;k++)oval(x+7*k,y-8,3,3,'#805749');}else if(p.kind===1){for(let k=0;k<6;k++){const a=k*Math.PI/3;oval(x+10*Math.cos(a),y+10*Math.sin(a),4,4,'#805749');}}else{for(let k=-1;k<=1;k++){c.beginPath();c.moveTo(x+k*5,y-11);c.lineTo(x+k*5,y+11);c.stroke();}}}
  for(let i=0;i<3;i++){const a=s.friends[i],x=px(a.x),y=py(a.z),p=a.pose;c.save();c.translate(x,y);c.scale(1.15,1.15);c.translate(-x,-y);oval(x,y+7,21,14,'#67474b');if(i===0){oval(x,y,22,14,color[i]);oval(x-14,y-9,7,13,'#a9764d');oval(x+14,y-9,7,13,'#a9764d');oval(x,y+6,10,7,'#f5d8a3');oval(x,y+9,4,3,'#382a30');}else if(i===1){for(let k=0;k<7;k++){const a=k*2*Math.PI/7;oval(x+(15+4*p)*Math.cos(a),y+(15+4*p)*Math.sin(a),9,9,color[i]);}oval(x,y,13,13,'#f0d398');}else{oval(x,y,22+3*p,18-3*p,color[i]);oval(x-17,y-13,6,9,'#f1c698');oval(x+17,y-13,6,9,'#f1c698');}
   const eyes=i===2?[-10,0,10]:[-6,6];for(const e of eyes){oval(x+e,y-2,4,5,'#fff0ca');oval(x+e+1,y-1,1.8,2.8,'#382a30');}c.restore();
  }
  oval(px(s.ball.x)+2,py(s.ball.z)+5,17,14,'#75534d');oval(px(s.ball.x),py(s.ball.z),16,16,'#f8dfb1');oval(px(s.ball.x)-4,py(s.ball.z)-5,4,3,'#fff4db');
  c.restore();c.strokeStyle='#a47a72';c.lineWidth=2;c.beginPath();c.roundRect(L,U,R-L,D-U,22);c.stroke();
 }
 function pick(nx,ny,s,cssWidth){const x=nx*W,y=ny*H;if(x<L||x>R||y<U||y>D)return null;if(Math.hypot(x-px(s.ball.x),y-py(s.ball.z))<Math.max(30,24*W/Math.max(1,cssWidth)))return {type:'pearl'};return {type:'floor',zone:zone((2*(x-L)/(R-L)-1)*X)};}
 return {draw,pick};
}
export function mountRoom(T,doc=document,win=window){
 const $=id=>doc.getElementById(id),canvas=$('world'),stage=$('stage'),fallback=$('fallback'),status=$('status'),sound=$('sound'),motion=$('motion'),controls=$('controls'),flatCanvas=$('relief');
 const state=initial();const flat=flatRelief(flatCanvas,doc);let gentle=win.matchMedia('(prefers-reduced-motion: reduce)').matches,enabled=false,ctx=null,renderer=null,view=null,held=null,last=0,acc=0,dirty=true,lastText='',lastImpressions=null,frame=0,disposed=false;
 function audio(i){if(!enabled||!ctx||ctx.state!=='running')return;const t=ctx.currentTime,o=ctx.createOscillator(),g=ctx.createGain();o.type=i===2?'triangle':'sine';o.frequency.setValueAtTime([196,293.66,130.81][i],t);o.frequency.exponentialRampToValueAtTime([247,392,98][i],t+.20);g.gain.setValueAtTime(.001,t);g.gain.exponentialRampToValueAtTime(.055,t+.025);g.gain.exponentialRampToValueAtTime(.001,t+.26);o.connect(g);g.connect(ctx.destination);o.start(t);o.stop(t+.28);}
 function announce(text){status.textContent=text;}
 function sync(force=false){const impressions=impressionDescription(state);if(impressions!==lastImpressions){lastImpressions=impressions;$('impressions').textContent=impressions;}const text=description(state);if(force||text!==lastText){lastText=text;$('describe').textContent=text;for(let i=0;i<3;i++){$('level'+i).textContent=state.land[i]>.22?'hill':state.land[i]<-.22?'hollow':'low clay';$('up'+i).disabled=state.land[i]>=LIMIT-1e-8;$('down'+i).disabled=state.land[i]<=-LIMIT+1e-8;}$('undo').disabled=!state.history.length;}}
 function draw(){if(view&&renderer){view.update(state);renderer.render(view.scene,view.camera);}else flat?.draw(state);sync();dirty=false;}
 function cancel(){if(!held)return false;const h=held;held=null;if(h.kind==='floor')state.land[h.zone]=h.old;if(h.el.hasPointerCapture?.(h.id))h.el.releasePointerCapture(h.id);dirty=true;sync(true);return true;}
 function settle(){if(gentle){const events=advance(state,1.8);for(const i of new Set(events))audio(i);if(events.length){const i=events.at(-1);state.friends[i].pose=Math.max(state.friends[i].pose,.78);}}dirty=true;sync(true);}
 function act(kind,i,delta){cancel();if(kind==='roll'){roll(state,i);announce(i===-1?'The pearl rolls left.':i===1?'The pearl rolls right.':'The pearl rolls across the clay.');}else if(kind==='undo'){if(undo(state))announce('The floor returns to its earlier shape; the impressions stay.');}else if(change(state,i,state.land[i]+delta)){announce(`${NAMES[i]} has ${state.land[i]>.22?'a hill':state.land[i]<-.22?'a hollow':'low clay'}.`);}settle();}
 function fallbackMode(){cancel();view?.dispose();view=null;renderer?.dispose();renderer=null;canvas.hidden=true;fallback.hidden=false;stage.dataset.presentation="flat";controls.open=true;dirty=true;}
 function resize(){cancel();if(!renderer)return;const w=stage.clientWidth,h=stage.clientHeight;if(w<1||h<1)return;try{renderer.setSize(w,h,false);view?.dispose();view=makeRoom(T,state,w/h);dirty=true;}catch{fallbackMode();}}
 try{renderer=new T.WebGLRenderer({canvas,antialias:true,alpha:false});renderer.setPixelRatio(Math.min(2,win.devicePixelRatio||1));resize();}catch{fallbackMode();}
 function target(e,el){const r=el.getBoundingClientRect(),nx=(e.clientX-r.left)/r.width,ny=(e.clientY-r.top)/r.height;if(el===flatCanvas)return flat?.pick(nx,ny,state,r.width);if(!view)return null;view.update(state);return view.pick(nx*2-1,1-ny*2);}
 function down(e,el){if(disposed||held||e.isPrimary===false||(e.pointerType==='mouse'&&e.button!==0))return;const h=target(e,el);if(!h)return;held={id:e.pointerId,el,kind:h.type,zone:h.zone,old:state.land[h.zone],y:e.clientY,x:e.clientX,moved:false};try{el.setPointerCapture(e.pointerId);}catch{}e.preventDefault();}
 function move(e){const h=held;if(!h||h.id!==e.pointerId)return;if(e.pointerType==='mouse'&&!(e.buttons&1)){cancel();return;}const dx=e.clientX-h.x,dy=e.clientY-h.y;if(Math.hypot(dx,dy)>5)h.moved=true;if(h.kind==='floor'&&h.moved){change(state,h.zone,h.old-dy/Math.max(65,stage.clientHeight*.23),false);dirty=true;}e.preventDefault();}
 function up(e){const h=held;if(!h||h.id!==e.pointerId)return;held=null;if(h.el.hasPointerCapture?.(h.id))h.el.releasePointerCapture(h.id);if(h.kind==='floor'){const value=h.moved?state.land[h.zone]:h.old-.45;state.land[h.zone]=h.old;change(state,h.zone,value);announce(`${NAMES[h.zone]} feels the clay change.`);}else if(h.kind==='pearl'){const dx=e.clientX-h.x;const direction=Math.abs(dx)>10?Math.sign(dx):0;roll(state,direction);announce(direction<0?'The pearl rolls left.':direction>0?'The pearl rolls right.':'The pearl rolls across the clay.');}settle();}
 const onCancel=e=>{if(held?.id===e.pointerId)cancel();};
 for(const el of [canvas,flatCanvas]){el.addEventListener('pointerdown',e=>down(e,el));el.addEventListener('pointermove',move);el.addEventListener('pointerup',up);el.addEventListener('pointercancel',onCancel);el.addEventListener('lostpointercapture',onCancel);el.addEventListener('pointerleave',e=>{if(held?.el===el&&held.id===e.pointerId&&!el.hasPointerCapture?.(e.pointerId))cancel();});}canvas.addEventListener('webglcontextlost',e=>{e.preventDefault();fallbackMode();announce('The clay controls still work without 3D.');});win.addEventListener('blur',cancel);doc.addEventListener('visibilitychange',()=>{cancel();last=0;acc=0;});
 for(let i=0;i<3;i++){ $('up'+i).addEventListener('click',()=>act('floor',i,.45));$('down'+i).addEventListener('click',()=>act('floor',i,-.45));}
 $('roll').addEventListener('click',()=>act('roll',-1));$('roll-right').addEventListener('click',()=>act('roll',1));$('undo').addEventListener('click',()=>act('undo'));
 sound.addEventListener('click',async()=>{enabled=!enabled;sound.setAttribute('aria-pressed',String(enabled));sound.textContent=enabled?'Sound on':'Sound off';if(enabled){try{const A=win.AudioContext||win.webkitAudioContext;ctx??=new A();await ctx.resume();}catch{enabled=false;sound.setAttribute('aria-pressed','false');sound.textContent='Sound unavailable';}}});
 function motionText(){motion.textContent=gentle?'Motion still':'Motion flowing';motion.setAttribute('aria-pressed',String(gentle));}motion.addEventListener('click',()=>{cancel();gentle=!gentle;acc=0;motionText();dirty=true;});motionText();
 const observer=typeof win.ResizeObserver==='function'?new win.ResizeObserver(resize):null;observer?.observe(stage);if(!observer)win.addEventListener('resize',resize);
 function loop(now){if(disposed)return;const dt=last?Math.min(.075,(now-last)/1000):0;last=now;if(!gentle&&!held&&!doc.hidden){acc+=dt;while(acc>=STEP){tick(state);for(const i of state.events)audio(i);acc-=STEP;}dirty=true;}else acc=0;if(dirty)draw();frame=win.requestAnimationFrame(loop);}
 sync(true);frame=win.requestAnimationFrame(loop);return {state,cancel,act,dispose(){disposed=true;cancel();win.cancelAnimationFrame(frame);observer?.disconnect();view?.dispose();renderer?.dispose();ctx?.close();}};
}
