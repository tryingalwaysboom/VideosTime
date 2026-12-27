from PIL import Image,ImageDraw,ImageFont,ImageFilter
import numpy as np,random
F=lambda n,s:ImageFont.truetype(f'f/{n}.ttf',s)
rng=np.random.default_rng(3)
def paper(w,h,c,am=7):
    n=rng.normal(0,1,(h//4+1,w//4+1));n=np.array(Image.fromarray(n.astype('f4')).resize((w,h),3))
    n2=rng.normal(0,1,(h//90+2,w//90+2));n2=np.array(Image.fromarray(n2.astype('f4')).resize((w,h),3))
    a=np.array(c)[None,None]+(n*am*.5+n2*am)[...,None]
    return Image.fromarray(a.clip(0,255).astype('u1'))
def ctext(d,xy,t,f,fill):d.text(xy,t,font=f,fill=fill,anchor='mm')
INK=(38,48,92)
def env(name,addr):
    im=paper(1600,1040,(233,217,184));d=ImageDraw.Draw(im,'RGBA')
    for i in range(0,1600,80):  # borde de correo aereo, tenue
        for y0,y1 in((0,26),(1014,1040)):
            d.polygon([(i,y0),(i+40,y0),(i+28,y1),(i-12,y1)],fill=(178,62,52,190) if (i//80)%2 else (52,78,130,190))
    # sello postal inventado
    d.rectangle((1310,80,1510,330),fill=(246,238,220,255));d.rectangle((1328,98,1492,312),fill=(60,104,98,255))
    d.ellipse((1365,140,1455,230),fill=(240,196,96,255));d.polygon([(1328,312),(1328,262),(1400,212),(1440,250),(1492,206),(1492,312)],fill=(28,58,60,255))
    for y in range(80,331,25):
        d.ellipse((1303,y-7,1317,y+7),fill=(233,217,184,255));d.ellipse((1503,y-7,1517,y+7),fill=(233,217,184,255))
    d.text((90,75),'DEPT. OF UNSAID THINGS',font=F('special-elite',46),fill=(90,70,50,255));d.text((90,130),'CASE 001',font=F('special-elite',46),fill=(170,50,40,255))
    if addr:
        d.text((170,400),'To the friend',font=F('reenie-beanie',232),fill=INK+(255,))
        d.text((170,600),'I stopped calling',font=F('reenie-beanie',232),fill=INK+(255,))
    else:
        d.text((250,395),'To:',font=F('reenie-beanie',210),fill=INK+(255,))
        for y in(570,730,890):d.line((480 if y==570 else 260,y,1330,y),fill=(120,100,75,255),width=5)
    im.save(f'tex/{name}.png')
env('env',1);env('envblank',0)
lab=['SORRY, DAD','I MISS US','TO MY BROTHER','I WAS WRONG','THANK YOU, MOM','COME HOME','I FORGIVE YOU','CALL ME BACK','IT WAS MY FAULT','I STILL LOVE YOU','I NEVER KNEW','DON\'T GO','WAIT FOR ME','YOU WERE RIGHT','I KEPT IT','STAY']
for i,t in enumerate(lab+['CASE 001']):
    im=paper(600,240,(238,226,196));d=ImageDraw.Draw(im);s=88
    while d.textlength(t,font=F('special-elite',s))>520:s-=4
    ctext(d,(300,126),t,F('special-elite',s),(45,35,30) if i<16 else (165,40,32));im.save(f'tex/lab{i}.png')
im=paper(1200,1600,(244,236,214),5);d=ImageDraw.Draw(im)
for y in range(360,1560,150):d.line((90,y,1110,y),fill=(176,190,205),width=4)
d.line((190,0,190,1600),fill=(214,140,130),width=4);im.save('tex/sheet.png')
im=paper(1024,1024,(236,226,204),4);im.save('tex/pap.png')
# madera
def wood(name,c1,c2,seed):
    r=np.random.default_rng(seed);h,w=1024,1024
    y,x=np.mgrid[0:h,0:w]/1024
    lo=np.array(Image.fromarray(r.normal(0,1,(6,5)).astype('f4')).resize((w,h),3))
    fi=np.array(Image.fromarray(r.normal(0,1,(512,14)).astype('f4')).resize((w,h),3))
    v=.5+.32*np.sin((y*26+lo*2.2)*2)+.16*fi;v=v.clip(0,1)[...,None]
    Image.fromarray((np.array(c1)*(1-v)+np.array(c2)*v).clip(0,255).astype('u1')).save(f'tex/{name}.png')
wood('wdesk',(116,72,40),(136,87,50),7);wood('wdark',(58,32,18),(98,58,32),1);wood('wmid',(118,74,40),(160,106,62),2);wood('wlight',(196,152,102),(222,184,136),4)
# papel pintado
def wall(name,bg,fg):
    im=paper(1024,1024,bg,3);d=ImageDraw.Draw(im)
    for j in range(8):
        for i in range(8):
            x=i*128+(64 if j%2 else 0);y=j*128+64
            for a in((0,-26),(0,26),(-18,0),(18,0)):d.ellipse((x+a[0]-9,y+a[1]-14,x+a[0]+9,y+a[1]+14),fill=fg)
    im.save(f'tex/{name}.png')
wall('wallblue',(112,140,152),(134,160,170));wall('wallred',(176,112,88),(194,132,106));wall('wallgreen',(138,152,122),(156,170,140))
