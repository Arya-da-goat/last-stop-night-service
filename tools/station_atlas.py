"""Rebuild the station's 4 x 4 hand-drawn material and signage atlas."""
from PIL import Image, ImageDraw, ImageFont
from pathlib import Path
import random, math
rng = random.Random(13)
S = 256
atlas = Image.new("RGB", (S*4,S*4))
bold = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
narrow = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
def font(n, regular=False):
    return ImageFont.truetype(narrow if regular else bold,n)
def base(col, grain):
    im=Image.new('RGB',(S,S))
    im.putdata([tuple(min(255,max(0,v+d)) for v in col) for d in (rng.randint(-grain,grain) for _ in range(S*S))])
    return im
def write(d,pos,text,size,ink,regular=False):
    d.text(pos,text,font=font(size,regular),fill=ink,stroke_width=0)
def slot(i,im):
    atlas.paste(im,((i%4)*S,(i//4)*S))
# Neutral tile used for all solid-painted details.
slot(0,Image.new('RGB',(S,S),'white'))
for idx,cols in [(1,((124,137,134),(75,90,89))),(2,((157,176,163),(86,104,100)))]:
    im=base(cols[0],5); d=ImageDraw.Draw(im)
    for row in range(2 if idx==1 else 4):
        h=128 if idx==1 else 64
        d.rectangle((0,row*h,255,row*h+2),fill=cols[1])
        for x in range(-128 if row%2 else 0,256,128):
            d.line((x,row*h,x,(row+1)*h),fill=cols[1],width=3)
            d.line((x+3,row*h+3,x+123,row*h+3),fill=tuple(min(255,v+17) for v in cols[0]))
    for _ in range(24):
        x,y=rng.randrange(256),rng.randrange(256)
        d.line((x,y,x+rng.randrange(2,12),y+1),fill=tuple(v-11 for v in cols[0]))
    slot(idx,im)
im=base((220,165,72),5);d=ImageDraw.Draw(im)
for y in range(8,256,16):
    for x in range(8,256,16):
        d.ellipse((x-4,y-3,x+4,y+5),fill='#946e39')
        d.ellipse((x-4,y-5,x+3,y+2),fill='#f1cd84')
slot(3,im)
im=base((80,98,99),3);d=ImageDraw.Draw(im)
for x in range(0,256,32):
    d.rectangle((x,0,x+4,255),fill='#314247')
    d.line((x+6,0,x+6,255),fill='#74898a')
slot(4,im)
# Poster graphics are original station artwork: a shoreline print, a route diagram, a departure board.
im=base((223,204,161),3);d=ImageDraw.Draw(im)
d.rectangle((10,10,245,245),outline='#364b4c',width=2)
write(d,(19,15),'NIGHT LINE',14,'#30494e')
d.ellipse((139,47,210,118),fill='#df8053')
for y in range(75,171,6):
    shift=int(16*math.sin(y*.14))
    d.polygon([(18,y+shift//4),(75,y-3),(145,y+1),(236,y-5),(236,y-2),(143,y+5),(75,y+1),(18,y+4+shift//4)],fill='#397479')
write(d,(18,172),'SALTWATER',33,'#213e40')
write(d,(20,217),'COASTAL RAIL   /   1978',13,'#435750')
slot(5,im)
im=base((28,58,60),2);d=ImageDraw.Draw(im)
write(d,(15,18),'KESTREL QUAY',25,'#ece0c4')
write(d,(17,56),'NIGHT ROUTE',15,'#e4ab6d')
for i,(x,y,n) in enumerate([(35,98,'Ticket Hall'),(57,143,'Signal Box'),(57,187,'Lost Property'),(35,227,'Platform 02')]):
    if i: d.line((ox,oy,x,y),fill='#eea868',width=5)
    d.ellipse((x-5,y-5,x+5,y+5),fill='#f5e6b9')
    write(d,(x+15,y-10),n,15,'#c7d9cc')
    ox,oy=x,y
slot(6,im)
im=base((25,37,40),2);d=ImageDraw.Draw(im)
write(d,(14,16),'DEPARTURES',23,'#b5c9bb')
d.line((14,53,240,53),fill='#8b9b8e',width=2)
write(d,(13,69),'00:13',58,'#ffbd72')
write(d,(16,150),'NIGHT SERVICE',22,'#ecc88d')
write(d,(16,204),'PLATFORM  02',20,'#c1d7cb')
slot(7,im)
im=base((213,201,155),2);d=ImageDraw.Draw(im)
d.rectangle((6,6,249,249),outline='#34494a',width=6)
write(d,(22,20),'PLATFORM',30,'#31494b')
write(d,(15,54),'02',136,'#31494b')
write(d,(21,216),'KESTREL QUAY',19,'#31494b')
slot(8,im)
im=base((33,60,65),2);d=ImageDraw.Draw(im)
d.ellipse((14,14,242,242),fill='#ded4b4',outline='#18292c',width=8)
for i in range(60):
    a=i*math.pi/30; r=87 if i%5==0 else 98
    d.line((128+r*math.sin(a),128-r*math.cos(a),128+104*math.sin(a),128-104*math.cos(a)),fill='#374747',width=4 if i%5==0 else 1)
d.line((128,128,136,68),fill='#273a3c',width=9)
d.line((128,128,215,109),fill='#273a3c',width=5)
d.ellipse((122,122,134,134),fill='#a8583e')
slot(9,im)
atlas.save(Path(__file__).resolve().parents[1]/'art'/'station_atlas.jpg',quality=90,optimize=True,subsampling=0)
