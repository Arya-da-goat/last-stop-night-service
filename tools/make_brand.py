"""Original night-service insignia: a train headlight inside a broken tunnel arch."""
from PIL import Image, ImageDraw
from pathlib import Path
out=Path(__file__).resolve().parents[1]/'brand'
out.mkdir(exist_ok=True)
s=1024
ink='#102128'; gold='#ffb85b'; ivory='#fff0c7'
mark=Image.new('RGBA',(s,s));d=ImageDraw.Draw(mark)
d.arc((174,128,850,804),180,360,fill=gold,width=62)
d.rectangle((174,457,234,647),fill=gold);d.rectangle((790,457,850,647),fill=gold)
d.rounded_rectangle((306,308,718,688),radius=80,fill=ivory)
d.rounded_rectangle((356,365,668,500),radius=33,fill=ink)
d.rectangle((496,365,528,500),fill=ivory)
for x in [388,636]:d.ellipse((x-28,555,x+28,611),fill=ink)
for p in [[(360,674),(425,674),(282,886),(178,886)],[(599,674),(664,674),(846,886),(742,886)],[(351,754),(673,754),(696,790),(327,790)]]:
    d.polygon(p,fill=gold)
def save(im,name):im.resize((432,432),Image.Resampling.LANCZOS).save(out/name)
save(mark,'emblem.png')
bg=Image.new('RGBA',(s,s),ink);save(bg,'background.png')
legacy=bg.copy();legacy.alpha_composite(mark);save(legacy,'launcher.png')
fg=Image.new('RGBA',(s,s));inner=mark.resize((748,748),Image.Resampling.LANCZOS);fg.alpha_composite(inner,(138,138));save(fg,'foreground.png')
