import assert from 'node:assert/strict';
import * as THREE from '../vendor/three.module.min.js';
import {create,tick} from '../src/model.mjs';
import {buildBody} from '../src/visual.mjs';
const s=create(),ray=new THREE.Raycaster(),m=new THREE.Mesh(new THREE.BufferGeometry(),new THREE.MeshBasicMaterial({side:THREE.DoubleSide}));m.updateMatrixWorld(true);
function inspect(){const b=buildBody(THREE,s);m.geometry.dispose();m.geometry=b.g;assert.equal(b.g.index.count/3,b.owners.length);assert(b.g.attributes.position.array.every(Number.isFinite));assert(b.g.attributes.normal.array.every(Number.isFinite));assert(b.owners.every(i=>Number.isInteger(i)&&i>=0&&i<s.nodes.length));return b;}
const a=inspect();assert.equal(a.parts,1);let sample=[];for(let j=0;j<s.tri.length;j+=9){const t=s.tri[j],p=[t.a,t.b,t.c].map(i=>s.nodes[i]);const x=p.reduce((n,p)=>n+p.x,0)/3,y=-p.reduce((n,p)=>n+p.y,0)/3;ray.set(new THREE.Vector3(x,y,2),new THREE.Vector3(0,0,-1));const hits=ray.intersectObject(m);if(hits.length)sample.push([x,y]);}
for(let i=0;i<1800;i++)tick(s);const b=inspect();let voids=0;for(const [x,y] of sample){ray.set(new THREE.Vector3(x,y,2),new THREE.Vector3(0,0,-1));if(!ray.intersectObject(m).length)voids++;}assert(b.parts>1);assert(voids>0);assert(s.broken>100);console.log(JSON.stringify({initialParts:a.parts,finalParts:b.parts,initialCoveredSamples:sample.length,nowVoidSamples:voids,broken:s.broken,validOwnerMapping:true,finite:true}));
