# -*- coding: utf-8 -*-
"""cost.py 가 비용을 늘리는 것을 잡는지, 문제없는 보드에서 조용한지 시험한다. tests/run.py 가 부른다: python3 cost.py <도구 폴더>"""
import sys
sys.path=[p for p in sys.path if not p.endswith('/tests')]; sys.path.insert(0,sys.argv[1]); sys.argv=['x']; import cost
K=cost.K; bad=0
def t(name,want,via=(.2,.45),std=False,**k):   # want: 나와야 하는 글. None 이면 '추가' 가 없어야 한다
    global bad; cost.load=lambda n:dict(segs=[],vias=[['A',0,0,*via]]) if n=='routes_board.json' else None
    old={a:getattr(K,a) for a in k}; [setattr(K,a,v) for a,v in k.items()]; r=cost.pcb(std); [setattr(K,a,v) for a,v in old.items()]
    ok=not any(q=='추가' for q,_,_ in r) if want is None else any(want in a for _,a,_ in r); bad+=not ok; print('맞음' if ok else '틀림',name)
t('비아 0.2/0.45 는 조용함',None); t('비아 0.3/0.4 는 조용함',None,(.3,.4)); t('비아 0.2/0.4','비아 0.2/0.4',(.2,.4)); t('비아 0.25/0.4','비아 0.25/0.4',(.25,.4)); t('비아 구멍 0.15','비아 0.15/0.45',(.15,.45))
t('8층','8층',NL=8); t('한 변 120','100 을 넘는다',W=120.); t('Standard 에서 작은 보드','70 x 70',std=True); t('Standard 에서 고정 구멍 고리','고정 구멍',std=True,HOLE=dict(K.HOLE,inset=3,pad=5.4))
cost.load=lambda n:{'C1':dict(model='옛 값')}; ok=cost.lookup({'C1','C2'},True)=={'C1':dict(model='옛 값'),'C2':None}; bad+=not ok; print('맞음' if ok else '틀림','모르는 부품은 빈 값')
print('틀린 것',bad)
