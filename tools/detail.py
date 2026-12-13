# SPDX-License-Identifier: GPL-2.0-only
from pathlib import Path
Path("tmp/pdfs").mkdir(parents=True,exist_ok=True)
import fitz
doc=fitz.open("output/pdf/7426029.pdf")
def show(n,x,y,r,b,k=3,deg=90):
 p=doc[(n-1)//2];t=fitz.Rect(p.get_image_info()[1+(n-1)%2]['bbox'])
 rect=fitz.Rect(x,y,r,b)*fitz.Matrix(1/3.055,1/3.055)+(t.x0,t.y0,t.x0,t.y0)
 p.get_pixmap(matrix=fitz.Matrix(k*3.055,k*3.055).prerotate(deg),clip=rect).save("tmp/pdfs/eut%d.png"%n)
show(27,230,382,580,675)
show(23,90,392,202,530,5)
show(21,0,425,65,775,3)
show(17,924,490,995,598,4,-90)
show(18,700,0,1090,111,2,0)
show(20,420,160,529,270,4,45)
show(9,275,393,760,495,2,0)
