#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""공용 도구를 보드 저장소로 복사하고, 나중에 원할 때만 새 버전을 가져온다.
  python3 kit.py new    <보드 저장소>            처음 한 번: tools/easyeda 와 문서 양식을 복사(있는 파일은 두고 넘어간다)
  python3 kit.py diff   <보드 저장소>            공용 도구와 무엇이 다른지 본다(바꾸지 않는다)
  python3 kit.py update <보드 저장소> [파일 ...]  보드에서 고치지 않은 파일만 새 버전으로. 고친 파일은 이름만 알려 준다
복사한 때의 버전과 파일 지문을 보드의 tools/easyeda/kit.lock.json 에 적는다."""
import hashlib,json,os,shutil,subprocess,sys
K=os.path.dirname(os.path.abspath(__file__)); SRC=K+'/tools/easyeda'
def files(): return sorted(os.path.relpath(os.path.join(d,f),SRC) for d,_,F in os.walk(SRC) for f in F if '__pycache__' not in d and '/build' not in d and not f.startswith('.') and not f.endswith('.pyc'))
def h(p): return hashlib.sha256(open(p,'rb').read()).hexdigest()[:16] if os.path.exists(p) else None
def git(*a): return subprocess.run(['git','-C',K,*a],capture_output=True,text=True).stdout.strip()
def ver(): return (git('rev-parse','--short','HEAD') or '?')+('+수정중' if git('status','--porcelain','tools') else '')
def state(D):   # 파일마다: 같음 / 새 버전 있음 / 보드에서 고침 / 둘 다 바뀜 / 없음
    L=D+'/kit.lock.json'; lock=json.load(open(L))['files'] if os.path.exists(L) else {}; o={}
    for f in files():
        a,b,c=h(f'{SRC}/{f}'),h(f'{D}/{f}'),lock.get(f)
        o[f]='같음' if a==b else '없음' if b is None else '새 버전 있음' if b==c else '보드에서 고침' if a==c else '둘 다 바뀜' if c else '기록 없이 다름'
    for f in lock:
        if f not in o: o[f]='공용에서 없어짐'
    return o
def save(D,done):   # 복사한 파일의 지문만 새로 적는다. 보드에서 고친 파일의 옛 지문은 그대로 둔다
    L=D+'/kit.lock.json'; j=json.load(open(L)) if os.path.exists(L) else {'files':{}}; j['kit']='https://github.com/chcbaram/baram-pcb-kit'
    if done: j['version']=ver()
    for f in done: j['files'][f]=h(f'{SRC}/{f}')
    json.dump(j,open(L,'w',encoding='utf-8'),indent=1,ensure_ascii=False,sort_keys=True)
def put(D,f): os.makedirs(os.path.dirname(f'{D}/{f}'),exist_ok=True); shutil.copy2(f'{SRC}/{f}',f'{D}/{f}')
def main():
    if len(sys.argv)<3 or sys.argv[1] not in('new','diff','update'): sys.exit(__doc__)
    cmd,R=sys.argv[1],os.path.abspath(sys.argv[2]); D=R+'/tools/easyeda'
    if R==K: sys.exit('공용 저장소 자신에는 쓰지 않는다')
    if cmd=='new':
        S=state(D); n=[f for f,s in S.items() if s=='없음']
        for f in n: put(D,f)
        save(D,n); print('도구 복사',len(n),'개, 버전',ver())
        for f,s in S.items():
            if s not in('없음','같음'): print('  그대로 둠',f,'('+s+')')
        for d,_,F in os.walk(K+'/template'):
            for f in F:
                if f.startswith('.DS'): continue
                r=os.path.relpath(os.path.join(d,f),K+'/template'); t=f'{R}/{r}'
                if os.path.exists(t): print('  있음, 그대로 둠',r); continue
                os.makedirs(os.path.dirname(t),exist_ok=True); shutil.copy2(os.path.join(d,f),t); print('  양식',r)
        print('다음: tools/easyeda/board.json 을 채우고 python3 tools/easyeda/setup/new_project.py')
        return
    if not os.path.isdir(D): sys.exit('tools/easyeda 가 없다. 먼저 new')
    S=state(D); L=D+'/kit.lock.json'; print('보드의 버전',json.load(open(L)).get('version') if os.path.exists(L) else '기록 없음','/ 공용',ver())
    if cmd=='diff':
        for f,s in S.items():
            if s!='같음': print(f'  {s:8s} {f}')
        print('같음',sum(s=='같음' for s in S.values()),'/',len(S)); print('내용 비교: diff -u <보드>/tools/easyeda/<파일>',SRC+'/<파일>'); return
    want=[f.replace('tools/easyeda/','') for f in sys.argv[3:]] or list(S); done=[]
    for f in want:
        s=S.get(f)
        if s in('새 버전 있음','없음'): put(D,f); done.append(f); print('  바꿈',f)
        elif s!='같음': print('  그대로 둠',f,'('+str(s)+')')
    save(D,done); print('바꾼 파일',len(done))
main()
