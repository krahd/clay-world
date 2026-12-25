"""Connect the original row prisms with sparse ribbons, within their endpoint hull."""
from collections import defaultdict
import networkx as nx
EPS=1e-8
WIDTH=.65

def union(spans):
    out=[]
    for a,b in sorted(spans):
        if out and a<=out[-1][1]+EPS:out[-1][1]=max(out[-1][1],b)
        else:out.append([a,b])
    return out

def overlap(r,s):return [max(r[0],s[0]),min(r[1],s[1]),max(r[2],s[2]),min(r[3],s[3])]
def positive(r):return r[1]-r[0]>EPS and r[3]-r[2]>EPS
def middle(r):return ((r[0]+r[1])/2,(r[2]+r[3])/2)
def volume(rows):return sum((r[1]-r[0])*(r[3]-r[2]) for row in rows for r in row)

def labels(rows):
    g=nx.Graph();g.add_nodes_from((y,j) for y,row in enumerate(rows) for j in range(len(row)))
    for y,row in enumerate(rows):
        for j,r in enumerate(row):
            for dy in (0,1):
                if y+dy==len(rows):continue
                for k,s in enumerate(rows[y+dy]):
                    if not dy and k<=j:continue
                    a,b,c,d=overlap(r,s);dx=b-a;dz=d-c
                    if (dy and dx>EPS and dz>EPS) or (not dy and dx>=-EPS and dz>=-EPS and (dx>EPS or dz>EPS)):
                        g.add_edge((y,j),(y+dy,k))
    return {v:i for i,c in enumerate(nx.connected_components(g)) for v in c}

def connect(rows,width=WIDTH):
    lab=labels(rows); hull=[[x+z for x in union([r[:2] for r in row]) for z in union([r[2:] for r in row])] for row in rows]
    graph=nx.Graph();terms={('p',i) for i in lab.values()};graph.add_nodes_from(sorted(terms));cells={('h',y,j):r for y,row in enumerate(hull) for j,r in enumerate(row)}
    graph.add_nodes_from(cells)
    # Connect each terminal to all hull cells it actually occupies.
    for y,row in enumerate(rows):
        for j,r in enumerate(row):
            for k,h in enumerate(hull[y]):
                if r[0]>=h[0]-EPS and r[1]<=h[1]+EPS and r[2]>=h[2]-EPS and r[3]<=h[3]+EPS:
                    a=('p',lab[y,j]);b=('h',y,k);area=(r[1]-r[0])*(r[3]-r[2]);weight=1+1/(1+area)
                    if not graph.has_edge(a,b) or weight<graph[a][b]['weight']:graph.add_edge(a,b,weight=weight,point=middle(r))
                    break
            else:raise ValueError('prism outside hull')
    for y,row in enumerate(hull[:-1]):
        for j,r in enumerate(row):
            for k,s in enumerate(hull[y+1]):
                q=overlap(r,s)
                if positive(q):graph.add_edge(('h',y,j),('h',y+1,k),weight=3,point=middle(q))
    # Any irrelevant disconnected hull cells can be discarded. All original components must be reachable.
    keep=nx.node_connected_component(graph,min(terms));assert terms<=keep
    tree=nx.minimum_spanning_tree(graph.subgraph(keep),weight='weight');leaves=[n for n in tree if n not in terms and tree.degree(n)<=1]
    while leaves:
        n=leaves.pop()
        if n not in tree or n in terms or tree.degree(n)>1:continue
        for m in list(tree.neighbors(n)):
            if m not in terms and tree.degree(m)==2:leaves.append(m)
        tree.remove_node(n)
    result=[[list(r) for r in row] for row in rows];added=0
    for n in tree:
        if n in terms:continue
        h=cells[n];y=n[1];pts=list(dict.fromkeys(tree[n][m]['point'] for m in tree.neighbors(n)))
        def strip(a,b):
            nonlocal added
            q=overlap(h,[min(a[0],b[0])-width/2,max(a[0],b[0])+width/2,min(a[1],b[1])-width/2,max(a[1],b[1])+width/2]);assert positive(q);result[y].append(q);added+=1
        # Explicit contact patches ensure overlap across rows even when a cell has one point.
        for p in pts:strip(p,p)
        pg=nx.Graph();pg.add_nodes_from(range(len(pts)))
        for i,a in enumerate(pts):
            for j,b in enumerate(pts[:i]):pg.add_edge(i,j,weight=abs(a[0]-b[0])+abs(a[1]-b[1]))
        for i,j in nx.minimum_spanning_edges(pg,data=False):
            a,b=pts[i],pts[j];p=(a[0],b[1]);strip(a,p);strip(p,b)
    assert len(set(labels(result).values()))==1
    for a,b in zip(rows,result):
        for ax in (0,2):
            u,v=union([r[ax:ax+2] for r in a]),union([r[ax:ax+2] for r in b]);assert len(u)==len(v) and all(abs(i-j)<EPS for p,q in zip(u,v) for i,j in zip(p,q))
    return result,{'original_components':len(terms),'final_components':1,'added_prisms':added,'original_prism_volume_sum':volume(rows),'final_prism_volume_sum':volume(result),'width':width}
