"""자동 배선: plan.py 의 단위를 배선기에 넣고 씨앗 여러 개를 동시에 돌려 가장 좋은 결과를 build/routes_raw.json 으로.
사용: python3 route/run.py [씨앗 수] [초] [배선기,배선기]. 씨앗은 plan.ROUTERS 에 고르게 나눈다. nr 은 빨리 줄고, nr45_v2 는 느리지만 끝까지 푸는 일이 많다(baram-pcb-kit 의 docs/router.md)
배선기는 소스가 바뀌었을 때만 여기서 빌드한다"""
import sys,os,json,math,subprocess,collections
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import rt,plan
B=rt.B; P=plan.P; NM=plan.N
nets=sorted({p.net for p in P if p.net}); ID={n:i+1 for i,n in enumerate(nets)}
bits=lambda L:(1 if 1 in L else 0)|(2 if 2 in L else 0)
def lines(vals,lim,step=.15):
    v=sorted(vals); out=[]
    for a in v:
        if out and a-out[-1][-1]<.004: out[-1].append(a)
        else: out.append([a])
    c=[sum(g)/len(g) for g in out]; n=int(round(2*lim/step)); reg=[-lim+i*step for i in range(1,n)]
    import bisect
    for r in reg:
        i=bisect.bisect(c,r); near=min([abs(c[k]-r) for k in(i-1,i) if 0<=k<len(c)] or [9])
        if near>.04: out.append([r])
    return sorted(sum(g)/len(g) for g in out)
def infile(router): return B+('nr.in' if router=='nr' else router+'.in')
def build(router='nr'):
    even=router.startswith('nr45')   # 고른 격자에서 8방향으로 가는 배선기
    xs=[p.x for p in P]; ys=[p.y for p in P]
    by=collections.defaultdict(list)
    for p in P: by[p.net].append(p)
    for n,q in by.items():   # 조금 어긋난 같은 넷 패드는 가운데 선을 넣는다
        if not n: continue
        for i,a in enumerate(q):
            for b in q[i+1:]:
                if abs(a.x-b.x)+abs(a.y-b.y)<8:
                    if .004<abs(a.x-b.x)<=.062: xs.append((a.x+b.x)/2)
                    if .004<abs(a.y-b.y)<=.062: ys.append((a.y+b.y)/2)
    for s in plan.segs: xs+=[s[2],s[4]]; ys+=[s[3],s[5]]
    if even: g,yt=plan.GRID; yt=rt.H2 if yt is None else yt; xs=[round(-rt.W2+i*g,4) for i in range(1,round(2*rt.W2/g))]; ys=[v for v in(round(-rt.H2+i*g,4) for i in range(1,round(2*rt.H2/g))) if v<=yt]
    else: xs,ys=lines(xs,rt.W2),lines(ys,rt.H2)
    S=[]
    pad=[p for p in P if 1 in p.L or 2 in p.L]
    for p in pad:
        r=.047 if p.hole else 0; n=ID.get(p.net,-7)   # 관통 패드는 0.2 를 띄운다(다른 것은 0.155)
        if p.ref=='MH': S.append((-8,3,2,p.x,p.y,p.x,p.y,rt.mhr(p)-.155)); continue
        S.append((n,bits(p.L),0,p.x-p.hw-r,p.y-p.hh-r,p.x+p.hw+r,p.y+p.hh+r,0))
    for x,y,r in plan.PEGS: S.append((-8,3,2,x,y,x,y,r+.1))
    for q in plan.KEEP1: S.append((ID['GND'],1,3,*q,0))
    for q in plan.KEEP: S.append((-8,3,3,*q,0))
    for n,l,a,b,c,d,w in [q for q in plan.segs if q[1] in(1,2)]: S.append((ID[n],1 if l==1 else 2,1,a,b,c,d,w/2))
    for n,x,y,h,d in plan.vias: S.append((ID[n],3,2,x,y,x,y,d/2))
    H=[(x,y,h/2) for n,x,y,h,d in plan.vias]+[(p.x,p.y,p.hole/2) for p in P if p.hole and p.ref!='MH']+[(x,y,r) for x,y,r in plan.PEGS]
    ix={id(p):i for i,p in enumerate(pad)}; Z=['']+plan.ZONES; zi={n:i+1 for i,(n,_) in enumerate(plan.ZONES)}
    U=[]   # (넷, 폭 등급, 평면(-1 없음, 0 GND), 묶음, 비아 등급, 간격, 비아 비용, 묶음 목록, 이름)
    t=lambda p:f'p {ix[id(p)]}'
    inside=lambda p,x,y:abs(x-p.x)<=p.hw+1e-3 and abs(y-p.y)<=p.hh+1e-3
    def groups(n,q):   # 손배선으로 이미 이어진 패드끼리 묶는다. 묶음 = (패드들, 손배선 끝점들)
        q=list(q); sg=[s for s in plan.segs if s[0]==n]; par=list(range(len(q)+len(sg)))
        def F(i):
            while par[i]!=i: i=par[i]
            return i
        vs=[v for v in plan.vias if v[0]==n]; E=lambda s:[(s[2],s[3],s[1]),(s[4],s[5],s[1])]
        def on(s,x,y): return min(s[2],s[4])-1e-3<=x<=max(s[2],s[4])+1e-3 and min(s[3],s[5])-1e-3<=y<=max(s[3],s[5])+1e-3 and abs((s[4]-s[2])*(y-s[3])-(s[5]-s[3])*(x-s[2]))<2e-3
        for i,s in enumerate(sg):
            for k,p in enumerate(q):
                if s[1] in p.L and any(inside(p,x,y) for x,y,_ in E(s)): par[F(k)]=F(len(q)+i)
            for j in range(i):
                u=sg[j]; same=u[1]==s[1] and (any(on(u,x,y) for x,y,_ in E(s)) or any(on(s,x,y) for x,y,_ in E(u)))
                if same or any(on(u,v[1],v[2]) and on(s,v[1],v[2]) for v in vs): par[F(j+len(q))]=F(len(q)+i)
        g=collections.defaultdict(list)
        for k,p in enumerate(q): g[F(k)].append(t(p))
        for i,s in enumerate(sg):
            if F(len(q)+i) in g: g[F(len(q)+i)]+=[f's {x} {y} {0 if l==1 else 1}' for x,y,l in E(s)]+[f's {v[1]} {v[2]} {k}' for v in vs if on(s,v[1],v[2]) for k in(0,1)]   # 손으로 놓은 비아에서는 어느 층으로든 이어 간다
        return list(g.values())
    for n in nets:
        if n in plan.MANUAL or n=='GND' or n in dict(plan.ZONES): continue
        q=by[n]
        if len(q)<2: continue
        if n in plan.SPLIT:
            for w,gs in plan.SPLIT[n]: U.append((n,plan.W[w],-1,plan.GRP.get(n,0),0,.155,3,[[t(NM[a]) for a in v.split('/')] for v in gs.split()],n+' '+gs))
            continue
        gs=groups(n,q)
        if len(gs)>1: U.append((n,plan.CLS.get(n,0),-1,plan.GRP.get(n,0),0,plan.CLR.get(n,.155),3,gs,n))
    COST=plan.COST+([(g,1,-rt.W2,-rt.H2,rt.W2,rt.H2,plan.BOTTOM) for g in range(8)] if rt.K.NL==2 else [])   # 2층: 아랫면은 GND 면이라 되도록 짧게
    if rt.K.NL==2: assert not plan.ZONES and not any(k for *_,k in plan.POWER),'2층에는 전원 영역(ZONES)과 POWER 의 비아가 없다'
    for n,w,ps,k in plan.POWER:
        q=[NM[a] for a in ps.split()]; c=plan.W[w]
        gs=groups(n,q) if len(q)>1 else [0]
        if len(gs)>1: U.append((n,c,-1,2,0,.155,6,gs,n+' '+ps))
        for i in range(k): U.append((n,c,zi[n],2,1 if c>=4 else 0,.155,1,[[t(p) for p in q]],n+f' 비아{i+1} '+ps))
    for n,w,ps in plan.EXTRA: U.append((n,plan.W[w],-1,2,0,.155,3,[[t(NM[a])] for a in ps.split()],n+' '+ps))
    for p in by['GND']:
        if p.name in plan.AUTOGND_SKIP or 2 in p.L: continue
        m=2*min(p.hw,p.hh); c=5 if m>=.8 else 4 if m>=.5 else 2 if m>=.25 else 1
        U.append(('GND',c,0,2,1 if m>=.8 else 0,.155,1,[[t(p)]],'GND '+p.name))
    o=[f'{rt.W2} {rt.H2}',f'{len(plan.CW)} '+' '.join(map(str,plan.CW)),f'{len(xs)} '+' '.join(f'{v:.5f}' for v in xs),f'{len(ys)} '+' '.join(f'{v:.5f}' for v in ys),str(len(S))]
    o+=[' '.join(map(str,s)) for s in S]+[str(len(pad))]+[f'{ID.get(p.net,-7)} {bits(p.L)} {p.x} {p.y} {p.hw:.4f} {p.hh:.4f} {rt.pin_axis(p)}' for p in pad]+[str(len(H))]+[' '.join(f'{v:.4f}' for v in h) for h in H]
    o+=[str(len(Z)),'0']+[f'1 {len(z)} '+' '.join(f'{a} {b}' for a,b in z) for _,z in plan.ZONES]+[str(len(COST))]+[' '.join(map(str,c)) for c in COST]+[str(len(U))]
    for n,c,pl,g,vc,clr,vcost,gs,_ in U: o.append(f'{ID[n]} {c} {pl} {g} {vc} {clr} {vcost} {len(gs)} '+' '.join(f'{len(v)} '+' '.join(v) for v in gs))
    open(infile(router),'w').write('\n'.join(o)); return U,len(xs),len(ys)
def collect(U,f,router='nr'):
    d=json.load(open(f)); segs,vias=list(map(list,plan.segs)),list(map(list,plan.vias)); bad=[]
    for u,r in zip(U,d['units']):
        if not r['ok'] or r['bad']: bad.append((u[8],'막힘' if not r['ok'] else f"겹침 {r['bad']}"))
        for s in r['seg']:
            l=1 if s[0]==0 else 2; pts=s[1:]; run=None
            for a,b in zip(pts,pts[1:]):
                w=b[2]; ax=(round((b[0]-a[0])*1e3),round((b[1]-a[1])*1e3)) if router.startswith('nr45') else 0 if abs(a[1]-b[1])<1e-6 else 1
                if run and run[1]==ax and abs(run[0][6]-w)<1e-6: run[0][4:6]=[b[0],b[1]]
                else: run=[[u[0],l,a[0],a[1],b[0],b[1],w],ax]; segs.append(run[0])
        for x,y in r['via']: vias.append([u[0],x,y,*((.3,.6) if u[4] else (.2,.45))])
    return segs,vias,bad
def score(U,f,router='nr'):   # 다 푼 답 가운데 고르는 기준: 비아 하나를 2 mm 로 치고, 신호마다 곧은 거리의 1.4 배를 넘겨 돌아간 만큼 세 배로 더한다
    segs,vias,_=collect(U,f,router); by=collections.defaultdict(list); L=collections.Counter(); det={}
    for p in P: by[p.net].append((p.x,p.y))
    for s in segs: L[s[0]]+=math.hypot(s[2]-s[4],s[3]-s[5])
    for n in {u[0] for u in U}-{'GND'}-set(dict(plan.ZONES)):
        q=by[n]; T=[q[0]]; m=0; R=q[1:]
        while R: d,b=min((max(abs(a[0]-b[0]),abs(a[1]-b[1]))+.414*min(abs(a[0]-b[0]),abs(a[1]-b[1])),b) for a in T for b in R); m+=d; T.append(b); R.remove(b)
        if L[n]>1.4*m+2: det[n]=round(L[n]-1.4*m-2,1)
    return round(sum(L.values())+2*len(vias)+3*sum(det.values()),1),det
def binary(router):
    src=os.path.dirname(os.path.abspath(__file__))+f'/{router}.cpp'; out=B+router
    if not os.path.exists(out) or os.path.getmtime(out)<os.path.getmtime(src): subprocess.run(['clang++','-O3',*(['-ffast-math'] if router!='nr' else []),'-march=native','-std=c++17',src,'-o',out],check=True)
    return out
if __name__=='__main__':
    n=int(sys.argv[1]) if len(sys.argv)>1 else 6; T=sys.argv[2] if len(sys.argv)>2 else '60'; RS=sys.argv[3].split(',') if len(sys.argv)>3 else list(plan.ROUTERS); US={}; job=[]
    for r in RS: U,a,b=build(r); US[r]=U; binary(r); print(r,'단위',len(U),'격자',a,b,a*b)
    for i in range(max(n,len(RS))): r=RS[i%len(RS)]; k=i//len(RS)+1; f=B+f'{r}_{k}'; job.append((r,k,f,subprocess.Popen([B+r,infile(r),f+'.json',str(k),T],stdout=open(f+'.log','w'))))
    R=[]
    for i,(r,k,f,p) in enumerate(job):
        p.wait()
        if p.returncode: print(r,k,'배선기가 멈춤',p.returncode); continue
        d=json.load(open(f+'.json')); sc,det=score(US[r],f+'.json',r) if not d['left'] else (sum(len(u['via']) for u in d['units']),{}); R.append((d['left'],sc,i)); print(f'{r:8}',open(f+'.log').read().strip().split('\n')[-1],*([] if d['left'] else ['점수',sc,'돌아간 신호',det]))
    if not R: sys.exit('결과가 없다')
    r,k,f,_=job[min(R)[2]]; segs,vias,bad=collect(US[r],f+'.json',r); print('고른 답',r,'씨앗',k,'문제',len(bad)); [print('  ',*x) for x in bad[:40]]
    json.dump(dict(segs=segs,vias=vias,bad=bad,router=r,seed=k),open(B+'routes_raw.json','w'))
