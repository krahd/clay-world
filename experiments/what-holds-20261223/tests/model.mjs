import assert from 'node:assert/strict';
import {createRequire} from 'node:module';
const {simulate}=createRequire(import.meta.url)('../simulation.cjs');
const a=simulate();assert.equal(a.frames.length,457);assert(a.released>0&&a.released<a.duration/a.dt);assert(a.fatigue>1080);
const xyz=(f,i)=>Array.from(f.slice(i*3,i*3+3));const initial=a.frames[0];let max=0;for(const f of a.frames){assert.equal(f.length,a.N*3);assert.deepEqual(xyz(f,a.left),xyz(initial,a.left));for(const v of f){assert(Math.abs(v)<32767);max=Math.max(max,Math.abs(v))}}
for(let n=0;n<a.released/a.sample;n++)assert.deepEqual(xyz(a.frames[n],a.right),xyz(initial,a.right));assert.notDeepEqual(xyz(a.frames.at(-1),a.right),xyz(initial,a.right));console.log(JSON.stringify({frames:a.frames.length,coordinates:a.frames.length*a.N*3,maxQuantizedCoordinate:max,releaseSeconds:a.released*a.dt}));
