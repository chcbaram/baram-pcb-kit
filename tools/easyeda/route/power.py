"""보드에서 읽은 실제 동박(패드 + 선 + 비아 + 부어진 면)만으로 모든 넷의 핀이 통하는지 보고, 전원 넷은 공급 핀에서 각 핀까지 저항과 전압 강하를 구한다.
check.py 와 따로 만든 검사다. 입력: build/poured.json, route_board.json, routes_board.json. python3 route/power.py"""
import sys,os,json,math,collections
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from PIL import Image,ImageDraw,ImageChops
from scipy import ndimage as ni
import scipy.sparse as sp
from scipy.sparse.linalg import splu
from concurrent.futures import ProcessPoolExecutor
import rt,plan,poured as Q
from rt import W2,H2
LY=rt.K.CU; RS={1:.5e-3,2:.5e-3,**{l:1.13e-3 for l in(15,16,17,18)}}   # 시트 저항: 바깥층 35 um, 안쪽층 15.2 um
RV={(i,i+1):t for i,t in enumerate({2:[1.5],4:[.21,1.065,.21],6:[.0994,.55,.1088,.55,.0994]}[len(LY)])}   # 층 사이 두께(mm): 2층 1.6 mm, JLC04161H-7628, JLC06161H-3313
P=[p for p in rt.load() if p.ref!='MH']; R=json.load(open(rt.B+'routes_board.json'))
POUR=collections.defaultdict(list); SPK=collections.defaultdict(list)
for o in Q.D['out']:
    n,l,net=Q.PP[o['pour']][1:4]
    for f in o['fills']:
        if f.get('fill',True):
            g=Q.rings(f['path']); g and POUR[net,l].append(g)
        else: v=[q for q in f['path'] if not isinstance(q,str)]; SPK[net,l].append((Q.TX(v[0]),Q.TY(v[1]),Q.TX(v[-2]),Q.TY(v[-1]),.254))
def grid(net,h):
    k=1/h; W,H=int(2*W2*k)+1,int(2*H2*k)+1; f=lambda x,y:((x+W2)*k,(H2-y)*k); M=[]
    for l in LY:
        im=Image.new('1',(W,H))
        for g in POUR[net,l]:
            o=Image.new('1',(W,H))
            for A in g: t=Image.new('1',(W,H)); ImageDraw.Draw(t).polygon([f(*p) for p in A],fill=1); o=ImageChops.logical_xor(o,t)
            d=ImageDraw.Draw(o)
            for A in g: d.line([f(*p) for p in A+A[:1]],fill=1,width=max(1,round(.2*k)))
            im=ImageChops.logical_or(im,o)
        a=np.array(im); gx=(np.arange(W)+.5)*h-W2; gy=H2-(np.arange(H)+.5)*h
        def cap(x0,y0,x1,y1,w):
            i0,i1=max(0,int((min(x0,x1)-w+W2)*k)-1),int((max(x0,x1)+w+W2)*k)+2; j0,j1=max(0,int((H2-max(y0,y1)-w)*k)-1),int((H2-min(y0,y1)+w)*k)+2
            X,Y=np.meshgrid(gx[i0:i1],gy[j0:j1]); dx,dy=x1-x0,y1-y0; L=dx*dx+dy*dy or 1; t=np.clip(((X-x0)*dx+(Y-y0)*dy)/L,0,1); a[j0:j1,i0:i1]|=np.hypot(X-x0-t*dx,Y-y0-t*dy)<=w
        for s in R['segs']:
            if s[0]==net and s[1]==l: cap(*s[2:6],s[6]/2)
        for s in SPK[net,l]: cap(*s[:4],s[4]/2)
        for v in R['vias']:
            if v[0]==net: cap(v[1],v[2],v[1],v[2],v[4]/2)
        for p in P:
            if p.net==net and l in p.L:
                if p.kind=='oval': w=min(p.hw,p.hh); cap(p.x-(p.hw-w),p.y-(p.hh-w),p.x+(p.hw-w),p.y+(p.hh-w),w)
                else: a[(abs(gy-p.y)<=p.hh)[:,None]&(abs(gx-p.x)<=p.hw)[None]]=1
        M.append(a)
    return np.stack(M)
cell=lambda x,y,h:(min(int((H2-y)/h),int(2*H2/h)),min(int((x+W2)/h),int(2*W2/h)))
def joints(net):   # 층을 잇는 자리: 비아와 관통 패드
    return [(v[1],v[2],v[3]) for v in R['vias'] if v[0]==net]+[(p.x,p.y,p.hole) for p in P if p.net==net and p.hole]
def conn(net,h=.05):
    M=grid(net,h); lab=[]; n=0
    for a in M: b,c=ni.label(a); b[b>0]+=n; n+=c; lab.append(b)
    par=list(range(n+1))
    def fd(i):
        while par[i]!=i: par[i]=par[par[i]]; i=par[i]
        return i
    for x,y,_ in joints(net):
        j,i=cell(x,y,h); q=[b[j,i] for b in lab if b[j,i]]
        for t in q[1:]: par[fd(t)]=fd(q[0])
    g=collections.defaultdict(set)
    for p in P:
        if p.net==net:
            j,i=cell(p.x,p.y,h); q=[lab[LY.index(l)][j,i] for l in p.L]; g[fd(next(t for t in q if t))].add(p.name)
    return net,sorted((sorted(v) for v in g.values()),key=len,reverse=True)
def solve(a):
    net,src,h=a; M=grid(net,h); idx=-np.ones(M.shape,int); n=int(M.sum()); idx[M]=np.arange(n); I,J,G=[],[],[]
    def add(a,b,g): I.append(a); J.append(b); G.append(np.broadcast_to(g,a.shape))
    for z,l in enumerate(LY):
        A=idx[z]
        for a,b in((A[:,:-1],A[:,1:]),(A[:-1],A[1:])): m=(a>=0)&(b>=0); add(a[m],b[m],1/RS[l])
    for x,y,d in joints(net):
        j,i=cell(x,y,h)
        zs=[z for z in range(len(LY)) if M[z,j,i]]
        for z0,z1 in zip(zs,zs[1:]): r=1.72e-5*sum(RV[q,q+1] for q in range(z0,z1))/(math.pi*d*.018); add(np.array([idx[z0,j,i]]),np.array([idx[z1,j,i]]),1/r)
    pins=[p for p in P if p.net==net]; N=n+len(pins)
    gy=H2-(np.arange(M.shape[1])+.5)*h; gx=(np.arange(M.shape[2])+.5)*h-W2
    for t,p in enumerate(pins):
        for l in p.L: z=LY.index(l); q=idx[z][np.ix_(abs(gy-p.y)<=p.hh*.9,abs(gx-p.x)<=p.hw*.9)].ravel(); q=q[q>=0]; add(q,np.full(q.shape,n+t),1e5)
    I,J,G=map(np.concatenate,(I,J,G)); L=sp.coo_matrix((np.r_[-G,-G],(np.r_[I,J],np.r_[J,I])),(N,N)).tocsr()
    c,lb=sp.csgraph.connected_components(L); s=[n+t for t,p in enumerate(pins) if p.name in src]; keep=np.flatnonzero(lb==lb[s[0]]); pos=-np.ones(N,int); pos[keep]=np.arange(len(keep)); K=L[keep][:,keep]
    K=K-sp.diags(np.asarray(K.sum(1)).ravel()); K=K.tolil(); 
    for q in s: K[pos[q],pos[q]]+=1e9
    F=splu(K.tocsc(),permc_spec='MMD_AT_PLUS_A',options=dict(SymmetricMode=True)); out={}
    for t,p in enumerate(pins):
        if n+t in s: continue
        if pos[n+t]<0: out[p.name]=None; continue
        b=np.zeros(len(keep)); b[pos[n+t]]=1; out[p.name]=F.solve(b)[pos[n+t]]*1e3
    return net,out
PW=plan.SUPPLY   # 넷: (공급 핀, 전류 A). 전류는 칩 규격 한도나 넉넉한 어림값
if __name__=='__main__':
    nets=sorted({p.net for p in P if p.net and sum(q.net==p.net for q in P)>1},key=lambda n:-len(POUR[n,1]))
    with ProcessPoolExecutor(8) as ex:
        c=ex.map(conn,nets); r=ex.map(solve,[(n,s,.05 if n not in plan.WIDE|{'VBUS'} else .08) for n,(s,_) in PW.items()])
        bad=[(n,g) for n,g in c if len(g)>1]; print('넷',len(nets),'핀',sum(p.net in set(nets) for p in P),'동박으로 끊긴 넷',len(bad)); [print('  ',n,g[1:]) for n,g in bad]
        print('전원 넷: 공급 핀 -> 가장 먼 핀 저항(mOhm), 전류(A)에서 전압 강하(mV)')
        for n,o in r:
            i=PW[n][1]; w=sorted(((v if v is not None else 9e9,k) for k,v in o.items()),reverse=True); print(f"  {n:9s} {'+'.join(PW[n][0]):18s} {i:5.2f} A  최대 {w[0][0]:6.1f} mOhm -> {w[0][0]*i:6.1f} mV ({w[0][1]})  IC:",' '.join(f'{k} {v:.0f}' for v,k in w if k[0] in 'UKQLFX')[:150])
