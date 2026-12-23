'use strict';
const canvas=document.querySelector('canvas'), ctx=canvas.getContext('2d',{alpha:false});
const play=document.getElementById('play'), restart=document.getElementById('restart');
const reduced=matchMedia('(prefers-reduced-motion: reduce)').matches;
let ready=false,t=0,running=!reduced,last=null,previous=NaN;
const assets={};
function load(key,src){return new Promise((resolve,reject)=>{let im=new Image();im.onload=()=>{assets[key]=im;resolve()};im.onerror=reject;im.src=src;});}
function cord(p,q,stroke,width,context=ctx){context.beginPath();context.moveTo(p.x,p.y);context.lineTo(q.x,q.y);context.lineWidth=width;context.strokeStyle=stroke;context.stroke();}
const scale=295;
const mask=document.createElement("canvas");mask.width=1440;mask.height=960;const mx=mask.getContext("2d");
function draw(time,coherent=false){
 const s=M.at(time,coherent);ctx.drawImage(assets.wall,0,0,1440,960);
 const offset={x:202,y:115},p={x:M.pivot.x+offset.x,y:M.pivot.y+offset.y};
 const q={x:s.shadow.x+offset.x,y:s.shadow.y+offset.y};
 // Shadow and cord have the same pose from a different moment.
 mx.clearRect(0,0,1440,960);mx.save();mx.filter='blur(2.1px)';cord(p,q,'#221a16',3.7,mx);mx.filter='none';
 mx.translate(q.x,q.y);mx.rotate(-s.shadow.a);mx.drawImage(assets.shadow,-scale*.53,-scale*.52,scale*1.06,scale*1.06);mx.restore();
 ctx.save();ctx.globalCompositeOperation='multiply';ctx.globalAlpha=.60;ctx.drawImage(mask,0,0);ctx.restore();
 // Fine highlights on twisted suspension thread.
 ctx.save();ctx.lineCap='round';cord(M.pivot,s.body,'#45362c',2.6);
 ctx.globalAlpha=.55;cord({x:M.pivot.x-.8,y:M.pivot.y},{x:s.body.x-.8,y:s.body.y},'#c3b5a0',.8);ctx.restore();
 ctx.save();ctx.translate(s.body.x,s.body.y);ctx.rotate(-s.body.a);ctx.drawImage(assets.weight,-scale/2,-scale/2,scale,scale);ctx.restore();
}
function label(){play.textContent=running?'Pause':t>=M.duration?'Replay':'Play';play.setAttribute('aria-label',play.textContent);}
function toggle(){if(!ready)return;if(t>=M.duration)t=0;running=!running;last=null;label();}
function reset(){t=0;last=null;running=!reduced;draw(t);previous=t;label();}
play.addEventListener('click',toggle);restart.addEventListener('click',reset);
function frame(now){if(running){if(last!==null)t=Math.min(M.duration,t+Math.min(.1,(now-last)/1000));last=now;if(t>=M.duration){running=false;label();}}else last=null;if(t!==previous){draw(t);previous=t;}requestAnimationFrame(frame);}
Promise.all(Object.entries(ASSET_DATA).map(([key,src])=>load(key,src))).then(()=>{ready=true;draw(0);label();document.querySelector('main').classList.add('ready');requestAnimationFrame(frame);}).catch(()=>{document.querySelector('#status').textContent='The image could not be loaded.';});
