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
a=start(1320,1080,'One log slot: header, pre-trigger and active recording regions')
text(a,40,50,'ONE SLOT · 72 KiB',34,True)
text(a,40,90,'18 sectors; each square represents 4 KiB. Offsets are relative to the slot base.',22)
colors=['#f1d5a4']+['#bfe0dc']*4+['#c8dbef']*13
for n,c in enumerate(colors):
 x=40+n*68;box(a,x,130,68,70,c);text(a,x+16,173,str(n),22,True)
# Same horizontal byte scale as the sector row above; only allocation borders below.
text(a,40,242,'Used / unused space within the same allocations',24,True)
for sector,sectors,used in [(0,1,56),(1,4,3840*2),(5,13,19200*2)]:
 x=40+sector*68;w=sectors*68;occupied=used/4096*68
 a.append(f'<rect x="{x}" y="262" width="{w}" height="66" fill="{colors[sector]}"/>')
 a.append(f'<rect x="{x+occupied}" y="262" width="{w-occupied}" height="66" fill="#d4d7dc"/>')
 a.append(f'<rect x="{x}" y="262" width="{w}" height="66" fill="none" stroke="#243449" stroke-width="2"/>')
for i,c in enumerate([colors[0],colors[1],colors[5]]):box(a,40+i*24,352,22,22,c)
text(a,122,371,'Used',21)
box(a,210,352,22,22,'#d4d7dc');text(a,244,371,'Unused',21)
text(a,360,371,'3,840 pre-trigger + approximately 19,200 active readings',23)
text(a,40,417,'Room for 4,352 more pre-trigger + approximately 7,424 more active readings.',24,True)
text(a,40,454,'Header: 4,040 unused bytes, reserved for metadata. Shorter logs leave more space.',23)
text(a,40,490,'Additional sample capacity requires changes to recording limits.',22)
a.append('<g transform="translate(0,300)">')
for y,c,title,detail in [(240,colors[0],'HEADER · sector 0 · 4 KiB','+0x00000–0x00FFF · 56 bytes written for the header'),(340,colors[1],'PRE-TRIGGER · sectors 1–4 · 16 KiB','+0x01000–0x04FFF · room for 8,192 two-byte samples'),(440,colors[5],'ACTIVE RECORDING · sectors 5–17 · 52 KiB','+0x05000–0x11FFF · room for 26,624 two-byte samples')]:
 box(a,40,y,28,28,c);text(a,90,y+25,title,26,True);text(a,90,y+64,detail,23)
text(a,40,575,'Header sector detail (expanded; not to scale)',26,True)
box(a,40,605,350,80,colors[0]);box(a,390,605,874,80,'#fff')
text(a,60,637,'56-byte header',24,True);text(a,60,670,'+0x0000–0x0037',22)
text(a,420,637,'4,040 bytes outside the header',24,True);text(a,420,670,'+0x0038–0x0FFF · not sample storage',22)
text(a,40,735,'Region capacity is not recording length: saved counts identify the valid samples.',23)
a.append('</g>')
save(a,'flash-slot-detail.svg')
print('Built flash-slots.svg and flash-slot-detail.svg')
