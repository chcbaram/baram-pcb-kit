from sch import *
pg=Page('POWER',IDS['pages']['POWER'])
# ---- USB-C 입력. A/B 면 데이터는 커넥터 옆에서 묶고 ESD 를 지나간다
pg.text(60,1110,'USB-C  2.0 High-Speed, bus powered')
G=880; cn=pg.comp('C165948','CN1',150,965,0,True)
pg.busv([cn(str(n)) for n in(4,3,2,1)],95,G); pg.gnd(95,G)
pg.stub(cn('A5'),'CC1','R',20); pg.stub(cn('B5'),'CC2','R',20); pg.nc(cn,'B8','A8')
pg.wire(cn('B7'),(230,980),(230,960)); pg.wire(cn('A7'),(230,960)); pg.wire((230,960),(325,960),(325,995),(365,995),net='USB_DM')
pg.wire(cn('A6'),(245,970),(245,950)); pg.wire(cn('B6'),(245,950)); pg.wire((245,950),(335,950),(335,935),(365,935),net='USB_DP')
pg.wire(cn('A4B9'),(270,1010)); pg.wire(cn('B4A9'),(270,920)); pg.wire((270,920),(270,1010)); pg.wire((270,1010),(270,1050)); f=pg.H('C2803344','F1',330,1050); pg.wire((270,1050),f('1'),net='VBUS_C'); pg.wire(f.o,(390,1050)); pg.wire((390,1050),(390,1070)); pg.pwr('VBUS',390,1070)
pg.wire(cn('A1B12'),(300,1020),(300,G)); pg.gnd(300,G); pg.wire(cn('B1A12'),(200,910),(200,G)); pg.gnd(200,G)
e=pg.comp('C7519','U12',430,965); pg.stub(e('6'),'USB_DM','R'); pg.stub(e('4'),'USB_DP','R'); pg.stub(e('5'),'VBUS_C','R')
pg.wire(e('2'),(350,965),(350,G)); pg.gnd(350,G)
pg.node(R5K1,'R101',80,820,'CC1'); pg.node(R5K1,'R102',220,820,'CC2')
pg.dec('VBUS',400,820,[(C10U,'C101'),(C100N,'C102')])
# ---- 저전압 LDO 3개: MCU·LCD 용 3.3 V, DAC VP 용 3.6 V, 그 뒤의 1.8 V(VP 가 먼저 켜지고 나중에 꺼진다)
def ldo(lc,ref,Y,vin,vout,cin,couts,title):
    side=GEO[lc]; px={p[1]:(p[2],p[3]) for p in side}; x=250; u=pg.comp(lc,ref,x,Y-px['IN'][1]); gy=Y-70
    pg.text(60,Y+45,title); pg.pwr(vin,100,Y+20); pg.wire((100,Y+20),(100,Y)); pg.cg(cin[0],cin[1],100,Y,gy)
    pg.rail(Y,[100,185]); pg.wire((185,Y),u('IN')); pg.wire(u('EN'),(185,u('EN')[1]),(185,Y))
    if u('GND')[0]==x: pg.wire(u('GND'),(x,gy)); pg.gnd(x,gy)
    else: pg.wire(u('GND'),(165,u('GND')[1]),(165,gy)); pg.gnd(165,gy)
    xs=[340+50*i for i in range(len(couts))]; pg.wire(u('OUT'),(340,Y)); pg.rail(Y,xs)
    for q,(c,r) in zip(xs,couts): pg.cg(c,r,q,Y,gy)
    pg.pwr(vout,xs[-1],Y+20); pg.wire((xs[-1],Y),(xs[-1],Y+20)); pg.nc(u,'N/C')
ldo('C80670','U7',670,'VBUS','+3V3',(C1U,'C103'),[(C1U,'C104')],'3.3 V  MCU, LCD')
ldo('C2873626','U8',510,'VBUS','+3V6',(C1U,'C105'),[(C4U7,'C106')],'3.6 V  DAC VP (low noise)')
ldo('C92498','U9',350,'+3V6','+1V8',(C1U,'C107'),[(C1U,'C108')],'1.8 V  DAC, from +3V6: VP rises first and falls last')
# DAC 아날로그 1.8 V
Y=190; pg.text(60,Y+45,'1.8 V analog  DAC VA, VCP'); pg.pwr('+1V8',100,Y+20); pg.wire((100,Y+20),(100,Y),(140,Y)); f=pg.H(FB,'FB103',140,Y)
pg.wire(f.o,(230,Y)); pg.cg(C100N,'C109',230,Y,Y-60); pg.wire((230,Y),(230,Y+20)); pg.pwr('+1V8A',230,Y+20)
# ---- +-6.5 V 스위칭 전원 TPS65131
pg.text(620,1110,'+-6.5 V converter  TPS65131, 1.38 MHz fixed (PSP = PSN = 0), VPOS 6.46 V, VNEG -6.51 V')
u=pg.comp('C87663','U4',1000,870); P=lambda n:u(str(n)); g=780
pg.busv([P(2),P(3),P(9),P(11)],935,g); pg.gnd(935,g)
pg.stub(P(1),'BST_SW','L'); pg.stub(P(4),'CONV_VIN','L'); pg.stub(P(5),'VBUS','L'); pg.stub(P(6),'VBUS','L')
pg.stub(P(7),'BSW','L'); pg.stub(P(8),'PWR_EN','L'); pg.stub(P(10),'PWR_EN','L'); pg.nc(u,'12','20')
pg.busv([P(25),P(19)],1065,g); pg.gnd(1065,g)
for n,net in((24,'BST_SW'),(23,'+6V5'),(22,'FBP'),(21,'CP'),(18,'CN'),(17,'VREF_NEG'),(16,'FBN'),(15,'-6V5'),(14,'INV_SW'),(13,'INV_SW')): pg.stub(P(n),net,'R')
# 승압: Q1 이 없으면 꺼져 있을 때 L-D 를 거쳐 5 V 가 +6V5 로 새어 나간다
Y=1060; gy=960; x=640; pg.pwr('VBUS',x,Y+20); pg.wire((x,Y+20),(x,Y)); pg.cg(C10U,'C110',x,Y,gy)
q=pg.comp('C15127','Q1',720,Y-10,90,True); pg.wire((x,Y),q('S')); pg.stub(q('G'),'BSW','R',30)
pg.wire(q('D'),(830,Y)); pg.cg(C10U,'C111',830,Y,gy); l=pg.H(LQ,'L1',870,Y); pg.wire((830,Y),l('1'))
pg.wire(l.o,(930,Y)); pg.wire((930,Y),(930,Y-20)); pg.port('BST_SW',930,Y-20,'R'); d=pg.H(DS,'D1',1020,Y,'2'); pg.wire((930,Y),d('2'))
xs=[1090,1140,1190]; pg.wire(d.o,(1090,Y)); pg.dec(None,1090,Y,[(C22U,'C112'),(C47P,'C113'),(C100N,'C114')],gy=gy)
def fb(ref,cref,x,y,top,mid,vt,vb,net):
    """피드백 분배기: 위(top) - 가운데(mid) - 아래. 앞먹임 커패시터는 위 저항과 나란히"""
    r=pg.V(vt,ref[0],x,y); c=pg.V(C12P,cref,x+50,y-5); pg.wire((x,y),(x+50,y),c('1')); m=(x,y-40); pg.wire(c.o,(x+50,y-40),m)
    b=pg.V(vb,ref[1],x,y-50); pg.wire(m,b('1')); pg.wire((x+50,y-40),(x+80,y-40)); pg.port(net,x+80,y-40,'R'); return b
pg.wire((1190,Y),(1250,Y)); pg.wire((1250,Y),(1250,Y+20)); pg.pwr('+6V5',1250,Y+20); b=fb(('R103','R104'),'C115',1250,Y,'+6V5','FBP',R562K,R130K,'FBP'); pg.wire(b.o,(1250,gy)); pg.gnd(1250,gy)
# 제어 전원·보상
pg.pwr('VBUS',1430,Y+20); pg.wire((1430,Y+20),(1430,Y)); f=pg.H(FB,'FB101',1430,Y); pg.wire(f.o,(1510,Y)); pg.cg(C100N,'C116',1510,Y,gy); pg.stub((1510,Y),'CONV_VIN','R',20)
for x,c,r,net in((1230,C10N,'C117','CP'),(1370,C4N7,'C118','CN'),(1500,C220N,'C119','VREF_NEG')): pg.node(c,r,x,880,net)
# 반전
Y=720; gy=640; x=640; pg.port('INV_SW',x,Y,'L'); l=pg.V(LQ,'L2',x+40,Y); pg.wire((x,Y),(x+40,Y)); pg.wire(l.o,(x+40,gy)); pg.gnd(x+40,gy)
d=pg.H(DS,'D2',740,Y); pg.wire((x+40,Y),d('1')); pg.wire(d.o,(820,Y)); pg.dec(None,820,Y,[(C22U,'C120'),(C47P,'C121','2'),(C100N,'C122')],gy=gy)
pg.wire((920,Y),(980,Y)); pg.wire((980,Y),(980,Y+20)); pg.pwr('-6V5',980,Y+20); b=fb(('R105','R106'),'C123',980,Y,'-6V5','FBN',R649K,R121K,'FBN'); pg.wire(b.o,(980,gy-20),(1000,gy-20)); pg.port('VREF_NEG',1000,gy-20,'R')
# ---- LC 필터 + 저잡음 LDO. EN 을 PWR_EN 으로 묶어 스위칭 전원과 함께 켜고 끈다
def head(Y,gy,vin,vf,L,c1,c2,neg,title):
    x=640; pg.text(620,Y+45,title); pg.pwr(vin,x,Y+20); pg.wire((x,Y+20),(x,Y)); l=pg.H(LF,L,x,Y); xs=[730,780]; pg.wire(l.o,(730,Y)); pg.wire((730,Y),(730,Y+20)); pg.pwr(vf,730,Y+20)
    pg.rail(Y,xs); pg.cg(C47P,c1,730,Y,gy,'2' if neg else '1'); pg.cg(C10U,c2,780,Y,gy)
def tail(Y,gy,x,vout,fbnet,R1,R2,Cff,co):
    r=pg.V(R31K6,R1,x,Y); c=pg.V(C10N,Cff,x+50,Y-5); pg.wire((x+50,Y),c('1')); m=(x,Y-40); pg.wire(c.o,(x+50,Y-40),m); b=pg.V(R10K,R2,x,Y-50); pg.wire(m,b('1')); pg.wire(b.o,(x,gy)); pg.gnd(x,gy)
    pg.rail(Y,[x,x+50,x+110,x+160])
    for q,rr in zip((x+110,x+160),co): pg.cg(C10U,rr,q,Y,gy)
    pg.pwr(vout,x+160,Y+20); pg.wire((x+160,Y),(x+160,Y+20)); return m
Y=540; gy=440; head(Y,gy,'+6V5','+6V5F','L3','C124','C125',0,'LC filter + LDO  +4.93 V')
u=pg.comp('C16430','U5',1000,Y-10,0,True); pg.wire((780,Y),u('IN')); pg.wire(u('9'),(940,Y+10),(940,gy)); pg.gnd(940,gy); pg.nc(u,'NC','DNC')
pg.stub(u('NR/SS'),'NR_P','L',45); pg.stub(u('EN'),'PWR_EN','L',25); pg.stub(u('FB'),'FB_P','R',15); pg.wire(u('GND'),(1055,u('GND')[1]),(1055,gy)); pg.gnd(1055,gy)
pg.wire(u('OUT'),(1200,Y)); m=tail(Y,gy,1200,'+5VA','FB_P','R107','R108','C126',('C127','C128')); pg.stub(m,'FB_P','L',15); pg.node(C10N,'C129',1480,Y-20,'NR_P',gy=gy)
Y=340; gy=230; head(Y,gy,'-6V5','-6V5F','L4','C130','C131',1,'LC filter + LDO  -4.9 V')
u=pg.comp('C33835','U6',1000,Y-40); pg.wire((780,Y),u('IN')); pg.nc(u,'NC','DNC'); pg.stub(u('EN'),'PWR_EN','L',25); pg.stub(u('NRSS'),'NR_N','R',15); pg.stub(u('FB'),'FB_N','R',15)
pg.wire(u('EP'),(990,gy)); pg.gnd(990,gy); pg.wire(u('GND'),(1010,gy),(990,gy))
pg.wire(u('OUT'),(1200,Y)); m=tail(Y,gy,1200,'-5VA','FB_N','R109','R110','C132',('C133','C134')); pg.stub(m,'FB_N','L',15); pg.node(C10N,'C135',1480,Y-20,'NR_N',gy=gy)
