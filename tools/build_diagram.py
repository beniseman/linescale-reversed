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
 ('flash','FLASH (log storage)','8 / 16 MiB supported · SPI NOR','100 log slots · 7.37 MB allocated','right',1230,[('PA4','CS#','out'),('PA5','SPI0_SCK','out'),('PA6','SPI0_MISO ← flash SO','in'),('PA7','SPI0_MOSI → flash SI','out')]),
 ('eeprom','EEPROM (settings)','Likely 2 KiB · 24Cxx-style','I²C 0x50–0x57 · settings 477 bytes','left',1540,[('PB0','SDA','both'),('PC5','SCL','out'),('PC4','write-protect candidate','out')]),
 ('host','USB thumb-drive host','CH376 family','Exact variant unconfirmed','right',1540,[('PA2','USART1_TX → host RX','out'),('PA3','USART1_RX ← host TX','in'),('PA1','INT#','in')]),
 ('bridge','USB-UART bridge','WCH CH340 family','PC / programming USB data path','left',1850,[('PA9','USART0_TX → bridge RX','out'),('PA10','USART0_RX ← bridge TX','in')]),
]
COLORS={'adc':'#267c92','oled':'#326baf','temp':'#bb622e','bt':'#6753aa','rtc':'#267d77','flash':'#94588c','eeprom':'#9a7728','host':'#326baf','bridge':'#326baf','sense':'#b85e3b'}
class SVG:
 def __init__(self,w,h,title):
  self.w,self.h=w,h;self.a=[f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-labelledby="title desc"><title id="title">{html.escape(title)}</title><desc id="desc">Illustrative hardware artwork. The overview lists functions and MCU GPIO names in component tables. Component drawings are not measured footprints.</desc><defs><marker id="arrow" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse"><path d="M0 0L10 5L0 10Z" fill="context-stroke"/></marker></defs><rect width="100%" height="100%" fill="#f5f7fa"/><g font-family="Arial, Helvetica, sans-serif">']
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

def tint(color,amount):
 rgb=[int(color[i:i+2],16) for i in (1,3,5)]
 return '#' + ''.join(f'{round(v+(255-v)*amount):02x}' for v in rgb)

def pin_table(s,x,y,rows,color,row_height=32,width=548):
 left=width-138
 s.text(x+12,y+22,'FUNCTION',20,'#536174',True)
 s.text(x+left+12,y+22,'MCU PIN',20,'#536174',True)
 for i,(role,gpio) in enumerate(rows):
  yy=y+30+i*row_height
  s.rect(x,yy,left,row_height,'#ffffff' if i%2==0 else '#e7ebef',r=0)
  s.rect(x+left,yy,138,row_height,tint(color,.83 if i%2==0 else .62),r=0)
  parts=role.split('\n')
  for j,label in enumerate(parts):s.text(x+12,yy+(row_height-26*len(parts))/2+22+j*26,label,24)
  s.text(x+left+18,yy+row_height/2+9,gpio,27,color,True)

s=SVG(2700,2980,'LineScale 3i hardware: components and MCU pins')
s.text(60,64,'LineScale 3i · inside the hardware',40,bold=True)
s.text(60,108,'Function and MCU GPIO inside each block. Lines connect related components.',24)
# Four independent peripherals across the top; connected groups occupy the sides.
layout={'oled':(60,160),'adc':(720,160),'temp':(1380,160),'rtc':(2040,160),
        'eeprom':(60,590),'bridge':(60,1020),'bt':(2040,1020),
        'flash':(2040,1450),'host':(2040,1880)}
for key,title,part,note,side,old_y,signals in GROUPS:
 x,y=layout[key];c=COLORS[key]
 s.rect(x,y,600,370,'#fff','#d8e1e9',16);icon(s,key,x+26,y+28)
 s.text(x+150,y+54,title,32,bold=True)
 if "unconfirmed" not in part: s.text(x+26,y+124,part,28)
 if key not in {"oled", "adc", "temp", "bt", "host"}: s.text(x+26,y+160,note,26)
 pin_table(s,x+26,y+174,[(role,gpio) for gpio,role,direction in signals],c)
# Compact MCU, without connection wires.
s.rect(1130,1215,440,670,'#263746','#172a37',18)
for yy in range(1255,1855,30):
 s.rect(1114,yy,16,10,'#adb9c4',r=1);s.rect(1570,yy,16,10,'#adb9c4',r=1)
s.circle(1160,1245,8,'#cbd5de')
for y,label,size in [(1400,'GigaDevice',34),(1455,'GD32F103RET6',34),(1505,'LQFP64',30),(1600,'Cortex-M3',32),(1650,'512 KiB flash',30),(1700,'64 KiB SRAM',30)]:
 s.text(1350,y,label,size,'#eff4f8',False,'middle')
# Battery monitoring and charging status stay with the battery.
s.rect(2040,590,600,370,'#fff','#d9e1e8',16)
icon(s,'battery',2066,618);s.text(2190,644,'Battery',34,bold=True)
s.text(2066,714,'BAT+ / BAT−',28,'#b85e3b',True)
pin_table(s,2066,738,[('Battery voltage · ADC_IN11','PC1'),('Battery correction input','PB7'),('Charging status','PA11')],'#b85e3b',44)
# Both USB connectors use matching artwork and bubble styling.
for x,y,title in [(60,1490,'USB port'),(2040,2350,'USB port for thumb drive')]:
 s.rect(x,y,600,300,'#fff','#d9e1e8',16)
 s.text(x+26,y+52,title,34,bold=True)
 icon(s,'micro_b_female',x+26,y+86,110,72)
 for dx,color,label in [(200,'#326baf','D+'),(360,'#6753aa','D−')]:
  s.line([(x+dx,y),(x+dx,y-100)],color,3,False,'both')
  s.text(x+dx+15,y-40,label,23,color,True)
 if x==60:
  pin_table(s,x+26,y+194,[('USB power sense · ADC_IN10','PC0')],'#b85e3b',52)
# USB and Power button start the latch; MCU output is documented inside.
s.line([(220,1790),(220,1960)],'#c3673c',4,False,'end')
s.text(250,1860,'VBUS / USB POWER',25,'#b85e3b',True)
s.text(250,1898,'latch high',24)
s.rect(60,1960,600,370,'#fff','#d9e1e8',16)
icon(s,'latch',86,1988);s.text(210,2014,'Power latch',34,bold=True)
s.text(86,2110,'latch low — power off',30,'#207b61',True)
s.text(86,2155,'latch high — power on',30,'#207b61',True)
pin_table(s,86,2190,[('MCU output','PC10')],'#207b61',48)
# Four separate buttons aligned along the bottom.
for title,gpio,x in [('Power button','PA12',60),('Speed / Up','PA8',720),('Unit / Down','PC8',1380),('Zero','PB1',2040)]:
 s.rect(x,2750,600,190,'#fff','#d9e1e8',16)
 icon(s,'button',x+26,2790,100,70)
 s.text(x+150,2818,title,34,bold=True)
 pin_table(s,x+26,2850,[('Low when pressed',gpio)],'#207b61',42)
s.line([(220,2750),(220,2330)],'#207b61',4,False,'end')
s.text(250,2540,'latch high',25,'#207b61',True)
s.save(ROOT/'assets/hardware.svg')
# Reusable component pictures; no external assets or fonts.
for kind in ['battery','micro_b_female','usb_a','usb','charger','latch','sense','adc','sensor','oled','bt','rtc','temp','eeprom','flash','host','bridge','button']:
 a=SVG(140,110,f'Illustrative {kind} component');icon(a,kind,20,20);a.save(ROOT/f'assets/{kind}.svg')
rows=['# MCU pin reference','', 'MCU pins use GPIO names for the **GD32F103RET6**. Roles describe this board, not all possible alternate functions. TX/RX are named from the MCU.','#SOURCE#','| Component | Function | MCU pin | Direction at MCU |','| --- | --- | --- | --- |']
for key,title,part,note,side,y,signals in GROUPS:
 for gpio,role,direction in signals:rows.append(f'| {title} | {role} | {gpio} | '+{'in':'Input','out':'Output','both':'Bidirectional'}[direction]+' |')
for gpio,role in [('PC1','ADC_IN11 · battery voltage sense'),('PB7','V4 battery correction input'),('PA11','Charging status')]:rows.append(f'| Battery | {role} | {gpio} | Input |')
rows.append('| USB port (power/programming) | ADC_IN10 · USB power sense | PC0 | Input |')
for name,gpio,direction in [('Power button','PA12','Input, active low'),('Speed / Up button','PA8','Input, active low'),('Unit / Down button','PC8','Input, active low'),('Zero button','PB1','Input, active low'),('Power latch','PC10','Output: high holds; low turns power off')]: rows.append(f'| {name} | {name} | {gpio} | {direction} |')
rows+=['','MCU supply pins: VBAT 1; VDDA 13; VDD 19, 32, 48, 64. Ground: VSSA 12; VSS 18, 31, 47, 63. These are package assignments; this overview does not establish board rail routing or VBAT backup wiring.','','SDA/SCL for the EEPROM and RTC are software-driven GPIO. The OLED uses GPIO-driven four-wire serial signaling, not a hardware SPI peripheral. CS# and RESET# are active low. Power-monitoring GPIO roles are software observations; resistor values and exact charger circuit connections remain unresolved.']
source='\nPin numbering: [GigaDevice GD32F103xx Rev 2.12, Figure 2-5 and LQFP64 pin table](https://www.gd32mcu.com/data/documents/datasheet/GD32F103xx_Datasheet_Rev2.12.pdf).\n'
(ROOT/'PINOUT.md').write_text('\n'.join(rows).replace('#SOURCE#',source)+'\n')
(ROOT/'assets/pins.json').write_text(json.dumps(PINS,indent=2)+'\n')
print('Built hardware.svg, 18 component illustrations, PINOUT.md and pins.json')
