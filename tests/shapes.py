# -*- coding: utf-8 -*-
"""route/loops.py 의 고리, 스침, 보호 소자 순서 검사를 작은 모양으로 시험한다. tests/run.py 가 부른다: python3 shapes.py <도구 폴더>"""
import sys
from types import SimpleNamespace as O
sys.path.insert(0,sys.argv[1]+'/route'); sys.argv=['x']; import loops
def pad(r,x,y): return O(ref=r,num='1',name=r+'.1',net='A',L=(1,),x=x,y=y,hw=.2,hh=.2)
def seg(*p,w=.2,l=1): return [['A',l,*a,*b,w] for a,b in zip(p,p[1:])]
via=lambda x,y:['A',x,y,.2,.45]
def t(name,want,got): ok=want==got; print('맞음' if ok else '틀림',name,got); return ok
CN,D,U=pad('CN1',0,0),pad('D1',3,0),pad('U1',6,0); P=[CN,D,U]; line=seg((0,0),(3,0),(6,0))
find=lambda s,v=():len(loops.find(dict(segs=s,vias=list(v)),P)); graze=lambda s,v=():len(loops.graze(dict(segs=s,vias=list(v)),P)); by=lambda s:loops.bypass(s,[],P,'A',{'CN1'},{'U1'},{'D1'})
r=[
t('한 줄은 고리가 아님',0,find(line)),
t('갈라졌다 다시 붙음',1,find(line+seg((3.5,0),(3.8,.3),(5,.3),(5.3,0)))),
t('가지는 고리가 아님',0,find(line+seg((4,0),(4,1)))),
t('비아 가장자리만 스침',True,graze(line+seg((0,3),(6,3),w=.25,l=2),[via(3,3.32)])>0),
t('비아 중심을 지남',0,graze(seg((0,3),(3,3),(6,3),w=.25,l=2),[via(3,3)])),
t('비아에서 멀리 떨어짐',0,graze(seg((0,3),(6,3),w=.25,l=2),[via(3,3.6)])),
t('나란한 두 선이 살짝 겹침',True,graze(seg((0,3),(6,3))+seg((0,3.18),(6,3.18)))>0),
t('보호 소자를 지나감',False,by(line)),
t('보호 소자가 가지로 달림',True,by(seg((0,0),(0,1),(6,1),(6,0))+seg((3,1),(3,0)))),
]
print('틀린 것',r.count(False))
