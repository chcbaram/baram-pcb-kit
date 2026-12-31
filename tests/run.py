#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""공용 도구를 고친 뒤 돌리는 시험. 예제 보드(baram-dac 4층, mini-2layer, mini-6layer)를 임시 폴더에서 검사하고, 저장해 둔 결과와 비교한다.
  python3 tests/run.py          비교. 다르면 차이를 보여 주고 1 로 끝난다
  python3 tests/run.py --save   지금 결과를 새 기준으로 저장(차이를 눈으로 확인한 뒤에만)
보드에 이미 복사된 도구에는 영향이 없다. baram-dac 의 회로도는 선을 정리하기 전 것이라 STYLE 3건이 나오는 것이 맞다(검사가 잡는지 보려고 남겨 둔다)."""
import difflib,hashlib,os,re,shutil,subprocess,sys,tempfile
from concurrent.futures import ThreadPoolExecutor
K=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); PY=sys.executable; bad=0
FN={'회로도 생성':'sch','선과 이름':'wires','배선 모양':'shapes','모양 점검':'audit','되읽기':'readback','회로도 대조':'netlist','배치':'place','부품 간격':'spacing','배선 검사':'route_check','스티칭과 면':'pour','배선기 입력':'router_in','부은 동박':'poured','전원 저항':'power','거버':'gerber','발주 파일':'production','JS 만들기':'js','배선기 빌드':'router_build','비용':'cost','비용 규칙':'cost_rules'}
for b in sorted(d for d in os.listdir(K+'/tests') if os.path.isdir(f'{K}/tests/{d}/tools')):
    S=f'{K}/tests/{b}'; W=tempfile.mkdtemp(prefix='pcbkit_'); E=W+'/tools/easyeda'
    shutil.copytree(K+'/tools/easyeda',E,ignore=shutil.ignore_patterns('build','__pycache__')); shutil.copytree(S+'/tools',W+'/tools',dirs_exist_ok=True)
    def sh(*c): r=subprocess.run(c,cwd=E,capture_output=True,text=True); return (r.stdout+r.stderr).replace(os.path.realpath(E),'<E>').replace(E,'<E>')
    def f(p): return hashlib.sha256(re.sub(rb'(/private)?'+re.escape(W.encode()),b'',open(E+'/'+p,'rb').read())).hexdigest()[:16]+' '+p+'\n'
    o={}; o['회로도 생성']=sh(PY,'run.py','-q')+f('build/netlist.json')+''.join(f(f'build/{p}.js') for p in sorted(n[:-3].upper() for n in os.listdir(E+'/pages') if n.endswith('.py'))); o['되읽기']=sh(PY,'route/readback.py')+f('build/routes_board.json')
    shutil.copy(E+'/build/routes_board.json',E+'/build/routes.json')
    J={'선과 이름':lambda:sh(PY,K+'/tests/wires.py',E),'배선 모양':lambda:sh(PY,K+'/tests/shapes.py',E),'모양 점검':lambda:sh(PY,'route/audit.py','build/routes_board.json'),'회로도 대조':lambda:sh(PY,'check_netlist.py'),'배치':lambda:sh(PY,'pcb/place.py')+f('build/place.json'),'부품 간격':lambda:sh(PY,'pcb/jlc_spacing.py'),'배선 검사':lambda:sh(PY,'route/check.py','build/routes_board.json'),
       '스티칭과 면':lambda:sh(PY,'route/pour.py','4','keep')+f('build/routes_final.json')+f('build/route_pour.js'),'배선기 입력':lambda:sh(PY,'-c',"import sys; sys.path.insert(0,'route'); import run; print(run.build()[1:])")+f('build/nr.in'),
       '부은 동박':lambda:sh(PY,'route/poured.py'),'전원 저항':lambda:sh(PY,'route/power.py'),'거버':lambda:sh(PY,'pcb/gerber_check.py','build/prod/gerber.zip'),'발주 파일':lambda:sh(PY,'pcb/production.py','build/prod'),'비용':lambda:sh(PY,'cost.py','5','--cached'),'비용 규칙':lambda:sh(PY,K+'/tests/cost.py',E),
       'JS 만들기':lambda:sh(PY,'js.py')+''.join(f('build/js/'+n) for n in sorted(os.listdir(E+'/build/js'))),'배선기 빌드':lambda:sh('clang++','-O3','-std=c++17','route/nr.cpp','-o','build/nr')+sh('clang++','-O3','-ffast-math','-std=c++17','route/nr45_v2.cpp','-o','build/nr45_v2') or 'ok\n'}
    if b!='baram-dac': [J.pop(k) for k in('선과 이름','배선 모양','회로도 대조','배선기 빌드','비용 규칙')]
    with ThreadPoolExecutor(6) as ex: o.update({k:r.result() for k,r in {k:ex.submit(g) for k,g in J.items()}.items()})
    os.makedirs(S+'/expected',exist_ok=True)
    for k,v in o.items():
        p=f'{S}/expected/{FN[k]}.txt'
        if '--save' in sys.argv: open(p,'w',encoding='utf-8').write(v); continue
        a=open(p,encoding='utf-8').read() if os.path.exists(p) else ''
        if a==v: print('같음',b,k)
        else: bad+=1; print('다름',b,k); print(''.join('    '+l for l in list(difflib.unified_diff(a.splitlines(True),v.splitlines(True),'기준','지금',n=0))[:14]))
    shutil.rmtree(W)
print('저장함' if '--save' in sys.argv else f'다른 것 {bad}'); sys.exit(bool(bad))
