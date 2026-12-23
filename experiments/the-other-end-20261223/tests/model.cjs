const assert=require('node:assert/strict');const {start,end,pull,legal,L}=require('../model.js');
let n=0;function check(s){assert(legal(s));let a=end(s,-1),b=end(s,1);assert(Math.abs(Math.hypot(a[0]-b[0],a[1]-b[1])-L)<1e-8);n++}
let s=start();check(s);
for(let [k,x,y] of [[-1,338,330],[1,140,330],[-1,520,330],[-1,730,330],[1,680,420]]){s=pull(s,k,x,y,check);check(s)}assert(s.x>470);
// Blocked crossing far from doorway.
let t=start();t=pull(t,-1,340,130,check);t=pull(t,-1,780,130,check);assert(t.x<430);
// Fuzz legal sampled states with both ends, including out-of-view targets.
let seed=347;function random(){seed=(Math.imul(seed,1664525)+1013904223)>>>0;return seed/2**32}
for(let i=0;i<750;i++){s=pull(s,random()<.5?-1:1,random()*1100-100,random()*860-100,check);check(s)}
console.log(n,'legal sampled poses, exact rigid length; threshold traversal and blocked off-door crossing');
