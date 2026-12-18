from PIL import Image, ImageDraw, ImageFont
from pathlib import Path
out=Path('build/portraits')
sheet=Image.new('RGB',(1200,940),'#142327')
d=ImageDraw.Draw(sheet)
def typeface(n):return ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',n)
d.text((25,15),'KESTREL QUAY   /   NIGHT SERVICE',font=typeface(31),fill='#e9e2cb')
for i,(key,title) in enumerate([('carriage','Tideway electric carriage'),('inspector','The night inspector'),('bench','Cast-iron waiting bench'),('validator','Mechanical ticket validator')]):
    x=16+(i%2)*593;y=72+(i//2)*432
    d.rounded_rectangle((x,y,x+576,y+417),radius=12,fill='#283a3e')
    im=Image.open(out/(key+'.png')).convert('RGBA');im.thumbnail((570,374))
    sheet.paste(im,(x+(576-im.width)//2,y+4),im)
    d.text((x+16,y+378),title,font=typeface(22),fill='#f2dfbd')
sheet.save('build/StationModels.jpg',quality=91)
