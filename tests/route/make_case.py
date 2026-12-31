# -*- coding: utf-8 -*-
"""끝난 보드에서 배선기 시험 문제를 만든다. 전원·GND·짝으로 가는 빠른 신호·안쪽 층을 쓰는 신호는 실제 배선 그대로 고정하고, 나머지 일반 신호만 지워 배선기가 다시 풀게 한다. 실제 배선이 정답지(ref)다.
  python3 tests/route/make_case.py <보드의 tools 폴더> <이름> [저장할 파일]      (build/route_board.json 이 있어야 한다. 그 폴더는 읽기만 한다)
  -> tests/route/cases/<이름>.json"""
import collections,json,math,os,re,subprocess,sys
D,NAME=os.path.abspath(sys.argv[1]),sys.argv[2]; HERE=os.path.dirname(os.path.abspath(__file__))
b=json.load(open(D+'/build/route_board.json')); J=json.load(open(D+'/board.json')) if os.path.exists(D+'/board.json') else {}
o=b['outline'][0]; W,H=(J['size'] if 'size' in J else (round(o[3]*.0254,3),round(o[4]*.0254,3)))
inner={t.get('layer') for t in b['tracks']}|{p.get('layer') for p in b['pours']}; NL=J.get('layers') or (6 if inner&{17,18} else 4 if inner&{15,16} else 2)
X=lambda v:round(v*.0254-W/2,4); Y=lambda v:round(v*.0254+H/2,4)
# 이 보드의 plan.py 가 정한 구멍·금지 자리·손배선 넷(있으면)
extra=dict(PEGS=[],KEEP=[],KEEP1=[],MANUAL=[])
if os.path.exists(D+'/route/plan.py'):
    r=subprocess.run([sys.executable,'-c','import sys,json;sys.path.insert(0,"route");import plan as p;print("@@"+json.dumps({k:sorted(v) if isinstance(v,set) else v for k,v in ((k,getattr(p,k,[])) for k in ("PEGS","KEEP","KEEP1","MANUAL"))}))'],cwd=D,capture_output=True,text=True)
    m=re.search(r'@@(.*)',r.stdout); extra.update(json.loads(m[1])) if m else print('plan.py 를 읽지 못함:',r.stderr.strip().split('\n')[-1:])
des={c['id']:c['des'] for c in b['comps']}; ref=lambda i:next((des[i[:k]] for k in range(len(i)-1,0,-1) if i[:k] in des),'MH')
S=[[t['net'],t['layer'],X(t['x1']),Y(t['y1']),X(t['x2']),Y(t['y2']),round(t['w']*.0254,3)] for t in b['tracks'] if t.get('net')]
V=[[v['net'],X(v['x']),Y(v['y']),round(v['h']*.0254,2),round(v['d']*.0254,2)] for v in b['vias'] if v.get('net')]
pads=collections.defaultdict(list)
for p in b['pads']: pads[p['net']].append(p)
pour={p.get('net') for p in b['pours']}|{'GND'}
def pair(n):   # 짝이 있는 신호(차동)
    for a,c in(('_P','_N'),('P','N'),('DP','DM'),('DP','DN'),('H','L'),('+','-')):
        for x,y in((a,c),(c,a)):
            if n.endswith(x) and n[:-len(x)]+y in pads: return True
    return False
def sd(p,a,c):
    dx,dy=c[0]-a[0],c[1]-a[1]; L=dx*dx+dy*dy; k=max(0,min(1,((p[0]-a[0])*dx+(p[1]-a[1])*dy)/L)) if L else 0; return math.hypot(p[0]-a[0]-k*dx,p[1]-a[1]-k*dy)
def ss(a,c,d,e):
    q=lambda p,r,s:(r[0]-p[0])*(s[1]-p[1])-(r[1]-p[1])*(s[0]-p[0])
    if q(a,c,d)*q(a,c,e)<0 and q(d,e,a)*q(d,e,c)<0: return 0
    return min(sd(a,d,e),sd(c,d,e),sd(d,a,c),sd(e,a,c))
O=[(s[0],s[1],(s[2],s[3]),(s[4],s[5]),s[6]/2,'s') for s in S]+[(v[0],0,(v[1],v[2]),(v[1],v[2]),v[4]/2,'v') for v in V]
tight=set()   # 실제 배선이 배선기 간격(선-선 0.102, 비아 0.152)보다 좁은 신호는 고정한다
G=collections.defaultdict(list)
for i,q in enumerate(O):
    for gx in range(int(min(q[2][0],q[3][0])-1),int(max(q[2][0],q[3][0])+2)):
        for gy in range(int(min(q[2][1],q[3][1])-1),int(max(q[2][1],q[3][1])+2)): G[gx,gy].append(i)
for L in G.values():
    for k,i in enumerate(L):
        for j in L[:k]:
            a,c=O[i],O[j]
            if a[0]!=c[0] and (a[1]==c[1] or not a[1] or not c[1]) and ss(a[2],a[3],c[2],c[3])-a[4]-c[4]<(.1 if a[5]==c[5]=='s' else .148): tight|={a[0],c[0]}
by=collections.defaultdict(list); [by[s[0]].append(s) for s in S]; vn=collections.Counter(v[0] for v in V); nets,why={},collections.Counter()
for n,q in sorted(pads.items()):
    if not n or len(q)<2: continue
    L=collections.Counter()
    for s in by[n]: L[s[6]]+=math.hypot(s[2]-s[4],s[3]-s[5])
    w=L.most_common(1)[0][0] if L else 0
    r='전원·면' if n in pour else '선 없음' if not L else '안쪽 층' if any(s[1] not in(1,2) for s in by[n]) else '굵은 선' if w>.26 or re.match(r'\+|V(DD|CC|BUS|IN|SYS|REF)|.*_(VDD|VBUS)',n) else '짝 신호' if pair(n) or n in extra['MANUAL'] else '좁은 간격' if n in tight else ''
    if r: why[r]+=1; continue
    nets[n]=dict(w=w,len=round(sum(L.values()),2),via=vn[n],pads=len(q))
fs=[s for s in S if s[0] not in nets and s[1] in(1,2)]; pd=[]
for p in pads['GND']:
    a=p['raw']
    if a[0]=='POLYGON': q=[v for v in a[1] if not isinstance(v,str)]; xs,ys=q[0::2],q[1::2]; pd.append((X((min(xs)+max(xs))/2),Y((min(ys)+max(ys))/2),max(max(xs)-min(xs),max(ys)-min(ys))*.0127))
    else: pd.append((X(p['x']),Y(p['y']),max(v if v>8 else v/.0254 for v in a[1:3])*.0127))
def stitch(v): return v[0]=='GND' and not any(s[0]=='GND' and sd(v[1:3],s[2:4],s[4:6])<.05 for s in fs) and not any(math.hypot(v[1]-x,v[2]-y)<r+.3 for x,y,r in pd)
fv=[v for v in V if v[0] not in nets and not stitch(v)]   # 스티칭 비아는 배선 뒤에 넣는 것이라 문제에서 뺀다
# 실제 배선을 채점기에 넣어 걸리는 신호(패드 옆이 규칙보다 좁다)도 고정한다. 그래야 정답지가 채점을 통과한다
sys.path.insert(0,HERE); from judge import judge
class Q: pass
JP=[]
for p in b['pads']:
    a=p['raw']; q=Q(); q.net,q.ref,q.hole=p['net'],ref(p['id']),p['layer']==12; q.L={1,2} if q.hole else {p['layer']}
    if a[0]=='POLYGON': z=[v for v in a[1] if not isinstance(v,str)]; xs,ys=z[0::2],z[1::2]; q.x,q.y,q.hw,q.hh,q.kind=X((min(xs)+max(xs))/2),Y((min(ys)+max(ys))/2),(max(xs)-min(xs))*.0127,(max(ys)-min(ys))*.0127,'rect'
    else:
        w,h=[v/.0254 if q.hole and v<8 else v for v in a[1:3]]; q.x,q.y,q.hw,q.hh,q.kind=X(p['x']),Y(p['y']),w*.0127,h*.0127,'rect' if a[0]=='RECT' else 'oval'
        if round(p['rot']/90)%2: q.hw,q.hh=q.hh,q.hw
    JP.append(q)
op,cl=judge(JP,set(nets),S,V,1e-3)
for n in op|cl: why['정답이 규칙보다 좁음']+=1; del nets[n]
fs=[s for s in S if s[0] not in nets and s[1] in(1,2)]; fv=[v for v in V if v[0] not in nets and not stitch(v)]
mh=[(X(p['x']),Y(p['y'])) for p in b['pads'] if ref(p['id'])=='MH' and p['layer']==12]; hole=dict(J.get('hole',{})); hole['keep']=round(max(.5,min([hole.get('keep',3.1)]+[sd(m,s[2:4],s[4:6])-s[6]/2-.1 for m in mh for s in S if s[0]!='GND'])),2)
P=[{k:p[k] for k in('num','id','x','y','rot','layer','raw','net','holeRaw') if k in p} for p in b['pads']]
R=dict(name=NAME,board=dict(name=NAME,rev='',schematic='',board='',pcb_name='',pages=[],size=[W,H],layers=NL,corner=J.get('corner',2),hole=hole),nets=nets,fixed=dict(segs=fs,vias=fv),
  plan={k:extra[k] for k in('PEGS','KEEP','KEEP1')},ref=dict(len=round(sum(v['len'] for v in nets.values()),1),via=sum(v['via'] for v in nets.values())),route_board=dict(pads=P,comps=[{k:c[k] for k in('id','des')} for c in b['comps']],outline=b['outline']))
f=os.path.abspath(sys.argv[3]) if len(sys.argv)>3 else f'{HERE}/cases/{NAME}.json'; json.dump(R,open(f,'w'),ensure_ascii=False,separators=(',',':'))
print(f'{NAME}: {W} x {H} mm {NL}층, 다시 풀 신호 {len(nets)}, 고정 {dict(why)}, 고정 선 {len(fs)} 비아 {len(fv)}/{len(V)}, 정답 비아 {R["ref"]["via"]} 길이 {R["ref"]["len"]} mm, {os.path.getsize(f)//1024} KB')
