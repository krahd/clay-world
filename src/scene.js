try{const T=await import('three');const {OrbitControls}=await import('three/addons/controls/OrbitControls.js');
const $=id=>document.getElementById(id),host=$('stage'),scene=new T.Scene();scene.background=new T.Color(0xd8bdb3);const camera=new T.PerspectiveCamera(35,1,.1,100);const renderer=new T.WebGLRenderer({antialias:true});renderer.setPixelRatio(Math.min(devicePixelRatio,2));renderer.shadowMap.enabled=true;renderer.shadowMap.type=T.PCFSoftShadowMap;renderer.toneMapping=T.ACESFilmicToneMapping;renderer.toneMappingExposure=1.08;renderer.domElement.tabIndex=0;renderer.domElement.setAttribute('aria-label','Clay World interactive island');host.prepend(renderer.domElement);$('error').hidden=true;const controls=new OrbitControls(camera,renderer.domElement);controls.enableDamping=true;controls.maxPolarAngle=Math.PI*.49;controls.minDistance=2.5;controls.maxDistance=70;
scene.add(new T.HemisphereLight(0xece4d4,0x52435a,.48));const key=new T.DirectionalLight(0xffe4cc,2.5);key.position.set(-7,8,6);key.castShadow=true;key.shadow.mapSize.set(2048,2048);Object.assign(key.shadow.camera,{left:-12,right:12,top:12,bottom:-12,near:.1,far:40});key.shadow.normalBias=.012;key.shadow.radius=4;scene.add(key);const fill=new T.DirectionalLight(0xd3e5ef,.95);fill.position.set(7,6,-4);scene.add(fill);const rim=new T.DirectionalLight(0xffc78f,1.55);rim.position.set(-2,4,-8);scene.add(rim);const floor=new T.Mesh(new T.PlaneGeometry(200,200),new T.MeshStandardMaterial({color:0xd8bdb3,roughness:1}));floor.rotation.x=-Math.PI/2;floor.position.y=-.55;floor.receiveShadow=true;scene.add(floor);
const dec=(s,C)=>new C(Uint8Array.from(atob(s),x=>x.charCodeAt(0)).buffer);const V=a=>new T.Vector3(...a);const actors=[];
const pointer=new T.Vector2(0,0),ray=new T.Raycaster();let tracking=false;
renderer.domElement.addEventListener('pointermove',e=>{const r=renderer.domElement.getBoundingClientRect();pointer.set(2*(e.clientX-r.left)/r.width-1,1-2*(e.clientY-r.top)/r.height);tracking=true;});renderer.domElement.addEventListener('pointerleave',()=>tracking=false);renderer.domElement.addEventListener('pointerdown',e=>{const r=renderer.domElement.getBoundingClientRect();pointer.set(2*(e.clientX-r.left)/r.width-1,1-2*(e.clientY-r.top)/r.height);tracking=true;});
const eyeSpecs={'Dog':[[1,2,3],[4,5,6]],'Egg':[[2],[3,4]],'Monster':[[13,14,15],[16,17,18]],'Floating head':[[1,2,3],[4,5,6]],'Orange figure':[[2,3,4],[5,6,7]],'Flower':[]};
const texCanvas=document.createElement('canvas');texCanvas.width=texCanvas.height=256;const cx=texCanvas.getContext('2d');let seed=71;function random(){seed=(1664525*seed+1013904223)>>>0;return seed/4294967296}cx.fillStyle='#808080';cx.fillRect(0,0,256,256);for(let i=0;i<3600;i++){let x=random()*256,y=random()*256,r=1+random()*3;const g=cx.createRadialGradient(x,y,0,x,y,r);g.addColorStop(0,random()>.5?'rgba(230,230,230,.22)':'rgba(25,25,25,.22)');g.addColorStop(1,'rgba(128,128,128,0)');cx.fillStyle=g;cx.fillRect(x-r,y-r,2*r,2*r)}const clayTexture=new T.CanvasTexture(texCanvas);clayTexture.wrapS=clayTexture.wrapT=T.RepeatWrapping;

// Source-drawing correspondence map, derived from the independently hashed original.
// Full extraction protocol and numerical evidence: art/dog-silhouette-study.py.
const dogPairs=[[[103,160],[107,211]],[[145,197],[143,225]],[[120,293],[209,279]],[[305,233],[366,229]],[[445,235],[552,271]],[[548,161],[613,227]],[[573,126],[621,130]],[[540,47],[568,41]],[[560,23],[588,38]],[[605,44],[633,73]],[[641,0],[620,0]],[[688,49],[651,60]],[[715,104],[696,82]],[[756,144],[778,192]],[[998,175],[999,230]],[[946,222],[946,250]],[[750,252],[790,247]],[[945,282],[930,273]],[[992,323],[981,302]],[[900,356],[910,340]],[[740,345],[760,311]],[[668,438],[660,380]],[[650,696],[690,630]],[[599,660],[622,574]],[[552,481],[566,402]],[[532,606],[551,502]],[[482,693],[538,566]],[[425,641],[501,531]],[[414,501],[473,382]],[[320,499],[339,407]],[[255,650],[230,558]],[[194,696],[177,604]],[[145,641],[155,552]],[[190,487],[213,400]],[[0,501],[0,439]],[[55,438],[82,384]],[[96,403],[173,323]],[[41,342],[157,282]],[[18,260],[105,218]],[[350,360],[360,310]],[[520,370],[540,340]],[[640,230],[680,190]],[[830,190],[850,220]],[[820,310],[840,290]],[[260,550],[250,460]],[[470,580],[510,470]],[[640,570],[640,500]]];
const dogSculpt=(()=>{
 const centres=dogPairs.map(p=>p[0].map(v=>v/1000)), n=centres.length, size=n+3;
 const shift=[.499,.348],scale=[.499,.348],smooth=.009,strength=.96;
 const poly=p=>[1,(p[0]-shift[0])/scale[0],(p[1]-shift[1])/scale[1]];
 const a=Array.from({length:size},()=>new Float64Array(size+2));
 for(let i=0;i<n;i++){
  const p=centres[i];for(let j=0;j<n;j++){const q=centres[j],d=(p[0]-q[0])**2+(p[1]-q[1])**2;a[i][j]=(d>0?.5*d*Math.log(d):0)+(i===j?smooth:0);}
  poly(p).forEach((v,k)=>{a[i][n+k]=v;a[n+k][i]=v});
  for(let j=0;j<2;j++)a[i][size+j]=dogPairs[i][1][j]/1000-p[j];
 }
 for(let i=0;i<size;i++){
  let pivot=i;for(let j=i+1;j<size;j++)if(Math.abs(a[j][i])>Math.abs(a[pivot][i]))pivot=j;
  if(Math.abs(a[pivot][i])<1e-12)throw Error('Singular dog sculpt correspondence map');
  [a[i],a[pivot]]=[a[pivot],a[i]];const d=a[i][i];for(let k=i;k<size+2;k++)a[i][k]/=d;
  for(let j=0;j<size;j++)if(j!==i){const f=a[j][i];for(let k=i;k<size+2;k++)a[j][k]-=f*a[i][k];}
 }
 return {bounds:[-2.5019500255584717,3.4748733043670654,4.961254119873047],strength,centres,coefficients:a.map(row=>Array.from(row.slice(size))),shift,scale};
})();
function dogPoint(v){
 const [xmin,ymax,w]=dogSculpt.bounds,x=(v[0]-xmin)/w,y=(ymax-v[1])/w;
 const {centres,coefficients:c,shift,scale,strength}=dogSculpt,n=centres.length;
 const ax=(x-shift[0])/scale[0],ay=(y-shift[1])/scale[1];
 let u=c[n][0]+ax*c[n+1][0]+ay*c[n+2][0],t=c[n][1]+ax*c[n+1][1]+ay*c[n+2][1];
 for(let i=0;i<n;i++){const dx=x-centres[i][0],dy=y-centres[i][1],d=dx*dx+dy*dy,k=d>0?.5*d*Math.log(d):0;u+=k*c[i][0];t+=k*c[i][1];}
 return [v[0]+strength*u*w,v[1]-strength*t*w,v[2]];
}
function dogVertices(m){
 const positions=m.meshes.map(g=>dec(g.v,Float32Array));
 for(const p of positions)for(let i=0;i<p.length;i+=3)p.set(dogPoint(p.subarray(i,i+3)),i);
 for(const ids of [[1,2,3],[4,5,6]]){
  const b=new T.Box3().setFromArray(positions[ids[0]]),c=b.getCenter(new T.Vector3()),sign=Math.sign(c.z);
  for(const id of ids){const p=positions[id];for(let i=0;i<p.length;i+=3){p[i]=c.x+(p[i]-c.x)*.53;p[i+1]=c.y+(p[i+1]-c.y)*.53;p[i+2]=c.z+(p[i+2]-c.z)*.62+sign*.025;}}
 }
 return positions;
}
// Monster: manual outer-stroke correspondences from the exact original drawing.
// Reproducible diagnostic: art/monster-silhouette-study.py. The third dimension
// remains an interpretation; use the same map for every mesh and rig pivot.
const monsterPairs=[[[10,139],[18,213]],[[80,93],[82,197]],[[200,118],[224,235]],[[259,165],[265,234]],[[250,60],[284,156]],[[345,118],[345,179]],[[375,80],[378,132]],[[425,108],[427,146]],[[486,20],[469,110]],[[530,82],[523,134]],[[615,10],[635,75]],[[643,79],[680,100]],[[698,51],[719,82]],[[740,132],[769,121]],[[884,47],[943,12]],[[989,133],[974,49]],[[866,235],[860,216]],[[916,258],[978,211]],[[798,305],[858,278]],[[799,329],[967,323]],[[712,353],[826,327]],[[768,423],[911,385]],[[666,400],[766,396]],[[660,443],[875,460]],[[591,449],[742,539]],[[535,521],[580,570]],[[499,451],[503,575]],[[435,468],[433,578]],[[359,554],[355,583]],[[332,475],[370,446]],[[291,482],[266,532]],[[264,421],[269,454]],[[176,442],[194,465]],[[174,381],[232,349]],[[101,355],[98,333]],[[136,316],[200,302]],[[114,290],[264,278]],[[168,258],[272,254]],[[55,202],[100,285]],[[375,215],[430,285]],[[625,155],[663,258]],[[480,330],[570,462]],[[490,215],[523,290]],[[500,410],[560,531]],[[720,290],[765,350]],[[290,300],[325,350]],[[560,100],[561,156]]];
const monsterSculpt=(()=>{
 const centres=monsterPairs.map(p=>p[0].map(v=>v/1000)),n=centres.length,size=n+3,shift=[.4995,.282],scale=[.4895,.272],smooth=.008;
 const poly=p=>[1,(p[0]-shift[0])/scale[0],(p[1]-shift[1])/scale[1]],a=Array.from({length:size},()=>new Float64Array(size+2));
 for(let i=0;i<n;i++){
  const p=centres[i];for(let j=0;j<n;j++){const q=centres[j],d=(p[0]-q[0])**2+(p[1]-q[1])**2;a[i][j]=(d>0?.5*d*Math.log(d):0)+(i===j?smooth:0);}
  poly(p).forEach((v,k)=>{a[i][n+k]=v;a[n+k][i]=v});for(let j=0;j<2;j++)a[i][size+j]=monsterPairs[i][1][j]/1000-p[j];
 }
 for(let i=0;i<size;i++){
  let pivot=i;for(let j=i+1;j<size;j++)if(Math.abs(a[j][i])>Math.abs(a[pivot][i]))pivot=j;
  if(Math.abs(a[pivot][i])<1e-12)throw Error('Singular monster sculpt correspondence map');
  [a[i],a[pivot]]=[a[pivot],a[i]];const d=a[i][i];for(let k=i;k<size+2;k++)a[i][k]/=d;
  for(let j=0;j<size;j++)if(j!==i){const f=a[j][i];for(let k=i;k<size+2;k++)a[j][k]-=f*a[i][k];}
 }
 return {bounds:[-2.9988057613372803,1.7040284872055054,6.178583145141602],centres,coefficients:a.map(row=>Array.from(row.slice(size))),shift,scale};
})();
function monsterPoint(v){
 const [xmin,ymax,w]=monsterSculpt.bounds,k=980/w,x=((v[0]-xmin)*k+10)/1000,y=((ymax-v[1])*k+10)/1000;
 const {centres,coefficients:c,shift,scale}=monsterSculpt,n=centres.length,ax=(x-shift[0])/scale[0],ay=(y-shift[1])/scale[1];
 let u=c[n][0]+ax*c[n+1][0]+ay*c[n+2][0],t=c[n][1]+ax*c[n+1][1]+ay*c[n+2][1];
 for(let i=0;i<n;i++){const dx=x-centres[i][0],dy=y-centres[i][1],d=dx*dx+dy*dy,h=d>0?.5*d*Math.log(d):0;u+=h*c[i][0];t+=h*c[i][1];}
 return [v[0]+u*1000/k,v[1]-t*1000/k,v[2]];
}
function monsterVertices(m){const positions=m.meshes.map(g=>dec(g.v,Float32Array));for(const p of positions)for(let i=0;i<p.length;i+=3)p.set(monsterPoint(p.subarray(i,i+3)),i);return positions;}

// Orange figure: asymmetric hand-drawn outline, lowered mouth and smaller inset eyes.
// Diagnostic correspondence is preserved in art/orange-silhouette-study.py.
const orangePairs=[[[130,58],[160,90]],[[180,86],[214,133]],[[232,136],[263,168]],[[240,78],[286,84]],[[268,53],[297,49]],[[295,75],[308,88]],[[315,110],[310,166]],[[338,64],[342,109]],[[370,20],[364,81]],[[397,45],[374,98]],[[402,113],[380,181]],[[445,86],[409,154]],[[487,65],[425,145]],[[509,91],[440,171]],[[486,140],[446,211]],[[540,144],[477,233]],[[573,170],[505,270]],[[544,198],[472,288]],[[480,212],[436,310]],[[515,277],[424,334]],[[527,337],[471,385]],[[509,392],[484,429]],[[440,454],[435,481]],[[371,493],[351,535]],[[310,505],[301,541]],[[250,493],[267,533]],[[173,450],[216,498]],[[112,389],[193,439]],[[87,330],[189,400]],[[112,265],[205,328]],[[155,197],[239,264]],[[171,149],[215,199]],[[235,218],[268,258]],[[370,204],[355,252]],[[301,305],[299,377]],[[270,340],[278,411]],[[347,336],[351,432]],[[215,375],[277,489]],[[300,415],[313,510]],[[395,368],[366,467]],[[307,465],[326,528]],[[268,552],[310,587]],[[350,548],[348,582]],[[224,569],[278,612]],[[180,550],[240,597]],[[140,522],[210,571]],[[96,580],[190,603]],[[153,634],[249,628]],[[188,614],[264,618]],[[255,621],[304,630]],[[385,571],[383,595]],[[450,529],[425,519]],[[487,487],[432,528]],[[501,523],[459,536]],[[535,540],[462,544]],[[513,570],[441,581]],[[488,607],[410,615]],[[410,618],[376,609]],[[350,621],[363,616]],[[250,648],[285,648]],[[230,671],[249,683]],[[282,700],[286,688]],[[308,682],[307,650]],[[365,698],[371,682]],[[385,675],[405,661]],[[330,650],[349,646]]];
const orangeSculpt=(()=>{
 const centres=orangePairs.map(p=>p[0].map(v=>v/1000)),n=centres.length,size=n+3,shift=[.33,.36],scale=[.243,.34],smooth=.003;
 const poly=p=>[1,(p[0]-shift[0])/scale[0],(p[1]-shift[1])/scale[1]],a=Array.from({length:size},()=>new Float64Array(size+2));
 for(let i=0;i<n;i++){
  const p=centres[i];for(let j=0;j<n;j++){const q=centres[j],d=(p[0]-q[0])**2+(p[1]-q[1])**2;a[i][j]=(d>0?.5*d*Math.log(d):0)+(i===j?smooth:0);}
  poly(p).forEach((v,k)=>{a[i][n+k]=v;a[n+k][i]=v});for(let j=0;j<2;j++)a[i][size+j]=orangePairs[i][1][j]/1000-p[j];
 }
 for(let i=0;i<size;i++){
  let pivot=i;for(let j=i+1;j<size;j++)if(Math.abs(a[j][i])>Math.abs(a[pivot][i]))pivot=j;
  if(Math.abs(a[pivot][i])<1e-12)throw Error('Singular Orange figure correspondence map');
  [a[i],a[pivot]]=[a[pivot],a[i]];const d=a[i][i];for(let k=i;k<size+2;k++)a[i][k]/=d;
  for(let j=0;j<size;j++)if(j!==i){const f=a[j][i];for(let k=i;k<size+2;k++)a[j][k]-=f*a[i][k];}
 }
 return {bounds:[0.10896015167236328,3.2275314331054688,3.2295432090759277],centres,coefficients:a.map(row=>Array.from(row.slice(size))),shift,scale};
})();
function orangePoint(v){
 const [xmid,ymax,h]=orangeSculpt.bounds,k=680/h,x=((v[0]-xmid)*k+330)/1000,y=((ymax-v[1])*k+20)/1000;
 const {centres,coefficients:c,shift,scale}=orangeSculpt,n=centres.length,ax=(x-shift[0])/scale[0],ay=(y-shift[1])/scale[1];
 let u=c[n][0]+ax*c[n+1][0]+ay*c[n+2][0],t=c[n][1]+ax*c[n+1][1]+ay*c[n+2][1];
 for(let i=0;i<n;i++){const dx=x-centres[i][0],dy=y-centres[i][1],d=dx*dx+dy*dy,h=d>0?.5*d*Math.log(d):0;u+=h*c[i][0];t+=h*c[i][1];}
 return [v[0]+u*1000/k,v[1]-t*1000/k,v[2]];
}
function orangeVertices(m){
 const positions=m.meshes.map(g=>dec(g.v,Float32Array));for(const p of positions)for(let i=0;i<p.length;i+=3)p.set(orangePoint(p.subarray(i,i+3)),i);
 for(const [ids,sx,sy] of [[[2,3,4],1.10,.48],[[5,6,7],.90,.60]]){
  const c=new T.Box3().setFromArray(positions[ids[0]]).getCenter(new T.Vector3());
  for(const id of ids){const p=positions[id];for(let i=0;i<p.length;i+=3){p[i]=c.x+(p[i]-c.x)*sx;p[i+1]=c.y+(p[i+1]-c.y)*sy+.06;p[i+2]=c.z+(p[i+2]-c.z)*.75;}}
 }
 return positions;
}

// Flower: irregular lanceolate petals from the original hand drawing, not the
// smiling generated reference. Dimensions are artist-selected 3D interpretations.
const flowerCentre=[-.24,1.196,0];
const flowerPetals=[
 // angle (degrees), length from centre, half-width, planar bend, depth curl
 [135,.88,.108,.09,.035],[171,1.03,.12,.04,-.055],
 [209,1.03,.104,-.09,.065],[238,.94,.082,-.025,-.035],
 [273,.77,.055,-.045,.045],[294,1.05,.076,.11,.11],
 [342,.94,.104,-.07,-.04],[7,1.04,.107,.08,.045],
 [42,1.00,.075,-.04,-.065],[75,.67,.055,.035,.04]
];
function flowerPetalGeometry(spec,i){
 const [angle,length,width,bend,curl]=spec,a=angle*Math.PI/180,dx=Math.cos(a),dy=Math.sin(a),ex=-dy,ey=dx;
 const [cx,cy,cz]=flowerCentre,base=.17,rows=15,sides=12,positions=[],indices=[],uv=[];
 function vertex(t,k,ring){
  const q=ring?2*Math.PI*k/sides:0,profile=ring?Math.pow(Math.sin(Math.PI*t),.72)*(1.18-.36*t):0,
   radial=base+(length-base)*t,side=bend*Math.sin(Math.PI*t)+width*profile*Math.cos(q),
   depth=curl*t*t+.045*Math.sin(Math.PI*t)+(.042+.012*Math.sin(i*1.9))*profile*Math.sin(q);
  positions.push(cx+dx*radial+ex*side,cy+dy*radial+ey*side,cz+depth);
  uv.push(t,ring?k/sides:.5);
 }
 vertex(0,0,false);
 for(let j=1;j<rows;j++)for(let k=0;k<sides;k++)vertex(j/rows,k,true);
 vertex(1,0,false);
 const tip=positions.length/3-1,last=1+(rows-2)*sides;
 for(let k=0;k<sides;k++){
  const next=(k+1)%sides;indices.push(0,1+next,1+k);
  for(let j=0;j<rows-2;j++){const r=1+j*sides,n=r+sides;indices.push(r+k,r+next,n+k,r+next,n+next,n+k);}
  indices.push(last+k,last+next,tip);
 }
 const geo=new T.BufferGeometry();geo.setAttribute('position',new T.Float32BufferAttribute(positions,3));
 geo.setAttribute('uv',new T.Float32BufferAttribute(uv,2));geo.setIndex(indices);geo.computeVertexNormals();
 geo.computeBoundingBox();return geo;
}
// The original drawn flower has NO face: a plain off-centre roundel, with
// petals drawn as irregular strokes. Remove the historical stock smile from
// its source mesh rather than merely masking it with another facial layer.
function facelessFlowerCentre(){
 const geo=new T.SphereGeometry(1,40,28),p=geo.attributes.position;
 const [cx,cy,cz]=flowerCentre;
 for(let i=0;i<p.count;i++){
  const x=p.getX(i),y=p.getY(i),z=p.getZ(i);
  const flutter=.024*Math.sin(5.7*x+2.6*y)+.016*Math.cos(8.1*y-3.4*x);
  p.setXYZ(i,cx+.237*x*(1+.09*y)+.025*y*y,
    cy+.271*y*(1-.035*x),
    cz+.064*z+.021*Math.sin(1.7*x+4.2*y)+flutter*.28);
 }
 p.needsUpdate=true;geo.computeVertexNormals();geo.computeBoundingBox();
 return geo;
}
function flowerCentreVertices(g){
 const p=dec(g.v,Float32Array);
 for(let i=0;i<p.length;i+=3){
  const x=p[i]-flowerCentre[0],y=p[i+1]-flowerCentre[1],z=p[i+2];
  p[i]=flowerCentre[0]+x*.81-y*.12;p[i+1]=flowerCentre[1]+y*1.11+x*.08;
  p[i+2]=z*.64+.018*Math.sin(x*9+y*7);
 }
 return p;
}
// BEGIN DRAWN FACES — traced from Tomas's original hand drawing, not generated clay preview.
// Crop coordinates are full-resolution PNG pixels: Egg (1570,450), Head (2110,310).
// Depth and material are 3D artistic interpretations; the outer stroke controls projection.
const drawnFaceSpecs={
 Egg:{center:[143,207],scale:1.48/330,y0:.77,front:.40,back:.34,color:0xe9d0ac,outline:[[122,45],[143,48],[165,57],[180,75],[194,104],[207,137],[220,173],[231,212],[239,250],[245,289],[243,332],[238,357],[225,370],[207,375],[181,374],[151,367],[119,359],[92,350],[77,322],[65,289],[53,250],[46,211],[43,176],[45,143],[53,111],[65,86],[82,64],[100,50]]},
 'Floating head':{center:[253,229],scale:1.86/385,y0:0,front:.59,back:.49,color:0xd9a277,outline:[[248,36],[283,40],[318,50],[353,66],[386,86],[415,113],[440,145],[458,181],[469,217],[474,252],[471,287],[460,324],[440,355],[414,379],[382,397],[348,408],[309,415],[270,420],[230,421],[190,419],[155,414],[124,405],[94,389],[70,369],[52,342],[42,309],[35,275],[35,241],[40,205],[50,172],[66,140],[88,111],[115,85],[147,64],[180,49],[215,39]]}
};
function drawnRadius(spec,angle){
 const [cx,cy]=spec.center,dx=Math.cos(angle),dy=Math.sin(angle);let best=Infinity;
 for(let i=0;i<spec.outline.length;i++){
  const a=spec.outline[i],b=spec.outline[(i+1)%spec.outline.length],ax=a[0]-cx,ay=cy-a[1],ex=b[0]-a[0],ey=a[1]-b[1],den=dx*ey-dy*ex;
  if(Math.abs(den)<1e-10)continue;const r=(ax*ey-ay*ex)/den,u=(ax*dy-ay*dx)/den;
  if(r>0&&u>=-1e-8&&u<=1+1e-8)best=Math.min(best,r);
 }
 if(!Number.isFinite(best))throw Error('Drawn outline does not enclose its centre');return best;
}
function drawnDepth(spec,r,angle,front){const d=(front?spec.front:-spec.back)*Math.sqrt(Math.max(0,1-r*r));return d*(1+.035*r*Math.sin(angle*3+.7)+.022*r*Math.cos(angle*5-1.2));}
function drawnFacePoint(spec,px,py,offset=0){const dx=px-spec.center[0],dy=spec.center[1]-py,angle=Math.atan2(dy,dx),r=Math.hypot(dx,dy)/drawnRadius(spec,angle);if(r>1.001)throw Error('Facial mark outside drawn outline');return new T.Vector3(dx*spec.scale,spec.y0+dy*spec.scale,drawnDepth(spec,r,angle,true)+offset);}
function drawnBodyGeometry(spec){
 const sides=112,rows=20,positions=[0,spec.y0,spec.front],indices=[];
 for(let j=1;j<rows*2;j++){
  const a=j*Math.PI/(rows*2),r=Math.sin(a),front=j<=rows;
  for(let k=0;k<sides;k++){const q=k*Math.PI*2/sides,d=drawnRadius(spec,q)*r*spec.scale;positions.push(Math.cos(q)*d,spec.y0+Math.sin(q)*d,drawnDepth(spec,r,q,front));}
 }
 const back=positions.length/3;positions.push(0,spec.y0,-spec.back);
 for(let k=0;k<sides;k++){
  const next=(k+1)%sides;indices.push(0,1+k,1+next);
  for(let j=0;j<rows*2-2;j++){const a=1+j*sides,b=a+sides;indices.push(a+k,b+k,b+next,a+k,b+next,a+next);}
  const a=1+(rows*2-2)*sides;indices.push(a+k,back,a+next);
 }
 const geo=new T.BufferGeometry();geo.setAttribute('position',new T.Float32BufferAttribute(positions,3));geo.setIndex(indices);geo.computeVertexNormals();geo.computeBoundingBox();return geo;
}
function drawnEllipse(cx,cy,rx,ry,tilt=0,n=36){return Array.from({length:n},(_,i)=>{const a=i*Math.PI*2/n,x=rx*Math.cos(a),y=ry*Math.sin(a);return [cx+x*Math.cos(tilt)-y*Math.sin(tilt),cy+x*Math.sin(tilt)+y*Math.cos(tilt)]});}
function drawnStroke(spec,points,radius,closed=false){
 const path=new T.CatmullRomCurve3(points.map(p=>drawnFacePoint(spec,p[0],p[1],.003)),closed,'centripetal');
 return new T.TubeGeometry(path,Math.max(24,points.length*4),radius,8,closed);
}
function drawnPupil(spec,px,py,rx,ry,tilt=0){
 const geo=new T.SphereGeometry(1,20,12),p=geo.attributes.position;
 for(let i=0;i<p.count;i++){const x=p.getX(i)*rx,y=-p.getY(i)*ry,z=p.getZ(i),q=drawnFacePoint(spec,px+x*Math.cos(tilt)-y*Math.sin(tilt),py+x*Math.sin(tilt)+y*Math.cos(tilt),.010+z*.012);p.setXYZ(i,q.x,q.y,q.z)}
 p.needsUpdate=true;geo.computeVertexNormals();geo.computeBoundingBox();return geo;
}
function drawnFaceParts(name){
 const s=drawnFaceSpecs[name],parts=[{geo:drawnBodyGeometry(s),color:s.color,label:'Traced clay body'}];
 const line=(points,r,color,closed=false,label='Clay slip line')=>parts.push({geo:drawnStroke(s,points,r,closed),color,label});
 const pupil=(x,y,rx,ry,tilt=0)=>parts.push({geo:drawnPupil(s,x,y,rx,ry,tilt),color:0x352b28,label:'Inlaid pupil',pupil:true});
 if(name==='Egg'){
  pupil(97,168,5.8,7.4,.12);pupil(151,147,17.5,24,-.12);
  line([[75,254],[95,241],[120,232],[145,224],[170,225],[193,232],[215,242],[232,251]],.014,0x49352c,false,'Downturned mouth');
  line([[102,347],[109,318],[112,341],[118,329],[127,338],[132,355]],.008,0x8a6245,false,'Small lower drawing mark');
 }else{
  line(drawnEllipse(147,158,32,41,.31),.014,0x654b39,true,'Left eye ring');
  line(drawnEllipse(147,158,24,34,.31),.006,0x9b7656,true,'Left inner ring');
  line(drawnEllipse(318,148,35,41,.22),.011,0x76583e,true,'Right eye ring');
  line(drawnEllipse(318,148,26,33,.22),.006,0x9b7656,true,'Right inner ring');
  pupil(147,160,5.8,9.5,.25);pupil(317,148,6.4,10,.20);
  line([[223,120],[229,177],[233,226],[240,269],[248,297]],.008,0x78543a,false,'Angular nose');
  line([[140,315],[173,311],[211,305],[248,297],[284,286],[313,277],[340,274]],.011,0x644630,false,'Nose base line');
  line([[168,399],[183,383],[207,369],[241,360],[274,355],[310,358],[333,365],[346,374],[344,379],[337,374]],.008,0x876045,false,'Quiet curved mouth');
 }
 return parts;
}
// END DRAWN FACES
for(const m of data){const root=new T.Group();root.position.fromArray(m.base);scene.add(root);const specs=[],map={};function add(name,parent,p){map[name]=specs.length;specs.push({name,parent:parent===null?-1:map[parent],p});return name}const old=m.bones;const p=n=>old.find(b=>b.name===n).pivot;const chains={};function chain(oldName,parent,points){let names=[];for(let i=0;i<points.length;i++){let name=oldName+(i?'_'+i:'');add(name,i?names[i-1]:parent,points[i]);names.push(name)}chains[oldName]=names;}
if(m.name==='Dog'){add('pelvis',null,[-1.15,1.53,0]);add('spine','pelvis',[-.35,1.65,0]);add('chest','spine',[.45,1.72,0]);chain('head','chest',[p('head')]);chain('jaw','head',[p('jaw')]);chain('tail','pelvis',[p('tail'),[-2.05,1.85,0],[-2.22,2.25,0]]);for(let i=0;i<4;i++){let a=p('leg'+i);chain('leg'+i,i===1||i===2?'chest':'pelvis',[a,[a[0]-.08,.82,a[2]],[a[0]-.12,.22,a[2]]])}chains.root=['pelvis','spine','chest'];}
else if(m.name==='Orange figure'){add('pelvis',null,[0,.23,0]);add('torso','pelvis',[0,.55,0]);add('neck','torso',[0,1.02,0]);chain('head','neck',[p('head')]);for(const s of [-1,1])chain('arm'+s,'torso',[p('arm'+s),[s*.43,.48,0],[s*.68,.53,0]]);chains.root=['pelvis','torso','neck'];}
else if(m.name==='Monster'){add('body',null,[0,0,0]);chains.root=chains.body=['body'];for(const b of old.slice(2)){if(b.name==='jaw'){chain('jaw','body',[b.pivot]);continue}const a=b.pivot;chain(b.name,'body',[a,[a[0]*1.28,a[1]*1.28,a[2]]]);}}
else if(m.name==='Flower'){add('base',null,[.2,.03,0]);chain('stem','base',[[.22,.25,0],[.08,.62,0],[-.16,.98,0]]);chain('bloom','stem_2',[p('bloom')]);chains.root=['base'];flowerPetals.forEach((spec,i)=>{const a=spec[0]*Math.PI/180;add('petal'+i,'bloom',[flowerCentre[0]+.17*Math.cos(a),flowerCentre[1]+.17*Math.sin(a),0]);});}
else {const n=m.name==='Egg'?'body':'head';add(n,null,p(n));chains.root=chains[n]=[n];}
const sculpted=m.name==='Dog'?dogVertices(m):m.name==='Monster'?monsterVertices(m):m.name==='Orange figure'?orangeVertices(m):null;if(sculpted)for(const spec of specs)spec.p=(m.name==='Dog'?dogPoint:m.name==='Monster'?monsterPoint:orangePoint)(spec.p);
const bones=specs.map(s=>{let b=new T.Bone();b.name=s.name;b.position.copy(V(s.p));if(s.parent>=0)b.position.sub(V(specs[s.parent].p));return b});specs.forEach((s,i)=>{if(s.parent>=0)bones[s.parent].add(bones[i]);else root.add(bones[i])});root.updateMatrixWorld(true);const skeleton=new T.Skeleton(bones);const meshes=[],drawnEyes=[];
for(const g of m.meshes){const geo=new T.BufferGeometry(),pos=sculpted?sculpted[m.meshes.indexOf(g)]:(m.name==='Flower'&&m.meshes.indexOf(g)===2?flowerCentreVertices(g):dec(g.v,Float32Array));geo.setAttribute('position',new T.BufferAttribute(pos,3));geo.setAttribute('normal',new T.BufferAttribute(dec(g.n,Float32Array),3));geo.setIndex(new T.BufferAttribute(dec(g.f,Uint32Array),1));geo.computeVertexNormals();const uv=new Float32Array(g.nv*2);for(let j=0;j<g.nv;j++){uv[j*2]=pos[j*3]*.65+pos[j*3+2]*.23;uv[j*2+1]=pos[j*3+1]*.65+pos[j*3+2]*.19;}geo.setAttribute('uv',new T.BufferAttribute(uv,2));const ob=dec(g.b,Uint8Array),ow=dec(g.w,Float32Array),off=g.bo?dec(g.bo,Uint32Array):null,bi=g.bi?dec(g.bi,Uint8Array):null,bs=g.bs?dec(g.bs,Float32Array):null;const ids=new Uint16Array(g.nv*4),weights=new Float32Array(g.nv*4);for(let i=0;i<g.nv;i++){const v=new T.Vector3().fromArray(pos,i*3),acc=new Map();function put(j,w){if(w<=0)return;const ns=chains[old[j].name]||[specs[0].name];if(ns.length===1){const id=map[ns[0]];acc.set(id,(acc.get(id)||0)+w);return;}let best=Infinity,seg=0,u=0;for(let k=0;k<ns.length-1;k++){const A=V(specs[map[ns[k]]].p),B=V(specs[map[ns[k+1]]].p),D=B.clone().sub(A);const q=T.MathUtils.clamp(v.clone().sub(A).dot(D)/Math.max(1e-8,D.lengthSq()),0,1),dist=v.distanceToSquared(A.addScaledVector(D,q));if(dist<best){best=dist;seg=k;u=q;}}const blend=T.MathUtils.smoothstep(u,.25,.85);for(const [k,f] of [[seg,1-blend],[seg+1,blend]]){const id=map[ns[k]];acc.set(id,(acc.get(id)||0)+w*f);} }if(off){for(let h=off[i];h<off[i+1];h++)put(bi[h],bs[h])}else{put(ob[2*i],ow[i]);put(ob[2*i+1],1-ow[i])}if(g!==m.meshes[0]){const ix=m.meshes.indexOf(g);const rigid=(m.name==='Dog'&&ix>=1)?'head':(m.name==='Orange figure'&&ix<=8)?'head':(m.name==='Orange figure'&&(ix===9||ix===10))?'pelvis':(m.name==='Monster'&&ix>=13)?'body':(m.name==='Flower'&&ix>=1)?'bloom':null;if(rigid&&map[rigid]!==undefined){acc.clear();acc.set(map[rigid],1)}}let a=[...acc].sort((a,b)=>b[1]-a[1]).slice(0,4),sum=a.reduce((s,x)=>s+x[1],0);if(!sum){a=[[0,1]];sum=1}a.forEach(([id,w],k)=>{ids[4*i+k]=id;weights[4*i+k]=w/sum})}geo.setAttribute('skinIndex',new T.BufferAttribute(ids,4));geo.setAttribute('skinWeight',new T.BufferAttribute(weights,4));const mesh=new T.SkinnedMesh(geo,new T.MeshStandardMaterial({color:'#'+g.c,roughness:g.c==='392b25'?.24:.76,bumpMap:g.c==='392b25'?null:clayTexture,bumpScale:.018}));mesh.castShadow=mesh.receiveShadow=true;mesh.frustumCulled=false;root.add(mesh);mesh.updateMatrixWorld(true);mesh.bind(skeleton,mesh.matrixWorld.clone());meshes.push(mesh)}
if(m.name==='Flower'){
 for(const i of [1,3,4,5]){meshes[i].visible=false;meshes[i].castShadow=false;}
 meshes[0].material.color.set(0x64764b);meshes[2].material.color.set(0xc49a4d);meshes[2].material.roughness=.83;
 // Replace baked smiling face geometry with a single unmarked clay centre.
 // The old mesh identity and bloom bone stay stable for animation and tests.
 const originalCentre=meshes[2].geometry,plain=facelessFlowerCentre();
 const n=plain.attributes.position.count,ids=new Uint16Array(n*4),weights=new Float32Array(n*4);
 for(let j=0;j<n;j++){ids[j*4]=map.bloom;weights[j*4]=1;}
 plain.setAttribute('skinIndex',new T.BufferAttribute(ids,4));
 plain.setAttribute('skinWeight',new T.BufferAttribute(weights,4));
 meshes[2].geometry=plain;meshes[2].name='Faceless original drawing flower centre';
 originalCentre.dispose();


 const colors=[0xf2e3bc,0xe7d7bd,0xe9dbb1,0xf2e9d2,0xd3c5a7,0xe5d4ae,0xf0e0b9,0xf1e6ce,0xe2d9be,0xe8d4b4];
 flowerPetals.forEach((spec,i)=>{const geo=flowerPetalGeometry(spec,i),n=geo.attributes.position.count,ids=new Uint16Array(n*4),w=new Float32Array(n*4);for(let j=0;j<n;j++){ids[j*4]=map['petal'+i];w[j*4]=1;}geo.setAttribute('skinIndex',new T.BufferAttribute(ids,4));geo.setAttribute('skinWeight',new T.BufferAttribute(w,4));const petal=new T.SkinnedMesh(geo,new T.MeshStandardMaterial({color:colors[i],roughness:.78,bumpMap:clayTexture,bumpScale:.013}));petal.name='Drawn petal '+i;petal.castShadow=petal.receiveShadow=true;petal.frustumCulled=false;root.add(petal);petal.updateMatrixWorld(true);petal.bind(skeleton,petal.matrixWorld.clone());meshes.push(petal);});
}
if(drawnFaceSpecs[m.name]){
 // The old geometry stays in the source archive; its generated facial interpretation is not displayed.
 for(const mesh of meshes){mesh.visible=false;mesh.castShadow=false;}
 for(const part of drawnFaceParts(m.name)){
  const geo=part.geo,p=geo.attributes.position,n=p.count,ids=new Uint16Array(n*4),weights=new Float32Array(n*4);
  for(let j=0;j<n;j++)weights[j*4]=1;
  if(!geo.attributes.uv){const uv=new Float32Array(n*2);for(let j=0;j<n;j++){uv[j*2]=p.getX(j)*.65+p.getZ(j)*.23;uv[j*2+1]=p.getY(j)*.65+p.getZ(j)*.19;}geo.setAttribute('uv',new T.BufferAttribute(uv,2));}
  geo.setAttribute('skinIndex',new T.BufferAttribute(ids,4));geo.setAttribute('skinWeight',new T.BufferAttribute(weights,4));
  const isBody=part.label==='Traced clay body',mesh=new T.SkinnedMesh(geo,new T.MeshStandardMaterial({color:part.color,roughness:part.pupil?.48:.80,bumpMap:isBody?clayTexture:null,bumpScale:.012}));mesh.name=part.label;mesh.castShadow=isBody;mesh.receiveShadow=true;mesh.frustumCulled=false;root.add(mesh);mesh.updateMatrixWorld(true);mesh.bind(skeleton,mesh.matrixWorld.clone());if(part.pupil)drawnEyes.push([meshes.length]);meshes.push(mesh);
 }
}
// Draw only anatomical segments, not attachment offsets across the torso.
const segments=specs.map((q,i)=>[q.parent,i]).filter(([j,i])=>j>=0&&(!/^(spike|ear|leg|arm|tail|jaw)/.test(specs[i].name)||/_\d+$/.test(specs[i].name)));
const helper=new T.LineSegments(new T.BufferGeometry(),new T.LineBasicMaterial({color:0x55ffe1,depthTest:false}));helper.geometry.setAttribute('position',new T.BufferAttribute(new Float32Array(segments.length*6),3));helper.frustumCulled=false;helper.renderOrder=100;helper.visible=false;scene.add(helper);
const eyes=(drawnEyes.length?drawnEyes:(eyeSpecs[m.name]||[])).map(indices=>{const white=indices.length===3?meshes[indices[0]]:null;const pupil=meshes[indices.length===3?indices[1]:indices[0]];const moving=indices.length===3?indices.slice(1):indices;const center=mesh=>{mesh.geometry.computeBoundingBox();return mesh.geometry.boundingBox.getCenter(new T.Vector3())};const pc=center(pupil),ec=white?center(white):pc.clone().add(new T.Vector3(0,0,drawnEyes.length?-.025:-.07));const normal=pc.clone().sub(ec).normalize();const radius=white?pc.distanceTo(ec):.045;return {moving,ec,normal,radius,inlaid:drawnEyes.length>0,original:moving.map(i=>meshes[i].geometry.attributes.position.array.slice()),normals:moving.map(i=>meshes[i].geometry.attributes.normal.array.slice()),q:new T.Quaternion()}});let restBottom=Infinity;for(const mesh of meshes){if(!mesh.visible)continue;mesh.geometry.computeBoundingBox();restBottom=Math.min(restBottom,mesh.geometry.boundingBox.min.y);}const mouthParts=m.name==='Monster'?meshes.slice(1,13).map((mesh,i)=>{const rest=mesh.geometry.attributes.position.array,source=dec(m.meshes[i+1].v,Float32Array),delta=new Float32Array(rest.length);for(let j=0;j<rest.length;j+=3){const [x,y,z]=source.subarray(j,j+3),q=monsterPoint([x,y+(y+.385)*.18,z]);for(let k=0;k<3;k++)delta[j+k]=q[k]-rest[j+k];}mesh.geometry.morphTargetsRelative=true;mesh.geometry.morphAttributes.position=[new T.BufferAttribute(delta,3)];mesh.updateMorphTargets();return {mesh};}):[];const restBounds=new T.Box3();let footprint=0;for(const mesh of meshes){if(!mesh.visible)continue;restBounds.union(mesh.geometry.boundingBox);const p=mesh.geometry.attributes.position;for(let j=0;j<p.count;j++)footprint=Math.max(footprint,Math.hypot(p.getX(j),p.getZ(j)));}actors.push({m,root,bones,helper,segments,meshes,eyes,mouthParts,restBottom,restBounds,footprint,visualScale:1});$('focus').add(new Option(m.name,actors.length-1));}
let world=makeCollective(2026);for(let i=0;i<actors.length;i++){const a=actors[i],q=world.agents[i];a.visualScale=Math.min(a.m.name==='Orange figure'?.49:.84,q.r*.93/Math.max(.1,a.footprint));a.root.scale.setScalar(a.visualScale);a.root.position.set(q.x,i===3?1.55:-a.restBottom*a.visualScale,q.z);a.root.updateMatrixWorld(true);}const groundRay=new T.Raycaster(),groundPlane=new T.Plane(new T.Vector3(0,1,0),0);let selected=-1,simAccumulator=0,uiClock=0;
const palette={grass:0xb3ad97,earth:0x665052,stone:0xd9c5aa,leaf:0x365f59,water:0x77a9ad};
const env=new T.Group();scene.add(env);const material=(color,roughness=.85)=>new T.MeshStandardMaterial({color,roughness,bumpMap:clayTexture,bumpScale:.012});
function shape(g,m,x,y,z,sx=1,sy=1,sz=1,parent=env){const o=new T.Mesh(g,m);o.position.set(x,y,z);o.scale.set(sx,sy,sz);o.castShadow=o.receiveShadow=true;parent.add(o);return o;}
// Exact static transforms, materials and shadow flags; dynamic objects remain individual meshes.
const staticMeshes=[];
function staticShape(...args){const mesh=shape(...args);staticMeshes.push(mesh);return mesh;}
function batchStatic(){
 const groups=new Map();let sourceMeshes=0,batchCount=0;
 for(const mesh of staticMeshes){
  if(mesh.children.length||mesh.material.transparent||!mesh.parent||mesh.matrixAutoUpdate===false)continue;
  const id=[mesh.parent.uuid,mesh.geometry.uuid,mesh.material.uuid,mesh.castShadow,mesh.receiveShadow,mesh.renderOrder,mesh.layers.mask].join('|');
  if(!groups.has(id))groups.set(id,[]);groups.get(id).push(mesh);
 }
 for(const group of groups.values()){
  if(group.length<2)continue;const first=group[0],parent=first.parent;
  const batch=new T.InstancedMesh(first.geometry,first.material,group.length);batch.name='Static ceramic batch';batch.castShadow=first.castShadow;batch.receiveShadow=first.receiveShadow;batch.renderOrder=first.renderOrder;batch.layers.mask=first.layers.mask;
  group.forEach((mesh,i)=>{mesh.updateMatrix();batch.setMatrixAt(i,mesh.matrix)});batch.instanceMatrix.needsUpdate=true;batch.computeBoundingSphere();batch.computeBoundingBox();
  parent.add(batch);for(const mesh of group)parent.remove(mesh);sourceMeshes+=group.length;batchCount++;
 }
 staticMeshes.length=0;return {sourceMeshes,batchCount,removedDrawObjects:sourceMeshes-batchCount};
}
const round=new T.SphereGeometry(1,28,20),grass=material(palette.grass),stone=material(palette.stone),earth=material(palette.earth),leaf=material(palette.leaf),bark=material(0x89634d);
scene.background.set(0x273b4b);scene.fog=new T.Fog(0x273b4b,26,75);floor.material.color.set(0x273b4b);
// Ceramic coast: closed, hand-built slab, not a machined circular pedestal.
// Its playable surface stays at y=0; the entire physical domain fits inside it.
function coastRadius(a){return 8.73+.22*Math.cos(3*a+.7)+.13*Math.sin(5*a-.9)+.07*Math.cos(2*a+1.4);}
function coastGeometry(){
 const count=192,profile=[[.23,0],[.49,0],[.72,0],[.88,0],[.95,0],[.982,0],[1,-.035],[1.009,-.11],[1.008,-.20],[1.001,-.32],[.988,-.43],[.964,-.52],[.75,-.52],[.35,-.52]],positions=[],colors=[],uv=[],idx=[];
 const sand=new T.Color(0xd5bb93),ochre=new T.Color(0xc5a278),clay=new T.Color(0x85534a),glazed=new T.Color(0x416f70),light=new T.Color(0xe3c4a0);
 const shades=[sand,sand,sand,ochre,ochre,light,light,glazed,glazed,clay,clay,clay,clay,clay];
 const put=(x,y,z,c)=>{positions.push(x,y,z);colors.push(c.r,c.g,c.b);uv.push(x*.13+.5,z*.13+.5)};
 put(0,0,0,sand);
 for(let r=0;r<profile.length;r++)for(let j=0;j<count;j++){
  const a=j/count*Math.PI*2,[scale,height]=profile[r],radius=coastRadius(a)*scale;
  const wobble=r>=6&&r<=10?(.021*Math.sin(7*a+r*.8)+.012*Math.sin(13*a-r*.45)):0;
  const c=shades[r].clone();if(r<=4){const s=.5+.5*Math.sin(a*2+scale*4)*Math.cos(a*3-scale*2);c.lerp(sand,.26*s);}else if(r>=6&&r<=10)c.lerp(light,.04+.055*Math.sin(a*12+r));
  c.multiplyScalar(1+.022*Math.sin(a*21+r*1.3));put(radius*Math.cos(a),height+wobble,radius*Math.sin(a),c);
 }
 const at=(r,j)=>1+r*count+(j%count);
 for(let j=0;j<count;j++)idx.push(0,at(0,j+1),at(0,j));
 for(let r=0;r<profile.length-1;r++)for(let j=0;j<count;j++){const a=at(r,j),b=at(r,j+1),c=at(r+1,j),d=at(r+1,j+1);idx.push(a,b,c,b,d,c);}
 const bottom=positions.length/3;put(0,-.52,0,clay);for(let j=0;j<count;j++)idx.push(at(profile.length-1,j),at(profile.length-1,j+1),bottom);
 const g=new T.BufferGeometry();g.setAttribute('position',new T.Float32BufferAttribute(positions,3));g.setAttribute('color',new T.Float32BufferAttribute(colors,3));g.setAttribute('uv',new T.Float32BufferAttribute(uv,2));g.setIndex(idx);g.computeVertexNormals();g.computeBoundingBox();return g;
}
function coastPoint(x,z,margin){const a=Math.atan2(z,x),d=Math.hypot(x,z),r=Math.min(d,coastRadius(a)-margin);return [r*Math.cos(a),r*Math.sin(a)];}
// End ceramic coast.
const coastMat=material(0xffffff,.72);coastMat.vertexColors=true;shape(coastGeometry(),coastMat,0,0,0);
const listeningSites=[[-6.65,-1.35,0xa06e58,0x214d55,1.04],[6.35,-3.85,0xd7bc91,0x284f66,1.12],[6.55,2.1,0x728d84,0x754e69,.84]];
// A low, tactile miniature landscape. All tall objects stay outside the roaming area.
for(let i=0;i<15;i++){const a=i*2*Math.PI/15+.12,rr=7.3+random()*.55,x=Math.cos(a)*rr,z=Math.sin(a)*rr;if(z>4.5||listeningSites.some(([u,v])=>Math.hypot(x-u,z-v)<1.7))continue;const h=.8+random()*1.4;shape(new T.CylinderGeometry(.09,.16,h,12),bark,x,h/2,z);for(let j=0;j<3;j++)staticShape(round,leaf,x+(j-1)*.28,h+.25+j*.12,z,.55+random()*.25,.65+random()*.35,.52);}
for(let i=0;i<44;i++){let a=random()*Math.PI*2,r=6.5+random()*1.35;staticShape(round,stone,Math.cos(a)*r,.08,Math.sin(a)*r,.13+random()*.24,.08+random()*.14,.13+random()*.2);}
// Rest station, music station, and two curiosity objects.
const bench=shape(new T.BoxGeometry(1,1,1),bark,-5,.28,3,1.35,.17,.48);for(let x of [-5.48,-4.52])shape(new T.BoxGeometry(1,1,1),stone,x,.12,3,.16,.24,.36);
const bells=[];for(let i=0;i<5;i++){let x=(i-2)*.25;const b=shape(new T.CylinderGeometry(.095,.14,.32+i*.055,24),material([0xe2a25e,0xd6bc75,0x9ba9c7,0xc78a9f,0x8cae94][i],.38),x,.36,4.5);bells.push(b);}shape(new T.BoxGeometry(1.6,.12,.48),bark,0,.06,4.5);
const curiosity=[];for(const [x,z,c] of [[4.9,-1.5,0xc7a2bc],[-.6,-4.9,0xe7b86d]]){shape(new T.CylinderGeometry(.43,.55,.16,32),stone,x,.08,z);const o=shape(new T.TorusKnotGeometry(.25,.075,80,12),material(c,.5),x,.58,z);curiosity.push(o);}
const ballMesh=shape(round,material(0xd96852,.55),0,.25,1.5,.25,.25,.25);const stripe=shape(new T.TorusGeometry(.249,.012,10,40),material(0xffe4ac),0,0,0,1,1,1,ballMesh);stripe.scale.setScalar(4); // child coordinates compensate for parent scale
// Additional stations: food bowl and water basin, with sculptural details.
const ceramic=material(0x8da7bc,.38),water=material(0x6ba9bc,.2),fruit=material(0xe0a052,.75);
for(const [x,z,m] of [[-4.6,-3.7,ceramic],[1.9,-4.5,stone]]){shape(new T.CylinderGeometry(.52,.36,.16,48),m,x,.08,z);shape(new T.TorusGeometry(.47,.065,12,48),m,x,.18,z).rotation.x=Math.PI/2;}
shape(new T.CylinderGeometry(.43,.43,.025,48),water,1.9,.17,-4.5);
for(let i=0;i<7;i++){let a=i*2.4;staticShape(round,fruit,-4.6+.25*Math.cos(a),.23,-3.7+.25*Math.sin(a),.12,.1,.12);}
// Peripheral sculptural arches and low planted beds.
const archMat=material(0xd9c0a2,.74),petalMat=material(0xd3a0a6,.82);
for(const [x,z] of [[-5.8,-5.2],[5.8,-5.2]]){const arch=shape(new T.TorusGeometry(.92,.14,16,48,Math.PI),archMat,x,.75,z);for(const side of [-1,1])shape(new T.CylinderGeometry(.14,.19,.75,16),archMat,x+side*.92,.375,z);}
for(let i=0;i<24;i++){const a=i*2.399963,r=6.6+.4*random(),x=Math.cos(a)*r,z=Math.sin(a)*r;staticShape(round,leaf,x,.09,z,.23,.12,.19);for(let j=0;j<3;j++)staticShape(round,petalMat,x+.12*Math.cos(j*2.1),.2,z+.12*Math.sin(j*2.1),.085,.075,.085);}
// Lantern atlas: terraced peripheral landscape and a shallow reflecting pool.
const atlasMat=material(0x9bada0,.83),bankMat=material(0xb2a58e,.85),poolMat=new T.MeshStandardMaterial({color:0x527e91,roughness:.19,metalness:.25});
const pool=shape(new T.CylinderGeometry(1.05,1.05,.035,64),poolMat,0,.055,-6.5,1,1,.62);
const poolRim=shape(new T.TorusGeometry(1.08,.09,12,64),bankMat,0,.07,-6.5,1,.62,1);poolRim.rotation.x=-Math.PI/2;
const ripples=[];for(let i=0;i<4;i++){const m=new T.MeshBasicMaterial({color:0xc4e1dc,transparent:true,opacity:.24,depthWrite:false});const r=shape(new T.TorusGeometry(.4,.008,6,48),m,0,.08,-6.5);r.rotation.x=-Math.PI/2;ripples.push(r);}
for(let side of [-1,1]){for(let j=0;j<5;j++){const [x,z]=coastPoint(side*(6.8+j*.23),-5.9+j*2.4,1.0);staticShape(round,atlasMat,x,.17,z,.65,.35,.85);for(let k=0;k<3;k++){const h=.35+random()*.55;const reed=shape(new T.CylinderGeometry(.025,.045,h,8),leaf,x+(random()-.5)*.5,.25+h/2,z+(random()-.5)*.6);reed.rotation.z=(random()-.5)*.4;}}}
const fireflies=new T.Group();scene.add(fireflies);const fireMat=new T.MeshBasicMaterial({color:0xffdf9a,transparent:true,opacity:.8});for(let i=0;i<32;i++){const f=shape(round,fireMat,0,0,0,.025,.025,.025,fireflies);f.userData.phase=random()*6.283;f.userData.radius=5.8+random()*1.2;}
function atlasFrame(t){ripples.forEach((r,i)=>{const q=(t*.3+i*.25)%1;r.scale.set(.3+q*2.2,.2+q*1.4,1);r.material.opacity=.28*(1-q)});fireflies.children.forEach((f,i)=>{const a=f.userData.phase+t*.12;f.position.set(Math.cos(a)*f.userData.radius,.65+.5*Math.sin(t*.8+i),Math.sin(a)*f.userData.radius)});}

// The island is a ceramic object, with incised paths and a suspended musical sculpture.
const glaze=material(0x517c80,.32),brass=material(0xcda66a,.38),ink=material(0x536b6c,.9);
// The coloured slip and glazed layers now belong to the closed coast mesh.
for(const [x,z] of [[-5,3],[0,4.5],[4.9,-1.5],[-.6,-4.9],[-4.6,-3.7],[1.9,-4.5]]){const points=[];for(let j=0;j<=20;j++){let u=j/20;points.push(new T.Vector3(x*u+.22*Math.sin(u*Math.PI)*z,.008,z*u-.15*Math.sin(u*Math.PI)*x));}const path=new T.CatmullRomCurve3(points);shape(new T.TubeGeometry(path,40,.018,6,false),ink,0,0,0);}
const mobile=new T.Group();mobile.position.set(0,3.8,-6.5);env.add(mobile);
const mast=shape(new T.CylinderGeometry(.055,.11,3.8,16),brass,0,1.9,-6.5);
const beam=shape(new T.CylinderGeometry(.035,.035,2.6,12),brass,0,0,0,1,1,1,mobile);beam.rotation.z=Math.PI/2;
const pendants=[];for(let i=0;i<5;i++){const x=(i-2)*.48,h=.35+(i%3)*.23;const g=new T.Group();g.position.x=x;mobile.add(g);shape(new T.CylinderGeometry(.009,.009,h,8),brass,0,-h/2,0,1,1,1,g);const m=material([0xe2a45f,0x9b6baf,0x82a884,0xd8a3a0,0xe9d3ac][i],.34);shape(new T.TorusGeometry(.13,.045,12,32),m,0,-h,0,1,1,1,g);pendants.push(g);}
const stars=new T.Group();scene.add(stars);const starGeo=new T.SphereGeometry(.035,8,6),starMat=new T.MeshBasicMaterial({color:0xd3d8c7});for(let i=0;i<90;i++){const a=random()*6.283,r=20+random()*18;staticShape(starGeo,starMat,Math.cos(a)*r,4+random()*18,Math.sin(a)*r,1,1,1,stars);}
function sculptureFrame(t){mobile.rotation.y=.18*Math.sin(t*.3);pendants.forEach((p,i)=>p.rotation.z=.12*Math.sin(t*1.6+i*.7));}


// Listening vessels: hollow, asymmetrically curved ceramic bodies responding to
// actual resonator events. They are scenery, not quest markers or reward meters.
function vesselGeometry(T,variant){
 const points=[[.28,0],[.34,.06],[.39,.18],[.37,.31],[.29,.49],[.25,.68],[.29,.91],[.39,1.12],[.54,1.34],[.69,1.51],[.73,1.60],[.72,1.66],[.66,1.68],[.62,1.63],[.60,1.52],[.46,1.34],[.33,1.11],[.23,.88],[.16,.64],[.18,.45],[.18,.23],[.10,.16],[.015,.16]];
 const g=new T.LatheGeometry(points.map(([r,y])=>new T.Vector2(r,y)),48);
 const pos=g.getAttribute('position'),colors=new Float32Array(pos.count*3);
 const outside=new T.Color(variant[2]),inside=new T.Color(variant[3]),lip=new T.Color(0xd5a870);
 for(let i=0;i<pos.count;i++){
  const k=i%points.length,y=pos.getY(i),x=pos.getX(i),z=pos.getZ(i),theta=Math.atan2(x,z),u=y/1.68;
  const wobble=1+.035*Math.sin(theta*3+variant[0])+.018*Math.sin(theta*5+u*4);
  pos.setXYZ(i,x*wobble+.29*u*u,y+.045*u*u*Math.sin(theta*2+variant[1]),z*wobble+.11*u*u);
  const col=(k>=10&&k<=13?lip:k>=14?inside:outside).clone().multiplyScalar(.92+.08*Math.sin(theta*3+u*2)**2);
  colors.set([col.r,col.g,col.b],i*3);
 }
 pos.needsUpdate=true;g.setAttribute('color',new T.BufferAttribute(colors,3));g.computeVertexNormals();g.computeBoundingBox();g.computeBoundingSphere();return g;
}
function listeningResponse(hits,time,x,z){
 let energy=0;const serials=[];
 for(const h of hits){
  const distance=Math.hypot(h.x-x,h.z-z),age=time-h.time-(.08+distance*.047);
  if(age<0||age>1.7)continue;
  const e=h.energy*Math.exp(-age*2.3)/(1+distance*.17);
  if(e>.012){energy+=e;serials.push(h.serial);}
 }
 return {energy:Math.min(1,energy),serials};
}
const listeningVessels=listeningSites.map((site,i)=>{
 const [x,z,c,inside,scale]=site,root=new T.Group();root.position.set(x,0,z);env.add(root);
 const base=shape(new T.CylinderGeometry(.52,.62,.18,48),material(c,.7),0,.09,0,1,1,1,root);
 const body=new T.Group();body.position.y=.18;body.rotation.y=Math.atan2(-x,-z);root.add(body);
 const tilt=new T.Group();tilt.rotation.z=-.25;body.add(tilt);tilt.scale.setScalar(scale);
 const shellMat=new T.MeshStandardMaterial({vertexColors:true,roughness:.38,metalness:.035,bumpMap:clayTexture,bumpScale:.012,side:T.DoubleSide});
 const shell=shape(vesselGeometry(T,site),shellMat,0,0,0,1,1,1,tilt);shell.name='Listening vessel '+i;
 const heartMat=new T.MeshStandardMaterial({color:0xe4bd78,emissive:0xffb76a,emissiveIntensity:.06,roughness:.35});
 const heart=shape(new T.SphereGeometry(.16,24,16),heartMat,.29,1.49,.11,1,1,1,tilt);heart.castShadow=false;
 const ringMat=new T.MeshBasicMaterial({color:0xffd19a,transparent:true,opacity:0,depthWrite:false});
 const ring=shape(new T.TorusGeometry(.58,.017,8,48),ringMat,.29,1.69,.11,1,1,1,tilt);ring.rotation.x=-Math.PI/2;ring.castShadow=ring.receiveShadow=false;
 return {x,z,body,tilt,heart,heartMat,ring,ringMat,response:{energy:0,serials:[]}};
});
function listeningFrame(){
 for(const v of listeningVessels){
  const response=listeningResponse(world.strikes,world.time,v.x,v.z),e=response.energy;
  v.response=response;v.heartMat.emissiveIntensity=.06+2.5*e;v.heart.scale.setScalar(1+.5*e);
  v.ring.visible=e>.015;v.ringMat.opacity=.66*Math.min(1,e*2.5);v.ring.scale.setScalar(1+.65*e);
  v.tilt.rotation.z=-.25+.09*e*Math.sin(world.time*16);
 }
}
// End listening vessels.

const pavilion=new T.Group();pavilion.position.set(-5.7,0,-5.6);pavilion.rotation.y=.38;env.add(pavilion);
const ivory=material(0xe6d6b9,.48),oxide=material(0x365b64,.42),goldLeaf=material(0xcfa969,.3);
shape(new T.CylinderGeometry(.91,1.05,.15,48),oxide,0,.075,0,1,1,1,pavilion);
for(let i=0;i<6;i++){const a=i*Math.PI/3;const x=.68*Math.cos(a),z=.68*Math.sin(a);shape(new T.CylinderGeometry(.065,.09,1.25,16),ivory,x,.78,z,1,1,1,pavilion);shape(round,goldLeaf,x,1.43,z,.10,.08,.10,pavilion);}
const roof=shape(new T.ConeGeometry(1.03,.62,48),oxide,0,1.75,0,1,1,1,pavilion);shape(round,goldLeaf,0,2.1,0,.11,.16,.11,pavilion);
const tileGeo=new T.CylinderGeometry(.15,.15,.022,6);for(let i=0;i<72;i++){const a=i*2.399963,r=1.35+.105*Math.sqrt(i);const tile=staticShape(tileGeo,i%5===0?goldLeaf:i%3===0?ivory:oxide,Math.cos(a)*r,.014,Math.sin(a)*r);tile.rotation.y=a;tile.castShadow=false;}
const horizon=new T.Group();scene.add(horizon);const haloMat=new T.MeshBasicMaterial({color:0x98b4b8,transparent:true,opacity:.12,depthWrite:false});for(let i=0;i<3;i++){const o=shape(new T.TorusGeometry(10.2+i*.65,.012,6,128),haloMat,0,-.62-i*.09,0,1,1,1,horizon);o.rotation.x=-Math.PI/2;o.castShadow=false;o.receiveShadow=false;}
const staticBatch=batchStatic();
const rainCount=350,rainPos=new Float32Array(rainCount*6);for(let i=0;i<rainCount;i++){rainPos[i*6]=(random()-.5)*16;rainPos[i*6+1]=random()*7;rainPos[i*6+2]=(random()-.5)*16;}
const rainGeo=new T.BufferGeometry();rainGeo.setAttribute('position',new T.BufferAttribute(rainPos,3));const rain=new T.LineSegments(rainGeo,new T.LineBasicMaterial({color:0xc7d7e9,transparent:true,opacity:.45}));rain.frustumCulled=false;rain.visible=false;scene.add(rain);
function weatherFrame(dt){rain.visible=world.weather==='rain';if(!rain.visible)return;for(let i=0;i<rainCount;i++){let k=i*6;rainPos[k+1]-=dt*5;if(rainPos[k+1]<0)rainPos[k+1]+=7;rainPos[k+3]=rainPos[k]+.035;rainPos[k+4]=rainPos[k+1]+.18;rainPos[k+5]=rainPos[k+2];}rainGeo.attributes.position.needsUpdate=true;}
$('festivalCall').onclick=()=>world.call(0,2.8);$('inspectToggle').onclick=()=>{$('panel').hidden=!$('panel').hidden};
// A small commons with a mosaic, lanterns, and a kinetic canopy.
const tileMat=[0xc5b08c,0xd9c5a4,0xaebc9d,0xc6a3a0].map(c=>material(c));
for(let ring=0;ring<3;ring++){let count=12+ring*8,r=.6+ring*.48;for(let j=0;j<count;j++){let a=j*Math.PI*2/count;let o=shape(new T.BoxGeometry(.22,.025,.16),tileMat[(j+ring)%4],Math.cos(a)*r,.012,2.8+Math.sin(a)*r);o.rotation.y=-a;}}
const lanterns=[];for(const x of [-6.5,6.5])for(const z of [-4.5,3.7]){shape(new T.CylinderGeometry(.045,.065,1.4,12),bark,x,.7,z);let m=new T.MeshStandardMaterial({color:0xffd69a,emissive:0xffb75a,emissiveIntensity:.1,roughness:.45});shape(round,m,x,1.48,z,.19,.24,.19);lanterns.push(m);}
const festivalRing=shape(new T.TorusGeometry(1.7,.025,8,80),new T.MeshBasicMaterial({color:0xffd08a,transparent:true,opacity:.6}),0,.035,2.8);festivalRing.rotation.x=-Math.PI/2;festivalRing.visible=false;
const marker=shape(new T.TorusGeometry(.45,.035,10,48),new T.MeshBasicMaterial({color:0xffe9a0}),0,.035,0);marker.rotation.x=-Math.PI/2;marker.visible=false;
// The resonators are individual ceramic objects, not UI buttons. Their sounding rings
// belong to the same scene and respond to both simulated impacts and the viewer's touch.
const resonatorGroup=new T.Group();scene.add(resonatorGroup);
const resonatorMeshes=world.pieces.map(p=>{
 const root=new T.Group();resonatorGroup.add(root);root.userData.piece=p.id;
 const clay=material(p.color,.39),dark=material(0x59494a,.53),glaze=material(0xe6cfa3,.3),r=p.r;
 const g=[new T.TorusGeometry(r*.69,r*.31,18,40),new T.SphereGeometry(r,24,18),new T.CapsuleGeometry(r*.65,r*.62,10,20),new T.IcosahedronGeometry(r,1),new T.TorusKnotGeometry(r*.55,r*.21,64,12)][p.id];
 const body=shape(g,clay,0,0,0,1,1,1,root);if(p.id===1)body.scale.set(1,.78,1);
 if(p.id===1||p.id===2){const band=shape(new T.TorusGeometry(r*.7,.018,8,32),glaze,0,0,0,1,1,1,root);band.rotation.x=Math.PI/2;}
 if(p.id===3)shape(new T.SphereGeometry(r*.22,12,8),dark,0,r*.65,0,1,.4,1,root);
 const pulse=shape(new T.TorusGeometry(1,.012,6,48),new T.MeshBasicMaterial({color:p.color,transparent:true,opacity:0,depthWrite:false}),p.x,.025,p.z,1,1,1,env);pulse.rotation.x=-Math.PI/2;pulse.castShadow=pulse.receiveShadow=false;pulse.visible=false;
 return {root,pulse};
});
const selectionRing=shape(new T.TorusGeometry(1,.018,6,64),new T.MeshBasicMaterial({color:0xffdc9c,transparent:true,opacity:.8,depthWrite:false}),0,.023,0);selectionRing.rotation.x=-Math.PI/2;selectionRing.castShadow=selectionRing.receiveShadow=false;selectionRing.visible=false;
let lastStrikeSerial=0;
// An audible connection leaves a brief, low luminous string between the ceramic objects.
const echoPos=new Float32Array(48*8*6),echoColor=new Float32Array(echoPos.length),echoGeo=new T.BufferGeometry();
echoGeo.setAttribute('position',new T.BufferAttribute(echoPos,3));echoGeo.setAttribute('color',new T.BufferAttribute(echoColor,3));
const echoLines=new T.LineSegments(echoGeo,new T.LineBasicMaterial({vertexColors:true,transparent:true,opacity:.7,depthWrite:false}));
echoLines.frustumCulled=false;scene.add(echoLines);
function echoFrame(){
 let k=0;
 for(const hit of world.strikes){
  const age=world.time-hit.time;if(!hit.source||age<0||age>1.2)continue;
  const a=hit.source,b=hit,fade=(1-age/1.2)*Math.min(1,hit.energy*2.8),color=new T.Color(world.pieces[hit.piece].color).multiplyScalar(fade);
  const point=u=>[T.MathUtils.lerp(a.x,b.x,u),T.MathUtils.lerp(a.y,b.y,u)+.15*Math.sin(Math.PI*u)*(1+.2*Math.sin(age*22-u*12)),T.MathUtils.lerp(a.z,b.z,u)];
  for(let j=0;j<8;j++){echoPos.set(point(j/8),k);echoColor.set([color.r,color.g,color.b],k);k+=3;echoPos.set(point((j+1)/8),k);echoColor.set([color.r,color.g,color.b],k);k+=3;}
 }
 echoGeo.setDrawRange(0,k/3);echoGeo.attributes.position.needsUpdate=true;echoGeo.attributes.color.needsUpdate=true;
}
// Acoustic fossils: small glazed clay tablets retain the direction and pitches
// of real echoes. Touch a tablet to hear the remembered interval in its place.
const fossilGroup=new T.Group(),fossilMeshes=new Map();scene.add(fossilGroup);
const fossilLens=new T.CylinderGeometry(1,1,.11,24),fossilNode=new T.SphereGeometry(1,12,8),fossilEtch=new T.TorusGeometry(1,.055,6,28);
let fossilWorld=world,lastVoiceSerial=0;
const replyHalo=new T.Mesh(fossilEtch,new T.MeshBasicMaterial({color:0xf8d497,transparent:true,opacity:0,depthWrite:false}));replyHalo.rotation.x=-Math.PI/2;replyHalo.visible=false;scene.add(replyHalo);
function removeFossil(id){const m=fossilMeshes.get(id);m.root.traverse(o=>{if(o.isMesh)o.material.dispose()});fossilGroup.remove(m.root);fossilMeshes.delete(id)}
function fossilFrame(){
 if(fossilWorld!==world){for(const id of [...fossilMeshes.keys()])removeFossil(id);fossilWorld=world;lastVoiceSerial=world.voices.at(-1)?.serial??0;}
 const live=new Set(world.fossils.map(f=>f.id));for(const id of [...fossilMeshes.keys()])if(!live.has(id))removeFossil(id);
 for(const f of world.fossils){
  let m=fossilMeshes.get(f.id);if(!m){const root=new T.Group();root.userData.fossil=f.id;root.position.set(f.x,.08,f.z);root.rotation.y=Math.atan2(f.b.x-f.a.x,f.b.z-f.a.z);fossilGroup.add(root);
   const surface=material(0x586f70,.52),body=shape(fossilLens,surface,0,0,0,.24,1,.45,root);body.castShadow=false;
   const etch=shape(fossilEtch,material(0xd8c4a2,.64),0,.063,0,.18,.36,.18,root);etch.rotation.x=-Math.PI/2;etch.castShadow=false;
   for(let i=0;i<2;i++){const n=shape(fossilNode,material(world.pieces.find(p=>p.tone===f.tones[i]).color,.32),0,.066,i?.24:-.24,.095,.048,.095,root);n.castShadow=false;}
   m={root,surface};fossilMeshes.set(f.id,m);
  }
  const age=world.time-f.lastPlayed,glow=age>=0&&age<1?Math.exp(-age*4):0;m.surface.emissive.setHex(0xe6a75a);m.surface.emissiveIntensity=glow*1.2;m.root.scale.setScalar(1+.08*Math.log2(f.visits));
 }
 const reply=world.listeningMemory.responses.at(-1),age=reply?world.time-reply.time:2,listener=reply&&world.agents[reply.listener];replyHalo.visible=!!listener&&age>=0&&age<1.2;if(replyHalo.visible){replyHalo.position.set(listener.x,.035,listener.z);replyHalo.scale.setScalar(listener.r+.14+age*.75);replyHalo.material.opacity=.85*(1-age/1.2);}
 for(const hit of world.voices){if(hit.serial<=lastVoiceSerial)continue;lastVoiceSerial=hit.serial;resonantNote(hit);}
}
function resonatorFrame(){
 echoFrame();listeningFrame();fossilFrame();
 for(const p of world.pieces){const {root,pulse}=resonatorMeshes[p.id];root.position.set(p.x,p.y,p.z);root.rotation.set(p.angle*.32,p.angle,p.angle*.57);const age=world.time-p.lastStrike;pulse.visible=age>=0&&age<1.1;pulse.position.set(p.x,.028,p.z);pulse.scale.setScalar(p.r+.9*Math.max(0,age));pulse.material.opacity=Math.max(0,.7*(1-age/1.1));}
 for(const hit of world.strikes){if(hit.serial<=lastStrikeSerial)continue;lastStrikeSerial=hit.serial;resonantNote(hit);}
 const i=world.manual.index,a=world.agents[i];selectionRing.visible=!!a;if(a){selectionRing.position.set(a.x,.024,a.z);selectionRing.scale.setScalar(a.r+.08);}
 const held=world.pieces.find(p=>p.holder===i&&i>=0),near=a&&a.speed&&world.pieces.filter(p=>p.holder<0&&p.y<1.5&&Math.hypot(p.x-a.x,p.z-a.z)<a.r+.8).sort((p,q)=>Math.hypot(p.x-a.x,p.z-a.z)-Math.hypot(q.x-a.x,q.z-a.z)||p.id-q.id)[0];
 $('grip').textContent=held?'Put down':near?'Pick up':'Move nearer';$('grip').disabled=i===5||(!held&&!near);$('grip').title=near?'Pick up the highlighted resonator':held?'Put the resonator down':'Approach a ceramic resonator';$('toss').disabled=!held;
 for(const p of world.pieces){const m=resonatorMeshes[p.id].root;m.traverse(o=>{if(o.isMesh&&o.material.emissive){o.material.emissive.setHex(p===near?0x9b6425:0);o.material.emissiveIntensity=p===near?.16:0;}});}

}
let audio=null,lastNote=-10;function note(i){if(!$('sound').checked)return;try{audio ||= new (window.AudioContext||window.webkitAudioContext)();if(audio.state!=='running')return;let o=audio.createOscillator(),g=audio.createGain();o.type='sine';o.frequency.value=[261.63,329.63,392,440,523.25][i%5];g.gain.setValueAtTime(.07,audio.currentTime);g.gain.exponentialRampToValueAtTime(.001,audio.currentTime+.5);o.connect(g).connect(audio.destination);o.start();o.stop(audio.currentTime+.52)}catch(e){$('sound').checked=false;}}
function resonantNote(hit){if(!$('sound').checked||!audio||audio.state!=='running')return;const at=audio.currentTime,base=[196,246.94,293.66,369.99,440][hit.tone],v=new T.Vector3(hit.x,hit.y,hit.z).sub(camera.position),right=new T.Vector3().setFromMatrixColumn(camera.matrixWorld,0),pan=Math.max(-1,Math.min(1,v.dot(right)/8)),gain=.095*hit.energy/(1+.028*v.length());const mix=audio.createGain(),stereo=audio.createStereoPanner();stereo.pan.value=pan;mix.connect(stereo).connect(audio.destination);let remain=4;for(const [k,ratio] of [1,1.995,2.76,4.08].entries()){const osc=audio.createOscillator(),env=audio.createGain(),decay=[.8,.49,.28,.17][k];osc.type='sine';osc.frequency.value=base*ratio;env.gain.setValueAtTime(.0001,at);env.gain.exponentialRampToValueAtTime(Math.max(.0002,gain/[1,3,5,9][k]),at+.008);env.gain.exponentialRampToValueAtTime(.0001,at+decay);osc.connect(env).connect(mix);osc.start(at);osc.stop(at+decay+.02);osc.onended=()=>{osc.disconnect();env.disconnect();if(--remain===0){mix.disconnect();stereo.disconnect();}}}}
$('sound').onchange=()=>{if($('sound').checked){try{audio ||= new (window.AudioContext||window.webkitAudioContext)();audio.resume().catch(()=>{$('sound').checked=false})}catch(e){$('sound').checked=false}}};
// The unmarked flower is also an instrument: ten deliberately uneven petals
// are independent tactile voices. No predetermined melody or puzzle solution.
const flowerInstrument=actors.find(a=>a.m.name==='Flower');
const flowerPetalMeshes=flowerInstrument.meshes.filter(m=>/^Drawn petal \d+$/.test(m.name));
const petalPitches=[0,2,4,7,9,12,14,16,19,21];
const petalStrikes=Array(10).fill(-100);
let petalTouches=0,lastPetal=-1,petalLastInvitation=-100;
function pluckFlowerPetal(index){
 if(!Number.isInteger(index)||index<0||index>=10)return false;
 const time=world.time;
 petalStrikes[index]=time;
 petalTouches++;lastPetal=index;
 // A nearby inhabitant may come to listen, but playing never forces one.
 if(world.manual.index<0&&time-petalLastInvitation>2.8){
  const a=world.agents[5];world.call(a.x,a.z);petalLastInvitation=time;
 }
 if($('sound').checked){
  try{
   audio ||=new (window.AudioContext||window.webkitAudioContext)();
   if(audio.state==='running'){
    const f=220*Math.pow(2,petalPitches[index]/12),at=audio.currentTime;
    const osc=audio.createOscillator(),overtone=audio.createOscillator(),env=audio.createGain();
    const filter=audio.createBiquadFilter();filter.type='lowpass';filter.frequency.value=1800;
    const stereo=audio.createStereoPanner();
    stereo.pan.value=Math.max(-1,Math.min(1,(index-4.5)/5));
    osc.type='triangle';osc.frequency.value=f;
    overtone.type='sine';overtone.frequency.value=2*f;
    const mix=audio.createGain();mix.gain.value=.7;
    env.gain.setValueAtTime(.0001,at);
    env.gain.exponentialRampToValueAtTime(.11,at+.014);
    env.gain.exponentialRampToValueAtTime(.0001,at+.86);
    osc.connect(env);overtone.connect(mix).connect(env);env.connect(filter).connect(stereo).connect(audio.destination);
    osc.start(at);overtone.start(at);osc.stop(at+.88);overtone.stop(at+.88);
    osc.onended=()=>{osc.disconnect();overtone.disconnect();mix.disconnect();env.disconnect();filter.disconnect();stereo.disconnect();};
   }
  }catch(e){console.warn('Flower instrument sound',e.message);}
 }
 return true;
}
function bloomInstrumentFrame(time){
 for(let i=0;i<flowerPetalMeshes.length;i++){
  const age=Math.max(0,time-petalStrikes[i]),energy=Math.exp(-3.2*age);
  flowerPetalMeshes[i].material.emissive.setHex(0x3d3719);
  flowerPetalMeshes[i].material.emissiveIntensity=energy*.32;
 }
}
Object.defineProperty(window,'clayFlowerProbe',{value:Object.freeze({
 read:()=>({touches:petalTouches,lastPetal,petals:flowerPetalMeshes.length,active:petalStrikes.map(t=>Math.max(0,Math.exp(-3.2*Math.max(0,world.time-t))))}),
 targets:()=>flowerPetals.map(([deg,length])=>{
  const theta=deg*Math.PI/180,p=new T.Vector3(flowerCentre[0]+Math.cos(theta)*length*.72,flowerCentre[1]+Math.sin(theta)*length*.72,flowerCentre[2]+.04);
  flowerInstrument.root.localToWorld(p);p.project(camera);
  const r=renderer.domElement.getBoundingClientRect();
  return {x:r.x+(p.x+1)*r.width/2,y:r.y+(1-p.y)*r.height/2,inside:p.z>-1&&p.z<1};
 })
})});
window.addEventListener('keydown',e=>{
 if(e.repeat||e.altKey||e.ctrlKey||e.metaKey||/^(INPUT|TEXTAREA|SELECT|BUTTON)$/.test(e.target?.tagName))return;
 if(+$('focus').value!==5)return;
 if(!/^Digit[0-9]$/.test(e.code))return;
 const digit=+e.code.slice(5);if(pluckFlowerPetal(digit===0?9:digit-1))e.preventDefault();
});

let down=null;
// The inhabitants leave faint, species-specific marks rather than generic
// walking-game footprints. Traces decay and never become scores or collectibles.
const trailShapes=[
 [[-.18,.03],[-.09,.09],[.02,-.06],[.16,.04]],
 [[-.09,-.07],[-.1,.03],[0,.11],[.10,.02],[.09,-.07]],
 [[-.18,0],[-.11,.12],[-.04,-.11],[.04,.11],[.14,-.07],[.21,.02]],
 [[-.15,-.01],[-.07,.07],[.03,.10],[.13,.03],[.17,-.03]],
 [[-.14,-.09],[-.05,.08],[.02,-.05],[.13,.09]],
 [[-.14,-.04],[-.07,.08],[0,-.04],[.08,.08],[.16,-.03]]
];
const trailColors=[0x745744,0x645c52,0x69516c,0x6b655c,0x925f36,0x536b54],trailMeshes=[],trailStates=[],trailDummy=new T.Object3D(),trailCapacity=36,trailLifespan=17;
let trailSerial=0;
for(let i=0;i<6;i++){
 const curve=new T.CatmullRomCurve3(trailShapes[i].map(([x,z])=>new T.Vector3(x,.02,z)),false,'centripetal');
 const geometry=new T.TubeGeometry(curve,24,.018,5,false);
 const material=new T.MeshBasicMaterial({color:trailColors[i],transparent:true,opacity:.52,depthWrite:false});
 // Flat pigment keeps the marks readable independently of directional light.
 const mesh=new T.InstancedMesh(geometry,material,trailCapacity);
 mesh.name='Fading handwriting of '+world.agents[i].name;
 mesh.count=0;mesh.frustumCulled=false;mesh.renderOrder=1;
 scene.add(mesh);trailMeshes.push(mesh);
 trailStates.push({lastX:world.agents[i].x,lastZ:world.agents[i].z,lastT:world.time,marks:[]});
}
function stampTrace(i){
 if(i<0||i>5||!$('traces').checked)return false;
 const state=trailStates[i],q=world.agents[i];
 state.marks.push({x:q.x,z:q.z,heading:q.heading,at:world.time,serial:++trailSerial});
 if(state.marks.length>trailCapacity)state.marks.shift();
 state.lastX=q.x;state.lastZ=q.z;state.lastT=world.time;
 return true;
}
function trailFrame(t){
 const visible=$('traces').checked;
 for(let i=0;i<trailStates.length;i++){
  const state=trailStates[i],q=world.agents[i],mesh=trailMeshes[i];
  mesh.visible=visible;
  state.marks=state.marks.filter(m=>t-m.at<trailLifespan);
  if(visible&&i!==5&&t-state.lastT>.50&&Math.hypot(q.x-state.lastX,q.z-state.lastZ)>.30){
   stampTrace(i);
  }
  if(!visible)continue;
  for(let j=0;j<state.marks.length;j++){
   const m=state.marks[j],age=t-m.at,fade=Math.max(0,Math.min(1,age*2,(trailLifespan-age)/3));
   trailDummy.position.set(m.x,.019,m.z);
   trailDummy.rotation.set(0,m.heading,0);
   trailDummy.scale.setScalar(Math.max(.0001,fade*(.82+.16*Math.sin(m.serial*2.41))));
   trailDummy.updateMatrix();mesh.setMatrixAt(j,trailDummy.matrix);
  }
  mesh.count=state.marks.length;
  mesh.instanceMatrix.needsUpdate=true;
 }
}
Object.defineProperty(window,'clayTrailProbe',{value:Object.freeze({read:()=>({
 enabled:$('traces').checked,stamps:trailSerial,live:trailStates.reduce((n,s)=>n+s.marks.length,0),
 perCharacter:trailStates.map(s=>s.marks.length),capacity:trailCapacity*trailStates.length
})})});

// Living ink: reversible, objective-free marks in actual island coordinates.
// Marks are finite, local-only, and keep the artist's irregular drawn language.
const inkGroup=new T.Group();inkGroup.name='Player-drawn clay marks';scene.add(inkGroup);
const inkPalette=[0x345f70,0x704e79,0xa15d40,0x506d52,0x6b5361,0x4a557e];
const inkLegacyColors=[0xb59078,0x638a8a,0xa08aa5,0xaf995c,0x9e6e6a,0x728b68];
const inkMarks=[];let inkActive=false,inkPending=null,inkSerial=0,inkPlayed=0;
const inkPlane=new T.Plane(new T.Vector3(0,1,0),-.085),inkRay=new T.Raycaster();
function inkWorldPoint(e){
 const r=renderer.domElement.getBoundingClientRect();
 inkRay.setFromCamera(new T.Vector2(2*(e.clientX-r.left)/r.width-1,1-2*(e.clientY-r.top)/r.height),camera);
 const p=inkRay.ray.intersectPlane(inkPlane,new T.Vector3());
 if(!p||!Number.isFinite(p.x+p.z)||Math.hypot(p.x,p.z)>7.7)return null;
 return [Math.round(p.x*100)/100,Math.round(p.z*100)/100];
}
function inkGeometry(points){
 const c=new T.CatmullRomCurve3(points.map(([x,z])=>new T.Vector3(x,.085,z)),false,'centripetal');
 return new T.TubeGeometry(c,Math.max(8,Math.min(240,points.length*3)),.068,8,false);
}
// Closed hand-drawn strokes germinate small listening sculptures. They inherit
// the gesture's area and hue; no points, prizes, or unbounded object growth.
const knotlingGroup=new T.Group();knotlingGroup.name='Hand-drawn listening garden';scene.add(knotlingGroup);
function removeKnotling(mark){
 if(!mark.knotling)return;
 knotlingGroup.remove(mark.knotling);
 mark.knotling.traverse(node=>{if(node.isMesh){node.geometry.dispose();if(Array.isArray(node.material))node.material.forEach(m=>m.dispose());else node.material.dispose();}});
 mark.knotling=null;mark.knotlingRing=null;
}
function makeKnotling(mark,restored=false){
 if(!mark.loop||mark.points.length<10)return;
 const points=mark.points;
 let sumX=0,sumZ=0,signed=0;
 for(let i=0;i<points.length;i++){
  const a=points[i],b=points[(i+1)%points.length],cross=a[0]*b[1]-b[0]*a[1];
  signed+=cross;sumX+=(a[0]+b[0])*cross;sumZ+=(a[1]+b[1])*cross;
 }
 const area=Math.abs(signed)/2;
 // Tiny accidental loops remain lines; sufficiently deliberate loops can grow.
 if(area<.10)return;
 let cx,cz;
 if(Math.abs(signed)>1e-5){cx=sumX/(3*signed);cz=sumZ/(3*signed)}
 else{cx=points.reduce((v,p)=>v+p[0],0)/points.length;cz=points.reduce((v,p)=>v+p[1],0)/points.length}
 if(!Number.isFinite(cx+cz)||Math.hypot(cx,cz)>7.6)return;
 const radius=Math.min(.98,Math.max(.34,Math.sqrt(area/Math.PI)*.91));
 const parent=new T.Group();parent.name='Loop-grown ceramic knotling '+mark.id;
 parent.position.set(cx,.12,cz);
 const baseColor=new T.Color(mark.color),glaze=baseColor.clone().lerp(new T.Color(0xf0c995),.4),pale=new T.Color(0xe4d9c1);
 const branches=Math.min(6,3+Math.floor(area*.8)),phase=mark.id*.717+points.length*.091+(signed<0?1.17:0);
 const stemMat=new T.MeshStandardMaterial({color:baseColor.clone().lerp(pale,.2),roughness:.86,bumpMap:clayTexture,bumpScale:.012});
 const podMat=new T.MeshPhysicalMaterial({color:glaze,roughness:.27,metalness:.11,clearcoat:.7,clearcoatRoughness:.29});
 const centre=new T.Mesh(new T.IcosahedronGeometry(radius*.20,1),new T.MeshStandardMaterial({color:pale,roughness:.85}));
 centre.position.y=radius*.19;centre.castShadow=true;parent.add(centre);
 for(let j=0;j<branches;j++){
  const a=j*Math.PI*2/branches+phase,h=radius*(1.1+.39*Math.sin(phase*2+j*3.7));
  const side=radius*(.64+.13*Math.cos(j*2.5+phase));
  const curve=new T.CatmullRomCurve3([
   new T.Vector3(0,radius*.13,0),
   new T.Vector3(Math.cos(a)*side*.28,h*.38,Math.sin(a)*side*.28),
   new T.Vector3(Math.cos(a+.32)*side*.85,h*.82,Math.sin(a+.32)*side*.85),
   new T.Vector3(Math.cos(a+.61)*side,h,Math.sin(a+.61)*side)
  ],false,'centripetal');
  const tube=new T.Mesh(new T.TubeGeometry(curve,18,.028+.006*(j%2),7,false),stemMat.clone());tube.castShadow=true;parent.add(tube);
  const tip=curve.getPoint(1),pod=new T.Mesh(new T.IcosahedronGeometry(radius*(.15+.05*(j%2)),1),podMat.clone());
  pod.position.copy(tip);pod.scale.set(1,1.5,.83);pod.castShadow=true;parent.add(pod);
 }
 stemMat.dispose();podMat.dispose();
 const ring=new T.Mesh(new T.TorusGeometry(radius*.28,.021,7,30),new T.MeshStandardMaterial({color:glaze,roughness:.55,emissive:0x274a44,emissiveIntensity:.03}));
 ring.rotation.x=-Math.PI/2;ring.position.y=radius*.11;parent.add(ring);
 parent.userData.inkId=mark.id;mark.knotling=parent;mark.knotlingRing=ring;mark.bornAt=restored?world.time-20:world.time;
 knotlingGroup.add(parent);
 // The authored mark persists even if the garden exceeds its sculptural budget.
 const living=inkMarks.filter(m=>m.knotling);
 if(living.length>=12)removeKnotling(living[0]);
}
function renderInkMark(item){
 const g=inkGeometry(item.points),m=new T.MeshStandardMaterial({color:item.color,roughness:.72,metalness:.02,emissive:item.loop?0x15382d:0x000000,emissiveIntensity:item.loop?.36:0});
 const mesh=new T.Mesh(g,m);mesh.castShadow=false;mesh.receiveShadow=true;mesh.name='Drawn living clay mark';mesh.userData.inkId=item.id;inkGroup.add(mesh);item.mesh=mesh;makeKnotling(item,!!item.restored);
}
function clearInk(){
 for(const item of inkMarks){removeKnotling(item);inkGroup.remove(item.mesh);item.mesh.geometry.dispose();item.mesh.material.dispose();}
 inkMarks.length=0;inkSerial=0;
}
function redrawInkPreview(){
 if(!inkPending)return;
 if(inkPending.mesh){inkGroup.remove(inkPending.mesh);inkPending.mesh.geometry.dispose();inkPending.mesh.material.dispose();}
 const points=inkPending.points;
 if(points.length<2)return;
 inkPending.mesh=new T.Mesh(inkGeometry(points),new T.MeshStandardMaterial({color:inkPending.color,roughness:.74,emissive:0x242218,emissiveIntensity:.08}));
 inkPending.mesh.castShadow=false;inkGroup.add(inkPending.mesh);
}
function finishInk(keep=true){
 if(!inkPending)return;
 const p=inkPending;inkPending=null;
 if(p.mesh){inkGroup.remove(p.mesh);p.mesh.geometry.dispose();p.mesh.material.dispose();}
 if(!keep||p.points.length<3)return;
 const first=p.points[0],last=p.points.at(-1);
 const loop=p.points.length>=10&&Math.hypot(first[0]-last[0],first[1]-last[1])<.52;
 const item={id:++inkSerial,points:p.points,color:p.color,loop,mesh:null};renderInkMark(item);inkMarks.push(item);
 if(inkMarks.length>28){const old=inkMarks.shift();removeKnotling(old);inkGroup.remove(old.mesh);old.mesh.geometry.dispose();old.mesh.material.dispose();}
 if(world.manual.index<0){const middle=p.points[Math.floor(p.points.length/2)];world.call(middle[0],middle[1]);}
 if($('sound').checked)note((Math.round(p.points.length/7)+(loop?4:0))%8);
}
function inspectLatestInk(){
 if(inkPending)finishInk(true);
 const m=inkMarks.at(-1);
 if(!m)return false;
 inkMode(false);
 $('director').checked=false;
 $('follow').checked=false;
 const points=m.points,avg=points.reduce((a,p)=>[a[0]+p[0],a[1]+p[1]],[0,0]),x=avg[0]/points.length,z=avg[1]/points.length;
 const target=m.knotling?m.knotling.position.clone().add(new T.Vector3(0,.45,0)):new T.Vector3(x,.16,z);
 const direction=new T.Vector3(.63,.93,1).normalize();
 // Preserve nearby scenery as scale; only the camera moves, never a simulation agent.
 const distance=m.knotling?3.6:4.4;
 controls.target.copy(target);camera.position.copy(target).addScaledVector(direction,distance);
 camera.lookAt(target);camera.updateMatrixWorld(true);controls.update();
 return true;
}
function undoInk(){if(inkPending)finishInk(false);const item=inkMarks.pop();if(!item)return;removeKnotling(item);inkGroup.remove(item.mesh);item.mesh.geometry.dispose();item.mesh.material.dispose();}
function inkMode(value){if(!value)finishInk(true);inkActive=value;controls.enabled=!value;$('inkToggle').setAttribute('aria-pressed',String(value));$('inkToggle').textContent=value?'Drawing…':'Draw';$('stage').classList.toggle('ink-active',value);}
$('inkToggle').onclick=()=>inkMode(!inkActive);
$('inspectInk').onclick=()=>inspectLatestInk();

$('undoInk').onclick=undoInk;$('clearInk').onclick=clearInk;
renderer.domElement.addEventListener('pointerdown',e=>{
 if(!inkActive||e.button!==0)return;
 e.preventDefault();e.stopImmediatePropagation();
 const p=inkWorldPoint(e);if(!p)return;
 renderer.domElement.setPointerCapture?.(e.pointerId);
 inkPending={pointerId:e.pointerId,points:[p],color:inkPalette[inkSerial%inkPalette.length],mesh:null};
},true);
renderer.domElement.addEventListener('pointermove',e=>{
 if(!inkActive||!inkPending||e.pointerId!==inkPending.pointerId)return;
 e.preventDefault();e.stopImmediatePropagation();
 const p=inkWorldPoint(e),points=inkPending.points;
 if(!p||points.length>=110)return;
 if(Math.hypot(p[0]-points.at(-1)[0],p[1]-points.at(-1)[1])<.095)return;
 points.push(p);redrawInkPreview();
},true);
renderer.domElement.addEventListener('pointerup',e=>{
 if(!inkActive||!inkPending||e.pointerId!==inkPending.pointerId)return;
 e.preventDefault();e.stopImmediatePropagation();finishInk(true);
},true);
renderer.domElement.addEventListener('pointercancel',e=>{
 if(!inkActive)return;e.stopImmediatePropagation();finishInk(false);
},true);
function inkFrame(t){
 for(const [i,mark] of inkMarks.entries()){
  const pulse=Math.exp(-3.8*Math.max(0,t-(mark.lastPlayed??-1000)));
  mark.mesh.position.y=(mark.loop?.014+.022*Math.sin(t*2+i*1.9):0)+.035*pulse;
  mark.mesh.material.emissive.setHex(0x224d4b);
  mark.mesh.material.emissiveIntensity=(mark.loop?.13:0)+.5*pulse;
  if(!mark.knotling)continue;
  const age=Math.max(0,t-mark.bornAt),grow=1-Math.exp(-age*2.8);
  mark.knotling.scale.setScalar(.24+.76*grow);
  mark.knotlingRing.material.emissiveIntensity=.06+.5*pulse;
  // A knotling quietly turns toward the next visitor. Approaching inhabitants
  // can elicit a note without granting the player a score or controlling them.
  const near=world.agents.find((a,j)=>j!==world.manual.index&&
    (a.x-mark.knotling.position.x)**2+(a.z-mark.knotling.position.z)**2<.8*.8);
  mark.knotling.rotation.z=.1*Math.sin(t*.82+i*.8)*(1+.55*pulse)+(near?.055*Math.sign(near.x-mark.knotling.position.x):0);
  mark.knotling.rotation.x=.07*Math.cos(t*.57+i*.9)+(near?.055*Math.sign(near.z-mark.knotling.position.z):0);
  if(near&&age>1.5&&t-(mark.lastAutomaticAt??-100)>8){
   mark.lastAutomaticAt=t;playInkMark(mark.mesh);
  }
 }
}
function inkSnapshot(){return {version:1,strokes:inkMarks.map(m=>({points:m.points.map(p=>p.slice()),color:m.color,loop:m.loop}))};}
function validateInk(s){
 if(s==null)return {version:1,strokes:[]};
 if(s.version!==1||!Array.isArray(s.strokes)||s.strokes.length>28)throw Error('Invalid clay drawing');
 for(const x of s.strokes){if(!Number.isInteger(x.color)||![...inkPalette,...inkLegacyColors].includes(x.color)||!Array.isArray(x.points)||x.points.length<3||x.points.length>110)throw Error('Invalid clay line');
  if(!x.points.every(p=>Array.isArray(p)&&p.length===2&&p.every(v=>Number.isFinite(v)&&Math.abs(v)<=7.7)&&Math.hypot(...p)<7.7))throw Error('Drawing outside island');}
 return s;
}
function restoreInk(data){
 const saved=validateInk(data);clearInk();for(const s of saved.strokes){const item={id:++inkSerial,points:s.points.map(p=>p.slice()),color:s.color,loop:!!s.loop,restored:true,mesh:null};renderInkMark(item);inkMarks.push(item);}
}
function playInkMark(mesh){
 const mark=inkMarks.find(m=>m.id===mesh.userData.inkId);if(!mark)return false;
 const now=performance.now();if(mark.lastTapTime && now-mark.lastTapTime<140)return true;
 mark.lastTapTime=now;mark.lastPlayed=world.time;inkPlayed++;
 const path=mark.points;let length=0,turn=0;
 for(let i=1;i<path.length;i++){const a=path[i-1],b=path[i];length+=Math.hypot(b[0]-a[0],b[1]-a[1]);}
 for(let i=2;i<path.length;i++){const a=path[i-2],b=path[i-1],c=path[i],ux=b[0]-a[0],uy=b[1]-a[1],vx=c[0]-b[0],vy=c[1]-b[1];turn+=Math.abs(Math.atan2(ux*vy-uy*vx,ux*vx+uy*vy));}
 if($('sound').checked)note((Math.floor(length*1.65+turn/Math.PI)+(mark.loop?2:0))%5);
 return true;
}
Object.defineProperty(window,'clayInkProbe',{value:Object.freeze({
 read:()=>({count:inkMarks.length,points:inkMarks.reduce((a,m)=>a+m.points.length,0),active:inkActive,loops:inkMarks.filter(m=>m.loop).length,sprouts:inkMarks.filter(m=>!!m.knotling).length,played:inkPlayed}),
 targets:()=>inkMarks.map(m=>{const p=m.points[Math.floor(m.points.length/2)],v=new T.Vector3(p[0],.085,p[1]).project(camera),r=renderer.domElement.getBoundingClientRect();return {x:r.left+(v.x+1)*r.width/2,y:r.top+(1-v.y)*r.height/2};}),
 sproutSignature:()=>inkMarks.filter(m=>m.knotling).map(m=>[m.color,m.points.length,m.knotling.children.length,...[m.knotling.position.x,m.knotling.position.z].map(n=>Math.round(n*1000)/1000)]),
 inspectLatest:()=>inspectLatestInk()
})});

renderer.domElement.addEventListener('pointerdown',e=>{down=[e.clientX,e.clientY]});// The figures are touchable protagonists, not decorative buttons.
// One tap offers a portrait; a deliberate second tap inhabits that figure.
// The cached second tap survives the camera cut after the first touch.
const livingFigureMeshes=actors.flatMap((a,i)=>a.meshes.map(mesh=>{
 mesh.userData.clayActorIndex=i;return mesh;
}));
let lastCreatureTap=null,creatureInspections=0,creatureInhabitations=0,creatureSelected=-1;
function targetForCreature(i){
 const p=subjectCenter(i).project(camera),r=renderer.domElement.getBoundingClientRect();
 return {x:r.left+(p.x+1)*r.width/2,y:r.top+(1-p.y)*r.height/2};
}
Object.defineProperty(window,'clayCreatureProbe',{value:Object.freeze({
 read:()=>({selected:creatureSelected,inspections:creatureInspections,inhabitations:creatureInhabitations}),
 targets:()=>actors.map((a,i)=>targetForCreature(i))
})});

renderer.domElement.addEventListener('pointerup',e=>{if(!down||Math.hypot(e.clientX-down[0],e.clientY-down[1])>6){down=null;return}down=null;const now=performance.now();if(world.manual.index<0&&lastCreatureTap&&now-lastCreatureTap.at<650&&Math.hypot(e.clientX-lastCreatureTap.x,e.clientY-lastCreatureTap.y)<25){const n=lastCreatureTap.index;lastCreatureTap=null;creatureInhabitations++;inhabit(n);return;}const r=renderer.domElement.getBoundingClientRect();groundRay.setFromCamera(new T.Vector2(2*(e.clientX-r.left)/r.width-1,1-2*(e.clientY-r.top)/r.height),camera);const inkHit=groundRay.intersectObjects([...inkGroup.children,...knotlingGroup.children],true)[0];if(inkHit){let n=inkHit.object;while(n&&n.userData.inkId===undefined)n=n.parent;if(n&&playInkMark(n))return;}const petalHit=groundRay.intersectObjects(flowerPetalMeshes,false)[0];if(petalHit){const j=Number(petalHit.object.name.split(' ').at(-1));if(pluckFlowerPetal(j))return;}const resonator=groundRay.intersectObjects(resonatorMeshes.map(m=>m.root),true)[0];if(resonator){let node=resonator.object;while(node&&node.userData.piece===undefined)node=node.parent;if(node){if(world.manual.index<0||Math.hypot(world.pieces[node.userData.piece].x-world.agents[world.manual.index].x,world.pieces[node.userData.piece].z-world.agents[world.manual.index].z)<world.agents[world.manual.index].r+1)world.strike(node.userData.piece);return;}}const fossil=groundRay.intersectObjects([...fossilMeshes.values()].map(m=>m.root),true)[0];if(fossil){let node=fossil.object;while(node&&node.userData.fossil===undefined)node=node.parent;if(node){world.revoice(node.userData.fossil);return;}}if(groundRay.intersectObject(ballMesh,true).length){if(world.manual.index>=0)gesture();else world.kick(world.ball.x-.3,world.ball.z-.2);return}if(world.manual.index>=0)return;
const figureHit=groundRay.intersectObjects(livingFigureMeshes,false).find(hit=>hit.object.visible&&hit.object.userData.clayActorIndex!==undefined);
if(figureHit){
 const index=figureHit.object.userData.clayActorIndex;
 creatureSelected=index;creatureInspections++;
 lastCreatureTap={index,x:e.clientX,y:e.clientY,at:performance.now()};
 $('focus').value=String(index);$('director').checked=false;$('follow').checked=false;fit();
 return;
}
const p=groundRay.ray.intersectPlane(groundPlane,new T.Vector3());if(p&&Math.hypot(p.x,p.z)<8){if(Math.hypot(p.x-world.ball.x,p.z-world.ball.z)<.8)world.kick(p.x-.3,p.z-.2);else world.call(p.x,p.z);}});
const artGroup=new T.Group();scene.add(artGroup);let artCount=0;
function updateCulture(){if(artCount>world.culture.artifacts.length){for(const o of [...artGroup.children]){o.geometry.dispose();o.material.dispose();artGroup.remove(o);}artCount=0;}while(artCount<world.culture.artifacts.length){const a=world.culture.artifacts[artCount++];const g=a.form===0?new T.TorusGeometry(.16,.065,16,32):a.form===1?new T.IcosahedronGeometry(.19,1):new T.CapsuleGeometry(.09,.25,8,16);const o=shape(g,material(a.color,.65),a.x,a.height,a.z,1,1,1,artGroup);o.rotation.set(a.id*.43,a.id*.71,a.id*.31);} }
$('saveHistory').onclick=()=>{const url=URL.createObjectURL(new Blob([JSON.stringify({...world.snapshot(),clayInk:inkSnapshot()})],{type:'application/json'}));const a=document.createElement('a');a.href=url;a.download='clay-history.json';a.click();setTimeout(()=>URL.revokeObjectURL(url),1000)};
$('loadHistory').onclick=()=>$('historyFile').click();$('historyFile').onchange=async e=>{try{const f=e.target.files[0];if(!f||f.size>2000000)return;const saved=JSON.parse(await f.text()),inkSaved=validateInk(saved.clayInk);const next=makeCollective(2026);next.restore(saved);world=next;restoreInk(inkSaved);lastStrikeSerial=world.strikes.at(-1)?.serial??0;clearInput();if(world.manual.index>=0){$('focus').value=String(world.manual.index);$('follow').checked=true;$('director').checked=false;fit();}playerUI();simAccumulator=0;artCount=Infinity;lastNote=world.time;}catch(err){alert(err.message)}e.target.value=''};


const assemblyGroup=new T.Group();scene.add(assemblyGroup);const assemblyMeshes=new Map();let previousCollective=world.collective;
const sharedShapes=[new T.TorusGeometry(.17,.065,16,32),new T.IcosahedronGeometry(.19,2),new T.CapsuleGeometry(.10,.22,8,16)];
const workHalo=shape(new T.TorusGeometry(.95,.018,8,64),new T.MeshBasicMaterial({color:0xffd69a,transparent:true,opacity:.7}),0,.045,0);workHalo.rotation.x=-Math.PI/2;
function updateAssembly(){const active=world.collective.active;workHalo.visible=!!active;if(active){workHalo.position.set(active.site.x,.045,active.site.z);workHalo.scale.setScalar(1+.08*Math.sin(world.time*3));}if(previousCollective!==world.collective){for(const o of assemblyMeshes.values()){o.material.dispose();assemblyGroup.remove(o)}assemblyMeshes.clear();previousCollective=world.collective;}const projects=[...world.collective.projects,...(world.collective.active?[world.collective.active]:[])];const live=new Set(projects.map(p=>String(p.id)));for(const [id,o] of assemblyMeshes){if(!live.has(id.split(':')[0])){o.material.dispose();assemblyGroup.remove(o);assemblyMeshes.delete(id);}}for(const p of projects){for(let i=0;i<p.parts.length;i++){const a=p.parts[i],id=p.id+':'+i;if(assemblyMeshes.has(id))continue;const o=shape(sharedShapes[a.form],material(a.color,.62),p.site.x+a.x,a.y,p.site.z+a.z,1,1,1,assemblyGroup);o.rotation.set(.3*Math.sin(a.angle),a.angle,.35*Math.cos(a.angle));assemblyMeshes.set(id,o)}}}
// The exhibition director alternates intimate three-quarter portraits with
// a breathing wide tableau, honouring six individually sculpted protagonists.
// It never changes their minds, actions or simulation state.
let directorClock=0,directorIndex=-1,directorApplied=-2,directorShotName='overview';
controls.addEventListener('start',()=>{$('director').checked=false;$('follow').checked=false;});
function directCamera(dt){
 if(!$('director').checked||$('follow').checked)return;
 directorClock-=dt;
 if(directorClock<=0){directorClock=12;directorIndex=(directorIndex+1)%8;}
 const p=world.collective.active,idx=directorIndex,wide=idx>=6;
 let target,angle,height,distance;
 if(wide){
  directorShotName=idx===6?'island tableau':'shared culture';
  target=p&&idx===7?new T.Vector3(p.site.x,.9,p.site.z):new T.Vector3(0,1.0,0);
  angle=world.time*.024+idx*.9;
  height=.72;
  distance=Math.max(24,29/Math.max(.70,camera.aspect));
 }else{
  const q=world.agents[idx],a=actors[idx],extent=a.restBounds.getSize(new T.Vector3()).multiplyScalar(a.visualScale);
  directorShotName=q.name;
  target=subjectCenter(idx);
  angle=q.heading-(idx===0?Math.PI/2:0)+(idx===0?.24:.31)+.08*Math.sin(world.time*.21+idx);
  height=idx===0?.24:idx===5?.27:.29;
  const extentMax=Math.max(extent.x,extent.y,extent.z);
  distance=Math.min(10.2,Math.max(3.8,(extentMax*2.15+.7)/Math.max(.73,Math.min(camera.aspect,1))));
 }
 const smooth=1-Math.exp(-Math.max(0,dt)*.56);
 const desired=target.clone().add(new T.Vector3(Math.sin(angle)*distance,distance*height,Math.cos(angle)*distance));
 if(directorApplied!==idx){controls.target.copy(target);camera.position.copy(desired);directorApplied=idx;}
 else{controls.target.lerp(target,smooth);camera.position.lerp(desired,smooth);}
 camera.lookAt(controls.target);
}
Object.defineProperty(window,'clayDirectorProbe',{value:Object.freeze({read:()=>({
 shot:directorShotName,index:directorIndex,
 distance:camera.position.distanceTo(controls.target),
 profileOffset:directorIndex===0?Math.atan2(Math.sin(Math.atan2(camera.position.x-controls.target.x,camera.position.z-controls.target.z)-actors[0].root.rotation.y),Math.cos(Math.atan2(camera.position.x-controls.target.x,camera.position.z-controls.target.z)-actors[0].root.rotation.y)):null,
 enabled:$('director').checked&&!$('follow').checked
})})});

const keys=new Set(),touch=new Map(),mapping={KeyW:'up',ArrowUp:'up',KeyS:'down',ArrowDown:'down',KeyA:'left',ArrowLeft:'left',KeyD:'right',ArrowRight:'right'};
function clearInput(){keys.clear();touch.clear();world.drive(0,0);}
function playerUI(){const i=world.manual.index,on=i>=0;$('inhabit').setAttribute('aria-pressed',String(on));$('inhabit').textContent=on?'Release':'Inhabit';$('playerControls').hidden=!on;$('playerHint').hidden=!on;if(on){$('playerHint').textContent=world.agents[i].name+(i===5?' · rooted in place · E or Gesture to greet':' · Move WASD · E gesture · F pick up / put down · R toss · Esc release');$('gesture').textContent=i===5?'Bloom / greet':'Gesture / roll';for(const b of document.querySelectorAll('[data-move]'))b.disabled=i===5;}}
function inhabit(i){clearInput();world.possess(i);if(i>=0){$('focus').value=String(i);$('follow').checked=true;$('director').checked=false;$('roam').checked=true;fit();renderer.domElement.focus({preventScroll:true});}playerUI();}
$('inhabit').onclick=()=>inhabit(world.manual.index>=0?-1:Math.max(0,+$('focus').value));
function gesture(){if(run&&+$('speed').value>0&&$('roam').checked){world.act();if(world.manual.index>=0)stampTrace(world.manual.index);}}
$('gesture').onclick=()=>{gesture();renderer.domElement.focus({preventScroll:true})};function grip(){if(run&&+$('speed').value>0)world.grip();}function toss(){if(run&&+$('speed').value>0)world.toss();}$('grip').onclick=()=>{grip();renderer.domElement.focus({preventScroll:true})};$('toss').onclick=()=>{toss();renderer.domElement.focus({preventScroll:true})};
window.addEventListener('keydown',e=>{if(world.manual.index<0||e.ctrlKey||e.metaKey||e.altKey||/^(INPUT|SELECT|TEXTAREA|BUTTON)$/.test(e.target?.tagName))return;if(mapping[e.code]){keys.add(e.code);e.preventDefault();}else if(e.code==='KeyE'&&!e.repeat){gesture();e.preventDefault();}else if(e.code==='KeyF'&&!e.repeat){grip();e.preventDefault();}else if(e.code==='KeyR'&&!e.repeat){toss();e.preventDefault();}else if(e.code==='Escape'){inhabit(-1);e.preventDefault();}});
window.addEventListener('keyup',e=>keys.delete(e.code));window.addEventListener('blur',clearInput);
document.addEventListener('visibilitychange',()=>{if(document.hidden)clearInput()});
for(const button of document.querySelectorAll('[data-move]')){button.addEventListener('pointerdown',e=>{e.preventDefault();button.setPointerCapture(e.pointerId);touch.set(e.pointerId,button.dataset.move);});for(const event of ['pointerup','pointercancel','lostpointercapture'])button.addEventListener(event,e=>touch.delete(e.pointerId));}
let inputTime=0;
function playerInput(dt){if(world.manual.index<0)return;inputTime+=dt;const pressed=new Set([...keys].map(k=>mapping[k]).concat([...touch.values()]));if(!pressed.size){world.drive(0,0);return;}if(inputTime<.1)return;inputTime=0;const x=Number(pressed.has('right'))-Number(pressed.has('left')),y=Number(pressed.has('up'))-Number(pressed.has('down'));if(!x&&!y){world.drive(0,0);return;}const f=camera.getWorldDirection(new T.Vector3());f.y=0;f.normalize();const r=new T.Vector3(-f.z,0,f.x),v=f.multiplyScalar(y).addScaledVector(r,x).normalize();const q=1000;world.drive(Math.round(v.x*q)/q,Math.round(v.z*q)/q);}
function updateWorld(dt){playerInput(dt);simAccumulator+=dt;while(simAccumulator>=1/60){world.step(1/60,$('roam').checked);simAccumulator-=1/60;}updateCulture();updateAssembly();resonatorFrame();ballMesh.position.set(world.ball.x,.25,world.ball.z);ballMesh.rotation.x+=world.ball.vz*dt*4;ballMesh.rotation.z-=world.ball.vx*dt*4;marker.visible=!!world.beacon;if(world.beacon)marker.position.set(world.beacon.x,.035,world.beacon.z);curiosity.forEach((o,i)=>{o.rotation.y=world.time*.55+i;o.rotation.x=.2*Math.sin(world.time+i)});festivalRing.visible=!!world.festival;festivalRing.scale.setScalar(1+.06*Math.sin(world.time*3));const playing=!!world.festival&&world.festival.duet||world.agents.some(a=>a.state==='music'&&Math.hypot(a.x,a.z-4.5)<1.5);if(playing&&world.time-lastNote>.55){lastNote=world.time;note(world.collective.motifs.at(-1)?.notes[Math.floor(world.time*2)%8]??Math.floor(world.time*2)%5)}bells.forEach((b,i)=>b.rotation.z=playing?.15*Math.sin(world.time*9+i):0);uiClock+=dt;if(uiClock>.25){uiClock=0;$('needs').textContent='Weather: '+world.weather+' | Greetings: '+world.metrics.greetings+' | Meals: '+world.metrics.meals+' | Drinks: '+world.metrics.drinks+' | Ensembles: '+world.metrics.duets+' | Artworks: '+world.culture.artifacts.length+' | Songs: '+world.culture.songs.length+' | Shared works: '+world.collective.projects.filter(p=>p.status==='complete').length;const f=+$('focus').value;if(f>=0){const a=world.agents[f];$('needs').textContent+=' | Energy '+Math.round(a.energy*100)+'% | Hunger '+Math.round(a.hunger*100)+'% | Thirst '+Math.round(a.thirst*100)+'%';}$('status').textContent=world.agents.map(a=>a.name+': '+a.state).join('  /  ');$('events').textContent=world.collective.journal.slice(-3).reverse().map(e=>e.kind+(e.author!==undefined?' / '+world.agents[e.author].name:'')).concat(world.events.slice(0,2).map(e=>e.who+' - '+e.text)).join('\n');}}

$('worldReset').onclick=()=>location.reload();
function subjectCenter(i){const a=actors[i],q=world.agents[i],center=a.restBounds.getCenter(new T.Vector3());return new T.Vector3(q.x,(i===3?1.55:-a.restBottom*a.visualScale)+center.y*a.visualScale,q.z)}
function cameraDistance(points,target,dir,margin=.87){const right=new T.Vector3().crossVectors(new T.Vector3(0,1,0),dir).normalize(),up=new T.Vector3().crossVectors(dir,right).normalize(),tan=Math.tan(T.MathUtils.degToRad(camera.fov*.5));let distance=0;for(const p of points){const v=p.clone().sub(target),depth=v.dot(dir);distance=Math.max(distance,depth+Math.abs(v.dot(right))/(tan*camera.aspect*margin),depth+Math.abs(v.dot(up))/(tan*margin));}return Math.max(3,distance);}
function fit(){const k=+$('focus').value,embodied=world.manual.index>=0;let target,dir,points=[];if(k<0){target=new T.Vector3(0,1.1,0);dir=new T.Vector3(.14,.82,1).normalize();for(let j=0;j<40;j++){const a=j*Math.PI*2/40;points.push(new T.Vector3(Math.cos(a)*coastRadius(a)*1.02,-.55,Math.sin(a)*coastRadius(a)*1.02));points.push(new T.Vector3(Math.cos(a)*8.2,2.8,Math.sin(a)*8.2));}points.push(new T.Vector3(0,4.1,-6.5));}
else{const a=actors[k],q=world.agents[k];target=subjectCenter(k);const size=a.restBounds.getSize(new T.Vector3()).multiplyScalar(a.visualScale),radius=Math.max(size.x,size.z)*.55;for(const x of [-radius,radius])for(const y of [-size.y*.6,size.y*.6])for(const z of [-radius,radius])points.push(target.clone().add(new T.Vector3(x,y,z)));const candidates=[0,.65,-.65,1.25,-1.25,Math.PI].map(offset=>{const angle=q.heading+offset;const d=new T.Vector3(Math.sin(angle),embodied?.95:.38,Math.cos(angle)).normalize();let obstruction=0;for(let j=0;j<world.agents.length;j++){if(j===k)continue;const b=world.agents[j],v=new T.Vector3(b.x-q.x,0,b.z-q.z),along=v.dot(d);if(along>0&&along<6){const lateral=Math.sqrt(Math.max(0,v.lengthSq()-along*along));obstruction+=Math.max(0,b.r+.3-lateral)*2;}}return {d,score:obstruction+Math.abs(offset-(a.m.name==='Dog'&&!embodied?.95:0))*(drawnFaceSpecs[a.m.name]&&!embodied?.38:.18)}}).sort((u,v)=>u.score-v.score);dir=candidates[0].d;}
const d=Math.min(65,Math.max(cameraDistance(points,target,dir),k>=0?(embodied?7.5:4.3):0));controls.target.copy(target);camera.position.copy(target).addScaledVector(dir,d);controls.update();camera.updateMatrixWorld(true);}
function resize(){renderer.setSize(Math.max(1,host.clientWidth),Math.max(1,host.clientHeight));camera.aspect=Math.max(1,host.clientWidth)/Math.max(1,host.clientHeight);camera.updateProjectionMatrix()}resize();fit();new ResizeObserver(()=>{const old=camera.aspect;resize();if(Math.abs(camera.aspect-old)>.05)fit()}).observe(host);$('focus').onchange=()=>{const i=+$('focus').value;if(world.manual.index>=0)inhabit(i);$('follow').checked=i>=0;fit()};$('reset').onclick=fit;$('compare').onclick=()=>{const el=$('ref');el.hidden=!el.hidden;$('materialRefImage').hidden=true;};$('materialCompare').onclick=()=>{const el=$('materialRefImage');el.hidden=!el.hidden;$('ref').hidden=true;};const atlasDay=new T.Color(0x283f4a),atlasNight=new T.Color(0x101b2c);let photoRequested=false,photoBusy=false,photoCount=0,photoBlob=null,photoURL=null;
const photoPreview=$('photoPreview');
function photoClose(){if(photoURL){URL.revokeObjectURL(photoURL);photoURL=null;}photoBlob=null;$('photoShelf').hidden=true;}
function photoRequest(){if(photoBusy)return;photoBusy=true;photoRequested=true;$('photoToast').hidden=false;$('photoToast').textContent='Making a small record…'}
function photoCapture(){
 photoRequested=false;
 renderer.domElement.toBlob(blob=>{
  photoBusy=false;$('photoToast').hidden=true;
  if(!blob||blob.size<1500){$('photoToast').hidden=false;$('photoToast').textContent='The picture could not be made';return;}
  if(photoURL)URL.revokeObjectURL(photoURL);
  photoBlob=blob;photoURL=URL.createObjectURL(blob);photoCount++;
  photoPreview.onload=()=>{$('photoShelf').hidden=false};
  photoPreview.src=photoURL;
  $('photoTitle').textContent='A moment in Clay World';
  $('photoMeta').textContent='DAY '+(1+Math.floor(world.time/240))+' · '+('0'+photoCount).slice(-2)+' · no score, only a memory';
 },'image/png');
}
$('photograph').onclick=photoRequest;
$('photoClose').onclick=photoClose;
$('photoSave').onclick=()=>{
 if(!photoURL||!photoBlob)return;
 const a=document.createElement('a');a.href=photoURL;
 a.download='clay-world-day-'+(1+Math.floor(world.time/240))+'-picture-'+String(photoCount).padStart(2,'0')+'.png';
 document.body.appendChild(a);a.click();a.remove();
};
window.addEventListener('keydown',e=>{
 if(e.code==='KeyP'&&!e.repeat&&!e.ctrlKey&&!e.altKey&&!e.metaKey&&!/^(INPUT|TEXTAREA|SELECT|BUTTON)$/.test(e.target?.tagName)){photoRequest();e.preventDefault();}
});
Object.defineProperty(window,'clayPhotoProbe',{value:Object.freeze({read:()=>({captured:photoCount,busy:photoBusy,bytes:photoBlob?.size||0,open:!$('photoShelf').hidden,width:photoPreview.naturalWidth,height:photoPreview.naturalHeight})})});
let clayFrameCapture=null;
window.clayCaptureFrame=()=>new Promise((resolve,reject)=>{
 if(clayFrameCapture)return reject(new Error('Frame capture already in progress'));
 clayFrameCapture={resolve,reject};
});
function resolveClayFrame(){
 if(!clayFrameCapture)return;
 const pending=clayFrameCapture;clayFrameCapture=null;
 renderer.domElement.toBlob(blob=>{
  if(!blob||blob.size<2048){pending.reject(new Error('WebGL frame export failed'));return;}
  const reader=new FileReader();
  reader.onerror=()=>pending.reject(new Error('Could not read the WebGL image'));
  reader.onload=()=>pending.resolve(reader.result);
  reader.readAsDataURL(blob);
 },'image/png');
}
let frameCount=0;Object.defineProperty(window,'clayWorldProbe',{value:Object.freeze({read:()=>({frame:frameCount,time:world.time,agents:world.agents.map(a=>({name:a.name,x:a.x,z:a.z,state:a.state})),ball:{...world.ball},pieces:world.pieces.map(p=>({...p})),strikes:world.strikes.slice(),fossils:world.fossils.map(f=>({...f,a:{...f.a},b:{...f.b},tones:f.tones.slice()})),voices:world.voices.slice(),listeningMemory:world.listeningMemory,acousticWaves:world.acousticWaves,listening:listeningVessels.map(v=>({x:v.x,z:v.z,...v.response,emissive:v.heartMat.emissiveIntensity,ringVisible:v.ring.visible})),audioState:audio?.state??'off',camera:{position:camera.position.toArray(),target:controls.target.toArray(),aspect:camera.aspect},manual:{...world.manual},beacon:world.beacon&&{...world.beacon},staticBatch:{...staticBatch},drawCalls:renderer.info.render.calls,triangles:renderer.info.render.triangles,revision:T.REVISION}),screen:(x,y,z)=>{const v=new T.Vector3(x,y,z).project(camera),r=renderer.domElement.getBoundingClientRect();return {x:r.left+(v.x+1)*r.width/2,y:r.top+(1-v.y)*r.height/2}}})});let run=true,t=0,last=performance.now();$('play').onclick=()=>{run=!run;if(!run)clearInput();$('play').textContent=run?'Pause':'Play'};renderer.setAnimationLoop(now=>{if(window.clayFreezeFrames===true&&!clayFrameCapture){last=now;return;}const dt=window.clayFreezeFrames===true?0:run?Math.max(0,Math.min(.05,(now-last)/1000))*+$('speed').value:0;t+=dt;last=now;updateWorld(dt);inkFrame(world.time);trailFrame(world.time);bloomInstrumentFrame(t);weatherFrame(dt);atlasFrame(world.time);sculptureFrame(world.time);directCamera(dt);const focusIndex=+$('focus').value;if($('follow').checked&&focusIndex>=0){const a=world.agents[focusIndex],desired=subjectCenter(focusIndex),delta=desired.sub(controls.target).multiplyScalar(1-Math.exp(-3*dt));controls.target.add(delta);camera.position.add(delta)}const day=$('daylight').checked&&world.weather!=='rain';const solar=day?(.65+.35*Math.sin(world.time*.025+1.2)):0;lanterns.forEach(m=>m.emissiveIntensity=day?.15+(1-solar)*.6:1.5);key.intensity=T.MathUtils.lerp(key.intensity,day?1.55+1.45*solar:.72,.04);fill.intensity=T.MathUtils.lerp(fill.intensity,day?.58:.88,.04);scene.background.lerp(day?atlasDay:atlasNight,.04);scene.fog.color.copy(scene.background);rim.intensity=day?1.3:1.9;controls.update();for(const a of actors){a.helper.visible=$('rig').checked&&a.root.visible;const idx=actors.indexOf(a),agent=world.agents[idx],velocity=Math.hypot(agent.vx,agent.vz),walk=agent.phase;for(const b of a.bones){let n=b.name;b.rotation.set(0,0,0);if(a.m.name==='Dog'){if(n.startsWith('leg')){let i=+n[3],k=n.includes('_')?+n.split('_')[1]:0;b.rotation.z=(k===1?.12:.20)*Math.sin(walk+([0,1,1,0][i]||0)*Math.PI+k*.7)*Math.min(1,velocity/.65)}if(n.startsWith('tail'))b.rotation.y=.18*Math.sin(t*8);if(n==='jaw')b.rotation.z=-.08*(1-Math.cos(t*3))}if(a.m.name==='Orange figure'&&n.startsWith('arm')){const k=n.includes('_')?+n.split('_')[1]:0,expressive=agent.state==='greet'||agent.state==='festival'||agent.state==='answer';b.rotation.z=(expressive?[.34,.18,.09]:[.13,.08,.04])[k]*Math.sin(t*3+(n.includes('-')?0:2)+k*.6);}if(a.m.name==='Monster'&&/^(ear|spike)/.test(n))b.rotation.z=.045*Math.sin(t*3+n.length);if(a.m.name==='Flower'&&n.startsWith('stem'))b.rotation.z=.055*Math.sin(t*2);if(a.m.name==='Flower'&&n.startsWith('petal')){const j=+n.slice(5),rhythm=['greet','answer'].includes(agent.state)?3.8:1.4;b.rotation.y=.075*Math.sin(t*rhythm+j*.87)+.42*Math.exp(-3.2*Math.max(0,t-petalStrikes[j]))*Math.sin(22*Math.max(0,t-petalStrikes[j]));b.rotation.z=.035*Math.sin(t*rhythm+j*1.31);}if(n==='head'||n==='body')b.rotation.y=.06*Math.sin(t*2);if(agent.state==='build'&&a.m.name==='Orange figure'&&n.startsWith('arm')){const k=n.includes('_')?+n.split('_')[1]:0;b.rotation.z=[.32,.22,.10][k]*Math.sin(t*5+(n.includes('-')?0:Math.PI)+k*.65);}if(agent.state==='fetch'&&a.m.name==='Dog'&&n==='head')b.rotation.z=-.12+.07*Math.sin(t*4);if(agent.state==='recover'&&n==='head')b.rotation.z=-.09;}const phase=agent.phase,roam=$('roam').checked;
a.root.position.set(agent.x,a.m.name==='Floating head'?1.55:-a.restBottom*a.visualScale,agent.z);
const facing=agent.heading-(a.m.name==='Dog'?Math.PI/2:0);const desiredYaw=roam?facing:(a.m.name==='Dog'?-.45:0);a.root.rotation.y+=Math.atan2(Math.sin(desiredYaw-a.root.rotation.y),Math.cos(desiredYaw-a.root.rotation.y))*(1-Math.exp(-8*dt));
if(a.m.name==='Dog')a.root.position.y+=.045*Math.min(1,velocity)*(1-Math.cos(phase*2));
if(['Orange figure','Monster','Egg'].includes(a.m.name))a.root.position.y+=.13*Math.min(1,velocity)*Math.pow(Math.sin(phase),2);
if(a.m.name==='Floating head')a.root.position.y+=.22*Math.sin(t*2)+.55;
if(agent.state==='greet'||agent.state==='festival'||agent.state==='answer')a.root.rotation.z=.075*Math.sin(t*5+idx*.8);else a.root.rotation.z=0;
const expressive=agent.state==='greet'||agent.state==='festival'||agent.state==='answer';const breath=1+.012*Math.sin(t*2+idx);a.root.scale.set(1/Math.sqrt(breath),breath,1/Math.sqrt(breath));if(a.m.name==='Egg'&&agent.state==='recover')a.root.scale.set(1.08,.86,1.08);if(idx===world.manual.index&&agent.state==='greet'){const p=.5+.5*Math.sin(world.time*9);if(a.m.name==='Egg')a.root.scale.set(1+.16*p,1-.18*p,1+.16*p);if(a.m.name==='Floating head')a.root.position.y+=.3*p;if(a.m.name==='Flower')for(const b of a.bones)if(b.name==='bloom')b.rotation.z=.22*Math.sin(world.time*8);}a.root.scale.multiplyScalar(a.visualScale);if(a.m.name==='Floating head')a.root.rotation.z+=.08*Math.sin(t*1.4);if(expressive){for(const b of a.bones)if(b.name==='head'||b.name==='body')b.rotation.z+=.09*Math.sin(t*3+idx);}if(a.mouthParts.length){const active=['greet','festival','music','answer'].includes(agent.state);const open=active?1+.16*Math.sin(t*7):1+.035*Math.sin(t*2);for(const {mesh} of a.mouthParts)mesh.morphTargetInfluences[0]=(open-1)/.18;}a.root.updateMatrixWorld(true);camera.updateMatrixWorld(true);ray.setFromCamera(pointer,camera);for(const eye of a.eyes){const mesh=a.meshes[eye.moving[0]],bone=mesh.geometry.attributes.skinIndex.getX(0);const center=eye.ec.clone();const bind=a.bones[bone].matrixWorld.clone().multiply(a.meshes[eye.moving[0]].skeleton.boneInverses[bone]).multiply(mesh.bindMatrix);const eyeWorld=center.clone().applyMatrix4(bind);const plane=new T.Plane().setFromNormalAndCoplanarPoint(camera.getWorldDirection(new T.Vector3()),eyeWorld);let hit=ray.ray.intersectPlane(plane,new T.Vector3());if(!tracking){const target=agent.partner>=0?world.agents[agent.partner]:agent.state==='fetch'?world.ball:agent.goal;hit=target?new T.Vector3(target.x,agent.state==='fetch'?.25:1.2,target.z):null;}let direction=eye.normal.clone();if(hit){const local=hit.clone().applyMatrix4(bind.clone().invert());const delta=local.sub(eye.ec);if(delta.lengthSq()>1e-8){delta.normalize();const lateral=delta.clone().addScaledVector(eye.normal,-delta.dot(eye.normal));direction.addScaledVector(lateral,Math.min(eye.inlaid?.22:.65,1/Math.max(.01,lateral.length())));direction.normalize();}}eye.q.slerp(new T.Quaternion().setFromUnitVectors(eye.normal,direction),1-Math.exp(-12*Math.max(dt,1/120)));const q=eye.q;const scratch=new T.Vector3();const blink=1-.92*Math.pow(Math.max(0,Math.cos(t*1.37+idx*2.1)),110);eye.moving.forEach((id,k)=>{const attr=a.meshes[id].geometry.attributes.position,orig=eye.original[k];for(let j=0;j<attr.count;j++){const v=scratch.fromArray(orig,j*3).sub(eye.ec).applyQuaternion(q);v.y*=blink;v.add(eye.ec);attr.setXYZ(j,v.x,v.y,v.z)}attr.needsUpdate=true;const na=a.meshes[id].geometry.attributes.normal;for(let j=0;j<na.count;j++){const n=scratch.fromArray(eye.normals[k],j*3).applyQuaternion(q);n.y/=Math.max(.08,blink);n.normalize();na.setXYZ(j,n.x,n.y,n.z)}na.needsUpdate=true;});}if(!a.helper.visible)continue;const hp=a.helper.geometry.attributes.position;const u=new T.Vector3();a.segments.forEach(([j,i],k)=>{a.bones[j].getWorldPosition(u);hp.setXYZ(k*2,u.x,u.y,u.z);a.bones[i].getWorldPosition(u);hp.setXYZ(k*2+1,u.x,u.y,u.z)});hp.needsUpdate=true;}renderer.render(scene,camera);frameCount++;resolveClayFrame();if(photoRequested)photoCapture();});


// The material plates are derived directly from the user-generated four-tile
// reference. This module treats their visual roughness as a stylistic signal;
// it makes no false physical-calibration claim. All data is embedded offline.
const tactileState={status:'loading',detailCount:0,categoryCounts:{},seamBound:0};
const tactileAssignments=[];
const tactileOriginals=new Map();
function ensurePlanarUV(mesh,sceneScale=1){
 const g=mesh.geometry;if(!g?.getAttribute('position')||g.getAttribute('uv'))return;
 const p=g.getAttribute('position'),bounds=new T.Box3().setFromBufferAttribute(p),sz=bounds.getSize(new T.Vector3());
 // Shared rest-space projection prevents a seam at independently skinned
 // joints. Thin illustrated figures receive frontal XY coordinates.
 const horizontal=sz.y<Math.max(sz.x,sz.z)*.45;
 const uv=new Float32Array(p.count*2),scale=.34*sceneScale;
 for(let i=0;i<p.count;i++){
  uv[2*i]=(p.getX(i)-bounds.min.x)*scale;
  uv[2*i+1]=(horizontal?p.getZ(i)-bounds.min.z:p.getY(i)-bounds.min.y)*scale;
 }
 g.setAttribute('uv',new T.BufferAttribute(uv,2));
}
function makeSurfaceTile(img,quadrant){
 const size=384,c=document.createElement('canvas');c.width=c.height=size;
 const x=c.getContext('2d',{willReadFrequently:true});
 x.drawImage(img,(quadrant%2)*size,Math.floor(quadrant/2)*size,size,size,0,0,size,size);
 const data=x.getImageData(0,0,size,size);
 const al=document.createElement('canvas'),ht=document.createElement('canvas'),rf=document.createElement('canvas');
 for(const canvas of [al,ht,rf])canvas.width=canvas.height=size;
 const ap=al.getContext('2d'),hp=ht.getContext('2d'),rp=rf.getContext('2d');
 const a=ap.createImageData(size,size),h=hp.createImageData(size,size),r=rp.createImageData(size,size);
 let seam=0;
 for(let i=0;i<data.data.length;i+=4){
  const red=data.data[i],green=data.data[i+1],blue=data.data[i+2];
  const lum=.2126*red+.7152*green+.0722*blue;
  const tint=Math.max(185,Math.min(253,226+(lum-145)*.28));
  a.data[i]=a.data[i+1]=a.data[i+2]=tint;a.data[i+3]=255;
  h.data[i]=h.data[i+1]=h.data[i+2]=lum;h.data[i+3]=255;
  const rough=Math.max(205,Math.min(247,233+(lum-145)*.055));
  r.data[i]=r.data[i+1]=r.data[i+2]=rough;r.data[i+3]=255;
 }
 ap.putImageData(a,0,0);hp.putImageData(h,0,0);rp.putImageData(r,0,0);
 const t=(canvas,colour)=>{const out=new T.CanvasTexture(canvas);out.wrapS=out.wrapT=T.RepeatWrapping;out.anisotropy=Math.min(8,renderer.capabilities.getMaxAnisotropy());if(colour)out.colorSpace=T.SRGBColorSpace;return out};
 return {map:t(al,true),height:t(ht,false),rough:t(rf,false)};
}
function registerTactile(mesh,kind,tiles){
 const mat=mesh.material;if(!mat?.isMeshStandardMaterial||Array.isArray(mat))return;
 if(!tactileOriginals.has(mat))tactileOriginals.set(mat,{map:mat.map,bumpMap:mat.bumpMap,roughnessMap:mat.roughnessMap,bumpScale:mat.bumpScale,roughness:mat.roughness});
 if(!mesh.geometry.getAttribute('uv'))ensurePlanarUV(mesh,mesh.isSkinnedMesh ? .82 : 1);
 if(!mesh.geometry.getAttribute('uv'))return;
 tactileAssignments.push({mat,kind});tactileState.categoryCounts[kind]=(tactileState.categoryCounts[kind]||0)+1;
}
function applyTactileTiles(tiles){
 const mapByName={clay:tiles[0],glaze:tiles[1],terracotta:tiles[2],moss:tiles[3]};
 // Facial features remain clean and legible. Restore every previous map when
 // the viewer disables the treatment; no geometry or animation is changed.
 const actorSet=new Set();
 for(const a of actors){
  const eyes=new Set((eyeSpecs[a.m.name]||[]).flat());
  a.meshes.forEach((mesh,i)=>{
   actorSet.add(mesh);
   if(eyes.has(i)||mesh.material.color.getHex()===0x392b25)return;
   registerTactile(mesh,a.m.name==='Flower'&&i===0?'moss':'clay',tiles);
  });
 }
 scene.traverse(o=>{
  if(!o.isMesh||o===floor||actorSet.has(o)||!o.material?.isMeshStandardMaterial)return;
  const m=o.material,hsl={h:0,s:0,l:0};m.color.getHSL(hsl);
  let kind='glaze';
  if(hsl.h>.18&&hsl.h<.46&&hsl.s>.12)kind='moss';
  else if((hsl.h<.12||hsl.h>.96)&&hsl.s>.24)kind='terracotta';
  registerTactile(o,kind,tiles);
 });
 const toggle=()=>{
  const on=$('tactile')?.checked!==false;
  for(const [mat,original] of tactileOriginals){
   const a=tactileAssignments.find(x=>x.mat===mat);if(!a)continue;
   const tile=mapByName[a.kind];
   mat.map=on?tile.map:original.map;
   mat.bumpMap=on?tile.height:original.bumpMap;
   mat.roughnessMap=on?tile.rough:original.roughnessMap;
   mat.bumpScale=on?{clay:.018,glaze:.008,terracotta:.024,moss:.012}[a.kind]:original.bumpScale;
   mat.needsUpdate=true;
  }
  tactileState.status=on?'active':'disabled';tactileState.detailCount=tactileAssignments.length;
 };
 $('tactile').addEventListener('change',toggle);toggle();
}
window.clayMaterialProbe=Object.freeze({read:()=>({status:tactileState.status,materials:tactileState.detailCount,types:{...tactileState.categoryCounts},toggled:$('tactile')?.checked!==false})});
const tactileImage=new Image();
tactileImage.onload=()=>{try{const tiles=[0,1,2,3].map(k=>makeSurfaceTile(tactileImage,k));applyTactileTiles(tiles)}catch(e){tactileState.status='error: '+e.message;console.warn('Tactile material setup',e)}};
tactileImage.onerror=()=>{tactileState.status='image decode error'};
tactileImage.src='data:image/webp;base64,@@MATERIAL_ATLAS@@';

$('offline').onclick=()=>{const a=document.createElement('a');a.href=location.href;a.download='clay-world.html';a.click();};

}catch(e){document.getElementById('error').hidden=false;document.getElementById('error').textContent='Three.js could not start: '+e.message;console.error(e)}
