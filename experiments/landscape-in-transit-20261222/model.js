// An interval of constant arc length traverses one open continuous path.
(function(root,factory){const m=factory(); if(typeof module==='object')module.exports=m;else root.Transit=m})(typeof globalThis==='object'?globalThis:this,()=>{
const rows=122, fraction=.36, duration=94;
function state(seconds,total=1){const t=Math.max(0,Math.min(duration,seconds)), span=total*fraction; const front=(total+span)*t/duration; return {head:Math.min(total,front),tail:Math.max(0,Math.min(total,front-span)),ended:t===duration};}
function segment(start,end,head,tail){const a=Math.max(start,tail),b=Math.min(end,head);return b>a?[a-start,b-start]:null;}
return {rows,fraction,duration,state,segment};
});
