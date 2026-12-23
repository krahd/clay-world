(function(root){'use strict';
const clamp=(x,a,b)=>Math.min(b,Math.max(a,x));
const edge=y=> 344+12*Math.sin(y*.036)+7*Math.sin(y*.083+1.1)+3*Math.sin(y*.19);
function separation(x,y){let g=0,min=Infinity,n=0;for(let v=105;v<=395;v+=2){let u=v-y;if(u<105||u>395)continue;let d=edge(u)+x-edge(v);min=Math.min(min,d);g+=Math.exp(-Math.max(0,d)/23);n++;}return {coupling:g/146,min,overlap:n/146};}
function position(x,y){y=clamp(y,-115,115);let min=separation(0,y).min;return {x:clamp(x,5-min,190),y};}
function modes(c){return [132,199,281].flatMap((f,i)=>{let det=[1.6,2.3,3.1][i],k=[7,10,14][i]*c,s=Math.hypot(det/2,k);return [f-s,f+s];});}
root.Gap={edge,separation,position,modes};if(typeof module!=='undefined')module.exports=root.Gap;
})(typeof globalThis!=='undefined'?globalThis:this);
