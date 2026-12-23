import assert from 'node:assert/strict';
import * as THREE from '../vendor/three.module.min.js';
import {create,tick} from '../src/model.mjs';
import {buildBody,castMap,GROUND,SHADOW_X,SHADOW_Y} from '../src/visual.mjs';
const s=create(),ray=new THREE.Raycaster(),mesh=new THREE.Mesh(new THREE.BufferGeometry(),new THREE.MeshBasicMaterial({side:THREE.DoubleSide}));
function inspect(){const b=buildBody(THREE,s);mesh.geometry=b.g;mesh.updateMatrixWorld(true);const shadow=castMap(b.g),dir=new THREE.Vector3(-SHADOW_X,-SHADOW_Y,1).normalize();let lit=0,dark=0,matched=0,n=0;for(let j=0;j<31;j++)for(let i=0;i<43;i++){const x=-1.05+i*.067,y=-1.05+j*.07;ray.set(new THREE.Vector3(x,y,GROUND),dir);const hit=ray.intersectObject(mesh).length>0,shade=shadow.sample(x,y,GROUND,0)>0;if(hit)dark++;else lit++;if(hit===shade)matched++;n++;}assert(dark>100&&lit>100);assert(matched/n>.97);return {parts:b.parts,lit,dark,matched,n};}
const initial=inspect();for(let i=0;i<1800;i++)tick(s);const dry=inspect();assert(dry.parts>initial.parts);console.log(JSON.stringify({initial,dry}));
