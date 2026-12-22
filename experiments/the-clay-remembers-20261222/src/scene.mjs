import {X,Z,ANCHORS,height,zone,MAX_PRINTS} from './model.mjs';
// Project-vendored Three.js; material is a single sampled height field, not a set of props.
export function makeRoom(T,s,aspect=1.5){
 const scene=new T.Scene();scene.background=new T.Color(0x302a35);
 const v=Math.max(3.85,4.75/aspect),camera=new T.OrthographicCamera(-v*aspect,v*aspect,v,-v,.1,50);
 camera.position.set(0,9.0,12.5);camera.lookAt(0,.85,0);
 scene.add(new T.HemisphereLight(0xffecd0,0x716081,2.1));const light=new T.DirectionalLight(0xffd0aa,2.5);light.position.set(-4,7,6);scene.add(light);
 const fill=new T.DirectionalLight(0x9dc6ce,.6);fill.position.set(6,4,-1);scene.add(fill);
 const all=[], materials=new Map(), geometries=new Set();const mat=c=>{if(!materials.has(c))materials.set(c,new T.MeshStandardMaterial({color:c,roughness:.91,vertexColors:true}));return materials.get(c);};
 const blob=new T.SphereGeometry(1,28,20);const bp=blob.attributes.position;const bc=[];
 for(let i=0;i<bp.count;i++){const x=bp.getX(i),y=bp.getY(i),z=bp.getZ(i);const n=Math.sin(13*x+11*y+17*z)*Math.cos(15*y-9*z);const d=1+.024*n+.022*Math.sin(x*5+y*7+z*3);bp.setXYZ(i,x*d,y*d,z*d);bc.push(.96+.035*n,.96+.035*n,.96+.035*n);}
 blob.setAttribute('color',new T.Float32BufferAttribute(bc,3));blob.computeVertexNormals();geometries.add(blob);
 const group=(p,x=0,y=0,z=0)=>{const g=new T.Group();g.position.set(x,y,z);p.add(g);return g;};
 function mesh(p,g,c,x,y,z,sx=1,sy=1,sz=1,rx=0,ry=0,rz=0){geometries.add(g);const m=new T.Mesh(g,mat(c));m.position.set(x,y,z);m.scale.set(sx,sy,sz);m.rotation.set(rx,ry,rz);p.add(m);all.push(m);return m;}
 const ell=(p,c,x,y,z,sx,sy,sz,rx=0,ry=0,rz=0)=>mesh(p,blob,c,x,y,z,sx,sy,sz,rx,ry,rz);
 function thread(p,pts,c,r=.055){const path=new T.CatmullRomCurve3(pts.map(a=>new T.Vector3(...a)));const g=new T.TubeGeometry(path,Math.max(16,pts.length*3),r,8,false);g.setAttribute('color',new T.BufferAttribute(new Float32Array(g.attributes.position.count*3).fill(1),3));return mesh(p,g,c,0,0,0);}
 const root=group(scene),ink=0x3b2832,cream=0xffe1b5,ochre=0xd79b63,teal=0x79ad9a,plum=0x9a6d97;
 // A cross-section of a ceramic house. Open front, thick coiled walls and
 // embedded thumbprints: a room, not a terrain map or a set of displays.
 ell(root,0x744951,0,1.09,-2.30,3.92,2.00,.43);
 // Coil impressions hug the front of the same wall instead of floating behind it.
 const wallFront=(x,y)=>-2.30+.43*Math.sqrt(Math.max(0,1-(x/3.92)**2-((y-1.09)/2)**2))+.035;
 for(let k=0;k<4;k++){const y=.68+.47*k;const span=3.48*Math.sqrt(Math.max(0,1-((y-1.09)/2)**2));thread(root,Array.from({length:17},(_,i)=>{const x=-span+2*span*i/16,yy=y+.07*Math.cos(x*1.3+k);return [x,yy,wallFront(x,yy)];}),0x9c6462,.035);}
 for(const sign of [-1,1]){ell(root,0x8e5959,sign*3.62,.67,-.88,.35,1.06,1.75);ell(root,0xd29679,sign*3.66,1.53,-1.76,.31,.27,.39);}
 for(let i=0;i<7;i++){const x=(i-3)*.76,y=2.53-.065*x*x,z=wallFront(x,y);ell(root,0x4c3c51,x,y,z,.17,.23,.065,0,0,-.18*x);ell(root,0xd5ab8b,x,y,z+.065,.09,.12,.033);}
 // Continuous top with a matching front/side skirt. All samples track the
 // same analytic field used for pearl motion; no hidden mode switches.
 const floorGeo=new T.PlaneGeometry(X*2,Z*2,56,34);floorGeo.rotateX(-Math.PI/2);const fp=floorGeo.attributes.position;const fc=[];
 const colors=[new T.Color(0xc18b65),new T.Color(0xc6ad79),new T.Color(0xb98474)];
 for(let i=0;i<fp.count;i++){const x=fp.getX(i),z=fp.getZ(i),w=colors.map((_,j)=>Math.exp(-((x-ANCHORS[j])**2)/2.1)),sum=w.reduce((a,b)=>a+b,0),c=new T.Color(0,0,0);for(let j=0;j<3;j++)c.add(colors[j].clone().multiplyScalar(w[j]/sum));const grain=.94+.055*Math.sin(x*29+z*16)*Math.cos(z*23-x*8);c.multiplyScalar(grain);fc.push(c.r,c.g,c.b);}
 floorGeo.setAttribute('color',new T.Float32BufferAttribute(fc,3));const floor=mesh(root,floorGeo,0xffffff,0,0,0);floor.material.side=T.DoubleSide;
 const edge=[];for(let i=0;i<57;i++)edge.push([-X+i*2*X/56,Z]);for(let i=1;i<=34;i++)edge.push([X,Z-i*2*Z/34]);for(let i=1;i<=56;i++)edge.push([X-i*2*X/56,-Z]);for(let i=1;i<=34;i++)edge.push([-X,-Z+i*2*Z/34]);
 const skirtGeo=new T.BufferGeometry(),sp=new Float32Array(edge.length*6),sc=new Float32Array(edge.length*6).fill(1),ix=[];for(let i=0;i<edge.length-1;i++)ix.push(2*i,2*i+1,2*i+2,2*i+1,2*i+3,2*i+2);skirtGeo.setAttribute('position',new T.BufferAttribute(sp,3));skirtGeo.setAttribute('color',new T.BufferAttribute(sc,3));skirtGeo.setIndex(ix);const skirt=mesh(root,skirtGeo,0x965d58,0,0,0);skirt.material.side=T.DoubleSide;
 // Low relief fingerprints reveal three regions. They bend with the floor.
 const stamps=[];
 // A thumbprint pressed into each region, modelled as continuous curved
 // grooves. Its position and normals follow the same clay surface.
 for(let j=0;j<3;j++)for(let ring=0;ring<3;ring++){
  const arr=[],ind=[],rad=.25+ring*.12;
  for(let k=0;k<=30;k++){const a=.35+k/30*(Math.PI*1.75);for(const sign of [-1,1]){const rr=rad+sign*.014;arr.push(ANCHORS[j]+rr*Math.cos(a),0,1.30+.55*rr*Math.sin(a));}if(k<30)ind.push(2*k,2*k+1,2*k+2,2*k+1,2*k+3,2*k+2);}
  const g=new T.BufferGeometry();g.setAttribute('position',new T.Float32BufferAttribute(arr,3));g.setAttribute('color',new T.BufferAttribute(new Float32Array(arr.length).fill(1),3));g.setIndex(ind);const m=mesh(root,g,0x8f6659,0,0,0);m.material.side=T.DoubleSide;stamps.push(m);
 }
 const pearl=group(root);ell(pearl,cream,0,0,0,.30,.30,.30);for(let k=0;k<5;k++){const a=k*Math.PI*2/5;ell(pearl,0xb46e61,.23*Math.cos(a),.13,.23*Math.sin(a),.062,.04,.062);}
 const actors=[];
 for(let i=0;i<3;i++){
  const g=group(root),body=group(g),head=group(body),parts=[];const eye=(p,x,y,z)=>{ell(p,cream,x,y,z,.11,.14,.07);ell(p,ink,x+.012,y,z+.055,.046,.071,.025);};
  if(i===0){ // Dog: horizontal body, hanging ears, very long searching nose.
   ell(body,ochre,0,.43,0,.59,.41,.42);head.position.set(.32,.79,.14);ell(head,ochre,0,0,0,.42,.42,.36);ell(head,0xb27a50,-.32,-.18,.00,.15,.37,.16,0,0,-.20);ell(head,0xb27a50,.32,-.18,0,.15,.37,.16,0,0,.20);ell(head,cream,.08,-.14,.30,.27,.18,.18);ell(head,ink,.08,-.10,.43,.11,.09,.08);eye(head,-.15,.10,.30);eye(head,.17,.10,.30);for(const x of [-.36,.34])ell(body,0xc18a59,x,.12,.21,.20,.17,.23);const tail=group(body,-.52,.48,0);thread(tail,[[0,0,0],[-.28,.08,0],[-.40,.35,.05]],ochre,.105);parts.push(tail);
  }else if(i===1){ // Flower: stem, wide petals with an asymmetrical face and two leaf feet.
   ell(body,0x548e79,0,.34,0,.20,.48,.21);for(const sign of [-1,1])ell(body,teal,sign*.28,.15,.10,.34,.14,.18,0,0,sign*.32);head.position.set(0,1.03,0);for(let k=0;k<7;k++){const a=k*Math.PI*2/7;const p=group(head,.30*Math.cos(a),.30*Math.sin(a),-.03);ell(p,k%2?0xe7b467:0xcf9561,.17*Math.cos(a),.17*Math.sin(a),0,.31,.17,.13,0,0,a);parts.push(p);}ell(head,0xe0bf88,0,0,.05,.35,.34,.23);eye(head,-.12,.06,.25);eye(head,.12,.06,.25);ell(head,ink,.02,-.14,.27,.07,.025,.025);
  }else{ // Monster: heavy pear-shaped body with three eyes and two hinged arms.
   ell(body,plum,0,.59,0,.60,.63,.40);head.position.set(0,.97,.16);ell(head,plum,0,0,0,.53,.39,.33);for(const x of [-.27,0,.27])eye(head,x,.08,.28);ell(head,ink,0,-.17,.30,.20,.075,.05);ell(head,cream,0,-.13,.34,.055,.05,.025);for(const sign of [-1,1]){ell(body,0x805a85,sign*.30,.14,.13,.25,.18,.23);const arm=group(body,sign*.46,.65,.08);ell(arm,plum,sign*.19,-.12,0,.27,.16,.19,0,0,-sign*.50);parts.push(arm);ell(head,0xd5ad8e,sign*.34,.34,0,.13,.20,.13,0,0,-sign*.25);}
  }
  actors.push({g,body,head,parts});
 }
 // Soft floor contact shadows, attached to the changing surface.
 const shadows=[];
 // Contact shading conforms to the floor, rather than burying a flattened
 // sphere in a slope. It never becomes a physical obstacle or a pick target.
 for(let j=0;j<4;j++){const arr=[0,0,0],idx=[],col=[1,1,1];for(let k=0;k<=28;k++){arr.push(0,0,0);col.push(1,1,1);if(k<28)idx.push(0,k+1,k+2);}const g=new T.BufferGeometry();g.setAttribute('position',new T.Float32BufferAttribute(arr,3));g.setAttribute('color',new T.Float32BufferAttribute(col,3));g.setIndex(idx);const m=mesh(root,g,0x8c685c,0,0,0);m.material.side=T.DoubleSide;shadows.push(m);}
 function shade(m,x,z,rx,rz,land,prints){const pos=m.geometry.attributes.position;pos.setXYZ(0,x,height(land,x,z,prints)+.025,z);for(let k=0;k<=28;k++){const a=2*Math.PI*k/28,xx=x+rx*Math.cos(a),zz=z+rz*Math.sin(a);pos.setXYZ(k+1,xx,height(land,xx,zz,prints)+.025,zz);}pos.needsUpdate=true;m.geometry.computeVertexNormals();m.geometry.computeBoundingSphere();}
 // Physical memory: depressions belong to the surface; their distinct ink-like
 // signs and recent trail make the material history readable. Only depressions
 // affect the pearl. Fixed-size buffers bound memory.
 const traceGeo=new T.BufferGeometry(),tp=new Float32Array(127*6*3),tc=new Float32Array(tp.length).fill(1);traceGeo.setAttribute('position',new T.BufferAttribute(tp,3));traceGeo.setAttribute('color',new T.BufferAttribute(tc,3));const trace=mesh(root,traceGeo,0x9d7660,0,0,0);trace.material.side=T.DoubleSide;
 const markGeo=new T.BufferGeometry(),mp=new Float32Array(MAX_PRINTS*7*12*3*3),mc=new Float32Array(mp.length).fill(1);markGeo.setAttribute('position',new T.BufferAttribute(mp,3));markGeo.setAttribute('color',new T.BufferAttribute(mc,3));const marks=mesh(root,markGeo,0x95635b,0,0,0);marks.material.side=T.DoubleSide;
 let signature='';
 function imprint(s){const sig=JSON.stringify([s.land,s.trail,s.prints]);if(sig===signature)return;signature=sig;tp.fill(0);mp.fill(0);let cursor=0;
  const vertex=(array,k,x,z)=>{array[k]=x;array[k+1]=height(s.land,x,z,s.prints)+.035;array[k+2]=z;return k+3;};
  for(let i=1;i<s.trail.length;i++){const [x,z]=s.trail[i-1],[xx,zz]=s.trail[i],d=Math.hypot(xx-x,zz-z)||1,dx=-(zz-z)/d*.024,dz=(xx-x)/d*.024;for(const [a,b] of [[x+dx,z+dz],[x-dx,z-dz],[xx+dx,zz+dz],[x-dx,z-dz],[xx-dx,zz-dz],[xx+dx,zz+dz]])cursor=vertex(tp,cursor,a,b);}
  traceGeo.attributes.position.needsUpdate=true;traceGeo.computeVertexNormals();traceGeo.computeBoundingSphere();cursor=0;
  function dot(x,z,rx,rz){for(let k=0;k<12;k++){const a=k*Math.PI/6,b=(k+1)*Math.PI/6;for(const [xx,zz] of [[x,z],[x+rx*Math.cos(a),z+rz*Math.sin(a)],[x+rx*Math.cos(b),z+rz*Math.sin(b)]])cursor=vertex(mp,cursor,xx,zz);}}
  for(const {kind,x,z} of s.prints){const xx=Math.max(-X+.24,Math.min(X-.24,x)),zz=Math.max(-Z+.24,Math.min(Z-.24,z));if(kind===0){dot(xx,zz+.04,.095,.075);for(let k=-1;k<=1;k++)dot(xx+k*.088,zz-.10,.038,.045);}else if(kind===1){dot(xx,zz,.044,.044);for(let k=0;k<6;k++){const a=k*Math.PI/3;dot(xx+.13*Math.cos(a),zz+.13*Math.sin(a),.061,.047);}}else{for(let k=-1;k<=1;k++)dot(xx+k*.13,zz,.035,.14);}}
  markGeo.attributes.position.needsUpdate=true;markGeo.computeVertexNormals();markGeo.computeBoundingSphere();
 }
 let oldField="";const p=new T.Vector3();
 function update(s){const field=JSON.stringify([s.land,s.prints]);if(field!==oldField){oldField=field;for(let i=0;i<fp.count;i++)fp.setY(i,height(s.land,fp.getX(i),fp.getZ(i),s.prints));fp.needsUpdate=true;floorGeo.computeVertexNormals();floorGeo.computeBoundingSphere();for(let i=0;i<edge.length;i++){const [x,z]=edge[i];sp.set([x,height(s.land,x,z,s.prints),z,x*.94,-.72-.13*(1-(x/X)**2),z*.94],i*6);}skirtGeo.attributes.position.needsUpdate=true;skirtGeo.computeVertexNormals();skirtGeo.computeBoundingSphere();for(const m of stamps){const p=m.geometry.attributes.position;for(let k=0;k<p.count;k++)p.setY(k,height(s.land,p.getX(k),p.getZ(k),s.prints)+.035);p.needsUpdate=true;m.geometry.computeVertexNormals();m.geometry.computeBoundingSphere();}}
  imprint(s);const b=s.ball;pearl.position.set(b.x,height(s.land,b.x,b.z,s.prints)+.30,b.z);pearl.rotation.set(b.z*2.5,0,-b.x*2.5);
  shade(shadows[3],b.x,b.z,.27,.23,s.land,s.prints);
  for(let i=0;i<3;i++){const a=s.friends[i],{g,body,head,parts}=actors[i],pose=a.pose;g.position.set(a.x,height(s.land,a.x,a.z,s.prints),a.z);g.rotation.y=.18*a.dir;body.scale.set(1+(i===2?.16:.06)*pose,1+(i===1?.23:i===2?-.20:.04)*pose,1);body.rotation.z=i===0?-.20*pose:0;head.rotation.z=i===0?.20*pose:0;head.position.z=i===0?.14+.14*pose:i===1?0:.16;for(let k=0;k<parts.length;k++){if(i===0)parts[k].rotation.y=.72*pose;else if(i===1)parts[k].scale.setScalar(1+.28*pose);else parts[k].rotation.z=(k?1:-1)*.95*pose;}shade(shadows[i],a.x,a.z,.44,.30,s.land,s.prints);}
  scene.updateMatrixWorld(true);camera.updateMatrixWorld(true);
 }
 const ray=new T.Raycaster(),pickable=all.filter(m=>!stamps.includes(m)&&!shadows.includes(m)&&m!==trace&&m!==marks);function pick(nx,ny){ray.setFromCamera({x:nx,y:ny},camera);const hits=ray.intersectObjects(pickable,false);if(!hits.length)return null;const h=hits[0];if(h.object===floor)return {type:'floor',zone:zone(h.point.x),x:h.point.x,z:h.point.z};return h.object.parent===pearl?{type:'pearl'}:null;}
 function dispose(){for(const g of geometries)g.dispose();for(const m of materials.values())m.dispose();}
 update(s);return {scene,camera,all,update,pick,dispose,actors,pearl,floor,stamps,trace,marks};
}
