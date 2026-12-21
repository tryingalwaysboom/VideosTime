import os
os.environ.setdefault('IN','/home/claude/videostime/descargas/video1_ia')
from render import *
img=BG.crop((60,60,60+W,60+H)).copy(); dr=ImageDraw.Draw(img)
def ctext(y,txt,sz,col,bold=True,stroke=0):
    dr.text((W//2,y),txt,font=F(sz,bold),fill=col,anchor='mm',stroke_width=stroke,stroke_fill=(8,8,14))
# todo dentro de la zona central (la cuadrícula de TikTok recorta arriba y abajo)
ctext(470,'TU SELFIE',104,WHITE,stroke=8)
ctext(590,'→ FOTO DE ESTUDIO',80,YEL,stroke=8)
pw,ph=430,573; y0=700
pimg(img,selfie,95,y0,pw,ph,34); pimg(img,studio,555,y0,pw,ph,34)
dr=ImageDraw.Draw(img)
pill(img,dr,115,y0+20,'ANTES',F(34,True),(0,0,0),WHITE,0.85,22,56)
pill(img,dr,555+pw-20-190,y0+20,'DESPUÉS',F(34,True),YEL,(20,20,20),0.97,22,56)
circ(img,W//2,y0+ph//2,46,(255,255,255)); poly(img,[(W//2-14,y0+ph//2-22),(W//2-14,y0+ph//2+22),(W//2+22,y0+ph//2)],(30,30,40))
dr=ImageDraw.Draw(img)
rr(img,(300,1340,780,1420),40,(108,76,255))
dr.text((W//2,1380),'CON 1 SOLO PROMPT',font=F(40,True),fill=(255,255,255),anchor='mm')
img.save('/home/claude/videostime/portada_trucos_ia_video1.png')
img.crop((0,240,W,1680)).resize((540,720)).save('/tmp/portada_grid.png')
