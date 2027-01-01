"""Single-sheet 360 mm vector print proof from the exact Artist SVG."""
import sys
from pathlib import Path
import cairosvg
import fitz

M = 72/25.4
source = fitz.open(stream=cairosvg.svg2pdf(bytestring=Path(sys.argv[1]).read_bytes()), filetype='pdf')
assert abs(source[0].rect.width / source[0].rect.height - 900/1160) < 1e-6
pdf = fitz.open()
page = pdf.new_page(width=420*M, height=594*M)
# Match the earlier 180 mm proof's relative position on its A4 sheet.
def rect(x,y,w,h): return fitz.Rect(x*M,y*M,(x+w)*M,(y+h)*M)
def text(x,y,s,size): page.insert_text((x*M,y*M),s,fontsize=size,fontname='helv',color=(.15,.15,.15))
text(30,30,'Una orilla / full drawing',20)
text(30,44,'360 x 464 mm artwork rectangle. Laboratory print proof, not a new edition.',12)
page.show_pdf_page(rect(30,60,360,464),source,0)
page.draw_line((30*M,564*M),(80*M,564*M),width=.7)
for x in [30,80]: page.draw_line((x*M,563*M),(x*M,565*M),width=.7)
text(85,565,'50 mm calibration / A2 / print at 100%',12)
pdf.set_metadata({'title':'Una orilla - full drawing, 360 mm','author':'Clay World Laboratory'})
pdf.save(sys.argv[2],garbage=4,deflate=True)
