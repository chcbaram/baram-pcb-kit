"""나란한 두 선 사이의 짧은 토막(계단)을 없애 한 줄로 편다. 45도 선 사이의 것도 본다. 한쪽 선을 옆으로 밀고, 그 끝은 다음 선을 따라 옮긴다. 손으로 그린 넷(plan.MANUAL)은 두 선 간격을 맞추려고 일부러 꺾은 것이 있어 건드리지 않는다. 끝이 패드·비아·갈림길이거나 간격이 모자라면 그대로 두고 알려 준다.
tidy.py 가 부른다. 이미 적용한 보드만 고칠 때: python3 route/straight.py build/routes_board.json build/routes.json"""
import sys,os,json,math,collections
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import rt,plan
K=lambda x,y:(round(x,3),round(y,3)); H=math.hypot
def sd(p,a,c): dx,dy=c[0]-a[0],c[1]-a[1]; L=dx*dx+dy*dy; k=max(0,min(1,((p[0]-a[0])*dx+(p[1]-a[1])*dy)/L)) if L else 0; return H(p[0]-a[0]-k*dx,p[1]-a[1]-k*dy)
def ss(a,c,d,e):
    q=lambda p,r,s:(r[0]-p[0])*(s[1]-p[1])-(r[1]-p[1])*(s[0]-p[0])
    return 0 if q(a,c,d)*q(a,c,e)<0 and q(d,e,a)*q(d,e,c)<0 else min(sd(a,d,e),sd(c,d,e),sd(d,a,c),sd(e,a,c))
def straight(segs,vias,P=plan.P,lim=.36,skip=(),track=.105):
    """-> (고친 수, 남은 것). segs 를 제자리에서 고친다"""
    def padd(p,a,b):
        x0,y0,x1,y1=p.x-p.hw,p.y-p.hh,p.x+p.hw,p.y+p.hh
        if any(x0<=q[0]<=x1 and y0<=q[1]<=y1 for q in(a,b)): return 0
        c=[(x0,y0),(x1,y0),(x1,y1),(x0,y1)]; return min(ss(a,b,c[i-1],c[i]) for i in range(4))
    def clear(n,l,a,b,w):
        return not any(s[0]!=n and s[1]==l and ss(a,b,(s[2],s[3]),(s[4],s[5]))-w/2-s[6]/2<track for s in segs) and not any(v[0]!=n and sd((v[1],v[2]),a,b)-w/2-v[4]/2<.152 for v in vias) and \
               not any(p.net!=n and l in p.L and padd(p,a,b)-w/2<(.2 if p.hole else .154) for p in P) and not any(x0-w/2<=t*b[0]+(1-t)*a[0]<=x1+w/2 and y0-w/2<=t*b[1]+(1-t)*a[1]<=y1+w/2 for x0,y0,x1,y1 in getattr(plan,'KEEP',[]) for t in(0,.25,.5,.75,1))
    V={(v[0],K(v[1],v[2])) for v in vias}
    def one(left):
        E=collections.defaultdict(list)
        for i,s in enumerate(segs):
            for j in(2,4): E[s[0],s[1],K(s[j],s[j+1])].append((i,j))
        def nxt(i,a):   # a 쪽 끝에 이어진 하나뿐인 선. 패드·비아·갈림길이면 없음
            s=segs[i]; n,l=s[:2]; q=(s[a],s[a+1]); o=[z for z in E[n,l,K(*q)] if z[0]!=i]
            if len(o)!=1 or (n,K(*q)) in V or any(p.net==n and l in p.L and abs(q[0]-p.x)<=p.hw+.01 and abs(q[1]-p.y)<=p.hh+.01 for p in P): return None
            return None if any(k not in(i,o[0][0]) and z[0]==n and z[1]==l and sd(q,(z[2],z[3]),(z[4],z[5]))<2e-3 for k,z in enumerate(segs)) else o[0]
        def U(s,b): L=H(s[2]-s[4],s[3]-s[5]); return (s[6-b]-s[b])/L,(s[7-b]-s[b+1])/L
        for d,i in sorted((H(s[2]-s[4],s[3]-s[5]),i) for i,s in enumerate(segs)):
            if d>=lim: break
            J=segs[i]; n,l=J[:2]
            if n in skip: continue
            A,B=nxt(i,2),nxt(i,4)
            if not A or not B: continue
            ua,ub=U(segs[A[0]],A[1]),U(segs[B[0]],B[1])
            if ua[0]*ub[0]+ua[1]*ub[1]>-.999 or len({segs[k][6] for k in(i,A[0],B[0])})>1 or min(H(*[segs[k][2+m]-segs[k][4+m] for m in(0,1)]) for k in(A[0],B[0]))<=d: continue   # 되돌아오는 모양, 폭이 다른 것, 토막보다 짧은 선은 뺀다
            best=None
            for (k,b),(h,e),u in((A,B,ub),(B,A,ua)):   # k 를 밀어 h 의 줄에 맞춘다
                t=segs[k]; W=nxt(k,6-b)
                if not W: continue
                w=segs[W[0]]; f=(w[W[1]],w[W[1]+1]); g=(w[6-W[1]],w[7-W[1]]); x=(g[0]-f[0],g[1]-f[1]); c=u[0]*x[1]-u[1]*x[0]; o=segs[h]; q=(o[e],o[e+1])
                if abs(c)<1e-6: continue
                r=((f[0]-q[0])*u[1]-(f[1]-q[1])*u[0])/c; pt=(round(f[0]+r*x[0],4),round(f[1]+r*x[1],4)); far=(o[6-e],o[7-e])
                if any(p.net==n and l in p.L and (abs(pt[0]-p.x)<=p.hw+.05 and abs(pt[1]-p.y)<=p.hh+.05 or not(abs(far[0]-p.x)<=p.hw and abs(far[1]-p.y)<=p.hh) and padd(p,far,pt)<J[6]/2+.02) for p in P): continue   # 꺾임점이 자기 패드 안에 놓이거나, 자기 패드를 비껴 덮지 않게
                if (1-r)*H(*x)<.05 or not clear(n,l,far,pt,J[6]) or r<0 and not clear(n,l,g,pt,w[6]): continue
                if any(z not in(i,k,h,W[0]) and s[0]==n and s[1]==l and ss(far,pt,(s[2],s[3]),(s[4],s[5]))<s[6]/2+J[6]/2+.02 and min(H(far[0]-s[m],far[1]-s[m+1]) for m in(2,4))>2e-3 for z,s in enumerate(segs)): continue   # 같은 넷에 새로 스치지 않게
                L=H(far[0]-pt[0],far[1]-pt[1])+(1-r)*H(*x)
                if best is None or L<best[0]: best=(L,k,h,W,far,pt)
            if best:
                _,k,h,W,far,pt=best; segs[W[0]][W[1]:W[1]+2]=pt; segs[h][2:6]=[*far,*pt]
                for z in sorted((i,k),reverse=True): del segs[z]
                return True
            left.append((n,l,round(d,2),round(J[2],2),round(J[3],2)))
        return False
    k=0; left=[]
    while one(left): k+=1; left=[]
    return k,left
if __name__=='__main__':
    R=json.load(open(sys.argv[1])); n0=len(R['segs']); k,left=straight(R['segs'],R['vias'],skip=plan.MANUAL); json.dump(R,open(sys.argv[2],'w')); print('편 계단',k,'선',n0,'->',len(R['segs']),'남은 것',len(left)); [print('  ',*q) for q in left]
