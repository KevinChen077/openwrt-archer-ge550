# SPDX-License-Identifier: GPL-2.0-only
from pathlib import Path
import fitz, hashlib
from PIL import Image,ImageDraw
base=Path('output/pdf')
(base/'photos').mkdir(parents=True,exist_ok=True)
f=base/'7426029.pdf'
assert hashlib.sha256(f.read_bytes()).hexdigest()=='32ebd34336739c4695039292e2ebe3abd6b9817d0cccb5ddce02b141122470ee'
d=fitz.open(f)
assert len(d)==14
catalog=['page\tphoto\tfile\twidth\theight\tsha256']
for p in d:
 photos=[i for i in p.get_image_info() if i['width']>1000]
 assert len(photos)==2
 for j,i in enumerate(photos):
  n=2*p.number+j+1
  if n% 8==1:
   sheet=Image.new("RGB",(1440,620),"white");draw=ImageDraw.Draw(sheet)
  b=fitz.Rect(i['bbox']); w,h=i['width'],i['height']
  if b.height>b.width:w,h=h,w
  pix=p.get_pixmap(matrix=fitz.Matrix(w/b.width,h/b.height),clip=b)
  path=base/'photos'/f'p{p.number+1:02}-eut{n:02}.png'
  pix.save(str(path))
  catalog.append(f'{p.number+1}\t{n}\t{path.name}\t{pix.width}\t{pix.height}\t'+hashlib.sha256(path.read_bytes()).hexdigest())
  im=Image.open(path); im.thumbnail((356,283));x=((n-1)%4)*360;y=((n-1)%8//4)*310;sheet.paste(im,(x,y));draw.text((x+12,y+285),f'P{p.number+1} / EUT {n}',fill='black')
  if n%8==0 or n==28:sheet.crop((0,0,1440,310 if n==28 else 620)).save(base/f'contact-{(n-1)//8+1}.jpg',quality=93)
(base/'index.tsv').write_text('\n'.join(catalog)+'\n')
