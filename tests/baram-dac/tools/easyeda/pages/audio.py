from sch import *
pg=Page('AUDIO',IDS['pages']['AUDIO'])
# ---- I2S 레벨 변환: 1번 뱅크 B->A (BCLK, LRCK), 2번 뱅크 A->B (DATA, RESET)
pg.text(60,1110,'I2S level shift  3.3 V - 1.8 V'); u=pg.comp('C133244','U10',230,960); P=lambda n:u(str(n)); g=905
pg.wire(P(16),(P(16)[0],1040),(145,1040)); pg.busv([P(1),P(4)],145,g); pg.wire((145,1040),(145,P(1)[1])); pg.gnd(145,g)
pg.stub(P(2),'+1V8','L'); pg.stub(P(3),'+3V3','L')
for n,y,net,s in((5,870,'+3V3','L'),(6,850,'I2S_BCLK','L'),(7,830,'I2S_LRCK','L'),(8,850,'I2S_DATA_R','R'),(15,1080,'DAC_BCLK_B','R'),(14,1065,'DAC_LRCK_B','R'),(13,1050,'DAC_SDIN','R')):
    x=160 if s=='L' else 310; pg.wire(P(n),(P(n)[0],y),(x,y)); pg.port(net,x,y,s)
pg.busv([P(10),P(11)],325,g); pg.gnd(325,g); pg.stub(P(9),'DAC_RESET','R',50); pg.stub(P(12),'DAC_RST','R',50)
pg.dec('+3V3',90,770,[(C100N,'C401')]); pg.dec('+1V8',200,770,[(C100N,'C402')]); pg.node(R10K,'R401',310,770,'DAC_RST',gy=710)
# ---- I2C 레벨 변환
pg.text(60,655,'I2C level shift'); u=pg.comp('C33196','U11',230,590); g=530
pg.wire(u('GND'),(150,u('GND')[1]),(150,g)); pg.gnd(150,g)
for n,net in(('VREF1','+1V8'),('SCL1','DAC_SCL_B'),('SDA1','DAC_SDA_B')): pg.stub(u(n),net,'L')
for n,net in(('SCL2','DAC_SCL'),('SDA2','DAC_SDA')): pg.stub(u(n),net,'R')
y=u('VREF2')[1]; pg.wire(u('EN'),(310,u('EN')[1]),(310,y)); pg.wire(u('VREF2'),(310,y)); pg.wire((310,y),(430,y)); r=pg.V(R200K,'R402',430,y+50); pg.wire(r.o,(430,y)); pg.pwr('+3V3',430,y+60); pg.wire((430,y+60),r('1')); pg.cg(C100N,'C403',430,y,g)
for x,y,ref,net,v in((80,430,'R403','DAC_SCL_B','+1V8'),(80,310,'R404','DAC_SDA_B','+1V8'),(260,430,'R405','DAC_SCL','+3V3'),(260,310,'R406','DAC_SDA','+3V3')): pg.up(R4K7,ref,x,y,net,v)
# ---- 오실레이터. 켜기 핀은 떠 있으면 켜지므로 1.8 V 분압(10k/12k)으로 확실히 끈다. 하나만 켠다
pg.text(510,1110,'MCLK  enable one only, both off at reset'); 
for lc,ref,y,net,ra,rb,rs,t in(('C5203547','X2',1010,'OSC_24M_EN','R407','R408','R409','24.576 MHz  48k family'),('C2901572','X3',860,'OSC_22M_EN','R410','R411','R412','22.5792 MHz  44.1k family')):
    x=730; o=pg.comp(lc,ref,x,y); p={n:o(str(n)) for n in(1,2,3,4)}; g=y-70; Y=p[1][1]
    pg.port(net,550,Y,'L'); r=pg.H(R10K,ra,560,Y); pg.wire((550,Y),r('1')); pg.wire(r.o,(615,Y)); pg.wire((615,Y),p[1]); pg.cg(R12K,rb,615,Y,g); pg.wire(p[2],(645,p[2][1]),(645,g)); pg.gnd(645,g)
    pg.wire(p[4],(825,Y),(825,Y+20)); pg.pwr('+1V8',825,Y+20); r=pg.H(R33,rs,835,p[3][1]); pg.wire(p[3],r('1')); pg.wire(r.o,(885,p[3][1])); pg.port('DAC_MCLK',885,p[3][1],'R'); pg.text(670,y+25,t,10)
pg.dec('+1V8',540,720,[(C100N,'C404'),(C100N,'C405')])
for ref,y,a,b in(('R413',730,'DAC_SCLK','DAC_BCLK_B'),('R414',690,'DAC_LRCK','DAC_LRCK_B')): r=pg.H(R33,ref,760,y); pg.stub(r('1'),a,'L',10); pg.stub(r.o,b,'R',10)
# ---- DAC CS43198. I2C 주소 0x30 (ADR = GND), 외부 MCLK 이므로 XTO 는 GND
cx,cy=1170,900; u=pg.comp('C1554755','U2',cx,cy); P=lambda n:u(str(n)); pg.text(1080,1110,'CS43198  I2S master, I2C 0x30'); g=760
L={1:'DAC_SCL_B',2:'DAC_SDIN',4:'+1V8',5:'DAC_FILTP',6:'DAC_FILTN',7:'+1V8A',9:'DAC_VAN',10:'FLYP_VA',11:'FLYN_VA',13:'REF_L',14:'DAC_OUT_L',16:'DAC_OUT_R',17:'REF_R',18:'VCP_FILTN',20:'FLYN_VCP'}
R={21:'VCP_FILTP',23:'FLYC_VCP',24:'FLYP_VCP',25:'+1V8A',26:'+3V6',28:'DAC_RST',31:'+1V8',34:'DAC_SCLK',37:'DAC_MCLK',38:'DAC_LRCK',39:'DAC_SDA_B'}
for n,net in L.items(): pg.stub(P(n),net,'L')
for n,net in R.items(): pg.stub(P(n),net,'R')
pg.busv([P(n) for n in(8,12,15,19)],cx-110,g); pg.gnd(cx-110,g); pg.busv([P(n) for n in(41,36,35,30)],cx+110,g); pg.gnd(cx+110,g); pg.nc(u,*[str(n) for n in(3,22,27,29,32,33,40)])
# 부동 커패시터와 디커플링 (Cirrus 권장값)
for ref,lc,y,a,b in(('C406',C15U,1080,'+1V8A','DAC_FILTP'),('C407',C15U,1035,'DAC_VAN','DAC_FILTN'),('C408',C2U2,990,'FLYP_VA','FLYN_VA'),('C409',C2U2,945,'FLYP_VCP','FLYC_VCP'),('C410',C2U2,900,'FLYC_VCP','FLYN_VCP')):
    c=pg.H(lc,ref,1490,y); pg.stub(c('1'),a,'L',10); pg.stub(c.o,b,'R',10)
pg.dec('+1V8',1430,820,[(C100N,'C411'),(C100N,'C412')]); pg.dec('+3V6',1540,820,[(C4U7,'C413'),(C100N,'C414')]); pg.dec('+1V8A',1430,690,[(C2U2,'C415'),(C2U2,'C416')])
for ref,x,net in(('C418',1080,'VCP_FILTP'),('C419',1240,'VCP_FILTN'),('C417',1540,'DAC_VAN')): pg.node(C2U2,ref,x,690,net,l=10)
# ---- 출력단: 의사 차동(AOUT - REF)을 받는 이득 1 차동 앰프. 기준은 잭의 GND 에서 채널마다 따로 가져온다
pg.text(520,615,'Difference amp, gain 1  (all signal R 1k 0.1%, C 470p C0G)'); x0=620
for ch,y0,r1,r2,c1,r3,r4,c2 in(('L',570,'R415','R416','C420','R417','R418','C421'),('R',350,'R419','R420','C422','R421','R422','C423')):
    X=x0+80; y1=y0-110; yb=y0-60
    r=pg.H(R1KF,r1,x0+20,y0); pg.wire((x0,y0),r('1')); pg.port('DAC_OUT_'+ch,x0,y0,'L'); pg.wire(r.o,(X,y0)); pg.rail(y0,[X,X+50]); pg.stub((X+50,y0),'INP_'+ch,'R',20)
    r=pg.V(R1KF,r2,X,y0-10); pg.wire((X,y0),r('1')); pg.wire(r.o,(X,yb)); c=pg.V(C470P,c1,X+50,y0-15); pg.wire((X+50,y0),c('1')); pg.wire(c.o,(X+50,yb)); pg.rail(yb,[X,X+50]); pg.wire((X,yb),(x0,yb)); pg.port('REF_'+ch,x0,yb,'L')
    r=pg.H(R1KF,r3,x0+20,y1); pg.wire((x0,y1),r('1')); pg.port('REF_'+ch,x0,y1,'L'); pg.wire(r.o,(X,y1)); r=pg.H(R1KF,r4,X+20,y1); pg.wire((X,y1),r('1')); e=X+80; pg.wire(r.o,(e,y1)); pg.stub((e,y1),'AMP_'+ch,'R',20)
    c=pg.H(C470P,c2,X+25,y1-30); pg.wire((X,y1),(X,y1-30),c('1')); pg.wire(c.o,(e,y1-30),(e,y1)); pg.wire((X,y1),(X,y1+25),(X+10,y1+25)); pg.port('INN_'+ch,X+10,y1+25,'R')
u=pg.comp('C2876559','U3',1050,470); P=lambda n:u(str(n)); g=400; pg.text(960,555,'OPA1622  thermal pad = V-')
# L 은 앰프 B, R 은 앰프 A: DAC 출력 핀 순서와 맞아 배선이 엇갈리지 않는다
for n,net in((1,'INP_R'),(2,'+5VA'),(4,'-5VA'),(5,'INP_L'),(6,'INN_L')): pg.stub(P(n),net,'L')
for n,net in((7,'AMP_L'),(8,'AMP_EN'),(9,'AMP_R'),(10,'INN_R'),(11,'-5VA')): pg.stub(P(n),net,'R')
pg.wire(P(3),(985,P(3)[1]),(985,g)); pg.gnd(985,g); pg.dec('+5VA',980,310,[(C100N,'C424'),(C10U,'C425')],gy=240); pg.dec('-5VA',1110,310,[(C100N,'C426'),(C10U,'C427')],gy=240)
# ---- 뮤트 릴레이: 꺼져 있으면 잭을 GND 에 붙인다
pg.text(560,165,'Headphone ESD  bidirectional 5 V, next to the jack'); pg.node('C84374','D4',600,130,'HP_L',gy=60); pg.node('C84374','D5',740,130,'HP_R',gy=60)
pg.text(1200,583,'Mute relay  off = jack to GND'); k=pg.comp('C47190','K1',1360,500); P=lambda n:k(str(n)); x=1310
pg.wire(P(5),(P(5)[0],560),(1420,560)); pg.port('AMP_L',1420,560,'R'); pg.wire(P(6),(P(6)[0],575),(1420,575)); pg.port('HP_L',1420,575,'R')
pg.wire(P(7),(P(7)[0],565),(x,565),(x,445)); pg.wire(P(8),(P(8)[0],550),(1290,550)); pg.port('RLY_COIL',1290,550,'L')
pg.wire(P(1),(P(1)[0],455),(1290,455)); pg.port('VBUS',1290,455,'L'); pg.wire(P(2),(P(2)[0],445),(x,445)); pg.wire((x,445),(x,425)); pg.gnd(x,425)
pg.wire(P(4),(P(4)[0],450),(1420,450)); pg.port('AMP_R',1420,450,'R'); pg.wire(P(3),(P(3)[0],435),(1420,435)); pg.port('HP_R',1420,435,'R')
q=pg.comp('C20526','Q3',1370,270); r=pg.H(R1K,'R423',1310,270); pg.stub(r('1'),'MUTE_RELAY','L',10); pg.wire(r.o,q('B')); pg.wire(q('E'),(1380,240)); pg.gnd(1380,240)
d=pg.V('C2128','D3',1380,360,'1'); pg.pwr('VBUS',1380,370); pg.wire((1380,370),d('1')); pg.wire(d.o,(1380,310)); pg.wire((1380,310),q('C')); pg.stub((1380,310),'RLY_COIL','L',20)
# ---- 3.5 mm 잭: 1 슬리브, 2 링2, 3 링1(R), 4 팁(L)
pg.text(1530,520,'3.5 mm TRS'); j=pg.comp('C431535','CN4',1590,460,0,True); g=400; pg.stub(j('4'),'HP_L','L',10); pg.stub(j('3'),'HP_R','L',10)
pg.wire(j('1'),(1565,j('1')[1]),(1565,j('2')[1])); pg.wire(j('2'),(1565,j('2')[1])); pg.wire((1565,j('2')[1]),(1565,g)); pg.gnd(1565,g)
for y,ref,net in((325,'R424','REF_L'),(290,'R425','REF_R')): r=pg.H(R0,ref,1525,y); pg.stub(r('1'),net,'L',10); pg.wire(r.o,(1580,y))
pg.wire((1580,325),(1580,290)); pg.wire((1580,290),(1580,240)); pg.gnd(1580,240)
pg.text(1470,355,'REF sense: join GND at the jack only',10)
