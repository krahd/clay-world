
// Deterministic utility-based agents; all distances in world units.
function makeWorld(seed=2026){
 let rng=seed>>>0;const random=()=>((rng=(Math.imul(rng,1664525)+1013904223)>>>0)/4294967296),clamp=(v,a,b)=>Math.max(a,Math.min(b,v)),dist=(a,b)=>Math.hypot(a.x-b.x,a.z-b.z);
 const traits=[['Dog',1.55,1.05,.9],['Egg',.53,.48,.25],['Monster',.85,1.25,.65],['Floating head',.95,.65,.5],['Orange figure',1.15,.62,.95],['Flower',0,.55,.4]],starts=[[-3.6,-1.8],[.3,-3.7],[2.5,.1],[3.8,-3.1],[-2.6,2.5],[3.6,2.8]];
 const stations=[{x:-5,z:3,kind:'rest',r:.7},{x:0,z:4.5,kind:'music',r:.8},{x:4.9,z:-1.5,kind:'inspect',r:.55},{x:-.6,z:-4.9,kind:'inspect',r:.55},{x:-4.6,z:-3.7,kind:'food',r:.45},{x:1.9,z:-4.5,kind:'water',r:.55}];
 const agents=traits.map(([name,speed,r,social],i)=>({name,speed,r,social,x:starts[i][0],z:starts[i][1],vx:0,vz:0,heading:i===0?1.1:0,energy:.85,hunger:.15,thirst:.12,curiosity:.6+random()*.4,loneliness:.3,state:'explore',timer:0,goal:null,partner:-1,phase:0,cooldown:0,affinity:Array(6).fill(0),visits:Array(6).fill(0),arrived:false,stuck:0,resting:false,waypoint:null}));
 // Five ceramic resonators: passive until touched, with bounded deterministic dynamics.
 const pieces=[[-2.8,2.1,.27,0x78a5a1,0],[1.9,2.1,.22,0xe9bb72,1],[-3.2,-2.7,.31,0xbd879b,2],[3.4,-2.9,.24,0xc8805d,3],[.2,-2.9,.28,0xe6d9bf,4]].map(([x,z,r,color,tone],id)=>({id,x,z,y:r,r,color,tone,vx:0,vy:0,vz:0,spin:0,angle:0,holder:-1,lastStrike:-10}));
 const strikes=[],waves=[],fossils=[],voices=[];let strikeSerial=0,fossilSerial=0,voiceSerial=0;
 // A fossil is a local clay record of an actual sympathetic resonance, not a reward.
 // Both endpoints are kept in world coordinates even if the resonators later move.
 function fossilise(hit){
  if(!hit.source||hit.energy<.09||Math.hypot(hit.source.x-hit.x,hit.source.z-hit.z)<.45)return;
  const first=hit.from< hit.piece, a=first?hit.source:hit,b=first?hit:hit.source;
  const tones=first?[pieces[hit.from].tone,hit.tone]:[hit.tone,pieces[hit.from].tone];
  const near=fossils.find(f=>f.tones[0]===tones[0]&&f.tones[1]===tones[1]&&Math.hypot(f.a.x-a.x,f.a.z-a.z)<.48&&Math.hypot(f.b.x-b.x,f.b.z-b.z)<.48);
  if(near){near.visits=Math.min(1000,near.visits+1);near.energy=Math.min(1,near.energy*.8+hit.energy*.5);return;}
  if(fossils.length>=36)fossils.shift();
  const dx=b.x-a.x,dz=b.z-a.z,d=Math.hypot(dx,dz),mx=(a.x+b.x)*.5,mz=(a.z+b.z)*.5;
  fossils.push({id:++fossilSerial,a:{x:a.x,z:a.z},b:{x:b.x,z:b.z},x:mx-dz/d*.58,z:mz+dx/d*.58,tones,energy:hit.energy,visits:1,author:hit.author,root:hit.root,created:time,lastPlayed:-10});
 }
 function voiceFossil(id,author,responseTo=null){
  if(!Number.isInteger(id)||id<1)throw Error('Invalid acoustic fossil');
  const f=fossils.find(q=>q.id===id),a=agents[author];
  if(!f||time-f.lastPlayed<.4||(a&&dist(a,f)>a.r+1.1))return false;
  f.lastPlayed=time;
  for(let i=0;i<2;i++){const p=i?f.b:f.a;voices.push({serial:++voiceSerial,fossil:id,tone:f.tones[i],x:p.x,y:.08,z:p.z,time,energy:Math.min(.5,.18+f.energy*.35),author,...(responseTo===null?{}:{responseTo})});}
  while(voices.length>48)voices.shift();return true;
 }
 function revoice(id){return voiceFossil(id,manual.index)}
 const COUPLING=2.65,MAX_WAVES=8;
 // A temporary wave is an acoustic event, not a persistent score or goal.
 // The visited mask prevents feedback loops even when several paths meet.
 function scheduleEchoes(p,hit,wave){
  for(const q of pieces){
   if(wave.seen&(1<<q.id))continue;
   const d=Math.hypot(p.x-q.x,p.y-q.y,p.z-q.z),energy=hit.energy*.70*(1-d/3.4);
   if(d>COUPLING||energy<.09)continue;
   wave.seen|=1<<q.id;
   wave.pending.push({at:time+.12+d*.16,from:p.id,to:q.id,energy,author:hit.author,hop:hit.hop+1});
  }
 }
 function soundPiece(p,energy,author=-1,wave=null,from=-1,hop=0){
  if(time-p.lastStrike<.12)return false;
  p.lastStrike=time;const serial=++strikeSerial;
  const hit={serial,piece:p.id,tone:p.tone,x:p.x,y:p.y,z:p.z,energy:clamp(energy,.06,1),author,time,root:wave?.root??serial,from,hop,source:from<0?null:{x:pieces[from].x,y:pieces[from].y,z:pieces[from].z}};
  strikes.push(hit);if(strikes.length>48)strikes.shift();fossilise(hit);
  if(wave)scheduleEchoes(p,hit,wave);
  else {const next={root:serial,seen:1<<p.id,pending:[]};scheduleEchoes(p,hit,next);if(next.pending.length){if(waves.length>=MAX_WAVES)waves.shift();waves.push(next);}}
  return true;
 }
 function advanceWaves(){
  for(let i=0;i<waves.length;){const wave=waves[i];
   wave.pending.sort((a,b)=>a.at-b.at||a.to-b.to);
   // At most four arrivals can ever be added to a five-piece wave.
   while(wave.pending.length&&wave.pending[0].at<=time+1e-9){
    const event=wave.pending.shift(),p=pieces[event.from],q=pieces[event.to];
    // A wave cannot leap across a gap opened by moving the object.
    if(Math.hypot(p.x-q.x,p.y-q.y,p.z-q.z)<=COUPLING)soundPiece(q,event.energy,event.author,wave,p.id,event.hop);
    wave.pending.sort((a,b)=>a.at-b.at||a.to-b.to);
   }
   if(wave.pending.length)i++;else waves.splice(i,1);
  }
 }
 function releasePiece(p,thrown=false){const a=agents[p.holder];p.holder=-1;if(!a)return;const x=Math.sin(a.heading),z=Math.cos(a.heading);p.vx=a.vx+x*(thrown?3.8:.35);p.vz=a.vz+z*(thrown?3.8:.35);p.vy=thrown?3.2:0;p.spin=thrown?3.5:.2;}
 function grip(){const i=manual.index,a=agents[i];if(!a||!a.speed)return false;const held=pieces.find(p=>p.holder===i);if(held){releasePiece(held);return true}const p=pieces.filter(q=>q.holder<0&&dist(q,a)<a.r+.8&&q.y<1.5).sort((u,v)=>dist(u,a)-dist(v,a)||u.id-v.id)[0];if(!p)return false;p.holder=i;p.vx=p.vy=p.vz=p.spin=0;soundPiece(p,.2,i);return true}
 function toss(){const p=pieces.find(q=>q.holder===manual.index&&q.holder>=0);if(!p)return false;releasePiece(p,true);return true}
 function strike(id){if(!Number.isInteger(id)||id<0||id>=pieces.length)throw Error('Invalid resonator');return soundPiece(pieces[id],.65,manual.index)}
 function playPieces(dt,roam){
  for(const p of pieces){
   if(p.holder>=0){const a=agents[p.holder],reach=a.r*.75+p.r*.4;p.x=a.x+Math.sin(a.heading)*reach;p.z=a.z+Math.cos(a.heading)*reach;p.y=p.holder===3?1.55:.68;p.angle=a.heading;continue}
   if(p.y>p.r+1e-5||Math.abs(p.vy)>.001||Math.hypot(p.vx,p.vz)>.001){
    p.vy-=9.8*dt;p.x+=p.vx*dt;p.y+=p.vy*dt;p.z+=p.vz*dt;p.angle=(p.angle+p.spin*dt)%(Math.PI*2);
    if(p.y<p.r){const impact=-p.vy;p.y=p.r;p.vy=impact>.55?impact*.32:0;if(impact>.65)soundPiece(p,impact/5);const damp=Math.exp(-3*dt);p.vx*=damp;p.vz*=damp;p.spin*=damp;}
    const d=Math.hypot(p.x,p.z),edge=7.65-p.r;if(d>edge){const nx=p.x/d,nz=p.z/d,v=p.vx*nx+p.vz*nz;p.x=nx*edge;p.z=nz*edge;if(v>0){p.vx-=1.65*v*nx;p.vz-=1.65*v*nz;soundPiece(p,v/4)}}
   }
   if(roam&&p.y<p.r+.1&&time-p.lastStrike>4){const i=agents.findIndex((a,i)=>i!==manual.index&&['inspect','music','festival'].includes(a.state)&&dist(a,p)<a.r+p.r+.25);if(i>=0)soundPiece(p,.25,i)}
  }
  // Equal-mass contact approximation, with a deterministic separation axis at coincidence.
  for(let i=0;i<pieces.length;i++)for(let j=i+1;j<pieces.length;j++){const a=pieces[i],b=pieces[j];if(a.holder>=0||b.holder>=0||Math.abs(a.y-b.y)>a.r+b.r)continue;const dx=b.x-a.x,dz=b.z-a.z,d=Math.hypot(dx,dz),gap=a.r+b.r;if(d>=gap)continue;const nx=d>1e-6?dx/d:1,nz=d>1e-6?dz/d:0,pen=(gap-d)*.5;a.x-=nx*pen;a.z-=nz*pen;b.x+=nx*pen;b.z+=nz*pen;const rel=(b.vx-a.vx)*nx+(b.vz-a.vz)*nz;if(rel<0){const impulse=-rel*.76;a.vx-=nx*impulse;a.vz-=nz*impulse;b.vx+=nx*impulse;b.vz+=nz*impulse;if(impulse>.2){soundPiece(a,impulse/3);soundPiece(b,impulse/3)}}}
 }
 const manual={index:-1,x:0,z:0};const ball={x:0,z:1.5,vx:0,vz:0};let time=0,events=[],beacon=null,weather='clear',weatherTimer=65,festival=null,nextFestival=35,metrics={greetings:0,kicks:0,meals:0,drinks:0,concerts:0,duets:0,festivals:0,emergencyRests:0};
 function log(a,text){events.unshift({time,who:a.name,text});events=events.slice(0,30)}
 function state(a,s,d,g=null,p=-1){if(a.state!==s)log(a,s);a.state=s;a.timer=d;a.goal=g;a.partner=p;a.arrived=false;a.waypoint=null;a.stuck=0;}
 function choose(a,i){if(!a.speed){state(a,'rooted',5);return}if(a.energy<.16){state(a,'recover',8);metrics.emergencyRests++;return}if(a.thirst>.82){state(a,'water',24,stations[5]);return}if(a.hunger>.85){state(a,'food',24,stations[4]);return}const options=[];const offer=(score,s,d,g,p=-1)=>options.push({score:score+random()*.12,s,d,g,p});
 offer(.25+a.curiosity*.25,'explore',5+random()*5,{x:(random()-.5)*9.8,z:(random()-.5)*9});offer((1-a.energy)*1.65,'rest',15,stations[0]);offer(a.hunger*1.7,'food',15,stations[4]);offer(a.thirst*1.8,'water',15,stations[5]);
 if(festival&&a.energy>.35&&a.hunger<.65&&a.thirst<.65)offer(1.45,'festival',18,festival);if(beacon)offer(1.35,'investigate',10,beacon);if(i===0)offer(.75+(a.cooldown<=0?.2:0),'fetch',9,ball);
 if(a.cooldown<=0)for(let j=0;j<agents.length;j++){const b=agents[j];if(j===i||!b.speed||b.cooldown>0||b.state==='greet'||b.state==='rest'||dist(a,b)>6)continue;offer(.18+a.social*.35+a.loneliness*.7+a.affinity[j]*.04-dist(a,b)*.035,'approach',10,b,j)}
 for(let j=1;j<=3;j++)offer(.3+a.curiosity*.35-a.visits[j]*.025,stations[j].kind,13,stations[j]);if(weather==='rain')offer(.8,'rest',14,stations[0]);const q=options.sort((x,y)=>y.score-x.score)[0];state(a,q.s,q.d,q.g,q.p);}
 function step(dt,roam=true){if(!Number.isFinite(dt)||dt<=0||dt>.25)throw Error('invalid timestep');time+=dt;if(time>=nextFestival&&!festival){festival={x:0,z:2.8,r:.45,until:time+24};metrics.festivals++;log({name:'Garden'},'music gathering');}if(festival&&time>festival.until){festival=null;nextFestival=time+50;for(const a of agents)if(a.state==='festival')a.timer=0;}weatherTimer-=dt;if(weatherTimer<=0){weather=weather==='clear'?'rain':'clear';weatherTimer=weather==='rain'?25:75;log({name:'Garden'},weather)}if(beacon&&time>beacon.until)beacon=null;
 ball.x+=ball.vx*dt;ball.z+=ball.vz*dt;ball.vx*=Math.exp(-1.4*dt);ball.vz*=Math.exp(-1.4*dt);for(const k of ['x','z'])if(Math.abs(ball[k])>5.6){ball[k]=Math.sign(ball[k])*5.6;ball[k==='x'?'vx':'vz']*=-.65;}
 for(let i=0;i<agents.length;i++){const a=agents[i];a.cooldown=Math.max(0,a.cooldown-dt);a.timer-=dt;const controlled=manual.index===i;if(controlled){if(a.timer<=0&&a.state!=="inhabit")state(a,"inhabit",1);a.goal=null;}else if((a.speed&&a.energy<.12&&a.state!=='recover')||(a.speed&&a.state!=='recover'&&((a.thirst>.82&&a.state!=='water')||(a.thirst<=.82&&a.hunger>.85&&a.state!=='food')))||a.timer<=0||a.state==='festival'&&!festival||a.state==='explore'&&!a.goal||a.state==='investigate'&&!beacon)choose(a,i);let dx=a.goal?a.goal.x-a.x:0,dz=a.goal?a.goal.z-a.z:0,d=Math.hypot(dx,dz),stop=a.state==='approach'?a.r+(agents[a.partner]?.r||.5)+.28:a.state==='fetch'?a.r+.18:a.goal?.r?a.r+a.goal.r+.12:.4;
 if(roam&&a.state==='approach'&&d<stop+.18){const j=a.partner,b=agents[j];if(b&&b.cooldown<=0&&!['greet','recover','food','water','rest'].includes(b.state)){state(a,'greet',3,null,j);state(b,'greet',3,null,i);a.cooldown=b.cooldown=9;a.affinity[j]=Math.min(5,a.affinity[j]+1);b.affinity[i]=Math.min(5,b.affinity[i]+1);a.loneliness=b.loneliness=0;metrics.greetings++;}else state(a,'explore',1);}
 if(roam&&a.state==='fetch'&&d<stop+.12&&a.cooldown<=0){let n=d||1;ball.vx=dx/n*4.2;ball.vz=dz/n*4.2;a.cooldown=1.8;metrics.kicks++;log(a,'nudged the ball');}
 let arrived=!!a.goal&&d<stop+.22;if(arrived&&!a.arrived&&stations.includes(a.goal)){a.visits[stations.indexOf(a.goal)]++;if(a.state==='food')metrics.meals++;if(a.state==='water')metrics.drinks++;if(a.state==='music')metrics.concerts++;log(a,'arrived at '+a.state);}a.arrived=arrived;
 let vx=0,vz=0;if(roam&&a.speed&&a.state!=='recover'&&a.goal&&d>stop){let v=a.speed*(weather==='rain'?.8:1)*Math.min(1,(d-stop)*2);vx=dx/d*v;vz=dz/d*v;
 // Steer around obstacles before contact. Deterministic side choice prevents oscillation.
 for(const o of stations){if(o===a.goal)continue;const ox=o.x-a.x,oz=o.z-a.z,along=(ox*dx+oz*dz)/d,cross=(ox*dz-oz*dx)/d,clear=a.r+o.r+.3;if(along>0&&along<Math.min(d,clear+1.2)&&Math.abs(cross)<clear){const side=Math.abs(cross)>.08?Math.sign(cross):(i%2?1:-1);vx+=-dz/d*side*v*.95;vz+=dx/d*side*v*.95;}}
 }
 if(controlled){vx=manual.x*a.speed;vz=manual.z*a.speed;}
 if(roam&&a.speed&&a.state!=='recover'){for(const o of stations){if(o===a.goal)continue;let x=a.x-o.x,z=a.z-o.z,l=Math.hypot(x,z),gap=a.r+o.r+.15;if(l<gap&&l>1e-5){vx+=x/l*(gap-l)*3;vz+=z/l*(gap-l)*3;}}for(let j=0;j<agents.length;j++){if(j===i||i===3||j===3)continue;const b=agents[j];let x=a.x-b.x,z=a.z-b.z,l=Math.hypot(x,z),gap=a.r+b.r+.25;if(l<gap&&l>1e-5){vx+=x/l*(gap-l)*3;vz+=z/l*(gap-l)*3;}}}
 let v=Math.hypot(vx,vz),cap=a.speed*1.2;if(v>cap&&v>0){vx*=cap/v;vz*=cap/v}let f=1-Math.exp(-5*dt);a.vx=roam?a.vx+(vx-a.vx)*f:0;a.vz=roam?a.vz+(vz-a.vz)*f:0;a.x=clamp(a.x+a.vx*dt,-5.4,5.4);a.z=clamp(a.z+a.vz*dt,-5.1,5.1);let speed=Math.hypot(a.vx,a.vz);let h=speed>.06?Math.atan2(a.vx,a.vz):a.state==='greet'&&agents[a.partner]?Math.atan2(agents[a.partner].x-a.x,agents[a.partner].z-a.z):a.heading;a.heading+=Math.atan2(Math.sin(h-a.heading),Math.cos(h-a.heading))*f;a.phase+=speed*dt*5;
 if(a.speed){a.energy=clamp(a.energy+dt*(a.state==='recover'?.16:a.state==='rest'&&arrived?.12:-.003-speed*.008),0,1);a.hunger=clamp(a.hunger+dt*(a.state==='food'&&arrived?-.16:.003),0,1);a.thirst=clamp(a.thirst+dt*(a.state==='water'&&arrived?-.18:.004),0,1);a.loneliness=clamp(a.loneliness+dt*.004,0,1);if(a.state==='recover'&&a.energy>.8)a.timer=0;if(arrived&&((a.state==='food'&&a.hunger<.08)||(a.state==='water'&&a.thirst<.08)||(a.state==='rest'&&a.energy>.94)))a.timer=0;}}
 if(festival&&roam){const present=agents.filter(a=>a.state==='festival'&&dist(a,festival)<3);if(present.length>=2){if(!festival.duet){metrics.duets++;festival.duet=true;log({name:'Garden'},'ensemble started');}for(const a of present){a.loneliness=Math.max(0,a.loneliness-dt*.08);a.phase+=dt*2;}}}if(roam)for(let pass=0;pass<5;pass++)for(let i=0;i<agents.length;i++)for(let j=i+1;j<agents.length;j++){if(i===3||j===3)continue;const a=agents[i],b=agents[j];let dx=a.x-b.x,dz=a.z-b.z,d=Math.hypot(dx,dz),gap=a.r+b.r;if(d>=gap)continue;if(d<1e-6){dx=1e-6;dz=0;d=1e-6}const push=(gap-d)*.85,wa=a.speed===0?0:b.speed===0?1:.5;for(const [q,w,sign] of [[a,wa,1],[b,1-wa,-1]]){q.x=clamp(q.x+sign*dx/d*push*w,-5.4,5.4);q.z=clamp(q.z+sign*dz/d*push*w,-5.1,5.1);}}
 playPieces(dt,roam);advanceWaves();
 }
 function possess(i){if(!Number.isInteger(i)||i< -1||i>=agents.length)throw Error('Invalid inhabitant');if(manual.index===i)return;for(const p of pieces)if(p.holder===manual.index&&p.holder>=0)releasePiece(p);const old=agents[manual.index];if(old){old.timer=0;old.goal=null;}manual.index=i;manual.x=manual.z=0;if(i>=0)state(agents[i],'inhabit',1);}
 function drive(x,z){if(!Number.isFinite(x)||!Number.isFinite(z)||Math.hypot(x,z)>1.001)throw Error('Invalid movement');if(manual.index<0)return;manual.x=x;manual.z=z;}
 function act(){const i=manual.index,a=agents[i];if(!a||a.cooldown>0)return;const d=dist(a,ball);if(d<a.r+.75){const dx=ball.x-a.x,dz=ball.z-a.z;ball.vx=(d>.001?dx/d:Math.sin(a.heading))*4.8;ball.vz=(d>.001?dz/d:Math.cos(a.heading))*4.8;metrics.kicks++;log(a,'rolled the ball');a.cooldown=1.2;return;}const j=agents.map((b,k)=>({k,b,d:dist(a,b)})).filter(q=>q.k!==i&&q.d<a.r+q.b.r+.75&&q.b.cooldown<=0).sort((u,v)=>u.d-v.d||u.k-v.k)[0]?.k;state(a,'greet',2,null,j??-1);a.cooldown=2.5;if(j!==undefined){const b=agents[j];if(b.speed)state(b,'greet',2,null,i);b.cooldown=2.5;a.affinity[j]=Math.min(5,a.affinity[j]+1);b.affinity[i]=Math.min(5,b.affinity[i]+1);a.loneliness=b.loneliness=0;metrics.greetings++;}else log(a,'made a gesture');}
 return {agents,ball,stations,step,metrics,manual,possess,drive,act,pieces,strikes,fossils,voices,revoice,voiceFossil,grip,toss,strike,get acousticWaves(){return waves.map(w=>({root:w.root,seen:w.seen,pending:w.pending.map(p=>({...p}))}))},get time(){return time},get events(){return events},get beacon(){return beacon},get weather(){return weather},get festival(){return festival},call(x,z){if(!Number.isFinite(x+z))return;beacon={x:clamp(x,-5.4,5.4),z:clamp(z,-5.1,5.1),until:time+12};agents.forEach(a=>a.timer=0)},kick(x,z){if(!Number.isFinite(x+z))return;let dx=ball.x-x,dz=ball.z-z,n=Math.hypot(dx,dz)||1;ball.vx=dx/n*5;ball.vz=dz/n*5;}};
}


function makeCivilisation(seed=2026){
 const w=makeWorld(seed), originalStep=w.step, originalCall=w.call, originalKick=w.kick;
 const culture={artifacts:[],songs:[],history:[],relationships:{},epoch:0};let tick=0,commands=[],replaying=false;
 const colors=[0xc96f58,0xe0b76b,0x779c91,0x9985b3,0x7f9cbe];
 const record=(type,data)=>{culture.history.push({tick,type,...data});if(culture.history.length>200)culture.history.shift()};
 const remember=(type,args)=>{if(!replaying)commands.push({tick,type,args})};
 w.call=(...args)=>{remember('call',args);originalCall(...args)};w.kick=(...args)=>{remember('kick',args);originalKick(...args)};
 const possess=w.possess,drive=w.drive,act=w.act;
 w.possess=i=>{const before=w.manual.index;possess(i);if(before!==i)remember('possess',[i]);};
 w.drive=(x,z)=>{const before=[w.manual.x,w.manual.z];drive(x,z);if(before[0]!==w.manual.x||before[1]!==w.manual.z)remember('drive',[x,z]);};
 w.act=()=>{if(w.manual.index>=0&&w.agents[w.manual.index].cooldown<=0){act();remember('act',[]);}};
 for(const name of ['grip','toss','strike','revoice']){const fn=w[name];w[name]=(...args)=>{const changed=fn(...args);if(changed)remember(name,args);return changed;};}
 let greetings=0,duets=0,lastRoam=true;
 w.step=(dt,roam=true)=>{if(Math.abs(dt-1/60)>1e-8)throw Error('Civilisation requires fixed timestep');if(roam!==lastRoam){remember("roam",[roam]);lastRoam=roam;}originalStep(dt,roam);tick++;
 if(w.metrics.greetings>greetings){greetings=w.metrics.greetings;for(let i=0;i<w.agents.length;i++){const a=w.agents[i];if(a.state==='greet'&&a.partner>i){const key=i+':'+a.partner;culture.relationships[key]=(culture.relationships[key]||0)+1;record('encounter',{people:[a.name,w.agents[a.partner].name]});}}}
 if(w.metrics.duets>duets){duets=w.metrics.duets;const members=w.agents.map((a,i)=>a.state==='festival'?i:-1).filter(i=>i>=0);const notes=Array.from({length:8},(_,i)=>(seed+duets*7+i*i+(members[i%members.length]??0)*3)%5);culture.songs.push({members,notes});if(culture.songs.length>32)culture.songs.shift();record('song',{members,notes});}
 if(tick%180===0&&roam){for(let i=0;i<w.agents.length;i++){const a=w.agents[i];if(a.state!=='inspect'||!a.arrived||a.energy<.2||culture.artifacts.length>=36)continue;const n=culture.artifacts.length;const angle=n*2.399963;const r=1.1+.12*Math.sqrt(n);const artifact={id:n,author:i,x:Math.cos(angle)*r,z:Math.sin(angle)*r-1.2,color:colors[(i+n)%colors.length],form:(i+n)%3,height:.22+(n%5)*.08};culture.artifacts.push(artifact);record('sculpture',{author:a.name,id:n});break;}}
 culture.epoch=Math.floor(w.time/120);w.afterCultureStep?.(roam);};
 w.culture=culture;w.snapshot=()=>({version:1,seed,tick,commands:commands.slice()});w.restore=s=>{if(!s||s.version!==1||s.seed!==seed||tick!==0||!Number.isInteger(s.tick)||s.tick<0||s.tick>2160000||!Array.isArray(s.commands)||s.commands.length>10000)throw Error('Invalid or oversized replay');let k=0;replaying=true;try{for(let t=0;t<=s.tick;t++){while(k<s.commands.length&&s.commands[k].tick===t){const c=s.commands[k++];if(c.type==='roam'&&typeof c.args?.[0]==='boolean'){lastRoam=c.args[0];continue;}if(!Object.hasOwn({call:2,kick:2,possess:1,drive:2,act:0,grip:0,toss:0,strike:1,revoice:1},c.type)||!Array.isArray(c.args)||c.args.length!==({call:2,kick:2,possess:1,drive:2,act:0,grip:0,toss:0,strike:1,revoice:1})[c.type]||!c.args.every(Number.isFinite))throw Error('Invalid command');w[c.type](...c.args);}if(t<s.tick)w.step(1/60,lastRoam);}if(k!==s.commands.length)throw Error('Invalid command order');commands=s.commands.slice();}finally{replaying=false;}};return w;
}


// Culture layer: negotiated shared projects, contributions and transmitted motifs.
function makeCollectiveBase(seed=2026){
 const w=makeCivilisation(seed),step=w.step,snapshot=w.snapshot,restore=w.restore;
 const c={projects:[],motifs:[],journal:[],active:null,relationships:Array.from({length:6},()=>Array(6).fill(0)),learned:Array.from({length:6},()=>[])};
 let tick=0,serial=0,lastGreetings=0,lastSong=null;const log=(kind,details)=>{c.journal.push({tick,kind,...details});if(c.journal.length>160)c.journal.shift()};
 const palette=[0xe2a45f,0xe9d3ac,0x9b6baf,0xd8a3a0,0xe98757,0x82a884];
 const distance=(a,b)=>Math.hypot(a.x-b.x,a.z-b.z);
 const sites=[{x:-2.8,z:-.6},{x:2.7,z:-1.5},{x:-.8,z:1.5},{x:3.2,z:3.4}];
 function propose(){if(c.projects.length>=12)c.projects.shift();const site=sites[serial%sites.length];const candidates=w.agents.map((a,i)=>({a,i,score:a.energy*.5+a.curiosity*.4+a.social*.1})).filter(q=>q.a.speed&&q.a.energy>.35).sort((a,b)=>b.score-a.score||a.i-b.i);if(candidates.length<2)return;const lead=candidates[0].i;const p={id:serial++,lead,site:{...site},members:[lead],parts:[],started:tick,deadline:tick+60*35,status:'building',form:(seed+serial)%3};c.active=p;log('proposal',{author:lead,project:p.id});}
 function contribute(p,i){const n=p.parts.length,a=(n*2.399963+p.id*.6),r=.32+Math.floor(n/3)*.17;const part={author:i,x:Math.cos(a)*r,z:Math.sin(a)*r,y:.17+n*.13,form:(i+p.form+n)%3,color:palette[i],angle:a};p.parts.push(part);if(!p.members.includes(i))p.members.push(i);log('contribution',{author:i,project:p.id});for(const j of p.members)if(j!==i){c.relationships[i][j]=Math.min(20,c.relationships[i][j]+1);c.relationships[j][i]=c.relationships[i][j];} }
 function finish(p){p.status=p.parts.length>=4&&p.members.length>=2?'complete':'abandoned';c.projects.push(p);c.active=null;log(p.status,{project:p.id,members:p.members.slice()});}
 function culturalStep(roam){if(!roam)return;if(tick%600===0&&!c.active)propose();const p=c.active;if(p&&tick%60===0){for(let i=0;i<w.agents.length;i++){const a=w.agents[i];if(!a.speed||a.energy<.25||a.hunger>.8||a.thirst>.8||a.state==='recover')continue;if(p.parts.filter(q=>q.author===i).length>=2)continue;const near=distance(a,p.site)<2.1;if(near&&p.parts.length<8){contribute(p,i);a.energy=Math.max(0,a.energy-.018);a.curiosity=Math.max(0,a.curiosity-.03);}}
 if(p.parts.length>=8||tick>=p.deadline)finish(p);else if(tick%240===0){for(let i=0;i<w.agents.length;i++){const a=w.agents[i];if(w.manual.index!==i&&a.speed&&a.energy>.5&&a.hunger<.6&&a.thirst<.6&&['explore','build'].includes(a.state)&&p.parts.filter(q=>q.author===i).length<2){a.goal=p.site;a.state="build";a.timer=9;a.arrived=false;}}}}
 if(tick%120===0){const f=w.agents[5];for(let i=0;i<5;i++){if(distance(f,w.agents[i])<2.5&&c.learned[i].length){const m=c.learned[i].at(-1);if(c.learned[5].at(-1)!==m){c.learned[5].push(m);if(c.learned[5].length>8)c.learned[5].shift();log('flower learned a motif',{author:5});}}}}const song=w.culture.songs.at(-1);if(song&&song!==lastSong){lastSong=song;const inherited=song.members.flatMap(i=>c.learned[i]).at(-1);const notes=song.notes.map((n,i)=>inherited&&i%3===0?inherited[i]:n);const motif={notes,members:song.members.slice(),tick};c.motifs.push(motif);if(c.motifs.length>64)c.motifs.shift();for(const i of song.members){c.learned[i].push(notes);if(c.learned[i].length>8)c.learned[i].shift()}log('motif',{members:motif.members});}
 if(w.metrics.greetings>lastGreetings){lastGreetings=w.metrics.greetings;for(let i=0;i<6;i++){const a=w.agents[i],j=a.partner;if(a.state==='greet'&&j>i){c.relationships[i][j]=Math.min(20,c.relationships[i][j]+1);c.relationships[j][i]=c.relationships[i][j];const motif=c.learned[i].at(-1)||c.learned[j].at(-1);if(motif){for(const k of [i,j])if(c.learned[k].at(-1)!==motif){c.learned[k].push(motif);if(c.learned[k].length>8)c.learned[k].shift()}}}}}}
 // Replay must execute the same wrapper during restore; use a step hook inside the base culture.
 w.afterCultureStep=roam=>{tick++;culturalStep(roam)};w.collective=c;return w;
}


// Call and response: an invitation arises only from a real player-voiced fossil.
// One eligible local inhabitant may answer it; the answer is never another invitation.
// v1 histories keep their original behaviour, including future continuation.
function makeCollective(seed=2026){
 const w=makeCollectiveBase(seed),step=w.step,snapshot=w.snapshot,restore=w.restore,revoice=w.revoice,voiceFossil=w.voiceFossil;
 delete w.voiceFossil;
 let enabled=true,tick=0;
 const pending=[],responses=[],lastAnswer=Array(w.agents.length).fill(-20);
 const distance=(a,b)=>Math.hypot(a.x-b.x,a.z-b.z);
 const available=a=>a.energy>.35&&a.hunger<.68&&a.thirst<.68;
 function release(q){const a=w.agents[q.listener];if(a?.state==='listen'&&w.manual.index!==q.listener){a.state='explore';a.goal=null;a.timer=0;a.arrived=false;}}
 function accept(q,f){
  const occupied=new Set(pending.map(p=>p.listener));
  const choices=w.agents.map((a,i)=>({a,i,d:distance(a,f)})).filter(({a,i,d})=>i!==q.author&&i!==w.manual.index&&!occupied.has(i)&&w.time-lastAnswer[i]>=8&&available(a)&&((a.speed&&['explore','inspect','music','approach'].includes(a.state)&&d<=3.6)||(!a.speed&&a.state==='rooted'&&d<=a.r+1.1)));
  choices.sort((u,v)=>(u.d-.7*u.a.curiosity)-(v.d-.7*v.a.curiosity)||u.i-v.i);
  if(!choices.length)return false;
  const {a,i}=choices[0];q.listener=i;
  if(a.speed){a.state='listen';a.goal={x:f.x,z:f.z};a.partner=-1;a.timer=9;a.arrived=false;a.waypoint=null;a.stuck=0;}
  return true;
 }
 function answer(q,f){
  const i=q.listener,a=w.agents[i];if(!voiceFossil(f.id,i,q.root))return false;
  lastAnswer[i]=w.time;
  a.heading=Math.atan2(f.x-a.x,f.z-a.z);a.state='answer';a.goal=null;a.partner=-1;a.timer=1.8;a.arrived=false;a.waypoint=null;
  const [u,v]=f.tones,notes=[u,v,u,v,v,u,(u+v+i)%5,v];
  const c=w.collective,motif={notes,members:[i],tick,source:'fossil',fossil:f.id,responseTo:q.root};
  c.motifs.push(motif);if(c.motifs.length>64)c.motifs.shift();c.learned[i].push(notes);if(c.learned[i].length>8)c.learned[i].shift();
  c.journal.push({tick,kind:'acoustic answer',author:i,fossil:f.id,responseTo:q.root,notes:notes.slice()});if(c.journal.length>160)c.journal.shift();
  responses.push({root:q.root,fossil:f.id,listener:i,time:w.time,notes:notes.slice()});if(responses.length>48)responses.shift();
  return true;
 }
 w.revoice=id=>{const ok=revoice(id);if(ok&&enabled&&pending.length<4&&!pending.some(q=>q.fossil===id)){
  const root=w.voices.at(-2).serial;pending.push({root,fossil:id,author:w.manual.index,listener:-1,due:w.time+.8,expires:w.time+9});
 }return ok;};
 w.step=(dt,roam=true)=>{step(dt,roam);tick++;if(!enabled)return;
  for(let j=0;j<pending.length;){const q=pending[j],f=w.fossils.find(f=>f.id===q.fossil);
   if(!f||w.time>q.expires){release(q);pending.splice(j,1);continue;}
   if(!roam){j++;continue;}
   if(q.listener<0){if(!accept(q,f)){j++;continue;}}
   const a=w.agents[q.listener];if(w.manual.index===q.listener||!available(a)||(a.speed?a.state!=='listen':a.state!=='rooted')){release(q);pending.splice(j,1);continue;}
   if(w.time>=q.due&&distance(a,f)<=a.r+1.1&&answer(q,f)){pending.splice(j,1);continue;}
   j++;
  }
 };
 Object.defineProperty(w,'listeningMemory',{get:()=>({enabled,pending:pending.map(p=>({...p})),responses:responses.map(r=>({...r,notes:r.notes.slice()}))})});
 w.snapshot=()=>({...snapshot(),version:enabled?2:1});
 w.restore=s=>{if(!s||![1,2].includes(s.version))throw Error('Invalid replay version');if(tick!==0)throw Error('Cannot restore into a running world');enabled=s.version===2;return restore({...s,version:1})};
 return w;
}
if(typeof module!=='undefined')module.exports=makeCollective;
