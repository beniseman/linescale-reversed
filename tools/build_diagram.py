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
 ('sense','Power monitoring','Battery / USB / charger status','Circuit endpoints partly inferred','right',1850,[('PC1','ADC_IN11 · battery sense','in'),('PC0','ADC_IN10 · USB power sense','in'),('PA11','charging status','in'),('PB7','V4 battery correction input','in')]),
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

s=SVG(2400,2470,'LineScale 3i hardware: components, power latch and MCU pin connections')
s.text(70,64,'LineScale 3i · inside the hardware',38,bold=True)
s.text(70,102,'Physical MCU pin number · GPIO · signal role. Functional connections, not PCB placement or a fabrication schematic.',21)
# Move signal circuitry up; power controls are grouped below the buttons.
s.a.append('<g transform="translate(0,-430)">')
s.text(70,579,'SIGNAL CONNECTIONS',21,bold=True)
s.text(1510,579,'# = active low  ·  TX / RX named from MCU',20)
# Central processor, arranged by function rather than physical pin order.
s.rect(1050,610,300,1510,'#263746','#172a37',16)
for yy in range(655,2080,26):
 s.rect(1036,yy,14,9,'#adb9c4',r=1);s.rect(1350,yy,14,9,'#adb9c4',r=1)
s.circle(1077,637,7,'#cbd5de')
for y,t,size in [(885,'GigaDevice',24),(925,'GD32F103RET6',26),(967,'LQFP64',21),(1060,'Cortex-M3',23),(1100,'512 KiB flash',20),(1134,'64 KiB SRAM',20),(1220,'Ports grouped',20),(1250,'by function',20),(1325,'Numbers refer to',18),(1353,'physical MCU pins.',18),(1430,'GPIO labels show',18),(1458,'the board role.',18),(1525,'Not a footprint',18),(1553,'or pad placement.',18)]:s.text(1200,y,t,size,'#eff4f8',False,'middle')
for key,title,part,note,side,y,signals in GROUPS:
 x=75 if side=='left' else 1840;c=COLORS[key]
 s.rect(x,y,485,270,'#fff','#d8e1e9',12);icon(s,key,x+22,y+22)
 s.text(x+140,y+42,title,24,bold=True);s.text(x+140,y+72,part,17);s.text(x+22,y+116,note,18)
 # each wire has its own physical pin / GPIO / role label; endpoint dots are illustrative terminals.
 for i,(gpio,role,direction) in enumerate(signals):
  yy=y+142+i*26
  if side=='left':a,b=560,1036
  else:a,b=1364,1840
  path=[(a,yy),(b,yy)]
  outward=(direction=='out')
  if (side=='left' and outward) or (side=='right' and not outward and direction!='both'):path.reverse()
  s.line(path,c,2,False,'both' if direction=='both' else 'end')
  s.rect(a+13,yy-23,b-a-26,23,'#f5f7fa',r=2)
  s.text((a+b)/2,yy-5,f'{PINS[gpio]} · {gpio} · {role}',18,c,True,'middle')
  s.circle(x+485 if side=='left' else x,yy,4,c)
 if key=='adc':
  icon(s,'sensor',x+20,y+171,105,68);s.text(x+143,y+200,'Strain-gauge bridge → ADC',18);s.text(x+143,y+228,'Analog pad numbers unverified',16)
 if key=='host':
  s.text(x+22,y+245,'↔ Separate USB thumb-drive port (D+ / D−)',17)
 if key=='bridge':s.text(x+22,y+242,'↔ PC USB data (D+ / D−); VBUS shown below',17)
# Four individually drawn physical buttons and direct labeled input paths.
s.rect(65,2180,2270,213,'#fff','#d9e1e8',16)
s.text(90,2378,'FOUR PHYSICAL BUTTONS · all four MCU inputs are active low',19,bold=True)
for i,(title,gpio,x) in enumerate([('Power','PA12',140),('Speed / Up','PA8',690),('Unit / Down','PC8',1240),('Zero','PB1',1790)]):
 icon(s,'button',x,2260,88,65);s.text(x+105,2280,title,24,bold=True);s.text(x+105,2312,f'{PINS[gpio]} · {gpio} · active low',20)
 yy=2140+i*10;mx=1100+i*65
 s.line([(x+44,2260),(x+44,yy),(mx,yy),(mx,2120)],'#52687e',2,False,'end')
 s.text(x+105,2350,'Also starts power latch' if i==0 else 'Firmware-scanned input',17,'#207b61' if i==0 else '#53657a')
s.a.append('</g>')
# Power port and latch sit directly below the physical Power button.
s.rect(65,1990,2270,405,'#fff','#d9e1e8',16)
for kind,x,y,title,sub in [
 ('usb',100,2040,'PC USB power port','VBUS · data path in bridge above'),
 ('latch',660,2040,'Power latch','Confirmed through use'),
 ('battery',100,2200,'Battery','Separate battery source'),
 ('charger',660,2200,'Charging / power path','Exact circuit and parts unresolved'),
 ('sense',1730,2200,'System supply','Regulation / rail topology unresolved')]:
 icon(s,kind,x,y,100,65);s.text(x+125,y+24,title,25,bold=True);s.text(x+125,y+55,sub,17)
# Battery / USB feed the functional power path; the exact topology remains dashed.
s.line([(500,2070),(570,2070),(570,2215),(645,2215)],'#c3673c',4,True,'end')
s.line([(500,2230),(645,2230)],'#c3673c',4,True,'end')
s.line([(710,2190),(710,2118)],'#c3673c',4,True,'end');s.text(730,2160,'power',18)
s.line([(1100,2080),(1620,2080),(1620,2230),(1715,2230)],'#c3673c',4,True,'end')
s.text(1210,2108,'switched supply',18)
# Power has two distinct paths: PA12 sensing above, and hardware latch start below.
s.line([(150,1840),(45,1840),(45,1974),(710,1974),(710,2040)],'#207b61',4,False,'end')
s.rect(115,1958,505,30,'#f5f7fa');s.text(130,1980,'POWER BUTTON → hardware latch start',20,'#207b61',True)
s.line([(1340,1690),(1340,1705),(1660,1705),(1660,2015),(970,2015),(970,2040)],'#207b61',4,False,'end')
s.rect(1070,1998,520,29,'#fff');s.text(1080,2020,'51 · PC10 · HOLD (high = on)',21,'#207b61',True)
s.text(100,2320,'POWER SOURCES & LATCH · beside the Power button',21,bold=True)
s.text(100,2350,'Dashed: unresolved charger / bypass / regulator topology. Solid green: confirmed start and hold functions.',18)
s.text(100,2378,'PC10 high holds power; low releases it. USB power, battery and the latch remain separate blocks.',18)
s.text(75,2425,'Artwork: Fritzing-inspired component symbols; no exact package pin count or physical board layout implied.',19)
s.text(75,2455,'Digital routes are firmware-derived. Latch behavior: owner-confirmed in use, 2026-12-02. See PINOUT.md and docs/POWER.md.',18)
s.save(ROOT/'assets/hardware.svg')
# Reusable component pictures; no external assets or fonts.
for kind in ['battery','usb','charger','latch','sense','adc','sensor','oled','bt','rtc','temp','eeprom','flash','host','bridge','button']:
 a=SVG(140,110,f'Illustrative {kind} component');icon(a,kind,20,20);a.save(ROOT/f'assets/{kind}.svg')
rows=['# MCU pin reference','', 'Physical pin numbers are for **GD32F103RET6, LQFP64**. Roles describe this board, not all possible alternate functions. TX/RX are named from the MCU. Peripheral package pad numbers are not guessed.','#SOURCE#','| Component | MCU pin | GPIO | Signal / role | Direction at MCU |','| --- | ---: | --- | --- | --- |']
for key,title,part,note,side,y,signals in GROUPS:
 for gpio,role,direction in signals:rows.append(f'| {title} | {PINS[gpio]} | {gpio} | {role} | '+{'in':'Input','out':'Output','both':'Bidirectional'}[direction]+' |')
for name,gpio,direction in [('Power button','PA12','Input, active low'),('Speed / Up button','PA8','Input, active low'),('Unit / Down button','PC8','Input, active low'),('Zero button','PB1','Input, active low'),('Power latch','PC10','Output: high holds; low releases')]: rows.append(f'| {name} | {PINS[gpio]} | {gpio} | {name} | {direction} |')
rows+=['','MCU supply pins: VBAT 1; VDDA 13; VDD 19, 32, 48, 64. Ground: VSSA 12; VSS 18, 31, 47, 63. These are package assignments; this overview does not establish board rail routing or VBAT backup wiring.','','SDA/SCL for the EEPROM and RTC are software-driven GPIO. The OLED uses GPIO-driven four-wire serial signaling, not a hardware SPI peripheral. CS# and RESET# are active low. Power-monitoring GPIO roles are software observations; resistor values and exact charger circuit connections remain unresolved.']
source='\nPin numbering: [GigaDevice GD32F103xx Rev 2.12, Figure 2-5 and LQFP64 pin table](https://www.gd32mcu.com/data/documents/datasheet/GD32F103xx_Datasheet_Rev2.12.pdf).\n'
(ROOT/'PINOUT.md').write_text('\n'.join(rows).replace('#SOURCE#',source)+'\n')
(ROOT/'assets/pins.json').write_text(json.dumps(PINS,indent=2)+'\n')
print('Built hardware.svg, 16 component illustrations, PINOUT.md and pins.json')
