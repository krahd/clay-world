(function(g){
'use strict';
const duration=44, motionEnd=24, delay=11, pivot={x:595,y:-170}, length=760;
function smooth(x){x=Math.max(0,Math.min(1,x));return x*x*(3-2*x);}
function angle(t){
 if(t<=3)return -.43;
 if(t>=motionEnd)return 0;
 const u=t-3, envelope=1-smooth(u/21);
 return -.43*envelope*Math.cos(2*Math.PI*u/7.8);
}
function shadowTime(t){return Math.max(0,t-delay);}
function pose(a){return {x:pivot.x+Math.sin(a)*length,y:pivot.y+Math.cos(a)*length,a};}
function at(t,coherent=false){t=Math.max(0,Math.min(duration,t));let a=angle(coherent?t:shadowTime(t)),b=angle(t);return {t,body:pose(a),shadow:pose(b)};}
const M={duration,motionEnd,delay,pivot,length,angle,shadowTime,pose,at};if(typeof module!=='undefined')module.exports=M;else g.M=M;
})(typeof globalThis!=='undefined'?globalThis:this);
