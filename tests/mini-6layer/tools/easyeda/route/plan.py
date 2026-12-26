# -*- coding: utf-8 -*-
from planlib import *
ZONES=[('+3V3',box(-4,-5,10,5))]
POWER=[('+3V3','.4','C2.1',1),('+3V3','.4','C3.1',1)]
SUPPLY={'+3V3':(['C2.1'],.25)}
if __name__=='__main__':
    import json; json.dump(dict(segs=segs,vias=vias),open(rt.B+'manual.json','w')); print('손배선 선',len(segs),'비아',len(vias))
