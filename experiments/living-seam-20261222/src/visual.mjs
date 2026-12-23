import {N,relief} from './model.mjs';
const clampColor=(v,a,b)=>Math.max(a,Math.min(b,v));
// Raking light, actual surface normals, cast occlusion and pigment in recesses.
// Both native and software views use the same coloured relief.
export function colour(s,h,rgba){
 const step=2/(N-1),lx=-.58,ly=-.55,lz=.60,scale=1/step;
 for(let y=0;y<N;y++)for(let x=0;x<N;x++){
  const i=y*N+x,j=i*4;if(!s.mask[i]){rgba[j+3]=0;continue;}
  const z=h[i],left=x? h[i-1]:z,right=x<N-1?h[i+1]:z,up=y?h[i-N]:z,down=y<N-1?h[i+N]:z;
  const dx=(right-left)*scale*.5,dy=(down-up)*scale*.5,inv=1/Math.sqrt(1+dx*dx+dy*dy),dot=(-dx*lx-dy*ly+lz)*inv;
  let shade=1;for(const d of [3,8,16,27]){if(x<d||y<d)break;const other=h[i-d*N-d];const diff=other-z-d*step*.79;if(diff>0)shade=Math.min(shade,1-clampColor(diff*8,0,.77));}
  const cut=clampColor(-(s.user[i]+s.traces[i]+s.live[i]*.35)*4.6,0,.60);
  const raised=clampColor((s.live[i]+s.traces[i]*.45)*3.7,0,.40),grain=s.grain[i],warm=.5+.5*Math.sin(x*.022+y*.016+2*Math.sin(y*.029));
  const lit=.49+.64*Math.max(0,dot)*shade+.09*Math.max(0,dot)*Math.max(0,dot);
  // A muted iron-rich slip on a pale body, brighter on pushed-up ridges.
  const red=112+warm*25+raised*95-cut*48+grain*12;
  const green=144+warm*17+raised*83-cut*63+grain*13;
  const blue=137+warm*10+raised*69-cut*56+grain*12;
  rgba[j]=clampColor(red*lit,0,255);rgba[j+1]=clampColor(green*lit,0,255);rgba[j+2]=clampColor(blue*lit,0,255);rgba[j+3]=Math.round(s.edge[i]*255);
 }
}
export function makeNative(THREE,host,source){
 let renderer=null;
 try{
  const canvas=document.createElement('canvas');const gl=canvas.getContext('webgl2',{alpha:true,antialias:true});if(!gl)return null;
  renderer=new THREE.WebGLRenderer({canvas,context:gl,alpha:true,antialias:true});renderer.setClearColor(0,0);renderer.setPixelRatio(Math.min(devicePixelRatio,2));
  const scene=new THREE.Scene(), camera=new THREE.OrthographicCamera(-1,1,1,-1,.1,20);camera.position.set(0,0,5);
  const geometry=new THREE.PlaneGeometry(2,2,N-1,N-1),texture=new THREE.CanvasTexture(source);texture.colorSpace=THREE.SRGBColorSpace;texture.generateMipmaps=false;texture.minFilter=THREE.LinearFilter;texture.magFilter=THREE.LinearFilter;
  const material=new THREE.MeshBasicMaterial({map:texture,transparent:true,toneMapped:false,depthWrite:false});const mesh=new THREE.Mesh(geometry,material);scene.add(mesh);
  canvas.setAttribute('aria-hidden','true');host.appendChild(canvas);
  const resize=()=>{const w=host.clientWidth;renderer.setSize(w,w,false);};resize();
  return {canvas,resize,draw(h){const p=geometry.attributes.position;for(let i=0;i<h.length;i++)p.array[i*3+2]=h[i];p.needsUpdate=true;texture.needsUpdate=true;renderer.render(scene,camera);},dispose(){geometry.dispose();material.dispose();texture.dispose();renderer.dispose();canvas.remove();}};
 }catch(e){renderer?.dispose();return null;}
}
