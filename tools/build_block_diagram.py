#!/usr/bin/env python3
"""Generate the simplified MCU signal-flow overview."""
from pathlib import Path
from html import escape
ROOT=Path(__file__).resolve().parents[1]
parts=[('OLED','left','out','#326baf'),('EEPROM','left','both','#9a7728'),('FLASH','left','both','#94588c'),('RTC','left','both','#267d77'),('ADC','left','both','#267c92'),('Temperature','left','both','#bb622e'),('Bluetooth','right','both','#6753aa'),('USB-UART','right','both','#326baf'),('USB host','right','both','#326baf'),('Battery','right','in','#b85e3b'),('Power latch','right','out','#207b61')]
a=['<svg xmlns="http://www.w3.org/2000/svg" width="1400" height="1100" viewBox="0 0 1400 1100" role="img"><title>LineScale hardware block diagram</title><desc>One connection per peripheral summarizes signal direction relative to the MCU. Two-way connections include control and returned data. Battery arrow represents monitoring, not power routing.</desc><defs><marker id="arrow" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="8" markerHeight="8" orient="auto-start-reverse"><path d="M0 0L10 5L0 10Z" fill="#536174"/></marker></defs><rect width="100%" height="100%" fill="#f5f7fa"/><g font-family="Arial, Helvetica, sans-serif">']
def text(x,y,label,size=28,color='#243449'):
 a.append(f'<text x="{x}" y="{y}" text-anchor="middle" font-size="{size}" font-weight="600" fill="{color}">{escape(label)}</text>')
def box(x,y,w,h,color):a.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="12" fill="{color}"/>')
def arrow(x1,y1,x2,y2,both=False):
 a.append(f'<path d="M{x1} {y1} L{x2} {y2}" fill="none" stroke="#536174" stroke-width="3" marker-end="url(#arrow)"'+(' marker-start="url(#arrow)"' if both else '')+'/>')
text(700,55,'LineScale · hardware blocks',36)
box(535,120,330,700,'#263746');text(700,465,'GD32',42,'#fff')
counts={'left':0,'right':0}
for label,side,direction,color in parts:
 i=counts[side];counts[side]+=1;y=120+i*115;x=60 if side=='left' else 1030
 box(x,y,310,80,color);text(x+155,y+51,label,29,'#fff')
 mcu=(535,y+40) if side=='left' else (865,y+40)
 peripheral=(370,y+40) if side=='left' else (1030,y+40)
 start,end=(peripheral,mcu) if direction=='in' else (mcu,peripheral)
 arrow(*start,*end,direction=='both')
for i,label in enumerate(['Power','Speed / Up','Unit / Down','Zero']):
 x=60+i*335;box(x,930,275,85,'#59636e');text(x+137.5,983,label,28,'#fff')
 arrow(x+137.5,930,575+i*83,820)
text(700,1070,'Arrows show signal / control direction; power wiring is omitted.',22)
a.append('</g></svg>');(ROOT/'assets/hardware-blocks.svg').write_text(''.join(a))
print('Built hardware-blocks.svg')
