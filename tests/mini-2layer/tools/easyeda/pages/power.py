# -*- coding: utf-8 -*-
from sch import *
pg=Page('POWER',IDS['pages']['POWER'])
# 예: 3.3 V LDO. 전원 심볼은 레일 끝 부품 바로 위, GND 는 같은 높이
pg.text(60,1110,'3.3 V')
pg.dec('VBUS',100,1040,[(C1U,'C1')],gy=960)
pg.dec('+3V3',300,1040,[(C1U,'C2'),(C100N,'C3')],gy=960)
