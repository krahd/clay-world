/* Four-connected paper; row zero is held by the mounting rail. */
class Paper {
  constructor(w,h){this.w=w;this.h=h;this.cells=new Uint8Array(w*h).fill(1);this.queue=new Int32Array(w*h);this.seen=new Uint8Array(w*h)}
  cut(x,y,r=1.45){const {w,h,cells}=this;for(let j=Math.max(1,Math.floor(y-r));j<=Math.min(h-1,Math.ceil(y+r));j++)for(let i=Math.max(0,Math.floor(x-r));i<=Math.min(w-1,Math.ceil(x+r));i++)if((i-x)**2+(j-y)**2<=r*r)cells[j*w+i]=0;}
  line(a,b,r=1.45){let n=Math.max(1,Math.ceil(Math.hypot(b[0]-a[0],b[1]-a[1])*2));for(let i=0;i<=n;i++){let t=i/n;this.cut(a[0]+(b[0]-a[0])*t,a[1]+(b[1]-a[1])*t,r)}}
  detach(){const {w,h,cells,queue,seen}=this;seen.fill(0);let tail=0,head=0;for(let i=0;i<w;i++)if(cells[i]){seen[i]=1;queue[tail++]=i;}
    const flood=()=>{while(head<tail){let k=queue[head++],x=k%w;for(let j of [x>0?k-1:-1,x<w-1?k+1:-1,k-w,k+w])if(j>=0&&j<cells.length&&cells[j]&&!seen[j]){seen[j]=1;queue[tail++]=j;}}};flood();let pieces=[];
    for(let k=0;k<cells.length;k++)if(cells[k]&&!seen[k]){head=0;tail=1;seen[k]=1;queue[0]=k;flood();let a=Array.from(queue.subarray(0,tail));for(let j of a)cells[j]=0;pieces.push(a);}return pieces;
  }
}
if(typeof module!=='undefined')module.exports=Paper;
