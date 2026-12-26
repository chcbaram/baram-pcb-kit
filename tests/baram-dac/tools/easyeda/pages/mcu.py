from sch import *
pg=Page('MCU',IDS['pages']['MCU'])
# ---- MCU. 핀과 신호는 docs/handoff/pinmap.md, 오실레이터 전환(PC2, PC3)만 추가했다
pg.text(700,1000,'AT32F405RCT7-7  LQFP64 7x7')
cx,cy=830,760; u=pg.comp('C19674180','U1',cx,cy); P=lambda n:u(str(n)); G=510; L=755-40; R=905
SIG={5:'HEXT_IN',6:'HEXT_OUT',7:'NRST',8:'DAC_SCL',9:'DAC_SDA',10:'OSC_24M_EN',11:'OSC_22M_EN',14:'MUTE_RELAY',15:'PWR_EN',16:'AMP_EN',19:'LCD_RESET',20:'LCD_CS',21:'LCD_SCL',22:'LCD_RS',
  23:'FLASH_IO1',24:'FLASH_IO2',25:'FLASH_IO3',26:'FLASH_IO0',27:'LCD_SDA',28:'FLASH_SCK',29:'FLASH_CS',32:'LCD_BL_PWM',34:'USB_DM',35:'USB_DP',42:'UART_TX',43:'UART_RX',46:'SWDIO',49:'SWCLK',
  50:'BTN_VOL_DN',53:'LED_STATUS',55:'BTN_VOL_UP',56:'BTN_EQ',57:'BTN_MUTE',58:'I2S_LRCK',59:'I2S_BCLK',60:'BOOT0',61:'DAC_RESET',62:'I2S_DATA'}
for n,net in SIG.items(): pg.stub(P(n),net,'L' if n<=32 else 'R',40)
pg.nc(u,*[str(n) for n in(2,3,4,17,18,30,37,38,39,40,41,44,45,47,48,51,52,54)])
pg.wire(P(1),(745,P(1)[1]),(745,P(1)[1]+25)); pg.pwr('+3V3',745,P(1)[1]+25); pg.wire(P(64),(915,P(64)[1]),(915,P(64)[1]+25)); pg.pwr('+3V3',915,P(64)[1]+25)
pg.stub(P(36),'+3V3','R'); pg.stub(P(13),'+3V3A','L')
x=570; pg.busv([P(12),P(31)],x,G); pg.gnd(x,G); pg.wire(P(63),(1090,P(63)[1]),(1090,G)); pg.gnd(1090,G)
pg.wire(P(33),(915,P(33)[1]),(915,P(33)[1]-10)); r=pg.V(R12K,'R201',915,P(33)[1]-10); pg.wire(r.o,(915,G)); pg.gnd(915,G); pg.text(935,585,'12k 1%, next to pin 33',10)
# ---- 전원 디커플링
pg.text(60,1110,'VDD  pins 1, 36, 64'); pg.dec('+3V3',80,1060,[(C4U7,'C201'),(C100N,'C202'),(C100N,'C203'),(C100N,'C204')])
pg.text(330,1110,'VDDA'); Y=1060; pg.pwr('+3V3',340,Y+20); pg.wire((340,Y+20),(340,Y)); f=pg.H(FB,'FB201',340,Y); pg.wire(f.o,(420,Y)); pg.dec(None,420,Y,[(C1U,'C205'),(C100N,'C206')]); pg.wire((420,Y),(420,Y+20)); pg.pwr('+3V3A',420,Y+20)
# ---- 12 MHz (CL 20 pF)
pg.text(60,930,'12 MHz  CL 20 pF'); x,y=190,840; q=pg.comp('C9002','X1',x,y)
pg.wire(q('1'),(115,y-10)); pg.cg(C33P,'C207',115,y-10,760); pg.wire((115,y-10),(115,y+30),(240,y+30)); pg.port('HEXT_IN',240,y+30,'R')
pg.wire(q('3'),(260,y+10)); pg.wire((260,y+10),(260,y-10)); pg.cg(C33P,'C208',260,y-10,760); pg.stub((260,y+10),'HEXT_OUT','R',20)
pg.wire(q('2'),(230,y-10),(230,760)); pg.gnd(230,760); pg.wire(q('4'),(150,y+10),(150,y+20),(85,y+20),(85,760)); pg.gnd(85,760)
# ---- 리셋, 부트 버튼. baram-hpm-jtag 의 SW5, SW4 와 같은 부품·같은 그림. 1-2 와 3-4 가 안에서 이어져 있다
pg.text(60,700,'Reset / boot'); y=640
nx=210; pg.cg(C100N,'C209',nx,y,y-70); pg.stub((nx,y),'NRST','R',20)
sw=pg.comp(SWS,'SW6',nx-80,y-5); pg.wire(sw('2'),(nx,y)); pg.wire(sw('4'),(nx-40,y-20),(nx-40,y-70)); pg.gnd(nx-40,y-70); pg.nc(sw,'1','3')
nx=430; sw=pg.comp(SWS,'SW5',nx-80,y+15); pg.wire(sw('2'),(nx,y+20),(nx,y+45)); pg.pwr('+3V3',nx,y+45); pg.nc(sw,'1','3')
pg.wire(sw('4'),(nx,y)); pg.cg(R3K3,'R202',nx,y,y-70); pg.stub((nx,y),'BOOT0','R',20)
pg.text(60,528,'USB DFU: hold BOOT, tap RESET, then release BOOT',10)
# ---- 리셋 중 상태를 정하는 풀다운
pg.text(60,470,'Reset state: outputs muted, analog power off'); y=420
for x,ref,net in((80,'R205','MUTE_RELAY'),(220,'R206','PWR_EN'),(360,'R207','AMP_EN'),(500,'R208','DAC_RESET')): pg.node(R10K,ref,x,y,net)
# ---- 직렬 저항 33 옴 (신호를 내보내는 MCU 쪽)
pg.text(60,290,'Series 33R at the driver')
for i,(ref,a) in enumerate((('R209','LCD_SCL'),('R210','LCD_SDA'),('R211','FLASH_SCK'),('R212','I2S_DATA'))):
    y=250-40*i; r=pg.H(R33,ref,200,y); pg.wire((180,y),r('1')); pg.port(a,180,y,'L'); pg.wire(r.o,(260,y)); pg.port(a+'_R',260,y,'R')
# ---- 디버그 커넥터: BARAM-FTDI-JTAG / HPM-JTAG CN3 과 같은 핀 순서. RX/TX 는 타깃(이 보드) 기준
pg.text(1250,1000,'SWD + UART  5 = MCU TX, 6 = MCU RX'); c=pg.comp('C2905013','CN2',1450,880); g=790
for n,net in((2,'SWDIO'),(3,'SWCLK'),(5,'UART_TX'),(6,'UART_RX')): pg.stub(c(str(n)),net,'L')
x=1290; pg.wire(c('1'),(x,c('1')[1]),(x,c('1')[1]+30)); pg.pwr('+3V3',x,c('1')[1]+30); pg.wire(c('4'),(x,c('4')[1]),(x,g)); pg.gnd(x,g)
pg.wire(c('8'),(1530,c('8')[1]),(1530,c('7')[1])); pg.wire(c('7'),(1530,c('7')[1])); pg.wire((1530,c('7')[1]),(1530,g)); pg.gnd(1530,g)
