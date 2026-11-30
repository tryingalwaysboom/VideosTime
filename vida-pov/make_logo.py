import numpy as np
from PIL import Image, ImageDraw
import make_vida_ep1 as m
S=1080
# background: soft radial pink-peach
Y,X=np.mgrid[0:S,0:S].astype(np.float32)
r=np.clip(np.sqrt((X-540)**2+(Y-470)**2)/760,0,1)[...,None]
bg=np.array([255,226,214],np.float32)*(1-r)+np.array([255,150,185],np.float32)*r
im=Image.fromarray(bg.astype(np.uint8)).convert("RGBA")
# baby big, face centered in circle
b=m.baby_s("happy",1500)
im.alpha_composite(b,(int(540-750),int(560-0.35*1500)))
# heart badge bottom-right inside circle
h=m.heart3d(200)
sp,o=m.shadowed(h,blur=12,off=(0,8),op=90)
im.alpha_composite(sp,(790-o,770-o))
im.convert("RGB").save("logo_perfil.png")
# preview circular crop
mask=Image.new("L",(S,S),0); ImageDraw.Draw(mask).ellipse([0,0,S,S],fill=255)
pv=Image.new("RGBA",(S,S),(255,255,255,255)); pv.paste(im,(0,0),mask)
pv.resize((360,360)).save("logo_preview.png")
