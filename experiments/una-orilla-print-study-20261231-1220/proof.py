"""Exact artwork vector proof on A4; no changes to original paths or colours."""
import sys
from pathlib import Path
import fitz
import cairosvg
svg=Path(sys.argv[1]).read_bytes()
out=Path(sys.argv[2])
source=fitz.open(stream=cairosvg.svg2pdf(bytestring=svg),filetype='pdf')
M=72/25.4
p=source[0].rect
pdf=fitz.open()
def rect(x,y,w,h): return fitz.Rect(x*M,y*M,(x+w)*M,(y+h)*M)
def text(page,x,y,s,size=9): page.insert_text((x*M,y*M),s,fontsize=size,fontname='helv',color=(.15,.15,.15))
def header(page,title,sub):
    text(page,15,15,title,15); text(page,15,22,sub,9)
def scale(page):
    y=282; x=15
    page.draw_line((x*M,y*M),((x+50)*M,y*M),width=.7)
    for t in [0,50]: page.draw_line(((x+t)*M,(y-1)*M),((x+t)*M,(y+1)*M),width=.7)
    text(page,70,283,'50 mm calibration / print at 100%')
page=pdf.new_page(width=210*M,height=297*M)
header(page,'Una orilla / full drawing','180 x 232 mm artwork rectangle. Laboratory print proof, not a new edition.')
page.show_pdf_page(rect(15,30,180,232),source,0)
scale(page)
page=pdf.new_page(width=210*M,height=297*M)
header(page,'Una orilla / lower seam','Same central point, three actual-size crops. No line or colour changes.')
for i,w in enumerate([180,360,540]):
    y=32+i*77
    sw=120/w*900; sh=65/w*900; cx,cy=300,735
    clip=fitz.Rect((cx-sw/2)*p.width/900,(cy-sh/2)*p.height/1160,(cx+sw/2)*p.width/900,(cy+sh/2)*p.height/1160)
    page.show_pdf_page(rect(15,y,120,65),source,0,clip=clip)
    text(page,142,y+10,f'{w} mm full width',11)
    text(page,142,y+16,f'{w/180:g}x reference')
    text(page,142,y+24,'Inspect taper,')
    text(page,142,y+29,'separation and')
    text(page,142,y+34,'colour density.')
scale(page)
pdf.set_metadata({'title':'Una orilla - Laboratory print proof','author':'Clay World Laboratory'})
pdf.save(out,garbage=4,deflate=True)
