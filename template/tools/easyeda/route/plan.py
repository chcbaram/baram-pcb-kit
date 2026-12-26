# -*- coding: utf-8 -*-
"""이 보드의 배선 계획. 도구와 바꿀 수 있는 값은 planlib.py"""
from planlib import *
# ZONES=[('+3V3',[(x,y),...])]        L3 전원 영역
# path('USB_DP',.24,'CN1.A6',(x,y),'U1.35'); via('GND',(x,y))
# THERMAL={'U1.49':(3.6,3.6)}; SUPPLY={'+3V3':(['U2.5'],.25)}
if __name__=='__main__':   # 손배선만 따로 검사: python3 route/plan.py; python3 route/check.py build/manual.json
    import json; json.dump(dict(segs=segs,vias=vias),open(rt.B+'manual.json','w')); print('손배선 선',len(segs),'비아',len(vias))
