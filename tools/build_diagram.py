#!/usr/bin/env python3
"""Rebuild editable component artwork, hardware overview and MCU pin reference. Stdlib only."""
from pathlib import Path
import html, json
ROOT=Path(__file__).resolve().parents[1]
PINS={'PC13':2,'PC14':3,'PC0':8,'PC1':9,'PC3':11,'PA0':14,'PA1':15,'PA2':16,'PA3':17,'PA4':20,'PA5':21,'PA6':22,'PA7':23,'PC4':24,'PC5':25,'PB0':26,'PB1':27,'PB10':29,'PB11':30,'PB12':33,'PB13':34,'PB14':35,'PB15':36,'PC6':37,'PC7':38,'PC8':39,'PC9':40,'PA8':41,'PA9':42,'PA10':43,'PA11':44,'PA12':45,'PA13':46,'PA14':49,'PA15':50,'PC10':51,'PB7':59}
# Signal names are board roles, not every alternate function listed by the MCU.
GROUPS=[
 ('adc','Load-cell ADC','CS1237-SO','User-identified part','left',610,[('PA0','DRDY / DOUT / DIN','both'),('PC3','SCLK','out')]),
 ('oled','128 × 64 OLED','SSD1306/SSD1309-style interface','Exact controller unconfirmed','right',610,[('PB12','CS#','out'),('PB13','SCLK','out'),('PB14','D/C#','out'),('PB15','SDIN','out'),('PC6','RESET#','out')]),
 ('temp','Temperature sensor','NST1001-compatible','Exact part unconfirmed','left',920,[('PA14','pulse input','in'),('PA15','control / enable','out')]),
 ('bt','Bluetooth module','HY-40R204PC · CC2640R2F','Module control roles partly inferred','right',920,[('PB10','USART2_TX → module RX','out'),('PB11','USART2_RX ← module TX','in'),('PC7','control / reset candidate','out'),('PC9','control output','out'),('PA13','status / interrupt input','in')]),
 ('rtc','Real-time clock','PCF8563-compatible','Software I²C · address 0x51','left',1230,[('PC13','SDA','both'),('PC14','SCL','out')]),
 ('flash','Log storage','8 / 16 MiB supported · SPI NOR','100 log slots · 7.37 MB allocated','right',1230,[('PA4','CS#','out'),('PA5','SPI0_SCK','out'),('PA6','SPI0_MISO ← flash SO','in'),('PA7','SPI0_MOSI → flash SI','out')]),
 ('eeprom','Calibration / settings','Likely 2 KiB · 24Cxx-style','I²C 0x50–0x57 · settings 477 bytes','left',1540,[('PB0','SDA','both'),('PC5','SCL','out'),('PC4','write-protect candidate','out')]),
 ('host','USB thumb-drive host','CH376 family','Exact variant unconfirmed','right',1540,[('PA2','USART1_TX → host RX','out'),('PA3','USART1_RX ← host TX','in'),('PA1','status / INT# candidate','in')]),
 ('bridge','PC USB-to-UART bridge','Exact bridge IC unconfirmed','PC / programming USB data path','left',1850,[('PA9','USART0_TX → bridge RX','out'),('PA10','USART0_RX ← bridge TX','in')]),
 ('sense','USB / charging status','Power inputs','Circuit endpoints partly inferred','right',1850,[('PC0','ADC_IN10 · USB power sense','in'),('PA11','charging status','in')]),
]
COLORS={'adc':'#267c92','oled':'#326baf','temp':'#bb622e','bt':'#6753aa','rtc':'#267d77','flash':'#94588c','eeprom':'#9a7728','host':'#326baf','bridge':'#326baf','sense':'#b85e3b'}
class SVG:
 def __init__(self,w,h,title):
  self.w,self.h=w,h;self.a=[f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-labelledby="title desc"><title id="title">{html.escape(title)}</title><desc id="desc">Illustrated functional connectivity. MCU package pin numbers and GPIO roles are labeled on each signal. Illustrations are not measured component footprints.</desc><defs><marker id="arrow" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse"><path d="M0 0L10 5L0 10Z" fill="context-stroke"/></marker></defs><rect width="100%" height="100%" fill="#f5f7fa"/><g font-family="Arial, Helvetica, sans-serif">']
 def rect(self,x,y,w,h,fill,stroke='none',r=8): self.a.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{fill}" stroke="{stroke}"/>')
 def text(self,x,y,t,size=19,fill='#243449',bold=False,anchor='start'):
  self.a.append(f'<text x="{x}" y="{y}" font-size="{size}" fill="{fill}" text-anchor="{anchor}" font-weight="{700 if bold else 400}">{html.escape(t)}</text>')
 def line(self,pts,color='#326baf',width=3,dash=False,arrows=''):
  self.a.append('<polyline points="'+' '.join(f'{x},{y}' for x,y in pts)+f'" fill="none" stroke="{color}" stroke-width="{width}" stroke-linejoin="round"'+(' stroke-dasharray="8 6"' if dash else '')+(' marker-end="url(#arrow)"' if arrows in ['end','both'] else '')+(' marker-start="url(#arrow)"' if arrows=='both' else '')+'/>')
 def circle(self,x,y,r,fill,stroke='none'): self.a.append(f'<circle cx="{x}" cy="{y}" r="{r}" fill="{fill}" stroke="{stroke}"/>')
 def save(self,p): p.write_text(''.join(self.a)+'</g></svg>')

def icon(s,kind,x,y,w=100,h=70):
 """Original Fritzing-inspired pictorial symbols, deliberately not package pinouts."""
 if kind=='battery':
  s.rect(x,y+8,w-10,h-16,'#c4cbd0','#78838d');s.rect(x+w-10,y+25,10,20,'#a5afb7');s.rect(x+8,y+15,20,h-30,'#e09b39');s.text(x+40,y+44,'+  −',23)
 elif kind=='usb_a':
  s.rect(x,y,w,h,'#bdc6ce','#667988',4);s.rect(x+6,y+7,w-12,h-14,'#465360','#71828f',2)
  s.rect(x+12,y+16,w-24,h-30,'#1d2630',r=1)
  for i in range(4):s.rect(x+20+i*17,y+19,9,26,'#d6b45e','#a88c44',1)
  s.rect(x+14,y+3,15,5,'#7c8b98',r=1);s.rect(x+w-29,y+3,15,5,'#7c8b98',r=1)
 elif kind in ['usb','drive','bridge']:
  s.rect(x,y,w,h,'#207d6c');s.rect(x+8,y+10,45,h-20,'#c6cdd2','#81919d');s.rect(x+13,y+20,35,h-40,'#263944');s.rect(x+64,y+23,25,30,'#242b31');
  for i in range(4):s.rect(x+68+i*6,y+h-8,3,7,'#d9b454',r=0)
 elif kind=='oled':
  s.rect(x,y,w,h,'#167c86');s.rect(x+7,y+5,w-14,h-16,'#18242b');s.text(x+w/2,y+40,'0.00',26,'#b5e7f2',True,'middle')
  for i in range(7):s.rect(x+16+i*10,y+h-8,5,8,'#d9b454',r=0)
 elif kind=='button':
  s.rect(x+12,y+5,w-24,h-10,'#aeb7bd','#71818a');s.circle(x+w/2,y+h/2,22,'#252f39');s.circle(x+w/2,y+h/2,14,'#404d58')
 elif kind=='bt':
  s.rect(x,y,w,h,'#167664');s.rect(x+8,y+9,52,h-18,'#b8c1c7','#647680');s.line([(x+72,y+10),(x+92,y+10),(x+92,y+22),(x+72,y+22),(x+72,y+34),(x+92,y+34),(x+92,y+50)],'#dcc278',3)
 elif kind=='sensor':
  s.rect(x+8,y+12,w-16,h-24,'#cbd2d7','#72818c');s.circle(x+28,y+h/2,11,'#f5f7fa','#8c969e');s.circle(x+w-28,y+h/2,11,'#f5f7fa','#8c969e');s.line([(x+42,y+22),(x+58,y+48),(x+42,y+48),(x+58,y+22)],'#c2843e',2)
 else:
  for i in range(4):
   s.rect(x+12+i*22,y,10,14,'#a6b0b8',r=1);s.rect(x+12+i*22,y+h-14,10,14,'#a6b0b8',r=1)
  s.rect(x+5,y+10,w-10,h-20,'#28333d','#15222b',5);s.circle(x+16,y+21,3,'#9aa7b0');s.text(x+w/2,y+42,{'rtc':'RTC','eeprom':'EEPROM','flash':'FLASH','adc':'ADC','temp':'TEMP','latch':'HOLD','sense':'SENSE','host':'HOST','charger':'POWER'}.get(kind,'IC'),12,'#e2e8ed',True,'middle')

s=SVG(2440,3220,'LineScale 3i hardware: USB power path, battery and MCU pins')
s.text(70,64,'LineScale 3i · inside the hardware',38,bold=True)
s.text(70,102,'MCU physical pin · GPIO · signal role. Named battery connections replace long wires.',21)
# Battery and both battery-related MCU inputs are together at the top.
s.rect(65,140,2300,240,'#fff','#d9e1e8',16)
icon(s,'battery',100,190,120,80);s.text(250,216,'Battery',29,bold=True)
s.text(250,251,'BAT+ / BAT−',21,'#b85e3b',True)
s.line([(220,235),(240,235)],'#b85e3b',3)
s.text(690,195,'BATTERY VOLTAGE SENSE',18,bold=True)
s.line([(690,250),(800,250)],'#b85e3b',3,False,'end')
s.text(820,257,'9 · PC1 · ADC_IN11',23,'#b85e3b',True)
s.text(690,300,'Named connection to MCU · sensing divider not drawn',18)
s.text(1530,195,'BATTERY CORRECTION',18,bold=True)
s.line([(1530,250),(1640,250)],'#b85e3b',3,False,'end')
s.text(1660,257,'59 · PB7 · V4 correction input',23,'#b85e3b',True)
s.text(1530,300,'Named connection to MCU · physical circuit unresolved',18)
s.text(250,300,'To power circuit below',18)
s.text(250,330,'Named links · no long wires',18)
s.a.append('<g transform="translate(-560,0)">')
# All regular signal blocks remain aligned with their own labeled lines.
s.text(675,439,'SIGNAL CONNECTIONS',21,bold=True)
s.text(2440,439,'# = active low · MCU TX / RX',18)
s.rect(1650,480,300,1510,'#263746','#172a37',16)
for yy in range(520,1950,26):
 s.rect(1636,yy,14,9,'#adb9c4',r=1);s.rect(1950,yy,14,9,'#adb9c4',r=1)
s.circle(1677,507,7,'#cbd5de')
for y,t,size in [(720,'GigaDevice',24),(760,'GD32F103RET6',26),(802,'LQFP64',21),(900,'Cortex-M3',23),(940,'512 KiB flash',20),(974,'64 KiB SRAM',20),(1080,'Ports grouped',20),(1110,'by function',20),(1200,'Numbers refer to',18),(1228,'physical MCU pins.',18),(1320,'Not a footprint',18),(1348,'or pad placement.',18)]:s.text(1800,y,t,size,'#eff4f8',False,'middle')
for yy,t in [(1450,'BATTERY SENSE'),(1480,'9 · PC1 · ADC_IN11'),(1550,'BATTERY CORRECTION'),(1580,'59 · PB7')]:s.text(1800,yy,t,17,'#f4c8a3',False,'middle')
s.text(1800,1630,'↗ Named links above',17,'#e6edf3',False,'middle')
left_y={'bridge':480,'adc':790,'temp':1100,'rtc':1410,'eeprom':1720}
for key,title,part,note,side,old_y,signals in GROUPS:
 y=left_y[key] if side=='left' else old_y-130
 x=675 if side=='left' else 2440;c=COLORS[key]
 s.rect(x,y,485,270,'#fff','#d8e1e9',12);icon(s,key,x+22,y+22)
 s.text(x+140,y+42,title,24,bold=True);s.text(x+140,y+72,part,17);s.text(x+22,y+116,note,18)
 for i,(gpio,role,direction) in enumerate(signals):
  yy=y+142+i*26;a,b=(1160,1636) if side=='left' else (1964,2440)
  path=[(a,yy),(b,yy)]
  if (side=='left' and direction=='out') or (side=='right' and direction=='in'):path.reverse()
  s.line(path,c,2,False,'both' if direction=='both' else 'end')
  s.rect(a+13,yy-23,b-a-26,23,'#f5f7fa',r=2)
  s.text((a+b)/2,yy-5,f'{PINS[gpio]} · {gpio} · {role}',18,c,True,'middle')
  s.circle(x+485 if side=='left' else x,yy,4,c)
 if key=='adc':
  icon(s,'sensor',x+20,y+171,105,68);s.text(x+143,y+200,'Strain-gauge bridge → ADC',18);s.text(x+143,y+228,'Analog pad numbers unverified',16)
 if key=='host':s.text(x+22,y+245,'↔ Separate USB thumb-drive port (D+ / D−)',17)
 if key=='bridge':
  s.text(x+22,y+210,'D+ ← USB connector below',18,c);s.text(x+22,y+240,'D− ← USB connector below',18,c)
# USB / latch / Power form a continuation of the left component column below EEPROM.
s.rect(675,2050,480,250,'#fff','#d9e1e8',14)
s.text(710,2085,'USB connection',27,bold=True);icon(s,'usb_a',710,2120,110,72)
s.line([(820,2140),(580,2140),(580,690),(675,690)],'#326baf',3,False,'both')
s.line([(820,2165),(610,2165),(610,720),(675,720)],'#6753aa',3,False,'both')
s.text(855,2140,'D+ → bridge above',18,'#326baf',True)
s.text(855,2172,'D− → bridge above',18,'#6753aa',True)
s.text(840,2240,'USB-A connection symbol',17)
s.text(840,2270,'Device port: micro-USB',17)
s.line([(765,2192),(765,2450)],'#c3673c',4,False,'end')
s.text(800,2363,'VBUS / USB POWER',21,'#b85e3b',True);s.text(800,2393,'USB insertion starts device',18)
s.rect(675,2450,480,250,'#fff','#d9e1e8',14)
icon(s,'latch',710,2490);s.text(835,2518,'Power latch',27,bold=True)
s.text(710,2590,'51 · PC10 · LOW TURNS POWER OFF',20,'#207b61',True)
s.text(710,2623,'PC10 HIGH holds the latch ON',19,'#207b61',True)
s.text(710,2660,'USB startup route through circuit: inferred',17)
s.line([(995,2407),(995,2450)],'#b85e3b',3,True,'end');s.text(920,2432,'BAT+ / BAT−',18,'#b85e3b',True)
# The firmware drives PC10; the switch separately pulls PA12 low.
s.line([(1700,1990),(1700,2010),(1220,2010),(1220,2570),(1155,2570)],'#207b61',3,False,'end')
s.rect(1320,1992,350,29,'#f5f7fa');s.text(1330,2015,'51 · PC10 · MCU output',19,'#207b61',True)
s.rect(675,2820,480,240,'#fff','#d9e1e8',14)
icon(s,'button',710,2870,88,65);s.text(830,2898,'Power button',25,bold=True)
s.text(710,2980,'1 · Press → PA12 LOW (pin 45)',20,bold=True)
s.text(710,3020,'2 · Firmware → PC10 HIGH (pin 51)',19,'#207b61',True)
s.line([(754,2870),(754,2700)],'#207b61',4,False,'end')
s.text(790,2765,'Initial hardware start',19,'#207b61',True)
s.line([(1155,2970),(1270,2970),(1270,2038),(1740,2038),(1740,1990)],'#52687e',2,False,'end')
s.rect(1320,2023,370,28,'#f5f7fa');s.text(1330,2044,'45 · PA12 · LOW when pressed',19)
# Remaining three buttons retain their individual MCU inputs.
s.rect(1340,2140,1585,150,'#fff','#d9e1e8',14)
for i,(title,gpio,x) in enumerate([('Speed / Up','PA8',1380),('Unit / Down','PC8',1900),('Zero','PB1',2420)]):
 icon(s,'button',x,2170,88,65);s.text(x+110,2198,title,24,bold=True);s.text(x+110,2230,f'{PINS[gpio]} · {gpio} · active low',19)
 yy=2080+i*10;mx=1800+i*65
 s.line([(x+44,2170),(x+44,yy),(mx,yy),(mx,1990)],'#52687e',2,False,'end')
s.rect(1400,2440,1450,350,'#fff','#d9e1e8',14)
s.text(1440,2490,'POWER BUTTON: TWO SIGNAL EFFECTS',25,bold=True)
s.text(1440,2550,'1. PA12 goes LOW while the button is pressed — MCU pin 45.',23)
s.text(1440,2600,'2. After the startup press qualifies, firmware drives PC10 HIGH',23)
s.text(1470,2640,'to hold the power latch on — MCU pin 51.',23)
s.text(1440,2700,'The initial press starts power before firmware takes over the hold.',21)
s.text(1440,2745,'PC10 is an MCU output; the button does not directly drive that GPIO.',21)
s.a.append('</g>')
s.text(80,3130,'Power drawing is functional: charger, regulator, battery protection and exact USB/latch topology are not resolved.',19)
s.text(80,3162,'PC10 low is the firmware shutdown action; USB can keep the charging screen powered. Component symbols are illustrative.',19)
s.save(ROOT/'assets/hardware.svg')
# Reusable component pictures; no external assets or fonts.
for kind in ['battery','usb_a','usb','charger','latch','sense','adc','sensor','oled','bt','rtc','temp','eeprom','flash','host','bridge','button']:
 a=SVG(140,110,f'Illustrative {kind} component');icon(a,kind,20,20);a.save(ROOT/f'assets/{kind}.svg')
rows=['# MCU pin reference','', 'Physical pin numbers are for **GD32F103RET6, LQFP64**. Roles describe this board, not all possible alternate functions. TX/RX are named from the MCU. Peripheral package pad numbers are not guessed.','#SOURCE#','| Component | MCU pin | GPIO | Signal / role | Direction at MCU |','| --- | ---: | --- | --- | --- |']
for key,title,part,note,side,y,signals in GROUPS:
 for gpio,role,direction in signals:rows.append(f'| {title} | {PINS[gpio]} | {gpio} | {role} | '+{'in':'Input','out':'Output','both':'Bidirectional'}[direction]+' |')
for gpio,role in [('PC1','ADC_IN11 · battery voltage sense'),('PB7','V4 battery correction input')]:rows.append(f'| Battery | {PINS[gpio]} | {gpio} | {role} | Input |')
for name,gpio,direction in [('Power button','PA12','Input, active low'),('Speed / Up button','PA8','Input, active low'),('Unit / Down button','PC8','Input, active low'),('Zero button','PB1','Input, active low'),('Power latch','PC10','Output: high holds; low turns power off')]: rows.append(f'| {name} | {PINS[gpio]} | {gpio} | {name} | {direction} |')
rows+=['','MCU supply pins: VBAT 1; VDDA 13; VDD 19, 32, 48, 64. Ground: VSSA 12; VSS 18, 31, 47, 63. These are package assignments; this overview does not establish board rail routing or VBAT backup wiring.','','SDA/SCL for the EEPROM and RTC are software-driven GPIO. The OLED uses GPIO-driven four-wire serial signaling, not a hardware SPI peripheral. CS# and RESET# are active low. Power-monitoring GPIO roles are software observations; resistor values and exact charger circuit connections remain unresolved.']
source='\nPin numbering: [GigaDevice GD32F103xx Rev 2.12, Figure 2-5 and LQFP64 pin table](https://www.gd32mcu.com/data/documents/datasheet/GD32F103xx_Datasheet_Rev2.12.pdf).\n'
(ROOT/'PINOUT.md').write_text('\n'.join(rows).replace('#SOURCE#',source)+'\n')
(ROOT/'assets/pins.json').write_text(json.dumps(PINS,indent=2)+'\n')
print('Built hardware.svg, 17 component illustrations, PINOUT.md and pins.json')
