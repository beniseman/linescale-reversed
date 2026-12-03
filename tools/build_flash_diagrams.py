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
a=start(1320,1140,'Flash allocation: 100 fixed 72 KiB log slots')
text(a,40,50,'FLASH · 100 fixed log slots',34,True)
text(a,40,90,'Each slot = 72 KiB = 18 erase sectors × 4 KiB',24)
for n in range(100):
 x=40+(n%10)*124;y=130+(n//10)*68
 box(a,x,y,112,56,'#e5d9eb');text(a,x+12,y+36,f'{n:02d}',26,True)
text(a,40,850,'Slot n starts at n × 0x12000. Slot numbers here are zero-based.',24)
text(a,40,890,'Allocated: 0x000000–0x707FFF · 7,372,800 bytes · 7.03125 MiB',24,True)
text(a,40,925,'ASSUMED 8 MiB CHIP · 8,388,608 bytes',25,True)
used=100*18*4096;total=8*1024*1024;w=1240*used/total
text(a,1000,925,f'{100*(total-used)/total:.0f}% unused',25,True)
a.append(f'<rect x="40" y="950" width="1240" height="60" fill="#d4d7dc"/>')
a.append(f'<rect x="40" y="950" width="{w}" height="60" fill="#e5d9eb"/>')
a.append('<rect x="40" y="950" width="1240" height="60" fill="none" stroke="#243449" stroke-width="2"/>')
text(a,40,1050,'7,372,800 bytes allocated to slots',23)
text(a,700,1050,'1,015,808 bytes outside the allocation',23)
text(a,40,1100,'8 MiB is an assumption; installed flash capacity has not been confirmed.',22)
save(a,'flash-slots.svg')
a=start(1320,870,'One log slot: allocation usage and unused percentages')
text(a,40,50,'ONE SLOT · 72 KiB',34,True)
text(a,40,90,'18 sectors; each numbered section represents 4 KiB.',23)
colors=['#f1d5a4']+['#bfe0dc']*4+['#c8dbef']*13
for n,c in enumerate(colors):
 x=40+n*68;box(a,x,130,68,70,c);text(a,x+16,173,str(n),22,True)
text(a,40,242,'Each allocation below is expanded to the same width; fill is proportional within it.',23)
regions=[('HEADER',4096,56,colors[0],0),('PRE-RECORDINGS',16384,7680,colors[1],1),('RECORDINGS',53248,38400,colors[5],5)]
for i,(title,capacity,used,color,sector) in enumerate(regions):
 y=292+i*185;unused=capacity-used;pct=100*unused/capacity
 text(a,40,y,f'{title} · {capacity:,} bytes',26,True)
 prefix=''
 text(a,920,y,f'{prefix}{pct:.0f}% unused',26,True)
 width=1224*used/capacity
 a.append(f'<rect x="40" y="{y+22}" width="1224" height="56" fill="#d4d7dc"/>')
 a.append(f'<rect x="40" y="{y+22}" width="{width}" height="56" fill="{color}"/>')
 a.append(f'<rect x="40" y="{y+22}" width="1224" height="56" fill="none" stroke="#243449" stroke-width="2"/>')
 text(a,40,y+112,f'{prefix}{used:,} bytes used · {unused:,} bytes unused',23)
 note=['56-byte header; remaining space is unused in this layout.','3,840 readings · room for 4,352 more two-byte readings.','19,200 readings · room for 7,424 more.'][i]
 text(a,40,y+147,note,23)
save(a,'flash-slot-detail.svg')
print('Built flash-slots.svg and flash-slot-detail.svg')

a=start(1320,860,'Flash storage comparison for 100 logs on an assumed 8 MiB chip')
text(a,40,50,'FLASH STORAGE · 100 logs · assumed 8 MiB',34,True)
text(a,40,92,'Bars use the same chip-wide scale. Gray shows unused space.',23)
chip=8388608
cases=[('CURRENT LAYOUT',4613600,2304000,'56-byte header · 2-byte force readings'),('MAXIMIZED · 2 BYTES',8388600,4187900,'128-byte header · 2-byte force readings'),('MAXIMIZED · 4 BYTES',8388400,2093900,'128-byte header · 2-byte force + 2-byte timestamp')]
for i,(title,used,count,note) in enumerate(cases):
 y=170+i*220
 text(a,40,y,title,27,True)
 text(a,850,y,f'{used/chip*100:.0f}% used',26,True)
 a.append(f'<rect x="40" y="{y+20}" width="1240" height="62" fill="#d4d7dc"/>')
 a.append(f'<rect x="40" y="{y+20}" width="{1240*used/chip}" height="62" fill="#94588c"/>')
 a.append(f'<rect x="40" y="{y+20}" width="1240" height="62" fill="none" stroke="#243449" stroke-width="2"/>')
 text(a,40,y+120,f'100 logs · {count:,} readings · {count/2304000*100:.0f}% of current',23)
 text(a,40,y+158,f'{used:,} bytes used · {note}',23)
text(a,40,835,'Maximized layouts are theoretical and require changes to storage and recording.',22)
save(a,'flash-comparison.svg')
