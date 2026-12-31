# -*- coding: utf-8 -*-
"""예제 보드(tests/baram-dac)를 plan.py 그대로 전부 풀고 run -> tidy -> pour -> check 까지 간다. 간격 위반이나 끊긴 넷이 있으면 1 로 끝난다.
  python3 tests/route/full.py [씨앗 수] [초]     배선기마다 따로 풀고, 동시에 돌린다
bench.py 는 신호만 다시 풀므로 전원·GND 비아(0.3 mm 구멍)에서 나는 문제는 여기서만 보인다."""
import itertools,os,re,shutil,subprocess,sys,tempfile
from concurrent.futures import ThreadPoolExecutor
K=os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); N,T=(sys.argv[1:]+['2','40'][len(sys.argv)-1:])[:2]
RS=re.search(r"^ROUTERS=\((.*?)\)",open(K+'/tools/easyeda/route/planlib.py',encoding='utf-8').read(),re.M).group(1).replace("'",'').strip(',').split(',')
def one(r):
    W=tempfile.mkdtemp(prefix='rfull_'); E=W+'/tools/easyeda'; shutil.copytree(K+'/tools/easyeda',E,ignore=shutil.ignore_patterns('build','__pycache__')); shutil.copytree(K+'/tests/baram-dac/tools',W+'/tools',dirs_exist_ok=True); o=''; bad=[]
    for c in(['run.py','-q'],['route/run.py',N,T,r],['route/tidy.py'],['route/pour.py','4'],['route/check.py','build/routes_final.json']):
        q=subprocess.run([sys.executable,*c],cwd=E,capture_output=True,text=True); o=q.stdout
        if q.returncode and c[0]!='run.py': return r,[f'{c[0]} 가 멈춤: '+(q.stderr.strip().split('\n') or [''])[-1]],''
        if c[0]=='route/run.py': s=[l for l in o.split('\n') if l.startswith(r) and '끝' in l]+[l for l in o.split('\n') if l.startswith('고른 답')]
    for k in('간격 위반','끊긴 넷'):
        i=o.split('\n').index(next(l for l in o.split('\n') if l.startswith(k))); L=o.split('\n')[i:]
        if L[0].split()[-1]!='0': bad+=[L[0]]+list(itertools.takewhile(lambda l:l.startswith('   '),L[1:9]))
    shutil.rmtree(W); return r,bad,'\n'.join('   '+l[:110] for l in s)
with ThreadPoolExecutor() as ex: R=list(ex.map(one,RS))
for r,bad,s in R: print(r,'통과' if not bad else '문제','\n'+s,*('\n   '+b for b in bad))
sys.exit(any(b for _,b,_ in R))
