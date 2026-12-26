from sch import *
pg=Page('UI',IDS['pages']['UI'])
# ---- LCD 1.14" ST7789 135x240, 8핀 0.5 mm FPC
pg.text(60,1110,'LCD  1.14" ST7789 135x240, 8-pin FPC 0.5 mm'); pg.text(60,1090,'Film folds under the panel: connector pin = 9 - LCD pin',10); c=pg.comp('C2856828','CN3',420,980); g=860; P=lambda n:c(str(9-n))      # n = LCD 핀. 필름이 패널 밑으로 접혀 들어와 커넥터의 핀 순서가 거꾸로다
for n,net in((1,'LCD_LEDA'),(3,'LCD_RESET'),(4,'LCD_RS'),(5,'LCD_SDA_R'),(6,'LCD_SCL_R'),(7,'LCD_VDD'),(8,'LCD_CS')): pg.stub(P(n),net,'L')
pg.wire(P(2),(240,P(2)[1]),(240,g)); pg.gnd(240,g); a,b=c('10'),c('9'); pg.wire(a,(470,a[1]),(470,b[1])); pg.wire(b,(470,b[1])); pg.wire((470,b[1]),(470,g)); pg.gnd(470,g)
# LCD 전원은 비드로 따로 거른다(3.3 V LDO 의 출력 커패시터 한도 10 uF 때문에 4.7 uF)
Y=1040; pg.text(620,1110,'LCD supply filter'); pg.pwr('+3V3',630,Y+20); pg.wire((630,Y+20),(630,Y)); f=pg.H(FB,'FB301',630,Y); pg.wire(f.o,(710,Y)); pg.dec(None,710,Y,[(C4U7,'C301'),(C100N,'C302')]); pg.stub((760,Y),'LCD_VDD','R',20)
pg.up(R10K,'R301',640,880,'LCD_CS','+3V3'); pg.node(R10K,'R302',800,900,'LCD_RESET')
# ---- 백라이트: 100 kHz PWM 을 RC 로 걸러 DC 전류로. 필터 커패시터는 VBUS 기준이라 켤 때 번쩍이지 않고 VBUS 잡음도 타지 않는다
pg.text(1080,1110,'Backlight  filtered to DC, about 13 mA (LED max 20 mA)'); Y=1060
pg.pwr('VBUS',1120,Y+20); pg.wire((1120,Y+20),(1120,Y)); pg.rail(Y,[1120,1220,1310]); n=(1120,960); b=(1220,960)
r=pg.V(R2K2,'R303',1120,Y); pg.wire(r.o,n); pg.stub(n,'LCD_BL_PWM','L',20); r=pg.H(R2K2,'R304',1150,960); pg.wire(n,r('1')); pg.wire(r.o,b)
k=pg.V(C4U7,'C303',1220,Y); pg.wire(k.o,b); q=pg.comp('C53444','Q2',1300,960,180,True); pg.wire(b,q('B')); r=pg.V(R150,'R305',1310,Y); pg.wire(r.o,q('E'))
pg.wire(q('C'),(1310,900)); pg.stub((1310,900),'LCD_LEDA','R',20); pg.text(1360,1000,'PB13: open drain, 100 kHz PWM',10)
# ---- 버튼 (MCU 내부 풀업). B3FS-1010P 1.0 N, 1-2 와 3-4 가 안에서 이어져 있어 대각선 핀 4(신호), 1(GND)을 쓴다
pg.text(60,740,'Buttons  active low, internal pull-up')
for i,(net,t) in enumerate((('BTN_VOL_DN','VOL -'),('BTN_VOL_UP','VOL +'),('BTN_EQ','EQ'),('BTN_MUTE','MUTE'))):
    x=240+260*i; s=pg.comp('C231324',f'SW{i+1}',x,640); pg.stub(s('4'),net,'L',20); pg.wire(s('1'),(x+50,s('1')[1]),(x+50,570)); pg.gnd(x+50,570); pg.nc(s,'2','3'); pg.text(x-20,680,t,10)
# ---- 상태 LED
pg.text(60,460,'Status LED'); x=160; r=pg.H(R1K,'R306',x,400); pg.stub(r('1'),'LED_STATUS','L',20); d=pg.V('C2297','LED1',x+60,390); pg.wire(r.o,(x+60,400),d('1')); pg.wire(d.o,(x+60,320)); pg.gnd(x+60,320)
# ---- 외부 플래시 16 MB (기본 실장). LCD 밑이라 높이 0.8 mm 인 WSON-8
pg.text(560,460,'QSPI flash  16 MB'); f=pg.comp('C190862','U13',800,370); g=280
for n,net in((1,'FLASH_CS'),(2,'FLASH_IO1'),(3,'FLASH_IO2')): pg.stub(f(str(n)),net,'L')
for n,net in((5,'FLASH_IO0'),(6,'FLASH_SCK_R'),(7,'FLASH_IO3'),(8,'+3V3')): pg.stub(f(str(n)),net,'R',50)
pg.wire(f('4'),(675,f('4')[1]),(675,g)); pg.gnd(675,g); pg.wire(f('9'),(800,440),(1060,440),(1060,g)); pg.gnd(1060,g)
pg.up(R10K,'R307',1160,370,'FLASH_CS','+3V3'); pg.dec('+3V3',1360,410,[(C100N,'C304')])
