const c=document.querySelector('#stage'),ctx=c.getContext('2d'),pause=document.querySelector('#pause'),status=document.querySelector('#status');
const paper=document.createElement('canvas');paper.width=W;paper.height=H;const pc=paper.getContext('2d'),line=pc.createImageData(W,1),blank=document.createElement('canvas');blank.width=W;blank.height=H;const bc=blank.getContext('2d'),blankImage=bc.createImageData(W,H);
for(let y=0;y<H;y++)for(let x=0;x<W;x++){const k=(y*W+x)*4,grain=(hash(x,y+999)-.5)*9+2*Math.sin(x*.053+y*.08);blankImage.data[k]=242+grain;blankImage.data[k+1]=232+grain;blankImage.data[k+2]=209+grain;blankImage.data[k+3]=255;}bc.putImageData(blankImage,0,0);
let paintedModel=null,paintedRows=0;
const PX=55,PY=126,PW=390,PH=416;
let m=create(),held=null,stopped=false,last=0,acc=0,dirty=true;
function draw(){
 ctx.clearRect(0,0,500,600);const bg=ctx.createLinearGradient(0,0,500,600);bg.addColorStop(0,'#302e28');bg.addColorStop(1,'#1e201d');ctx.fillStyle=bg;ctx.fillRect(0,0,500,600);
 // Compute each new paper row once. Texture travels with the sheet, not the viewport.
 if(paintedModel!==m||paintedRows>m.row){paintedRows=0;paintedModel=m;}
 for(;paintedRows<m.row;paintedRows++){const y=paintedRows;for(let x=0;x<W;x++){const k=x*4,grain=(hash(x,y+999)-.5)*9+2*Math.sin(x*.053+y*.08),v=m.sheet[y*W+x],ink=(1-Math.exp(-v*1.7))*(.85+.15*hash(x,y+199));line.data[k]=242+grain-ink*139;line.data[k+1]=232+grain-ink*169;line.data[k+2]=209+grain-ink*171;line.data[k+3]=255;}pc.putImageData(line,0,H-1-y);}
 ctx.save();ctx.shadowColor='#100f0d';ctx.shadowBlur=18;ctx.shadowOffsetY=9;ctx.fillStyle='#e6dac2';ctx.fillRect(PX,PY,PW,PH);ctx.restore();ctx.drawImage(blank,PX,PY,PW,PH);if(m.row>0)ctx.drawImage(paper,0,H-m.row,W,m.row,PX,PY,PW,PH*m.row/H);
 ctx.strokeStyle='#ded1b3';ctx.lineWidth=.8;ctx.strokeRect(PX+.5,PY+.5,PW-1,PH-1);
 // A rail, fine falling dust, and a ceramic screen whose openings visibly fill.
 ctx.strokeStyle='#777269';ctx.lineWidth=1;ctx.beginPath();ctx.moveTo(PX-8,61);ctx.lineTo(PX+PW+8,61);ctx.stroke();
 const left=PX+PW*(m.x-K/(2*W)),bw=PW*K/W,top=68,bh=39;
 if(!stopped&&m.row<H){for(let j=0;j<180;j++){const x=PX+hash(j,4)*PW,yy=20+hash(j,m.row+15)*97,k=Math.floor((x-left)/bw*K);if(yy>top+bh&&k>=0&&k<K&&hash(j,m.row+33)>permeability(m,k))continue;if(yy>top&&yy<top+bh&&k>=0&&k<K)continue;ctx.fillStyle=`rgba(186,133,85,${.12+.45*hash(j,99)})`;ctx.fillRect(x,yy,.8,1.4+hash(j,51)*2);}}
 ctx.save();ctx.shadowColor='#10100f';ctx.shadowOffsetY=5;ctx.shadowBlur=8;ctx.fillStyle='#97765b';ctx.beginPath();ctx.roundRect(left,top,bw,bh,7);ctx.fill();ctx.restore();
 ctx.save();ctx.beginPath();ctx.roundRect(left,top,bw,bh,7);ctx.clip();for(let j=0;j<K;j++){const x=left+j*bw/K,t=permeability(m,j),init=opening((j+.5)/K),deposit=1-Math.exp(-m.caught[j]*.018),n=hash(j,17);let r=161+deposit*37+n*9,g=120+deposit*26+n*7,b=81+deposit*12+n*5;ctx.fillStyle=`rgb(${r},${g},${b})`;ctx.fillRect(x,top,bw/K+1,bh);const hole=init*25;ctx.fillStyle=`rgba(29,24,19,${.12+.85*t})`;ctx.fillRect(x,top+bh/2-hole/2,bw/K+1,hole);}
 const light=ctx.createLinearGradient(0,top,0,top+bh);light.addColorStop(0,'#ffe3ae55');light.addColorStop(.25,'#ffffff00');light.addColorStop(.8,'#00000000');light.addColorStop(1,'#1d0e0a99');ctx.fillStyle=light;ctx.fillRect(left,top,bw,bh);ctx.restore();
 ctx.strokeStyle='#d3b18b70';ctx.strokeRect(left+2,top+1,bw-4,1);ctx.fillStyle='#bcb3a1';ctx.font='10px system-ui';ctx.letterSpacing='1px';ctx.fillText('SUSPENDED CLAY',PX,19);ctx.fillText('PAPER',PX,PH+PY+20);
 c.dataset.rows=m.row;c.dataset.printed=m.printed;c.dataset.retained=m.retained;c.dataset.source=m.source;c.dataset.position=m.x;
}
function frame(t){if(!last)last=t;let dt=Math.min(.25,(t-last)/1000);last=t;if(!stopped&&m.row<H){acc+=dt;while(acc>=DT){step(m);acc-=DT;dirty=true;}if(m.row===H){status.textContent='The sheet is complete. Start a new sheet to continue.';pause.disabled=true;}}if(dirty){draw();dirty=false;}requestAnimationFrame(frame);}
function move(x){m.x=clamp(x,K/(2*W),1-K/(2*W));dirty=true;}
function pos(e){const r=c.getBoundingClientRect();return [(e.clientX-r.left)*500/r.width,(e.clientY-r.top)*600/r.height];}
c.addEventListener('pointerdown',e=>{if(held!==null||e.button!==0)return;const [x,y]=pos(e);if(y<43||y>121||x<PX-10||x>PX+PW+10)return;held=e.pointerId;c.setPointerCapture(held);move((x-PX)/PW);e.preventDefault();});c.addEventListener('pointermove',e=>{if(e.pointerId===held)move((pos(e)[0]-PX)/PW);});for(const name of ['pointerup','pointercancel','lostpointercapture'])c.addEventListener(name,e=>{if(e.pointerId===held){held=null;}});
function toggle(){if(m.row>=H)return;stopped=!stopped;pause.textContent=stopped?'Let it fall':'Hold time';dirty=true;}
pause.addEventListener('click',toggle);document.querySelector('#reset').addEventListener('click',()=>{m=create();acc=0;held=null;stopped=false;pause.disabled=false;pause.textContent='Hold time';status.textContent='New sheet.';dirty=true;});c.addEventListener('keydown',e=>{if(e.key==='ArrowLeft')move(m.x-.025);else if(e.key==='ArrowRight')move(m.x+.025);else if(e.key===' ')toggle();else return;e.preventDefault();});
draw();requestAnimationFrame(frame);
