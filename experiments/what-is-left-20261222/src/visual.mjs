import {radius} from "./model.mjs";
// A true discontinuous surface: each triangle is divided into three dual cells.
// Vertices at an intact edge share the same displacement; at a failed edge
// they belong to their own side. The remaining gap is geometry, not pigment.
export function buildBody(THREE,s){
 const {nodes,edges,tri}=s,positions=[],colours=[],indices=[],owners=[],parts=[];
 const seen=new Int32Array(nodes.length).fill(-1);
 for(let i=0;i<nodes.length;i++){if(seen[i]>=0)continue;const id=parts.length,q=[i];seen[i]=id;for(let k=0;k<q.length;k++)for(const ei of nodes[q[k]].bonds){const e=edges[ei];if(e.broken)continue;const n=e.a===q[k]?e.b:e.a;if(seen[n]<0){seen[n]=id;q.push(n);}}let x=0,y=0,m=0;for(const n of q){x+=nodes[n].x;y+=nodes[n].y;m+=nodes[n].m;}parts.push({x:x/q.length,y:y/q.length,m:m/q.length,n:q.length});}
 // Reposition the dual vertices in their original triangles, rather than
 // drawing the hexagonal lattice at the scale of the artwork. Shared edge
 // intersections are calculated once and used by both material faces.
 const boundary=new Set(),vpos=nodes.map(p=>[p.x,p.y]);
 for(const e of edges)if(e.ts.length===1){boundary.add(e.a);boundary.add(e.b);}
 for(const i of boundary){const p=nodes[i],t=Math.atan2(p.y,p.x),r=radius(t)-.004;vpos[i]=[r*Math.cos(t),r*Math.sin(t)];}
 const centers=tri.map(t=>[(vpos[t.a][0]+vpos[t.b][0]+vpos[t.c][0])/3,(vpos[t.a][1]+vpos[t.b][1]+vpos[t.c][1])/3]);
 let smooth=centers;
 for(let it=0;it<4;it++)smooth=smooth.map((p,i)=>{const t=tri[i],neighbours=[];for(const ei of t.edges){const e=edges[ei];if(e.broken&&e.ts.length===2)neighbours.push(e.ts[0]===i?e.ts[1]:e.ts[0]);}if(neighbours.length!==2||t.cracks!==2)return p;const a=smooth[neighbours[0]],b=smooth[neighbours[1]],x=.50*p[0]+.25*(a[0]+b[0]),y=.50*p[1]+.25*(a[1]+b[1]),c=centers[i];
 // All three wedges retain positive area: limit movement to an interior
 // barycentric region (weights at least 0.10).
 const [u,v,w]=[vpos[t.a],vpos[t.b],vpos[t.c]],den=(v[1]-w[1])*(u[0]-w[0])+(w[0]-v[0])*(u[1]-w[1]);if(Math.abs(den)<1e-8)return c;const A=((v[1]-w[1])*(x-w[0])+(w[0]-v[0])*(y-w[1]))/den,B=((w[1]-u[1])*(x-w[0])+(u[0]-w[0])*(y-w[1]))/den,C=1-A-B;if(Math.min(A,B,C)<.10){const f=Math.min(1,(1/3-.10)/(1/3-Math.min(A,B,C)));return [c[0]+f*(x-c[0]),c[1]+f*(y-c[1])];}return [x,y];});
 const mids=edges.map(e=>{const a=vpos[e.a],b=vpos[e.b],x=(a[0]+b[0])/2,y=(a[1]+b[1])/2;if(e.ts.length===1){const t=Math.atan2(y,x),r=radius(t)-.004;return [r*Math.cos(t),r*Math.sin(t)];}if(!e.broken)return [x,y];const p=smooth[e.ts[0]],q=smooth[e.ts[1]],dx=b[0]-a[0],dy=b[1]-a[1],ex=q[0]-p[0],ey=q[1]-p[1],den=dx*ey-dy*ex;if(Math.abs(den)<1e-8)return [x,y];const f=Math.max(.12,Math.min(.88,((p[0]-a[0])*ey-(p[1]-a[1])*ex)/den));return [a[0]+f*dx,a[1]+f*dy];});
 function point(x,y,ns){let dx=0,dy=0,m=0;for(const n of ns){dx+=nodes[n].px-nodes[n].x;dy+=nodes[n].py-nodes[n].y;m+=nodes[n].m;}dx/=ns.length;dy/=ns.length;m/=ns.length;const comp=parts[seen[ns[0]]],dry=1-comp.m;
 // Free islands lift unevenly at their edges. The tilt is a stylisation of
 // the material curl, not a prediction of an actual clay experiment.
 const split=parts.length>1?dry*Math.min(1,220/comp.n):0,rx=x-comp.x,ry=y-comp.y;
 const z=.020*(1-x*x-y*y)+.002*Math.sin(x*17+y*11)+split*(.055+.17*rx*Math.sin(comp.x*8+comp.y*3)+.16*ry*Math.cos(comp.y*7));
 const drift=split*.028;return [x+dx+drift*comp.x,-y-dy-drift*comp.y,z,m];}
 function pigment(v,side=false){const [x,y,z,m]=v,grain=.011*Math.sin(x*53+y*67+2*Math.sin(y*14))+.013*Math.cos(y*39-x*53+2*Math.sin(x*19))+.022*Math.sin(x*12+y*21+2*Math.cos(y*3));return [.77-.34*m+grain,.70-.32*m+grain,.59-.27*m+grain].map(x=>Math.max(0,x*(side?.64:1)));}
 function face(a,b,c,owner,side=false){const k=positions.length/3;for(const v of [a,b,c]){positions.push(...v.slice(0,3));colours.push(...pigment(v,side));}indices.push(k,k+1,k+2);owners.push(owner);}
 function side(a,b,owner){const aa=[a[0],a[1],a[2]-.044,a[3]],bb=[b[0],b[1],b[2]-.044,b[3]];face(a,aa,b,owner,true);face(b,aa,bb,owner,true);}
 for(let ti=0;ti<tri.length;ti++){const t=tri[ti],ids=[t.a,t.b,t.c],es=t.edges,[x,y]=smooth[ti];
 for(let j=0;j<3;j++){const a=ids[j],b=ids[(j+1)%3],c=ids[(j+2)%3],p=nodes[a],q=nodes[b],r=nodes[c],ab=edges[es[j]],ca=edges[es[(j+2)%3]],bc=edges[es[(j+1)%3]];
 let group=[a];if(!ab.broken||(!ca.broken&&!bc.broken))group.push(b);if(!ca.broken||(!ab.broken&&!bc.broken))group.push(c);
 const v=point(...vpos[a],[a]),m1=point(...mids[es[j]],ab.broken?[a]:[a,b]),m2=point(...mids[es[(j+2)%3]],ca.broken?[a]:[a,c]),o=point(x,y,group);
 // XY converted to Y-up. Ensure positive top face orientation.
 if((m1[0]-v[0])*(o[1]-v[1])-(m1[1]-v[1])*(o[0]-v[0])>0){face(v,m1,o,a);face(v,o,m2,a);}else{face(v,o,m1,a);face(v,m2,o,a);}
 if(ab.broken)side(m1,o,a);if(ca.broken)side(o,m2,a);if(ab.ts.length===1)side(v,m1,a);if(ca.ts.length===1)side(m2,v,a);
 }}
 const g=new THREE.BufferGeometry();g.setAttribute('position',new THREE.Float32BufferAttribute(positions,3));g.setAttribute('color',new THREE.Float32BufferAttribute(colours,3));g.setIndex(indices);g.computeVertexNormals();return {g,owners,parts:parts.length};
}
export function makeSoftware(THREE,canvas,camera,objects){
 const ctx=canvas.getContext('2d',{alpha:true}),w=canvas.width,h=canvas.height,img=ctx.createImageData(w,h),zbuf=new Float32Array(w*h),v=new THREE.Vector3(),nn=new THREE.Vector3(),normalMat=new THREE.Matrix3(),light=new THREE.Vector3(-.6,.75,.8).normalize();
 function draw(values){img.data.fill(0);zbuf.fill(Infinity);for(let side=0;side<objects.length;side++){
  const m=objects[side];m.updateMatrixWorld(true);normalMat.getNormalMatrix(m.matrixWorld);const g=m.geometry,p=g.attributes.position,n=g.attributes.normal,c=g.attributes.color,ix=g.index.array,count=p.count;const xs=new Float32Array(count),ys=new Float32Array(count),zs=new Float32Array(count),rgb=new Float32Array(count*3);
  for(let i=0;i<count;i++){v.fromBufferAttribute(p,i).applyMatrix4(m.matrixWorld).project(camera);xs[i]=(v.x*.5+.5)*w;ys[i]=(.5-v.y*.5)*h;zs[i]=v.z;nn.fromBufferAttribute(n,i).applyMatrix3(normalMat).normalize();const diffuse=Math.max(0,nn.dot(light)),fill=Math.max(0,nn.x*.55+.1),lit=.30+.91*diffuse+.22*fill;for(let k=0;k<3;k++)rgb[i*3+k]=Math.min(255,Math.max(0,c.array[i*3+k]*lit*255));}
  for(let j=0;j<ix.length;j+=3){const a=ix[j],b=ix[j+1],c=ix[j+2],ax=xs[a],ay=ys[a],bx=xs[b],by=ys[b],cx=xs[c],cy=ys[c];const den=(by-cy)*(ax-cx)+(cx-bx)*(ay-cy);if(Math.abs(den)<1e-5)continue;const minx=Math.max(0,Math.floor(Math.min(ax,bx,cx))),maxx=Math.min(w-1,Math.ceil(Math.max(ax,bx,cx))),miny=Math.max(0,Math.floor(Math.min(ay,by,cy))),maxy=Math.min(h-1,Math.ceil(Math.max(ay,by,cy)));for(let y=miny;y<=maxy;y++)for(let x=minx;x<=maxx;x++){const u=((by-cy)*(x+.5-cx)+(cx-bx)*(y+.5-cy))/den, v=((cy-ay)*(x+.5-cx)+(ax-cx)*(y+.5-cy))/den, t=1-u-v;if(u<0||v<0||t<0)continue;const z=u*zs[a]+v*zs[b]+t*zs[c],k=y*w+x;if(z>=zbuf[k])continue;zbuf[k]=z;const noise=(((x*19349663)^(y*83492791))&255)/255-.5;for(let ch=0;ch<3;ch++)img.data[k*4+ch]=u*rgb[a*3+ch]+v*rgb[b*3+ch]+t*rgb[c*3+ch]+noise*10;img.data[k*4+3]=255;}}
 }ctx.putImageData(img,0,0);}
 return {draw};
}
