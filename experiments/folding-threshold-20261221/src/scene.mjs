import {ROOMS} from './model.mjs';
// No browser dependency: the exact authored Three scene is also inspectable on CPU.
const CLAY=[0xd4a17b,0x7eafa0,0x737ba2], WALL=[0x9f5e49,0x3d6661,0x3f416a], FLOOR=[0xbe7956,0x608c85,0x595776];
const INK=0x3d272b, CREAM=0xf6d5a0, MARK=[0xb64b46,0x3f887d,0x7774c4];
export const shapeScale=[[1,1,1],[1.34,.59,1.14],[.76,1.36,.79]];
export function makeScene(T,state,aspect=1.5){
 const scene=new T.Scene();scene.background=new T.Color([0x332823,0x203d39,0x28263f][state.room]);
 const v=Math.max(state.room===2?4.35:4.0,(state.room===2?3.65:5.05)/aspect), camera=new T.OrthographicCamera(-v*aspect,v*aspect,v,-v,.1,80);
 if(state.room===2){camera.position.set(.85,5.1,15);camera.lookAt(0,3.3,0);}else{camera.position.set(1.6,5.8,15);camera.lookAt(0,2.2,0);}
 const hemi=new T.HemisphereLight(0xffe8cb,0x76667d,2.0);scene.add(hemi);
 const light=new T.DirectionalLight(0xffdbab,2.5);light.position.set(-4,8,7);scene.add(light);
 const fill=new T.DirectionalLight(0x9ed2df,.8);fill.position.set(6,3,2);scene.add(fill);
 const all=[], picks=[], targets={}, entries={}, gates={}, petals=[], materials=new Map(), geometries=new Map();
 const mat=(c)=>{if(!materials.has(c))materials.set(c,new T.MeshStandardMaterial({color:c,roughness:.84,metalness:0,vertexColors:true}));return materials.get(c);};
 function geo(key,make){if(geometries.has(key))return geometries.get(key);const g=make();const p=g.attributes.position, color=[];for(let i=0;i<p.count;i++) {const x=p.getX(i),y=p.getY(i),z=p.getZ(i),n=Math.sin(x*14+y*8+z*13)*Math.cos(y*15-z*11);const tone=.95+.045*n; color.push(tone,tone,tone);if(key==='blob'){const d=1+.021*n+.021*Math.sin(x*5+y*7+z*3);p.setXYZ(i,x*d,y*d,z*d);}}g.setAttribute('color',new T.Float32BufferAttribute(color,3));g.computeVertexNormals();geometries.set(key,g);return g;}
 const blob=geo('blob',()=>new T.SphereGeometry(1,32,24)), box=geo('box',()=>new T.BoxGeometry(1,1,1,4,4,4)), cyl=geo('cyl',()=>new T.CylinderGeometry(1,1,1,48,1)), torus=geo('torus',()=>new T.TorusGeometry(1,.13,12,64));
 const group=(parent,x=0,y=0,z=0)=>{const g=new T.Group();g.position.set(x,y,z);parent.add(g);return g;};
 function mesh(parent,g,c,x,y,z,sx=1,sy=1,sz=1,rx=0,ry=0,rz=0){const m=new T.Mesh(g,mat(c));m.position.set(x,y,z);m.scale.set(sx,sy,sz);m.rotation.set(rx,ry,rz);parent.add(m);all.push(m);return m;}
 const ell=(p,c,x,y,z,sx,sy,sz,rx=0,ry=0,rz=0)=>mesh(p,blob,c,x,y,z,sx,sy,sz,rx,ry,rz);
 const slab=(p,c,x,y,z,sx,sy,sz)=>mesh(p,box,c,x,y,z,sx,sy,sz);
 const disc=(p,c,x,y,z,sx,sy,sz,rx=0)=>mesh(p,cyl,c,x,y,z,sx,sy,sz,rx);
 const ring=(p,c,x,y,z,sx,sy,sz,rx=0,ry=0,rz=0)=>mesh(p,torus,c,x,y,z,sx,sy,sz,rx,ry,rz);
 // Distinct embossed shapes as well as pigment: low ring, middle leaf, high three-pronged star.
 function glyph(p,n,x,y,z,size=1){const g=group(p,x,y,z);g.scale.setScalar(size);if(n===0){ring(g,MARK[n],0,0,0,.12,.12,.75);ell(g,0xe5b58d,0,0,-.018,.06,.06,.025);}else if(n===1){ell(g,MARK[n],0,0,0,.095,.175,.065,0,0,-.55);ell(g,CREAM,0,0,.053,.013,.11,.013,0,0,-.55);}else{for(let k=0;k<3;k++){const a=k*Math.PI*2/3;ell(g,MARK[n],.075*Math.cos(a),.075*Math.sin(a),0,.11,.07,.059,0,0,a);}ell(g,CREAM,0,0,.051,.035,.035,.022);}return g;}
 function thread(p,pts,c,radius=.027){const path=new T.CatmullRomCurve3(pts.map(a=>new T.Vector3(...a)));const g=new T.TubeGeometry(path,Math.max(20,pts.length*3),radius,8,false);const colors=new Float32Array(g.attributes.position.count*3).fill(1);g.setAttribute('color',new T.BufferAttribute(colors,3));geometries.set('thread'+geometries.size,g);return mesh(p,g,c,0,0,0);}
 function action(g,id){g.traverse(o=>{if(o.isMesh){o.userData.action=id;picks.push(o);}});targets[id]=g;}
 let sky=null,skyLimbs=[],skyHead=null,skyMarks=[];
 const r=state.room,root=group(scene), floor=FLOOR[r],wall=WALL[r],clay=CLAY[r];
 // Cutaway miniature architecture: open front, enclosed on three sides, no distant island overview.
 if(r===0){
  slab(root,floor,0,-.23,0,8.8,.46,6.1);ell(root,0x744434,0,-.48,0,4.55,.2,3.18);
  // The back is a hand-built coil wall rather than a pristine box.
  ell(root,wall,0,1.60,-2.83,4.42,2.30,.36);
  for(let i=0;i<3;i++){const y=1.1+i*.72;thread(root,[[-4.0+i*.30,y,-2.50],[-2,y+.12,-2.43],[0,y-.09,-2.46],[2,y+.06,-2.43],[4.0-i*.30,y,-2.50]],0xb17455,.045);}
  for(const x of [-4.15,4.15]) {ell(root,wall,x,1.05,-.35,.43,1.4,2.65);ell(root,clay,x,2.4,-2.35,.53,.32,.55);}
  // A broken crescent of tool impressions at the top of the warm wall.
  for(let i=0;i<7;i++){const x=-2.75+i*.88;ell(root,0xc27f59,x,3.53-.09*x*x,-2.69,.34,.13,.19,0,0,-.15*x);}
  for(let i=0;i<4;i++){ring(root,0x774333,-1.65+i*1.10,2.70+.07*Math.sin(i),-2.49,.23,.29,.7,0,0,.08*i);ell(root,0xd8a77b,-1.65+i*1.10,2.70+.07*Math.sin(i),-2.48,.075,.11,.05);}
  // Workbench, small clay tools and a row of imperfect thumb prints.
  ell(root,0x865440,0,.36,.5,1.55,.33,1.02);ell(root,CREAM,0,.64,.5,1.42,.12,.94);
  for(let i=0;i<6;i++)ell(root,0xb5896c,-1.05+i*.42,.72,.91,.13,.025,.10);
 }else if(r===1){
  disc(root,floor,0,-.22,-.1,4.55,.45,3.2);ell(root,0x294743,0,-.48,-.1,4.6,.18,3.25);
  for(let i=0;i<11;i++){const a=Math.PI+(i+1)*Math.PI/12,x=4.0*Math.cos(a),z=2.85*Math.sin(a);const ht=1.64+.25*Math.sin(i*.92);ell(root,wall,x,1.42,z,.65,ht,.47,0,-a);ell(root,clay,x,1.45+ht,z,.42,.25,.40);}
  // A continuous carved rib at the rear; sides stay low so doorways read clearly.
  for(const x of [-3.9,3.9])ell(root,wall,x,.62,-.25,.52,.82,2.0);
  for(let j=0;j<2;j++)thread(root,[[-3.5,2.65+j*.28,-2.25],[-1.7,3.24+j*.16,-2.74],[0,3.5+j*.14,-2.80],[1.7,3.24+j*.16,-2.74],[3.5,2.65+j*.28,-2.25]],0x9db9ac,.085);
  for(let i=0;i<4;i++)ring(root,0x76968b,0,.07+i*.055,.45,1.1+i*.33, .8+i*.25,.8,Math.PI/2);
  ell(root,0x416d63,0,.34,.45,1.05,.37,.91);ell(root,CREAM,0,.65,.45,.92,.12,.75);
 }else{
  // A tall, cutaway seed-vessel: the sky is above the doorways and the floor is a small bowl.
  disc(root,floor,0,-.19,0,3.38,.38,2.78);ell(root,0x35314c,0,-.43,0,3.44,.19,2.84);
  ell(root,wall,0,3.02,-2.34,3.37,3.48,.42);
  for(const x of [-3.07,3.07]){ell(root,wall,x,1.18,-.65,.36,1.58,1.86);thread(root,[[x,.3,-.55],[x*.98,2.7,-1.74],[x*.70,4.9,-2.03],[x*.24,6.02,-2.18]],0x6c6d97,.095);}
  // Clay constellations around the relief lead the eye upward; hanging ledges grow from the wall.
  for(let i=0;i<12;i++){const a=.25+i*2.399,x=Math.cos(a)*(2.02+(i%3)*.20),y=3.80+Math.sin(a)*1.88;if(y<2.75)continue;ell(root,0xb1a4be,x,y,-1.88,.045+.02*(i%3),.045+.02*(i%3),.035);}
  ell(root,0x56547b,-2.0,2.15,-.48,1.02,.24,.76,0,0,.08);ell(root,0x4d4c6f,2.05,2.56,-.42,.85,.22,.69,0,0,-.08);
  for(let i=0;i<3;i++)ell(root,[0x6f6b8d,0x777290,0x877da3][i],0,.05+i*.10,-1.50-i*.33,1.40-i*.18,.14+i*.11,.53);
  // The wall is the night, not a framed picture. A moon form is translated into
  // one of three articulated clay creatures, sharing the moon's note marks.
  // Every figure stays within the same cavity, with room for doorways below.
  const wallMoon=group(root,0,4.44,-1.69);
  sky=group(wallMoon);sky.rotation.z=.22*Math.sin(state.angle*Math.PI/3);sky.rotation.y=.16*Math.cos(state.angle*Math.PI/3);
  const pearl=0xe8ca9e, ochre=0xc9a17c, lilac=0xb8adc9;
  const curve=(p,pts,c=pearl,r=.072)=>thread(p,pts.map(([x,y,z=0])=>[x,y,z]),c,r);
  const bead=(p,x,y,z=.08,rad=.10,c=pearl)=>ell(p,c,x,y,z,rad,rad,.055);
  const limb=(x,y)=>{const g=group(sky,x,y,0);skyLimbs.push(g);return g;};
  let anchors;
  if(state.shape===0){
   // Curl: an enormous spiral with a tiny head and two searching feelers.
   const spiral=Array.from({length:36},(_,i)=>{const t=i/35,a=t*Math.PI*3.1+.6,rad=.10+.98*t;return [rad*Math.cos(a)-.18,rad*Math.sin(a)+.05,.06]});
   curve(sky,spiral,pearl,.105);
   const [x,y]=spiral.at(-1);skyHead=group(sky,x,y,.06);curve(skyHead,[[0,0],[.27,-.04],[.48,.15]],ochre,.10);ell(skyHead,pearl,.48,.16,.06,.24,.23,.12);bead(skyHead,.52,.19,.18,.043,INK);
   for(const side of [-1,1]){const g=group(skyHead,.48+side*.09,.32,0);skyLimbs.push(g);curve(g,[[0,0],[side*.12,.22],[side*.17,.40]],pearl,.045);bead(g,side*.17,.40,.08,.078);}
   anchors=[{p:sky,xy:spiral[12]},{p:sky,xy:spiral[24]},{p:sky,xy:spiral[34]}];
  }else if(state.shape===1){
   // Skate: two articulated fins, a face and a long gently crooked tail.
   ell(sky,pearl,0,.12,0,.43,.30,.15);skyHead=group(sky,0,.30,.02);ell(skyHead,ochre,0,.08,0,.29,.20,.10);for(const side of [-1,1])bead(skyHead,side*.115,.12,.11,.046,INK);
   for(const side of [-1,1]){const g=limb(side*.22,.1);curve(g,[[0,0],[side*.36,.37],[side*.98,.53],[side*1.23,.20],[side*.93,-.32],[side*.36,-.29],[0,0]],pearl,.078);curve(g,[[0,0],[side*.54,.08],[side*.96,.38]],lilac,.043);bead(g,side*.98,.53,.08,.09);}
   const tail=limb(0,-.12);curve(tail,[[0,0],[.12,-.38],[-.12,-.76],[.19,-1.05],[.42,-.97]],ochre,.067);bead(tail,.42,-.97,.07,.11);
   anchors=[{p:skyLimbs[0],xy:[-.98,.53]},{p:skyLimbs[1],xy:[.98,.53]},{p:tail,xy:[.42,-.97]}];
  }else{
   // Stilt: a long-legged, long-necked animal that looks into the room.
   ell(sky,pearl,-.18,-.11,0,.46,.28,.14);curve(sky,[[-.20,.02],[.05,.43],[.12,.84],[.28,1.13]],pearl,.096);skyHead=group(sky,.28,1.13,.03);ell(skyHead,ochre,.15,0,.04,.29,.22,.14);bead(skyHead,.24,.05,.18,.052,INK);curve(skyHead,[[.31,0],[.53,-.07],[.39,-.16]],pearl,.055);
   for(const side of [-1,1]){const g=limb(-.18+side*.19,-.29);curve(g,[[0,0],[side*.10,-.36],[side*.27,-.76],[side*.39,-.85]],pearl,.068);bead(g,side*.39,-.85,.05,.09);}
   const wing=limb(-.35,-.04);curve(wing,[[0,0],[-.36,.29],[-.81,.12],[-.60,-.25],[0,0]],lilac,.07);anchors=[{p:wing,xy:[-.81,.12]},{p:skyHead,xy:[.15,.18]},{p:skyLimbs[1],xy:[.39,-.85]}];
  }
  // Imprinted notes become tangible stars near the animal, in the same order.
  // No blank sockets or completion targets: a silent moon has an animal too.
  state.notes.forEach((n,i)=>{const {p,xy:[x,y]}=anchors[i];const sign=x<0?-1:1,xx=x+sign*.16,yy=y+.17;curve(p,[[x,y,.06],[xx,yy,.1]],MARK[n],.032);const mark=glyph(p,n,xx,yy,.16,1.25);mark.userData.note=n;skyMarks.push(mark);});
  // A sparse hand-pressed constellation of background marks, independent of score.
  for(let i=0;i<15;i++){const a=i*2.399,rad=1.45+(i%3)*.19,x=Math.cos(a)*rad,y=Math.sin(a)*rad;if(Math.abs(x)>1.9||y>1.67)continue;bead(wallMoon,x,y,-.05,.035+(i%4)*.013,i%3?0xada4be:0xd3b999);}
  // A small physical lantern target remains accessible even if a thin curve is missed.
  action(wallMoon,'reveal');ell(root,0x353451,0,.25,.75,1.03,.27,.91);ell(root,CREAM,0,.52,.75,.9,.1,.78);
 }
 // Two walk-through door-like clay arches. Each bears the next room's material colour.
 const exits=[0,1,2].filter(i=>i!==r);for(let k=0;k<2;k++){
  const dest=exits[k],x=(k===0?-1:1)*(r===2?2.15:2.94),door=group(root,x,.08,r===1?-1.13:r===2?-1.22:-1.62);const dc=CLAY[dest];if(r===2)door.scale.setScalar(.87);entries[dest]=door;
  const gate=group(door,0,1.05,0);gates[dest]=gate;
  ell(gate,0x242132,0,0,-.12,.78,1.15,.16);ell(gate,dc,-.80,-.32,.02,.23,.78,.32);ell(gate,dc,.80,-.32,.02,.23,.78,.32);
  for(let i=0;i<9;i++){const a=i*Math.PI/8;ell(gate,dc,.81*Math.cos(a),.39+.80*Math.sin(a),.03,.25,.27,.31,0,0,a);}
  ell(door,dc,0,.03,.22,.96,.12,.52);// The emblem is a room sign: a pressed disk, three pipes, or a crescent.
  const emblem=group(gate);gate.userData.emblem=emblem;
  if(dest===0){ell(emblem,CREAM,0,.53,.10,.21,.20,.055);ell(emblem,0xb67856,0,.53,.15,.10,.07,.022);}else if(dest===1){for(let i=0;i<3;i++)ell(emblem,CREAM,(i-1)*.17,.47+i*.10,.10,.065,.19,.058);}else{ell(emblem,CREAM,0,.56,.10,.20,.20,.06);ell(emblem,0x242132,.085,.61,.156,.15,.16,.035);}
  action(door,'go'+dest);
 }
 // A large, close, expressive inhabitant instead of six tiny overlapping figures.
 const friend=group(root,r===1?-1.95:r===2?-2.02:-1.91,r===2?2.38:.02,r===2?-.25:1.52);if(r===2)friend.scale.setScalar(.86);const body=group(friend,0,0,0);
 if(r===0){ // Dog: long clay muzzle, floppy ears, uneven paws.
  ell(body,0xa56c49,0,.68,0,.59,.68,.59);ell(body,0xc58a5e,0,1.53,.13,.69,.62,.56);ell(body,0xe3b989,0,1.29,.62,.45,.29,.32);ell(body,INK,0,1.41,.86,.17,.11,.10);
  ell(body,0x875139,-.58,1.48,.03,.22,.60,.30,0,0,-.37);ell(body,0x875139,.57,1.45,.02,.23,.56,.29,0,0,.4);
  for(const x of [-.27,.29])ell(body,0xc58a5e,x,.18,.32,.26,.18,.38);
 }else if(r===1){ // Monster: soft, three eyes, mismatched horns.
  ell(body,0x9a669c,0,.87,0,.69,.88,.57);ell(body,0xb27db0,0,1.50,.08,.69,.56,.57);
  ell(body,0xd4aa8c,-.45,2.01,.01,.17,.39,.19,0,0,.34);ell(body,0xe6c195,.45,1.93,.04,.17,.31,.18,0,0,-.48);
  ell(body,0x6d477a,0,1.13,.57,.27,.13,.12);ell(body,CREAM,0,1.18,.67,.12,.06,.07);
  for(const x of [-.47,.47])ell(body,0x9865a0,x,.35,.28,.26,.22,.35);
 }else{ // Flower: small rooted creature with a face among petals.
  ell(body,0x79977b,0,.55,0,.28,.55,.32);ell(body,0x6c997a,-.36,.51,.04,.42,.17,.27,0,0,-.44);ell(body,0x6c997a,.39,.76,.05,.43,.19,.25,0,0,.51);
  for(let i=0;i<7;i++){const a=i*Math.PI*2/7,g=group(body,.59*Math.cos(a),1.5+.59*Math.sin(a),.03);g.rotation.z=a;petals.push({g,a});ell(g,0xc6a2bd,0,0,0,.32,.35,.27);}
  ell(body,0xdcb88b,0,1.5,.21,.54,.53,.38);ell(body,0x865f59,0,1.27,.56,.16,.065,.05);
 }
 const eyeZ=r===0?.61:r===1?.59:.56;for(const x of (r===1?[-.35,0,.35]:[-.23,.23])){ell(body,CREAM,x,1.67,eyeZ,.115,.14,.07);ell(body,INK,x+.025,1.66,eyeZ+.06,.048,.063,.039);}
 action(friend,'friend');
 // The exact same object is present in every chamber. Its silhouette and note marks travel.
 const [sx,sy,sz]=shapeScale[state.shape];const pedestal=r===2?.62:.77;const moon=group(root,0,pedestal+.68*sy+.012,r===2?.75:.52),form=group(moon);form.scale.set(sx,sy,sz);
 ell(form,0xe7b98e,0,0,0,.68,.68,.68);ell(form,0xf0c9a0,-.20,.25,.46,.20,.12,.08);
 for(let i=0;i<state.notes.length;i++)glyph(form,state.notes[i],(i-1)*.35,-.02,.65-.065*Math.abs(i-1),.83);
 if(r===0)action(moon,'shape');else if(r===2)action(moon,'reveal');else action(moon,'friend');
 if(r===1){for(let i=0;i<3;i++){const bell=group(root,1.70+i*.83,0,1.34);ell(bell,0x294743,0,.11,0,.41,.15,.41);ell(bell,MARK[i],0,.64,0,.37,.51+.12*i,.37);ring(bell,CREAM,0,.58,0,.37,.37,.78,Math.PI/2);glyph(bell,i,0,.78,.38,.82);action(bell,'note'+i);}}
 if(r===0){ell(root,0x795043,2.30,.24,1.45,.65,.25,.44);for(let i=0;i<3;i++)ell(root,[0xdec7a4,0x9e6556,0xb68a60][i],1.90+i*.37,.48,1.47,.18,.19,.19);}
 if(r===2){const lantern=group(root,2.02,2.78,-.15);ell(lantern,0x8c745d,0,.18,0,.43,.22,.43);ell(lantern,CREAM,0,.78,0,.36,.56,.36);ring(lantern,0x8c745d,0,1.18,0,.27,.27,.85);const dial=group(lantern,0,.64,0);dial.rotation.y=state.angle*Math.PI/3;ell(dial,0xc89a6c,0,0,.35,.075,.27,.08);action(lantern,'reveal');}
 scene.updateMatrixWorld(true);camera.updateMatrixWorld(true);
 const resting=moon.position.clone(),friendRest=friend.position.clone(),restCam=camera.position.clone(),restLook=new T.Vector3(0,r===2?3.3:2.2,0);
 const ease=t=>t*t*(3-2*t);
 const throatColor=new T.Color(0x242132),restBg=scene.background.clone();
 function arrive(from,t){const entry=entries[from];if(!entry||!Number.isFinite(t))return false;t=Math.max(0,Math.min(1,t));const start=new T.Vector3(0,1.24,.39).applyMatrix4(entry.matrixWorld);root.worldToLocal(start);const u=t*t*(3-2*t);moon.position.copy(start).lerp(resting,u);moon.position.y+=Math.sin(Math.PI*t)*.64;moon.scale.setScalar(.68+.32*u);scene.updateMatrixWorld(true);return true;}
 // A clay threshold is a deliberately non-Euclidean seam: at the middle of
 // a crossing both rooms share the same moon-sized, unmarked dark throat.
 // phase=0 is the room; phase=1 is the shared aperture, in either direction.
 function passage(dest,phase){
  const door=entries[dest],gate=gates[dest];if(!door||!Number.isFinite(phase))return false;
  const p=Math.max(0,Math.min(1,phase)),u=ease(p),reach=ease(p);
  const close=ease(Math.max(0,(p-.26)/.74));
  const d=door.scale.x;
  // Shape itself pushes the clay seam apart; exaggeration is local and reversible.
  const targetH=.53*d/Math.min(1,aspect),targetW=targetH*aspect;
  const gx=Math.max(1.35*sx,2.35*targetW/d),gy=Math.max(1.35*sy,1.75*targetH/d);
  gate.scale.set(1+(gx-1)*u,1+(gy-1)*u,1+.08*u);
  // The lip of the soft doorway folds forward around the moon. At the
  // shared throat, foreground figures and architecture are behind the lip.
  gate.position.z=ease(Math.max(0,(p-.69)/.31))*(4.1-door.position.z)/d;
  // The inhabitants make room for the travelling clay, rather than obscuring it.
  friend.position.copy(friendRest);if(r!==2&&door.position.x<0)friend.position.x+=1.42*Math.sin(Math.PI*p);
  body.rotation.z=-Math.sign(door.position.x)*.13*Math.sin(Math.PI*p);
  const emblem=gate.userData.emblem;emblem.scale.setScalar(Math.max(.001,1-ease(Math.min(1,p*1.35))));
  const center=new T.Vector3(0,1.05,.46+gate.position.z).applyMatrix4(door.matrixWorld);root.worldToLocal(center);
  moon.position.copy(resting).lerp(center,reach);moon.position.y+=Math.sin(Math.PI*reach)*.90;moon.position.z+=Math.sin(Math.PI*reach)*2.5;
  moon.scale.setScalar(1+(.34*d-1)*u);
  // The same orthographic view closes around the throat from both sides. At
  // peak the near plane leaves foreground furniture behind, not the moon.
  const moonCenter=root.localToWorld(moon.position.clone()),at=restLook.clone().lerp(moonCenter,ease(Math.min(1,p*2.5)));
  camera.position.copy(at).add(restCam.clone().sub(restLook).lerp(new T.Vector3(0,0,1.65*d),close));
  camera.zoom=Math.pow(v/targetH,close);camera.lookAt(at);camera.updateProjectionMatrix();
  scene.background.copy(restBg).lerp(throatColor,close);scene.updateMatrixWorld(true);camera.updateMatrixWorld(true);return true;
 }
 function settle(){friend.position.copy(friendRest);body.rotation.z=0;moon.position.copy(resting);moon.scale.setScalar(1);form.scale.set(sx,sy,sz);for(const gate of Object.values(gates)){gate.scale.setScalar(1);gate.position.z=0;gate.userData.emblem.scale.setScalar(1);}camera.position.copy(restCam);camera.lookAt(restLook);camera.zoom=1;camera.updateProjectionMatrix();scene.background.copy(restBg);scene.updateMatrixWorld(true);camera.updateMatrixWorld(true);}
 // Continuous, user-controlled tactile preview. No history mutation, geometry
 // replacement or new input mode. The carried glyphs stretch with the clay.
 function previewMould(value){
  if(r!==0||!Number.isFinite(value))return false;
  const q=Math.max(-1,Math.min(1,value)),end=shapeScale[q<0?1:2],a=Math.abs(q);
  form.scale.set(1+(end[0]-1)*a,1+(end[1]-1)*a,1+(end[2]-1)*a);
  moon.position.copy(resting);moon.position.y+=.68*(form.scale.y-sy);moon.scale.setScalar(1);
  body.scale.set(1+(q<0?.3:-.15)*a,1+(q<0?-.21:.26)*a,1);
  body.rotation.z=.12*q;scene.updateMatrixWorld(true);return true;
 }
 // A performance is a reversible pose, not a state change. Different animals
 // have different joint timing and Flower responds in its own material language.
 function perform(effect,phase,weight=1){
  const k=Math.max(0,Math.min(1,weight)),t=Math.max(0,Math.min(1,phase)),w=2*Math.PI*t;
  body.rotation.z=0;body.scale.set(1,1,1);
  if(r===0){body.rotation.z=.12*k*Math.sin(w);body.scale.set(1+(state.shape===1?.30:state.shape===2?-.15:.06)*k,1+(state.shape===1?-.21:state.shape===2?.26:.06)*k,1);}
  else if(r===1){const note=effect.pose?.startsWith('bell')?Number(effect.pose.at(-1)):state.notes[Math.min(state.notes.length-1,Math.floor(t*3))]??1;body.rotation.z=(note-1)*.18*k;body.scale.set(1+.12*k,1+(.10*(note-1))*k,1);}
  else{
   const shape=state.shape,dir=state.angle%2===0?1:-1;const noteIndex=Math.min((effect.notes?.length??0)-1,Math.floor(t*3));const accent=noteIndex>=0?(effect.notes[noteIndex]-1)*.09:0;
   body.rotation.z=shape===0?.30*k*dir:shape===1?.16*k*Math.sin(w):-.08*k*dir;body.rotation.z+=accent*k;
   body.scale.set(1+(shape===0?-.13:shape===1?.25:-.11)*k,1+(shape===0?-.18:shape===1?-.10:.20)*k,1);
   petals.forEach(({g,a},i)=>{const pulse=shape===0?-.13:shape===1?.19*Math.cos(a):.13*Math.sin(a);const radius=.59+pulse*k;g.position.set(radius*Math.cos(a),1.5+radius*Math.sin(a),.03+.09*k*Math.sin(w+i));g.rotation.z=a+(shape===0?.55:shape===1?.18*Math.sign(Math.cos(a)):-.28*Math.sin(a))*k;});
   skyLimbs.forEach((g,i)=>{g.rotation.z=shape===0?(.36*(i?1:-1))*k:shape===1?(i===2?.42*Math.sin(w):.40*(i?1:-1))*k:(i===2?.40: .36*(i?1:-1))*k;});
   skyMarks.forEach((g,i)=>g.scale.setScalar(1.25*(1+(i===noteIndex?.24*k:0))));
   if(skyHead)skyHead.rotation.z=(shape===0?.26:shape===1?-.10: .38)*k*dir;
  }
  scene.updateMatrixWorld(true);
 }
 function restPerformance(){perform({},0,0);}
 function hit(ndc){const ray=new T.Raycaster();ray.setFromCamera(new T.Vector2(...ndc),camera);const hits=ray.intersectObjects(all,false);return hits[0]?.object.userData.action??null;}
 return {scene,camera,targets,entries,gates,passage,friend:body,moon:form,moonRig:moon,arrive,settle,previewMould,perform,restPerformance,sky,skyLimbs,skyHead,skyMarks,petals,all,hit,dispose(){for(const g of geometries.values())g.dispose();for(const m of materials.values())m.dispose();}};
}
