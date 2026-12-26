# -*- coding: utf-8 -*-
from planlib import *
CLS={'+3V3':W['.4']}; GRP={'+3V3':2}
SUPPLY={'+3V3':(['C2.1'],.25)}
if __name__=='__main__':
    import json; json.dump(dict(segs=segs,vias=vias),open(rt.B+'manual.json','w'))
