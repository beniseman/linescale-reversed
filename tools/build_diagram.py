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
 ('bridge','USB-UART bridge','Exact bridge IC unconfirmed','PC / programming USB data path','left',1850,[('PA9','USART0_TX → bridge RX','out'),('PA10','USART0_RX ← bridge TX','in')]),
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
 elif kind=='micro_b_female':
  # Front view of a female micro-B receptacle: tapered metal shell and five contacts.
  points=[(x+8,y+10),(x+w-8,y+10),(x+w,y+25),(x+w-8,y+h-10),(x+8,y+h-10),(x,y+25)]
  s.a.append('<polygon points="'+' '.join(f'{a},{b}' for a,b in points)+'" fill="#b8c3cb" stroke="#667988" stroke-width="2"/>')
  points=[(x+15,y+18),(x+w-15,y+18),(x+w-8,y+28),(x+w-15,y+h-18),(x+15,y+h-18),(x+8,y+28)]
  s.a.append('<polygon points="'+' '.join(f'{a},{b}' for a,b in points)+'" fill="#25313c"/>')
  s.rect(x+19,y+29,w-38,12,'#53606b',r=2)
  for i in range(5):s.rect(x+24+i*12,y+27,6,15,'#d4b45e',r=1)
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

s=SVG(2440,2920,'LineScale 3i hardware: USB power path, battery and MCU pins')
s.text(70,64,'LineScale 3i · inside the hardware',38,bold=True)
s.text(70,102,'MCU physical pin · GPIO · signal role. Connections link component blocks.',21)
s.a.append('<g transform="translate(-560,-300)">')
# Battery takes the top-right component slot, beside the MCU.
s.rect(2440,480,485,270,'#fff','#d9e1e8',14)
icon(s,'battery',2462,502,100,70);s.text(2580,527,'Battery',27,bold=True)
s.text(2580,561,'BAT+ / BAT−',20,'#b85e3b',True)
s.text(2462,596,'Voltage sensing / correction inputs',18)
s.text(2462,715,'BAT+ / BAT− links to power circuit below',17)
# All regular signal blocks remain aligned with their own labeled lines.
s.text(675,439,'SIGNAL CONNECTIONS',21,bold=True)
s.text(2440,439,'# = active low · MCU TX / RX',18)
s.rect(1650,480,300,1820,'#263746','#172a37',16)
for yy in range(520,2260,26):
 s.rect(1636,yy,14,9,'#adb9c4',r=1);s.rect(1950,yy,14,9,'#adb9c4',r=1)
s.circle(1677,507,7,'#cbd5de')
for y,t,size in [(720,'GigaDevice',24),(760,'GD32F103RET6',26),(802,'LQFP64',21),(900,'Cortex-M3',23),(940,'512 KiB flash',20),(974,'64 KiB SRAM',20),(1080,'Ports grouped',20),(1110,'by function',20),(1200,'Numbers refer to',18),(1228,'physical MCU pins.',18),(1320,'Not a footprint',18),(1348,'or pad placement.',18)]:s.text(1800,y,t,size,'#eff4f8',False,'middle')
# Battery signals use the same line and pin-label style as all peripheral blocks.
for yy,gpio,role in [(622,'PC1','ADC_IN11 · battery voltage sense'),(648,'PB7','V4 battery correction input')]:
 s.line([(2440,yy),(1964,yy)],'#b85e3b',2,False,'end')
 s.rect(1977,yy-23,450,23,'#f5f7fa',r=2)
 s.text(2202,yy-5,f'{PINS[gpio]} · {gpio} · {role}',18,'#b85e3b',True,'middle')
 s.circle(2440,yy,4,'#b85e3b')
layout={'oled':('left',480),'adc':('left',790),'temp':('left',1100),'eeprom':('left',1410),'bridge':('left',1720),'bt':('right',790),'rtc':('right',1100),'flash':('right',1410),'host':('right',1720),'sense':('right',2450)}
for key,title,part,note,side,old_y,signals in GROUPS:
 side,y=layout[key]
 x=675 if side=='left' else 2440;c=COLORS[key]
 s.rect(x,y,485,270,'#fff','#d8e1e9',12);icon(s,key,x+22,y+22)
 s.text(x+140,y+42,title,24,bold=True);s.text(x+140,y+72,part,17);s.text(x+22,y+116,note,18)
 for i,(gpio,role,direction) in enumerate(signals):
  if key=='sense':
   my=2210+i*30; lane=2040+i*60; hy=2390-i*40; px=2500+i*200
   s.line([(px,y),(px,hy),(lane,hy),(lane,my),(1964,my)],c,2,False,'end')
   s.rect(lane+8,hy-23,px-lane-16,23,'#f5f7fa',r=2)
   s.text((lane+px)/2,hy-5,f'{PINS[gpio]} · {gpio} · {role}',17,c,True,'middle')
   s.circle(px,y,4,c)
   continue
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
  s.text(x+22,y+240,'USB D+ / D− from connector below',18,c)
# USB / latch / Power form a continuation of the left component column below EEPROM.
s.rect(675,2050,480,250,'#fff','#d9e1e8',14)
s.text(710,2085,'USB port',27,bold=True);icon(s,'micro_b_female',710,2120,110,72)
s.line([(850,2050),(850,1990)],'#326baf',3,False,'both')
s.line([(980,2050),(980,1990)],'#6753aa',3,False,'both')
s.text(865,2028,'D+',18,'#326baf',True);s.text(995,2028,'D−',18,'#6753aa',True)
s.text(840,2240,'Female USB micro-B',17)
s.line([(765,2300),(765,2450)],'#c3673c',4,False,'end')
s.text(800,2363,'VBUS / USB POWER',21,'#b85e3b',True);s.text(800,2393,'latch high',18)
s.rect(675,2450,480,250,'#fff','#d9e1e8',14)
icon(s,'latch',710,2490);s.text(835,2518,'Power latch',27,bold=True)
s.text(710,2590,'51 · PC10 · LOW TURNS POWER OFF',20,'#207b61',True)
s.text(710,2623,'Firmware holds PC10 HIGH',19,'#207b61',True)
s.text(710,2650,'to keep the latch on.',19,'#207b61')
s.text(710,2680,'USB startup route through circuit: inferred',16)
# Matching female micro-B thumb-drive port directly beneath the USB host.
s.rect(2440,2050,480,250,'#fff','#d9e1e8',14)
s.text(2475,2085,'USB port',27,bold=True);icon(s,'micro_b_female',2475,2120,110,72)
s.line([(2615,2050),(2615,1990)],'#326baf',3,False,'both')
s.line([(2745,2050),(2745,1990)],'#6753aa',3,False,'both')
s.text(2630,2028,'D+',18,'#326baf',True);s.text(2760,2028,'D−',18,'#6753aa',True)
s.text(2605,2240,'Female USB micro-B',17)
s.text(2605,2270,'Thumb-drive connection',17)
# The firmware drives PC10; the switch separately pulls PA12 low.
s.line([(1700,2300),(1700,2320),(1220,2320),(1220,2570),(1155,2570)],'#207b61',3,False,'end')
s.rect(1320,2302,350,29,'#f5f7fa');s.text(1330,2325,'51 · PC10 · MCU output',19,'#207b61',True)
s.rect(675,2820,480,240,'#fff','#d9e1e8',14)
icon(s,'button',710,2870,88,65);s.text(830,2898,'Power button',25,bold=True)
s.text(830,2930,'45 · PA12 · low',19)
s.text(830,2962,'51 · PC10 · high',19)
s.line([(754,2820),(754,2700)],'#207b61',4,False,'end')
s.text(790,2765,'latch high',19,'#207b61',True)
s.line([(1100,2820),(1740,2300)],'#52687e',2,False,'end')
# Remaining three buttons retain their individual MCU inputs.
for i,(title,gpio,x) in enumerate([('Speed / Up','PA8',1380),('Unit / Down','PC8',1900),('Zero','PB1',2420)]):
 s.rect(x-35,2820,480,240,'#fff','#d9e1e8',14)
 icon(s,'button',x,2870,88,65);s.text(x+110,2898,title,24,bold=True);s.text(x+110,2930,f'{PINS[gpio]} · {gpio} · low',19)
 mx=1800+i*65
 s.line([(x+44,2820),(mx,2300)],'#52687e',2,False,'end')
s.a.append('</g>')
s.text(80,2830,'Power drawing is functional: charger, regulator, battery protection and exact USB/latch topology are not resolved.',19)
s.text(80,2862,'PC10 low is the firmware shutdown action; USB can keep the charging screen powered. Component symbols are illustrative.',19)
s.save(ROOT/'assets/hardware.svg')
# Reusable component pictures; no external assets or fonts.
for kind in ['battery','micro_b_female','usb_a','usb','charger','latch','sense','adc','sensor','oled','bt','rtc','temp','eeprom','flash','host','bridge','button']:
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
print('Built hardware.svg, 18 component illustrations, PINOUT.md and pins.json')
