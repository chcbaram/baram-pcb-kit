# -*- coding: utf-8 -*-
"""배선기와 따로 답을 재는 채점기. bench.py, make_case.py, selfcheck.py 가 쓴다"""
import collections,math
def sd(p,a,c):
    dx,dy=c[0]-a[0],c[1]-a[1]; L=dx*dx+dy*dy; k=max(0,min(1,((p[0]-a[0])*dx+(p[1]-a[1])*dy)/L)) if L else 0; return math.hypot(p[0]-a[0]-k*dx,p[1]-a[1]-k*dy)
def ss(a,c,d,e):
    q=lambda p,r,s:(r[0]-p[0])*(s[1]-p[1])-(r[1]-p[1])*(s[0]-p[0])
    if q(a,c,d)*q(a,c,e)<0 and q(d,e,a)*q(d,e,c)<0: return 0
    return min(sd(a,d,e),sd(c,d,e),sd(d,a,c),sd(e,a,c))
def judge(P,nets,segs,vias,tol=2e-3):
    """배선기가 낸 답을 처음부터 다시 잰다 -> (이어지지 않은 신호, 간격이 모자란 신호)"""
    O=[]   # 넷, 층들, 점, 점, 반지름, 종류
    for s in segs: O.append((s[0],{s[1]},(s[2],s[3]),(s[4],s[5]),s[6]/2,'s'))
    for v in vias: O.append((v[0],{1,2},(v[1],v[2]),(v[1],v[2]),v[4]/2,'v'))
    for p in P:
        if not p.L&{1,2} or p.ref=='MH': continue
        if p.kind=='oval': r=min(p.hw,p.hh); O.append((p.net,p.L,(p.x-p.hw+r,p.y-p.hh+r),(p.x+p.hw-r,p.y+p.hh-r),r,'h' if p.hole else 'p'))
        else: O.append((p.net,p.L,(p.x-p.hw,p.y-p.hh),(p.x+p.hw,p.y+p.hh),0,'H' if p.hole else 'P'))
    def gap(a,b):
        ra,rb=a[5] in 'PH',b[5] in 'PH'
        if ra and rb: dx=max(0,a[2][0]-b[3][0],b[2][0]-a[3][0]); dy=max(0,a[2][1]-b[3][1],b[2][1]-a[3][1]); return math.hypot(dx,dy)
        if rb: a,b=b,a; ra=True
        if ra:
            (x0,y0),(x1,y1)=a[2],a[3]
            if any(x0<=q[0]<=x1 and y0<=q[1]<=y1 for q in(b[2],b[3])): return -b[4]
            c=[(x0,y0),(x1,y0),(x1,y1),(x0,y1)]; return min(ss(b[2],b[3],c[i-1],c[i]) for i in range(4))-b[4]
        return ss(a[2],a[3],b[2],b[3])-a[4]-b[4]
    G=collections.defaultdict(set)
    for i,o in enumerate(O):
        for gx in range(int(math.floor(min(o[2][0],o[3][0])-o[4]-.2)),int(math.floor(max(o[2][0],o[3][0])+o[4]+.2))+1):
            for gy in range(int(math.floor(min(o[2][1],o[3][1])-o[4]-.2)),int(math.floor(max(o[2][1],o[3][1])+o[4]+.2))+1): G[gx,gy].add(i)
    par=list(range(len(O))); bad=set(); seen=set()
    def F(i):
        while par[i]!=i: par[i]=par[par[i]]; i=par[i]
        return i
    for L in G.values():
        L=sorted(L)
        for k,i in enumerate(L):
            for j in L[:k]:
                x,y=O[i],O[j]
                if (i,j) in seen or not x[1]&y[1] or not(x[0] in nets or y[0] in nets): continue
                seen.add((i,j)); d=gap(x,y)
                if x[0]==y[0]:
                    if d<-1e-3: par[F(i)]=F(j)
                elif d<(.102 if x[5]==y[5]=='s' else .2 if x[5] in 'hH' or y[5] in 'hH' else .152)-tol: bad|={x[0],y[0]}&set(nets)
    H=[(v[0],v[1],v[2],v[3]/2) for v in vias]+[(p.net,p.x,p.y,p.hole/2) for p in P if p.hole and p.ref!='MH']; nv=len(vias)   # 구멍 사이 0.45. 같은 넷도 본다
    for i in range(nv):
        for q in H[i+1:]:
            v=H[i]
            if (v[0] in nets or q[0] in nets) and abs(v[1]-q[1])<2 and abs(v[2]-q[2])<2 and math.hypot(v[1]-q[1],v[2]-q[2])-v[3]-q[3]<.45-tol: bad|={v[0],q[0]}&set(nets)
    g=collections.defaultdict(set)
    for i,o in enumerate(O):
        if o[0] in nets and o[5] in 'pPhH': g[o[0]].add(F(i))
    return {n for n in nets if len(g[n])>1},bad
