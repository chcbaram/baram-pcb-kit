# -*- coding: utf-8 -*-
"""배선기 비교 시험. cases/*.json 의 보드를 다시 풀어 남은 신호, 비아, 길이를 실제 배선(정답)과 비교한다.
  python3 tests/route/bench.py [--tools 폴더] [--router nr|nr45|nr45_v2] [--grid .05] [--sec 25] [--clr .155] [--seeds 3] [--case 이름,이름] [--extra 파일.json] [--out 결과.json]
  --tools: 시험할 route/ 가 든 easyeda 도구 폴더(기본은 kit 의 tools/easyeda). 원본은 고치지 않고 임시 폴더에 복사해 돌린다
채점은 배선기와 따로 여기서 한다: 이어지지 않은 신호, 다른 넷과의 간격(선-선 0.102, 그 밖 0.152, 관통 패드 0.2)."""
import argparse,collections,glob,json,math,os,shutil,subprocess,sys,tempfile,time
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from judge import judge
HERE=os.path.dirname(os.path.abspath(__file__)); K=os.path.dirname(os.path.dirname(HERE))
a=argparse.ArgumentParser(); a.add_argument('--tools',default=K+'/tools/easyeda'); a.add_argument('--router',default='nr'); a.add_argument('--grid',type=float,default=.05); a.add_argument('--sec',default='25'); a.add_argument('--seeds',type=int,default=3); a.add_argument('--case',default=''); a.add_argument('--extra',default=''); a.add_argument('--out',default=''); a.add_argument('--clr',type=float,default=.155); a.add_argument('--jobs',type=int,default=0); a.add_argument('--keep',action='store_true'); a=a.parse_args()
PLAN='''from planlib import *
import json,os
_c=json.load(open(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))+'/case.json')); segs[:]=[list(s) for s in _c['fixed']['segs']]; vias[:]=[list(v) for v in _c['fixed']['vias']]
PEGS=[tuple(q) for q in _c['plan']['PEGS']]; KEEP=[tuple(q) for q in _c['plan']['KEEP']]; KEEP1=[tuple(q) for q in _c['plan']['KEEP1']]
_n=_c['nets']; CW=sorted({round(max(.0635,v['w']/2),4) for v in _n.values()}); CW=(CW+[.15,.2,.25,.3,.35,.4])[:max(6,len(CW))]; CLS={n:CW.index(round(max(.0635,v['w']/2),4)) for n,v in _n.items()}
CLR={n:_CLR for n in _n}; MANUAL={p.net for p in P if p.net}-set(_n); AUTOGND_SKIP={p.name for p in P if p.net=='GND'}
'''
CASES=[f for f in sorted(glob.glob(HERE+'/cases/*.json')) if not a.case or os.path.basename(f)[:-5] in a.case.split(',')]+[f for f in a.extra.split(',') if f]
W=tempfile.mkdtemp(prefix='rbench_'); BIN=W+'/router'; src=f'{a.tools}/route/{a.router}.cpp'
r=subprocess.run(['clang++','-O3','-ffast-math','-march=native','-std=c++17',src,'-o',BIN],capture_output=True,text=True)
if r.returncode: sys.exit(r.stderr[-2000:])
out={}
def one(f):
    c=json.load(open(f)); n=c['name']; E=f'{W}/{n}'; os.makedirs(E+'/build')
    for q in('route','board.py','ids.json'):
        s=f'{a.tools}/{q}'
        if os.path.isdir(s): shutil.copytree(s,f'{E}/{q}',ignore=shutil.ignore_patterns('__pycache__','plan.py'))
        elif os.path.exists(s) and q!='ids.json': shutil.copy(s,f'{E}/{q}')
    shutil.copy(BIN,f'{E}/build/{a.router}'); json.dump(c['board'],open(E+'/board.json','w')); json.dump(c['route_board'],open(E+'/build/route_board.json','w')); json.dump(c,open(E+'/case.json','w'))
    open(E+'/route/plan.py','w').write(PLAN.replace('_CLR',str(a.clr))+(f'GRID=({a.grid},rt.H2)\n' if a.router.startswith('nr45') else ''))
    drv='''import sys,json,pickle
sys.path.insert(0,'route'); import run,rt,plan
if len(sys.argv)==1:
    U,x,y=run.build(); pickle.dump(U,open('build/U.pkl','wb')); print(json.dumps([len(U),x,y]))
else:
    U=pickle.load(open('build/U.pkl','rb')); R=[]
    for i in range(int(sys.argv[1])):
        s,v,b=run.collect(U,f'build/nr_{i}.json'); R.append([s[len(plan.segs):],v[len(plan.vias):],[q[0] for q in b]])
    P=[dict(net=p.net,L=sorted(p.L),x=p.x,y=p.y,hw=p.hw,hh=p.hh,kind=p.kind,hole=p.hole,ref=p.ref) for p in plan.P]; json.dump([R,P],open('build/ans.json','w'))
'''
    open(E+'/drv.py','w').write(drv); r=subprocess.run([sys.executable,'drv.py'],cwd=E,capture_output=True,text=True)
    if r.returncode: print(n,'입력을 만들지 못함',r.stderr.strip().split('\n')[-1]); return
    U=json.loads(r.stdout.strip().split('\n')[-1]); t=time.time()
    ps=[subprocess.Popen([f'{E}/build/{a.router}',E+'/build/nr.in',f'{E}/build/nr_{i}.json',str(i+1),a.sec],stdout=open(f'{E}/build/nr_{i}.log','w'),stderr=subprocess.STDOUT) for i in range(a.seeds)]
    [p.wait() for p in ps]; t=time.time()-t; r=subprocess.run([sys.executable,'drv.py',str(a.seeds)],cwd=E,capture_output=True,text=True)
    if r.returncode: print(n,'결과를 읽지 못함',r.stderr.strip().split('\n')[-1],open(f'{E}/build/nr_0.log').read()[-300:]); return
    class Q: pass
    R,PD=json.load(open(E+'/build/ans.json')); P=[]
    for d in PD: q=Q(); q.__dict__.update(d); q.L=set(d['L']); P.append(q)
    res=[]
    for s,v,b in R:
        o,g=judge(P,set(c['nets']),c['fixed']['segs']+s,c['fixed']['vias']+v); res.append(dict(left=len(o|g),open=len(o),close=len(g-o),via=len(v),len=round(sum(math.hypot(q[2]-q[4],q[3]-q[5]) for q in s),1)))
    res.sort(key=lambda q:(q['left'],q['via']*2+q['len'])); b=res[0]; out[n]=dict(best=b,all=res,nets=len(c['nets']),ref=c['ref'],grid=U[1:],sec=round(t,1))
    print(f"{n:9} 신호 {len(c['nets']):3} | 남음 {b['left']:3} (끊김 {b['open']}, 간격 {b['close']}) | 다 푼 씨앗 {sum(q['left']==0 for q in res)}/{len(res)} | 비아 {b['via']:3} (실제 {c['ref']['via']}) | 길이 {b['len']:7} (실제 {c['ref']['len']}) | 격자 {U[1]}x{U[2]} | {t:.0f}초",flush=True)
from concurrent.futures import ThreadPoolExecutor
with ThreadPoolExecutor(len(CASES) if a.jobs==0 else a.jobs) as ex: list(ex.map(one,CASES))   # 보드를 동시에 푼다. 비교할 때는 두 설정을 같은 --jobs, --seeds 로 돌린다
if a.out: json.dump(dict(router=a.router,grid=a.grid,sec=a.sec,seeds=a.seeds,cases=out),open(a.out,'w'),ensure_ascii=False,indent=1)
print('작업 폴더',W) if a.keep else shutil.rmtree(W)
