import os, sys
from render import *
from PIL import ImageDraw, ImageFont
cols=6; tw,th=360,640
rows=(len(SHOTS)+cols-1)//cols
sheet=Image.new("RGB",(cols*tw+ (cols+1)*16, rows*(th+90)+120),(240,226,196))
dr=ImageDraw.Draw(sheet); F=ImageFont.truetype(FONT,40); f2=ImageFont.truetype(FONT,22)
dr.text((16,30),"CONTACT SHEET - one still per shot (mid-shot, finished, captioned)",font=F,fill=(23,11,8))
for i,s in enumerate(SHOTS):
    tm=s.t0+(s.t1-s.t0)*0.6
    im=frame(int(tm*FPS)).convert("RGB").resize((tw,th))
    x=16+(i%cols)*(tw+16); y=110+(i//cols)*(th+90)
    sheet.paste(im,(x,y))
    dr.text((x,y+th+6),"%d  %s  %.1f-%.1fs"%(s.n,s.kind,s.t0,s.t1),font=f2,fill=(23,11,8))
    dr.text((x,y+th+34),s.who[:34],font=f2,fill=(80,40,30))
    print(i+1,flush=True)
sheet.save("../docs/contact_sheet.png")
