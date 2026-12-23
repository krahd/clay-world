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
  const moisture=s.wet[i], gap=s.gap[i], lip=s.lip[i], grain=s.grain[i], warm=.5+.5*Math.sin(x*.016+y*.021+2*Math.sin(y*.022));
  // Exposed dry kaolin is pale; the same body darkens where water is retained.
  // Fissure interiors have no specular response. Their dark tone is material,
  // not a pre-drawn line or separate overlay.
  const lit=.52+.61*Math.max(0,dot)*shade+.12*moisture*Math.max(0,dot)**5;
  const red=(205+warm*20-moisture*94+grain*19+lip*4)*(1-.86*gap);
  const green=(189+warm*16-moisture*87+grain*18+lip*3)*(1-.90*gap);
  const blue=(165+warm*13-moisture*73+grain*17+lip*2)*(1-.91*gap);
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
