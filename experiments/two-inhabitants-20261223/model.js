// Original geometric silhouettes. Coordinates in an integer 48 x 48 section.
const N=48;
const bird=[[[8,23],[11,18],[17,16],[22,13],[25,6],[29,3],[35,3],[39,7],[39,11],[47,13],[38,15],[34,14],[33,22],[30,30],[25,35],[19,36],[12,32],[1,34],[7,27]],[[19,33],[23,34],[23,45],[29,45],[30,47],[15,47],[15,45],[20,44]],[[26,32],[29,32],[31,43],[36,45],[36,47],[26,47],[26,45],[28,43]]];
const chair=[[[6,3],[12,3],[16,25],[38,25],[40,28],[39,31],[16,31],[13,47],[9,47],[10,29]],[[34,30],[38,30],[40,47],[36,47]]];
function inside(poly,x,y){let v=false;for(let i=0,j=poly.length-1;i<poly.length;j=i++){let a=poly[i],b=poly[j];if((a[1]>y)!=(b[1]>y)&&x<(b[0]-a[0])*(y-a[1])/(b[1]-a[1])+a[0])v=!v}return v}
function mask(polys){return Array.from({length:N},(_,y)=>Array.from({length:N},(_,x)=>polys.some(p=>inside(p,x+.5,y+.5))))}
// Align the vertical extents so every occupied level has a counterpart.
const A=mask(bird),B=mask(chair);for(let y=0;y<N;y++)if(!A[y].some(Boolean)||!B[y].some(Boolean)){A[y].fill(false);B[y].fill(false)}
const voxels=[],rows=Array.from({length:N},()=>[]),solid=new Set();
const key=(x,y,z)=>x+N*(z+N*y);
for(let y=0;y<N;y++)for(let x=0;x<N;x++)if(A[y][x])for(let z=0;z<N;z++)if(B[y][z]){voxels.push([x,y,z]);rows[y].push([x,z]);solid.add(key(x,y,z))}
function has(x,y,z){return x>=0&&x<N&&y>=0&&y<N&&z>=0&&z<N&&solid.has(key(x,y,z))}
// Orthographic parallel light. Merge overlapping projected voxel intervals by row.
function shadow(angle){const c=Math.cos(angle),s=Math.sin(angle),w=Math.abs(c)+Math.abs(s);return rows.map(row=>{let a=row.map(([x,z])=>{let q=(x+.5-N/2)*c+(z+.5-N/2)*s;return [q-w/2,q+w/2]}).sort((a,b)=>a[0]-b[0]);let merged=[];for(const r of a){const last=merged.at(-1);if(last&&r[0]<=last[1]+1e-9)last[1]=Math.max(last[1],r[1]);else merged.push(r)}return merged})}
