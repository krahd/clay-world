// Both renderers share the same actual hollow vessel geometry and pose.
export function bodies(THREE){
 const group=new THREE.Group(),objects=[];
 const profile=[[.02,-.94],[.30,-.93],[.52,-.81],[.68,-.56],[.72,-.25],[.67,.06],[.57,.39],[.51,.65],[.55,.84],[.52,.90],[.45,.90],[.43,.82],[.43,.62],[.47,.39],[.57,.06],[.62,-.26],[.56,-.55],[.40,-.72],[.20,-.78],[.02,-.79]];
 function profileAt(t){const n=profile.length-1,p=t*n,i=Math.min(n-1,Math.floor(p)),f=p-i;return [0,1].map(k=>{const a=profile[Math.max(0,i-1)][k],b=profile[i][k],c=profile[i+1][k],d=profile[Math.min(n,i+2)][k];return b+.5*f*(c-a+f*(2*a-5*b+4*c-d+f*(3*(b-c)+d-a)));});}
 for(let side=0;side<2;side++){
  const pos=[],colors=[],idx=[],rings=55,around=80;const base=side===0?[.69,.38,.235]:[.36,.49,.48];
  for(let j=0;j<=rings;j++){let t=j/rings;const [rad,h]=profileAt(t);for(let i=0;i<=around;i++){const a=i/around*Math.PI*2,warp=1+.105*Math.sin(3*a+.8*side+2*h)+.043*Math.sin(7*a-3*h),rim=Math.exp(-(((h-.88)/.17)**2));const y=h+rim*(.09*Math.sin(3*a+side)+.034*Math.cos(5*a));const r=Math.max(.008,rad*warp);const lean=.10*Math.sin(h*2.2+side);pos.push(r*Math.cos(a)+lean,y,r*Math.sin(a)*(.85+side*.09));const grain=.026*Math.sin(a*51+h*31)*Math.cos(h*47-a*27)+.033*Math.sin(8*a+h*8)+.019*Math.cos(17*a-h*19),stripe=.028*Math.cos(32*h+2*Math.sin(a*4));colors.push(...base.map((x,k)=>Math.max(0,x+grain+stripe*(1-k*.18)-(t>.55?.045:0))));}}
  for(let j=0;j<rings;j++)for(let i=0;i<around;i++){const a=j*(around+1)+i,b=a+around+1;idx.push(a,b,a+1,b,b+1,a+1);}
  const g=new THREE.BufferGeometry();g.setAttribute('position',new THREE.Float32BufferAttribute(pos,3));g.setAttribute('color',new THREE.Float32BufferAttribute(colors,3));g.setIndex(idx);g.computeVertexNormals();
  // Weld duplicated angular seam normals for smooth software and native shading.
  const n=g.attributes.normal;for(let j=0;j<=rings;j++){let a=j*(around+1),b=a+around;const v=new THREE.Vector3(n.getX(a)+n.getX(b),n.getY(a)+n.getY(b),n.getZ(a)+n.getZ(b)).normalize();n.setXYZ(a,v.x,v.y,v.z);n.setXYZ(b,v.x,v.y,v.z);}
  const mesh=new THREE.Mesh(g,new THREE.MeshStandardMaterial({vertexColors:true,roughness:.88,metalness:0,side:THREE.DoubleSide}));mesh.position.set(side===0?-1.0:1.0,side===0?.12:-.08,0);mesh.rotation.set(.34,side===0?-.3:.7,side===0?-.38:.43);mesh.scale.setScalar(side===0?1.07:.94);group.add(mesh);objects.push(mesh);
 }
 return {group,objects};
}
export function pose(objects,values,held){objects.forEach((m,i)=>{const e=values[i],s=i===0?1.07:.94;m.scale.set(s*(1+.045*e),s*(1-.025*e),s*(1+.045*e));m.rotation.z=(i===0?-.38:.43)+(i===0?1:-1)*.025*e;m.rotation.x=.34+.025*e;m.position.y=(i===0?.12:-.08)+.038*e;m.material.emissive.setRGB(.028*e,.021*e,.016*e);});}
export function makeSoftware(THREE,canvas,camera,objects){
 const ctx=canvas.getContext('2d',{alpha:true}),w=canvas.width,h=canvas.height,img=ctx.createImageData(w,h),zbuf=new Float32Array(w*h),v=new THREE.Vector3(),nn=new THREE.Vector3(),normalMat=new THREE.Matrix3(),light=new THREE.Vector3(-.6,.75,.8).normalize();
 function draw(values){img.data.fill(0);zbuf.fill(Infinity);for(let side=0;side<objects.length;side++){
  const m=objects[side];m.updateMatrixWorld(true);normalMat.getNormalMatrix(m.matrixWorld);const g=m.geometry,p=g.attributes.position,n=g.attributes.normal,c=g.attributes.color,ix=g.index.array,count=p.count;const xs=new Float32Array(count),ys=new Float32Array(count),zs=new Float32Array(count),rgb=new Float32Array(count*3);
  for(let i=0;i<count;i++){v.fromBufferAttribute(p,i).applyMatrix4(m.matrixWorld).project(camera);xs[i]=(v.x*.5+.5)*w;ys[i]=(.5-v.y*.5)*h;zs[i]=v.z;nn.fromBufferAttribute(n,i).applyMatrix3(normalMat).normalize();const diffuse=Math.max(0,nn.dot(light)),fill=Math.max(0,nn.x*.55+.1),lit=.30+.91*diffuse+.22*fill+.12*values[side];for(let k=0;k<3;k++)rgb[i*3+k]=Math.min(255,Math.max(0,c.array[i*3+k]*lit*255));}
  for(let j=0;j<ix.length;j+=3){const a=ix[j],b=ix[j+1],c=ix[j+2],ax=xs[a],ay=ys[a],bx=xs[b],by=ys[b],cx=xs[c],cy=ys[c];const den=(by-cy)*(ax-cx)+(cx-bx)*(ay-cy);if(Math.abs(den)<1e-5)continue;const minx=Math.max(0,Math.floor(Math.min(ax,bx,cx))),maxx=Math.min(w-1,Math.ceil(Math.max(ax,bx,cx))),miny=Math.max(0,Math.floor(Math.min(ay,by,cy))),maxy=Math.min(h-1,Math.ceil(Math.max(ay,by,cy)));for(let y=miny;y<=maxy;y++)for(let x=minx;x<=maxx;x++){const u=((by-cy)*(x+.5-cx)+(cx-bx)*(y+.5-cy))/den, v=((cy-ay)*(x+.5-cx)+(ax-cx)*(y+.5-cy))/den, t=1-u-v;if(u<0||v<0||t<0)continue;const z=u*zs[a]+v*zs[b]+t*zs[c],k=y*w+x;if(z>=zbuf[k])continue;zbuf[k]=z;const noise=(((x*19349663)^(y*83492791))&255)/255-.5;for(let ch=0;ch<3;ch++)img.data[k*4+ch]=u*rgb[a*3+ch]+v*rgb[b*3+ch]+t*rgb[c*3+ch]+noise*8;img.data[k*4+3]=255;}}
 }ctx.putImageData(img,0,0);}
 return {draw};
}
