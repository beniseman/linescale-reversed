#!/usr/bin/env python3
"""Draw the recovered fixed-slot flash allocation."""
from pathlib import Path
from html import escape
ROOT=Path(__file__).resolve().parents[1]
def start(w,h,title):
 return [f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img"><title>{escape(title)}</title><rect width="100%" height="100%" fill="#f5f7fa"/><g font-family="Arial, Helvetica, sans-serif" fill="#243449">']
def text(a,x,y,t,size=22,bold=False):a.append(f'<text x="{x}" y="{y}" font-size="{size}" font-weight="{700 if bold else 400}">{escape(t)}</text>')
def box(a,x,y,w,h,color):a.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="6" fill="{color}" stroke="#bbc9d6"/>')
def save(a,name): (ROOT/'assets'/name).write_text(''.join(a)+'</g></svg>')
a=start(1320,950,'Flash allocation: 100 fixed 72 KiB log slots')
text(a,40,50,'FLASH · 100 fixed log slots',34,True)
text(a,40,90,'Each slot = 72 KiB = 18 erase sectors × 4 KiB',24)
for n in range(100):
 x=40+(n%10)*124;y=130+(n//10)*68
 box(a,x,y,112,56,'#e5d9eb');text(a,x+12,y+36,f'{n:02d}',26,True)
text(a,40,850,'Slot n starts at n × 0x12000. Slot numbers here are zero-based.',24)
text(a,40,890,'Allocated: 0x000000–0x707FFF · 7,372,800 bytes · 7.03125 MiB',24,True)
text(a,40,925,'Remaining chip capacity is outside this 100-slot allocation.',22)
save(a,'flash-slots.svg')
a=start(1320,780,'One log slot: header, pre-trigger and active recording regions')
text(a,40,50,'ONE SLOT · 72 KiB',34,True)
text(a,40,90,'18 sectors; each square represents 4 KiB. Offsets are relative to the slot base.',22)
colors=['#f1d5a4']+['#bfe0dc']*4+['#c8dbef']*13
for n,c in enumerate(colors):
 x=40+n*68;box(a,x,130,62,70,c);text(a,x+16,173,str(n),22,True)
for y,c,title,detail in [(240,colors[0],'HEADER · sector 0 · 4 KiB','+0x00000–0x00FFF · 56 bytes written for the header'),(340,colors[1],'PRE-TRIGGER · sectors 1–4 · 16 KiB','+0x01000–0x04FFF · room for 8,192 two-byte samples'),(440,colors[5],'ACTIVE RECORDING · sectors 5–17 · 52 KiB','+0x05000–0x11FFF · room for 26,624 two-byte samples')]:
 box(a,40,y,28,28,c);text(a,90,y+25,title,26,True);text(a,90,y+64,detail,23)
text(a,40,575,'Header sector detail (expanded; not to scale)',26,True)
box(a,40,605,350,80,colors[0]);box(a,390,605,874,80,'#fff')
text(a,60,637,'56-byte header',24,True);text(a,60,670,'+0x0000–0x0037',22)
text(a,420,637,'4,040 bytes outside the header',24,True);text(a,420,670,'+0x0038–0x0FFF · not sample storage',22)
text(a,40,735,'Region capacity is not recording length: saved counts identify the valid samples.',23)
save(a,'flash-slot-detail.svg')
# Allocation-relative bars: each full bar represents its own region's capacity.
a=start(1320,900,'Unused space within one log slot')
text(a,40,50,'ONE SLOT · used and unused space',34,True)
text(a,40,90,'At 3,840 pre-trigger and approximately 19,200 active readings; two bytes per reading.',23)
box(a,40,118,26,26,'#cf6e98');text(a,80,140,'Unused space',22)
text(a,400,140,'Each bar spans its own allocation; other colors mark occupied space.',22)
regions=[
 (195,'HEADER · 4,096 bytes',4096,56,'#f1d5a4','56 bytes used','4,040 bytes unused','Reserved header space; not available for readings in this layout.'),
 (405,'PRE-TRIGGER · 16,384 bytes',16384,3840*2,'#bfe0dc','7,680 bytes used · 3,840 readings','8,704 bytes unused','Space for 4,352 more two-byte readings within this allocation.'),
 (615,'ACTIVE RECORDING · 53,248 bytes',53248,19200*2,'#c8dbef','Approximately 38,400 bytes used · 19,200 readings','Approximately 14,848 bytes unused','Space for approximately 7,424 more two-byte readings within this allocation.')]
for y,title,capacity,used,color,used_label,free_label,extra in regions:
 text(a,40,y,title,26,True)
 width=1240*used/capacity
 box(a,40,y+24,1240,52,'#cf6e98')
 box(a,40,y+24,width,52,color)
 text(a,40,y+112,used_label,23)
 text(a,730,y+112,free_label,23)
 text(a,40,y+153,extra,24,True)
text(a,40,845,'Combined sample regions: space for approximately 11,776 additional readings.',25,True)
text(a,40,880,'Physical room only: using it would require changes to recording limits. Shorter logs leave more unused space.',22)
save(a,'flash-slot-unused.svg')
print('Built flash-slots.svg, flash-slot-detail.svg and flash-slot-unused.svg')
