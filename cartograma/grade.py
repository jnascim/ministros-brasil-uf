"""Calcula a grade do cartograma (1 quadrado = 1 ministro).
Uso: python grade.py ministros|territorio [semente]
Deforma a malha por difusão até a área ser proporcional à contagem e depois ajusta a grade por recozimento simulado,
mantendo cada UF contínua. Grava entradas/grade_*.csv só se todas as contagens fecharem; senão, tente outra semente.
"""
import sys,os,csv,random,math,numpy as np,geopandas as gpd,shapely
from shapely.geometry import Polygon,MultiPolygon
from shapely.ops import unary_union,transform
from scipy.fft import dctn,idctn
from scipy.ndimage import gaussian_filter,map_coordinates
from contagem import IB,ENT,n
mode=sys.argv[1]; seed=int(sys.argv[2]) if len(sys.argv)>2 else {'ministros':35,'territorio':21}.get(mode); assert mode in('ministros','territorio'); random.seed(seed)
g=gpd.read_file(os.path.join(ENT,'malha_uf_ibge.json')).set_crs(4326,allow_override=True).to_crs('+proj=laea +lat_0=-15 +lon_0=-54')
g['uf']=g.codarea.astype(int).map(IB)
def big(x): return max(x.geoms,key=lambda p:p.area) if x.geom_type=='MultiPolygon' else x
geo={u:big(x.buffer(0)) for u,x in zip(g.uf,g.geometry)}
area={u:geo[u].area for u in geo}; U=sorted(geo); T=sum(n.values())
nb={(a,b) for a in U for b in U if a!=b and geo[a].buffer(4000).intersects(geo[b])}
if mode=='territorio':
    A=sum(area.values()); q={u:area[u]/A*T for u in U}; t={u:max(1,int(q[u])) for u in U}
    for u in sorted(U,key=lambda u:-(q[u]-int(q[u])))*2:
        if sum(t.values())<T and q[u]>1: t[u]+=1
else: t=dict(n)
assert sum(t.values())==T
b=unary_union(list(geo.values())).bounds; L=max(b[2]-b[0],b[3]-b[1])*1.7; N=384
cx,cy=(b[0]+b[2])/2,(b[1]+b[3])/2
tr=lambda x,y,z=None:((np.asarray(x)-cx)/L*N+N/2,(np.asarray(y)-cy)/L*N+N/2)
geo={u:transform(tr,shapely.segmentize(geo[u],15000)) for u in U}
if mode!='territorio':
    yy,xx=np.mgrid[0:N,0:N]+.5
    k=np.pi*np.arange(N)/N; K=-(k[:,None]**2+k[None,:]**2); K[0,0]=1
    for it in range(14):
        tot=sum(p.area for p in geo.values()); rb=T/tot; rho=np.full((N,N),rb)
        for u in U:
            rho[shapely.contains_xy(geo[u],xx,yy)]=t[u]/geo[u].area
        rho=gaussian_filter(rho,max(1,6-it*.6),mode='nearest'); m=rho.mean()
        f=dctn(rho-m,type=2)/K; f[0,0]=0; psi=idctn(f,type=2); gy,gx=np.gradient(psi)
        def flow(x,y,z=None):
            x=np.array(x,float);y=np.array(y,float);S=60
            def v(x,y,s):
                c=[y-.5,x-.5]; h=lambda a:map_coordinates(a,c,order=1,mode='nearest')
                r=(1-s)*h(rho)+s*m; return h(gx)/r,h(gy)/r
            for i in range(S):
                a,bv=v(x,y,i/S); a,bv=v(x+a/S/2,y+bv/S/2,(i+.5)/S); x=x+a/S; y=y+bv/S
            return x,y
        geo={u:transform(flow,geo[u]) for u in U}
    geo={u:big(geo[u].buffer(0)) for u in U}
    tot=sum(p.area for p in geo.values())
    print('erro max area',max(abs(geo[u].area/tot*T/t[u]-1) for u in U))
tot=sum(p.area for p in geo.values()); s=math.sqrt(T/tot)
nat=unary_union([p.buffer(.05) for p in geo.values()]); b=nat.bounds; ox,oy=random.random(),random.random()
geo=[None]+[transform(lambda x,y,z=None:((np.asarray(x)-b[0])*s+3+ox,(b[3]-np.asarray(y))*s+3+oy),geo[u]) for u in U]
nat=unary_union([p.buffer(.05) for p in geo[1:]])
W=int((b[2]-b[0])*s)+8;H=int((b[3]-b[1])*s)+8
yy,xx=np.mgrid[0:H,0:W]+.5; pts=shapely.points(xx,yy)
D=np.stack([np.where(shapely.contains(nat,pts),shapely.distance(nat.boundary,pts),0)]+[shapely.distance(p,pts) for p in geo[1:]])**1.5
lab=np.zeros((H,W),int)
for i,p in enumerate(geo[1:],1): lab[shapely.contains(p,pts)]=i
from scipy.ndimage import label as comp,binary_fill_holes
land=binary_fill_holes(lab>0)
for y,x in zip(*np.where(land&(lab==0))): lab[y,x]=1+np.argmin(D[1:,y,x])
for i in range(1,28):
    c,k=comp(lab==i)
    if k>1:
        z=np.bincount(c.ravel());z[0]=0
        for y,x in zip(*np.where((c>0)&(c!=z.argmax()))):
            o=[lab[y+a,x+d] for a,d in((0,1),(1,0),(0,-1),(-1,0)) if lab[y+a,x+d]!=i]; lab[y,x]=o[0] if o else i
for i in range(1,28):
    if not (lab==i).any():
        o=np.argsort(D[i].ravel()+ .01*((xx-geo[i].centroid.x)**2+(yy-geo[i].centroid.y)**2).ravel())
        for k in o:
            y,x=divmod(k,W)
            if lab[y,x]==0 or (lab==lab[y,x]).sum()>1: lab[y,x]=i;break
tg=[0]+[t[u] for u in U]; cnt=np.bincount(lab.ravel(),minlength=28).tolist()
ok=[[False]*28 for _ in range(28)]
for a,c in nb: ok[U.index(a)+1][U.index(c)+1]=True
E=[[0]*28 for _ in range(28)]
Lb=lab.tolist(); DD=D.tolist(); N4=((0,1),(1,0),(0,-1),(-1,0)); R=((-1,-1),(-1,0),(-1,1),(0,1),(1,1),(1,0),(1,-1),(0,-1))
for y in range(H-1):
    for x in range(W-1):
        for a,d in((0,1),(1,0)):
            p,q=Lb[y][x],Lb[y+a][x+d]
            if p!=q:E[p][q]+=1;E[q][p]+=1
def conn(ring,f):
    r=[f(v) for v in ring]
    if not(r[1] or r[3] or r[5] or r[7]): return False
    k=0
    for i in(1,3,5,7):
        if r[i] and not(r[(i+1)%8] and r[(i+2)%8]): k+=1
    return k<=1
def pe(a,c,e):  # energia de fronteira
    if a==0 or c==0: return .30*e
    if ok[a][c]: return .30*e+(4 if e==0 else 0)
    return .30*e+.9*e
STEPS=700000
for st in range(STEPS):
    fr=st/STEPS; Tm=1.2*(1-fr)**2+.02; lam=.15+1.5*fr+(12 if fr>.8 else 0)
    y=random.randrange(1,H-1);x=random.randrange(1,W-1);a=Lb[y][x]
    dy,dx=N4[int(random.random()*4)];c=Lb[y+dy][x+dx]
    if a==c: continue
    if a and cnt[a]<=1: continue
    ring=[Lb[y+i][x+j] for i,j in R]
    if not conn(ring,lambda v:v==a): continue
    if c==0 and not conn(ring,lambda v:v>0): continue
    if a==0 and (y<2 or x<2 or y>H-3 or x>W-3): continue
    d=DD[c][y][x]-DD[a][y][x]
    if a:d+=lam*((cnt[a]-1-tg[a])**2-(cnt[a]-tg[a])**2)
    if c:d+=lam*((cnt[c]+1-tg[c])**2-(cnt[c]-tg[c])**2)
    de={}
    for i in(1,3,5,7):
        v=ring[i]
        if v!=a:k=(min(a,v),max(a,v));de[k]=de.get(k,0)-1
        if v!=c:k=(min(c,v),max(c,v));de[k]=de.get(k,0)+1
    for (p,q),e in de.items():
        if e:d+=pe(p,q,E[p][q]+e)-pe(p,q,E[p][q])
    if d<=0 or random.random()<math.exp(-d/Tm):
        Lb[y][x]=c;cnt[a]-=1;cnt[c]+=1
        for (p,q),e in de.items():E[p][q]+=e;E[q][p]+=e
lab=np.array(Lb); bad={U[i-1]:(cnt[i],tg[i]) for i in range(1,28) if cnt[i]!=tg[i]}
en=sum(DD[Lb[y][x]][y][x] for y in range(H) for x in range(W))+sum(pe(a,c,E[a][c]) for a in range(28) for c in range(a))
conec=all(comp(lab==i)[1]==1 for i in range(1,28))
miss=[U[a-1]+U[c-1] for a in range(1,28) for c in range(1,a) if ok[a][c] and not E[a][c]]
print(mode,seed,'E',round(en,1),'bad',bad,'contig',conec,'faltam',miss)
if bad or not conec: sys.exit('Contagem não fechou; tente outra semente.')
with open(os.path.join(ENT,f'grade_{mode}.csv'),'w',newline='') as f: csv.writer(f,lineterminator='\n').writerows([[U[v-1] if v else '' for v in r] for r in Lb])
