/** Native geometry and causal acoustic response for the Listening Garden. */
import fs from 'node:fs';import assert from 'node:assert/strict';
const root=new URL('../',import.meta.url),read=p=>fs.readFileSync(new URL(p,root),'utf8');
const vendor=['vendor/three/three.module.min-00.txt','vendor/three/three.module.min-01.txt'].map(read).join('');
const T=await import('data:text/javascript;base64,'+Buffer.from(vendor).toString('base64'));
const src=read('src/scene.js'),start=src.indexOf('function vesselGeometry('),end=src.indexOf('const listeningVessels=',start);
assert.ok(start>=0&&end>start);
const {vesselGeometry,listeningResponse}=new Function(src.slice(start,end)+';return {vesselGeometry,listeningResponse}')();
assert.equal(T.REVISION,'170');
for(const site of [[-6.65,-1.35,0xa06e58,0x214d55,1.04],[6.35,-3.85,0xd7bc91,0x284f66,1.12],[6.55,2.1,0x728d84,0x754e69,.84]]){
 const g=vesselGeometry(T,site),p=g.getAttribute('position'),n=g.getAttribute('normal'),c=g.getAttribute('color');
 assert.equal(p.count,49*23);assert.equal(n.count,p.count);assert.equal(c.count,p.count);
 assert.ok([...p.array,...n.array,...c.array].every(Number.isFinite));assert.ok(g.boundingBox.max.y>1.6&&g.boundingBox.min.y===0);
 const v=new T.Vector3(),w=new T.Vector3(),u=new T.Vector3();let minArea=Infinity;
 for(let i=0;i<g.index.count;i+=3){v.fromBufferAttribute(p,g.index.getX(i));w.fromBufferAttribute(p,g.index.getX(i+1));u.fromBufferAttribute(p,g.index.getX(i+2));minArea=Math.min(minArea,w.sub(v).cross(u.sub(v)).length());}
 assert.ok(minArea>1e-7,'degenerate surface');g.dispose();
}
const hit={serial:17,x:0,z:0,time:5,energy:.65},delay=.08+5*.047;
assert.deepEqual(listeningResponse([hit],5+delay-.001,3,4),{energy:0,serials:[]});
const near=listeningResponse([hit],5+delay+.05,3,4),later=listeningResponse([hit],5+delay+.5,3,4);
assert.deepEqual(near.serials,[17]);assert.ok(near.energy>later.energy&&later.energy>0);
assert.equal(listeningResponse([hit],8,3,4).energy,0);assert.ok(listeningResponse(Array(48).fill(hit),5+delay+.05,3,4).energy<=1);
console.log('Three native vessel meshes, finite nondegenerate geometry and bounded causal acoustic response passed.');
