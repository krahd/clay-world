(function(root){
 const W=840,H=560,CW=420,CH=280;
 const defaults=[[210,140],[210,140],[210,140],[210,140]];
 const clamp=(v,max)=>Math.max(0,Math.min(max,Math.round(v)));
 function aperture(x,y){return [clamp(x-CW/2,W-CW),clamp(y-CH/2,H-CH)]}
 function move(p,dx,dy){return [clamp(p[0]+dx,W-CW),clamp(p[1]+dy,H-CH)]}
 function rectangles(p,mode){const [x,y]=p;if(mode==='kept')return [[x,y,CW,CH]];if(mode==='omitted')return [[0,0,W,y],[0,y+CH,W,H-y-CH],[0,y,x,CH],[x+CW,y,W-x-CW,CH]].filter(r=>r[2]>0&&r[3]>0);return [[0,0,W,H]]}
 // The final right-hand strip starts at x+CW and ends at W.
 const api={W,H,CW,CH,defaults,aperture,move,rectangles};if(typeof module!=='undefined')module.exports=api;else root.RecordModel=api;
})(globalThis);
