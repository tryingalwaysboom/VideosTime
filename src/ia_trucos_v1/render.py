import sys, os, math, subprocess, bisect
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageChops, ImageFilter
from common import *
IN=os.environ.get('IN','/workspace/in'); SS=4
_f={}
def F(sz,bold=False):
    k=(sz,bold)
    if k not in _f:
        cs=(['/usr/share/fonts/truetype/noto/NotoSans-Bold.ttf','/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf','/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'] if bold else ['/usr/share/fonts/truetype/noto/NotoSans-Regular.ttf','/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf','/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'])
        for c in cs:
            if os.path.exists(c): _f[k]=ImageFont.truetype(c,sz); break
    return _f[k]
CARD=(21,24,33); HEAD=(27,31,43); BOX=(14,17,25); OUTC=(58,64,88); ACC=(124,92,255); ACC2=(41,211,194)
YEL=(255,214,10); WHITE=(245,247,252); GRAY=(150,158,180); BUB=(72,56,160)
def ramp(t,a,b): return min(1.0,max(0.0,(t-a)/(b-a)))
def ease(x): x=min(1.0,max(0.0,x)); return x*x*(3-2*x)
def eo3(x): x=min(1.0,max(0.0,x)); return 1-(1-x)**3
def eob(x,s=1.7): x=min(1.0,max(0.0,x)); return 1+(s+1)*(x-1)**3+s*(x-1)**2
def lerp(a,b,u): return a+(b-a)*u
def lrect(r0,r1,u): return tuple(lerp(a,b,u) for a,b in zip(r0,r1))
def Lc(c,a,bg): return tuple(int(round(bg[i]+(c[i]-bg[i])*a)) for i in range(3))
_mc={}
def rrm(w,h,r):
    k=(w,h,r)
    if k not in _mc:
        if len(_mc)>400: _mc.clear()
        m=Image.new('L',(w*SS,h*SS),0); ImageDraw.Draw(m).rounded_rectangle((0,0,w*SS-1,h*SS-1),min(r,w//2,h//2)*SS,fill=255); _mc[k]=m.resize((w,h),Image.BOX)
    return _mc[k]
def am(m,a):
    return m if a>=0.999 else m.point(lambda v:int(v*a))
def rr(img,box,r,fill,outline=None,ow=2,al=1.0):
    x0,y0,x1,y1=[int(round(v)) for v in box]; w,h=x1-x0,y1-y0
    if w<2 or h<2 or al<=0.01: return
    if outline is not None:
        img.paste(outline,(x0,y0,x1,y1),am(rrm(w,h,r),al))
        x0+=ow;y0+=ow;w-=2*ow;h-=2*ow;r=max(1,r-ow)
        if w<2 or h<2: return
    img.paste(fill,(x0,y0,x0+w,y0+h),am(rrm(w,h,r),al))
def circ(img,cx,cy,r,fill,outline=None,ow=2,al=1.0): rr(img,(cx-r,cy-r,cx+r,cy+r),r,fill,outline,ow,al)
def poly(img,pts,fill):
    xs=[p[0] for p in pts]; ys=[p[1] for p in pts]
    x0,y0=int(min(xs))-2,int(min(ys))-2; x1,y1=int(max(xs))+3,int(max(ys))+3; w,h=x1-x0,y1-y0
    m=Image.new('L',(w*SS,h*SS),0); ImageDraw.Draw(m).polygon([((x-x0)*SS,(y-y0)*SS) for x,y in pts],fill=255)
    img.paste(fill,(x0,y0,x1,y1),m.resize((w,h),Image.BOX))
def pline(img,pts,wd,fill):
    xs=[p[0] for p in pts]; ys=[p[1] for p in pts]; pad=int(wd)+2
    x0,y0=int(min(xs))-pad,int(min(ys))-pad; x1,y1=int(max(xs))+pad,int(max(ys))+pad; w,h=x1-x0,y1-y0
    m=Image.new('L',(w*SS,h*SS),0); ImageDraw.Draw(m).line([((x-x0)*SS,(y-y0)*SS) for x,y in pts],fill=255,width=int(wd*SS),joint='curve')
    img.paste(fill,(x0,y0,x1,y1),m.resize((w,h),Image.BOX))
def star(cx,cy,ro,ri):
    pts=[]
    for i in range(8):
        a=-math.pi/2+i*math.pi/4; r=ro if i%2==0 else ri; pts.append((cx+r*math.cos(a),cy+r*math.sin(a)))
    return pts
selfie=Image.open(f'{IN}/selfie.png').convert('RGB').resize((768,1024)); studio=Image.open(f'{IN}/studio.png').convert('RGB').resize((768,1024))
_rc={}
def rs(im,w,h):
    k=(id(im),w,h)
    if k not in _rc:
        if len(_rc)>60: _rc.clear()
        _rc[k]=im.resize((w,h),Image.BICUBIC)
    return _rc[k]
def pimg(dst,im,x,y,w,h,r,a=1.0,flash=0.0):
    w=int(round(w));h=int(round(h))
    if w<4 or h<4 or a<=0.01: return
    s=rs(im,w,h)
    if flash>0.01: s=Image.blend(s,Image.new('RGB',(w,h),(255,255,255)),flash)
    dst.paste(s,(int(round(x)),int(round(y))),am(rrm(w,h,r),a))
def wrap(text,font,maxw):
    lines=[];cur=''
    for w in text.split(' '):
        t=(cur+' '+w) if cur else w
        if font.getlength(t)<=maxw: cur=t
        else: lines.append(cur);cur=w
    lines.append(cur); return lines
PF=F(33); PL=wrap(PROMPT,PF,722); PS=[]; _s=0
for l in PL: PS.append(_s); _s+=len(l)+1
# ---------- static assets
BW,BH=W+120,H+120
yy=np.linspace(0,1,BH,dtype=np.float32)[:,None,None]
base=np.array([12,15,28],np.float32)+(np.array([30,18,56],np.float32)-np.array([12,15,28],np.float32))*yy
base=np.broadcast_to(base,(BH,BW,3)).copy()
Y,X=np.mgrid[0:BH,0:BW].astype(np.float32)
for cx,cy,r,col,al in [(260,600,700,(124,92,255),.30),(900,1500,760,(41,211,194),.20)]:
    g=np.exp(-(((X-cx)**2+(Y-cy)**2)/(2*(r/2.2)**2)))
    base+=g[...,None]*al*(np.array(col,np.float32)-base)
BG=Image.fromarray(np.clip(base,0,255).astype(np.uint8)); del X,Y,base
CX,CY,CW,CH=120,280,840,840
sh=Image.new('L',(CW+180,CH+180),0); ImageDraw.Draw(sh).rounded_rectangle((90,90,90+CW,90+CH),48,fill=150); SHADOW=sh.filter(ImageFilter.GaussianBlur(36))
CARDM=rrm(CW,CH,44)
inner=Image.new('L',(CW,CH),0); inner.paste(rrm(CW-6,CH-6,41),(3,3)); RING=ImageChops.subtract(CARDM,inner)
CB=Image.new('RGB',(CW,CH),CARD); cbd=ImageDraw.Draw(CB); cbd.rectangle((0,0,CW,84),fill=HEAD); cbd.line((0,84,CW,84),fill=(38,43,60),width=2)
circ(CB,46,42,21,ACC); poly(CB,star(46,42,11,3.5),(255,255,255))
cbd.text((82,33),'Asistente IA',font=F(28,True),fill=WHITE,anchor='lm')
circ(CB,90,58,5,(52,211,153)); cbd.text((102,58),'en línea',font=F(20),fill=GRAY,anchor='lm')
for i in range(3): circ(CB,760+i*20,42,3,GRAY)
# ---------- geometry (card-local)
BIGR=(157,112,525,700); THUMB=(40,108,150,200); PH=(40,310,375,500)
NR=np.random.RandomState(5)
XY=(np.arange(375,dtype=np.float32)[None,:]+0.5*np.arange(500,dtype=np.float32)[:,None])
def selfie_rect(t):
    cx=BIGR[0]+BIGR[2]/2; cy=BIGR[1]+BIGR[3]/2
    sc=(0.94+0.06*eo3(ramp(t,0,0.45)))*(1+0.04*ramp(t,0,7.3))
    big=(cx-BIGR[2]*sc/2,cy-BIGR[3]*sc/2,BIGR[2]*sc,BIGR[3]*sc)
    if t<7.3: return big
    if t<8.0: return lrect(big,THUMB,ease(ramp(t,7.3,8.0)))
    return THUMB
def draw_composer(cd,dr,t,a):
    if a<=0.01: return
    typing=TS<=t<SEND_T
    rr(cd,(30,330,810,690),26,Lc(BOX,a,CARD),Lc(ACC if typing else OUTC,a,CARD),2)
    n=bisect.bisect_right(CT,t)
    if n==0: dr.text((58,352),'Describe lo que quieres…',font=F(33),fill=Lc(GRAY,a,BOX))
    for ph,t0,t1 in HL:
        k=PROMPT.find(ph); e=k+len(ph)
        ha=ramp(t,t0-0.05,t0+0.12)*(1-ramp(t,t1,t1+0.35))
        if ha<=0.01: continue
        for i,l in enumerate(PL):
            s=PS[i]; aa_=max(k,s); bb=min(e,s+len(l))
            if aa_<bb and n>=bb:
                x0=58+PF.getlength(l[:aa_-s]); x1=58+PF.getlength(l[:bb-s]); y=352+i*46
                rr(cd,(x0-5,y-3,x1+5,y+41),9,Lc(YEL,0.38*ha*a,BOX))
    cx=None
    for i,l in enumerate(PL):
        vis=max(0,min(len(l),n-PS[i])); y=352+i*46
        if vis>0: dr.text((58,y),l[:vis],font=PF,fill=Lc(WHITE,a,BOX))
        if vis>0 and (n-PS[i])<=len(l): cx=(58+PF.getlength(l[:vis])+4,y)
    if cx and n>0 and (n<len(PROMPT) or int(t*2)%2==0) and t<SEND_T:
        rr(cd,(cx[0],cx[1]+2,cx[0]+3,cx[1]+38),1,Lc(ACC2,a,BOX))
    dr.text((210,128),'selfie.jpg',font=F(30,True),fill=Lc(WHITE,a,CARD))
    dr.text((210,168),'1 imagen adjunta',font=F(24),fill=Lc(GRAY,a,CARD))
    circ(cd,58,748,28,Lc((38,43,60),a,CARD)); rr(cd,(46,746,70,750),2,Lc(WHITE,a,CARD)); rr(cd,(56,736,60,760),2,Lc(WHITE,a,CARD))
    pu=1+0.16*math.sin(math.pi*ramp(t,SEND_T-0.1,SEND_T+0.2)); r=int(40*pu)
    circ(cd,770,748,r,Lc(ACC,a,CARD))
    poly(cd,[(770+x*pu,748+y*pu) for x,y in [(0,-16),(15,0),(6,0),(6,16),(-6,16),(-6,0),(-15,0)]],Lc(WHITE,a,CARD))
def pg(t): return ramp(t,17.9,22.9)
def draw_chat(cd,dr,t,a):
    if a<=0.01: return
    sl=(1-eo3(ramp(t,17.5,17.95)))*80
    by=104+sl
    rr(cd,(230,by,810,by+124),26,Lc(BUB,a,CARD))
    pimg(cd,selfie,246,by+14,72,96,12,a)
    dr.text((336,by+26),'Convierte esta selfie en un retrato',font=F(26),fill=Lc(WHITE,a,BUB))
    dr.text((336,by+66),'profesional de estudio. Fondo gris…',font=F(26),fill=Lc(WHITE,a,BUB))
    ay=250+sl
    circ(cd,52,ay+22,18,Lc(ACC,a,CARD)); poly(cd,star(52,ay+22,10,3),Lc((255,255,255),a,CARD))
    dr.text((84,ay+22),'Generando tu foto…',font=F(28,True),fill=Lc(WHITE,a,CARD),anchor='lm')
    p=pg(t); x,y=PH[0],PH[1]+sl; w,h=PH[2],PH[3]
    b=np.empty((h,w,3),np.float32); b[:]=(30,35,50)
    pos=((t*420)%900)-250
    band=np.exp(-((XY-pos)/70.0)**2)*45; b+=band[...,None]*np.array([1,1,1.4],np.float32)
    amp=(1-p)*0.5; noise=NR.randint(0,255,(h,w,1)).astype(np.float32)
    b=b*(1-amp)+noise*amp*0.5
    tile=Image.fromarray(np.clip(b,0,255).astype(np.uint8))
    cd.paste(tile,(x,int(y)),am(rrm(w,h,26),a))
    rr(cd,(x+w/2-92,y+h/2-62,x+w/2+92,y+h/2+62),26,Lc(BOX,a*0.92,CARD))
    dr.text((x+w/2,y+h/2-10),f'{int(p*100)}%',font=F(66,True),fill=Lc(WHITE,a,BOX),anchor='mm')
    dr.text((x+w/2,y+h/2+38),'generando…',font=F(22),fill=Lc(GRAY,a,BOX),anchor='mm')
    for i,(lab,th) in enumerate([('Analizando rostro',.2),('Aplicando luz de estudio',.5),('Ajustando detalles',.8)]):
        yy_=380+i*78+sl; done=p>=th
        if done:
            circ(cd,472,yy_+16,15,Lc(ACC2,a,CARD)); pline(cd,[(465,yy_+16),(470,yy_+21),(479,yy_+10)],3.4,Lc((10,20,30),a,CARD))
        else:
            circ(cd,472,yy_+16,15,Lc(OUTC,a,CARD)); circ(cd,472,yy_+16,12,Lc(CARD,a,CARD))
        dr.text((504,yy_+16),lab,font=F(28),fill=Lc(WHITE if done else GRAY,a,CARD),anchor='lm')
    rr(cd,(450,690+sl,810,706+sl),8,Lc((40,45,62),a,CARD))
    if p>0.01: rr(cd,(450,690+sl,450+360*p,706+sl),8,Lc(ACC,a,CARD))
def dval(t):
    if t<24.1: return 0.0
    if t<24.9: return ease((t-24.1)/0.8)
    if t<25.0: return 1.0
    if t<25.7: return 1-0.5*ease((t-25.0)/0.7)
    return 0.5
def pill(cd,dr,x,y,txt,font,fill,tc,al=1.0,pad=18,hh=44):
    tw=int(font.getlength(txt)); rr(cd,(x,y,x+tw+2*pad,y+hh),hh//2,fill,al=al)
    if al>0.05: dr.text((x+pad,y+hh/2+1),txt,font=font,fill=Lc(tc,min(1.0,al*1.4),fill),anchor='lm')
    return tw+2*pad
def draw_result(cd,dr,t,a):
    if t<23.0 or a<=0.01: return
    if t<23.35: s=1+0.07*math.sin(math.pi*ramp(t,23.0,23.35)); cx=PH[0]+PH[2]/2; cy=PH[1]+PH[3]/2; rect=(cx-PH[2]*s/2,cy-PH[3]*s/2,PH[2]*s,PH[3]*s)
    elif t<24.0: rect=lrect(PH,BIGR,ease(ramp(t,23.35,24.0)))
    else: rect=BIGR
    fl=0.6*(1-ramp(t,23.0,23.4)); d=dval(t) if t>=24.0 else 0.0
    x,y,w,h=[int(round(v)) for v in rect]
    st=rs(studio,w,h)
    if d>0:
        xd=int(round(w*d)); comp=st.copy(); comp.paste(rs(selfie,w,h).crop((0,0,xd,h)),(0,0))
    else: comp=st
    if fl>0.01: comp=Image.blend(comp,Image.new('RGB',(w,h),(255,255,255)),fl)
    cd.paste(comp,(x,y),am(rrm(w,h,28),a))
    if t>=24.0:
        if 0.02<d<0.98:
            xd=int(round(w*d)); rr(cd,(x+xd-2,y,x+xd+2,y+h),1,(255,255,255),al=a)
            circ(cd,x+xd,y+h//2,26,(255,255,255),al=a)
            poly(cd,[(x+xd-6,y+h//2-9),(x+xd-6,y+h//2+9),(x+xd-16,y+h//2)],(40,44,60)); poly(cd,[(x+xd+6,y+h//2-9),(x+xd+6,y+h//2+9),(x+xd+16,y+h//2)],(40,44,60))
        al1=ramp(d,0.12,0.28)*a
        if al1>0.05: pill(cd,dr,x+16,y+16,'ANTES',F(24,True),(0,0,0),WHITE,0.7*al1,16,42)
        al2=(1-ramp(d,0.72,0.88))*a
        if al2>0.05:
            tw=int(F(24,True).getlength('DESPUÉS'))+32; pill(cd,dr,x+w-16-tw,y+16,'DESPUÉS',F(24,True),ACC,WHITE,al2,16,42)
    if t>=23.5:
        ca=ramp(t,23.5,24.0)*a; f=F(21,True); tw=int(f.getlength('EJEMPLO GENERADO CON IA'))+32
        pill(cd,dr,x+(w-tw)//2,y+h-58,'EJEMPLO GENERADO CON IA',f,(0,0,0),(255,255,255),0.72*ca,16,38)
def draw_end(cd,dr,t,a):
    if a<=0.01: return
    pimg(cd,selfie,40,104,110,147,16,a); pimg(cd,studio,196,104,110,147,16,a)
    poly(cd,[(160,168),(160,188),(184,178)],Lc(GRAY,a,CARD))
    dr.text((330,150),'Resultado',font=F(34,True),fill=Lc(WHITE,a,CARD),anchor='lm')
    dr.text((330,192),'ejemplo generado con IA',font=F(26),fill=Lc(GRAY,a,CARD),anchor='lm')
    dr.text((34,284),'PROMPT',font=F(22,True),fill=Lc(ACC2,a,CARD),anchor='lm')
    rr(cd,(30,306,810,642),26,Lc(BOX,a,CARD),Lc(OUTC,a,CARD),2)
    for i,l in enumerate(PL): dr.text((58,328+i*46),l,font=PF,fill=Lc(WHITE,a,BOX))
    s=1+0.16*abs(math.sin(math.pi*ramp(t,27.9,29.8)*1.5))*(1 if t<29.9 else 0)
    bx,by=44,668; bw,bh=30*s,44*s
    poly(cd,[(bx,by),(bx+bw,by),(bx+bw,by+bh),(bx+bw/2,by+bh*0.72),(bx,by+bh)],Lc(YEL,a,CARD))
    dr.text((96,by+24),'Guárdalo para copiar el prompt',font=F(28),fill=Lc(WHITE,a,CARD),anchor='lm')
    cs=eob(ramp(t,29.9,30.3))
    if cs>0.02:
        wd=780*cs; hh=84*cs; cx=420; cy=770
        rr(cd,(cx-wd/2,cy-hh/2,cx+wd/2,cy+hh/2),int(hh/2),ACC)
        if cs>0.6: dr.text((cx,cy-2),'¿Qué foto pruebo? Coméntala',font=F(38,True),fill=WHITE,anchor='mm')
# ---------- captions
CF=F(84,True)
def build_caps():
    ws=[(w,st+a,st+b) for st,l in zip(STARTS,LINES) for (w,a,b) in l]
    ph=[];cur=[]
    for w in ws:
        if cur:
            j=' '.join(x[0] for x in cur+[w])
            if len(cur)>=3 or CF.getlength(j)>800 or cur[-1][0][-1] in '.,?!' or w[0]=='¿' or w[1]-cur[-1][2]>0.6:
                ph.append(cur);cur=[]
        cur.append(w)
    ph.append(cur); return ph
CAPS=build_caps()
def draw_caps(img,t):
    dr=ImageDraw.Draw(img)
    for i,p in enumerate(CAPS):
        t0=p[0][1]-0.03; t1=p[-1][2]+0.28
        if i+1<len(CAPS): t1=min(t1,CAPS[i+1][0][1]-0.03)
        if not(t0<=t<t1): continue
        j=' '.join(x[0] for x in p); tw=CF.getlength(j); x=(W-tw)/2; y=1330+int(14*(1-eo3((t-t0)/0.12)))
        sp=CF.getlength(' ')
        for k,(w,a,b) in enumerate(p):
            nxt=p[k+1][1] if k+1<len(p) else b+0.28
            act=a<=t<nxt
            dr.text((x,y),w,font=CF,fill=YEL if act else (255,255,255),stroke_width=9,stroke_fill=(8,8,14),anchor='lm')
            x+=CF.getlength(w)+sp
        return
def zoom(t):
    z1=1+0.05*ease(ramp(t,8.8,10.5))*(1-ease(ramp(t,16.7,17.5)))
    z2=1+0.03*ease(ramp(t,25.5,27.4))*(1-ease(ramp(t,27.4,28.0)))
    return z1*z2
def frame(t):
    ox=int(60+30*math.sin(t*0.45)); oy=int(60+30*math.cos(t*0.33))
    world=BG.crop((ox,oy,ox+W,oy+H))
    world.paste((0,0,0),(CX-90,CY-60,CX-90+CW+180,CY-60+CH+180),SHADOW)
    cd=CB.copy(); dr=ImageDraw.Draw(cd)
    comp_a=(0.35*ramp(t,5.2,5.8)+0.65*ramp(t,7.4,8.0))*(1-ramp(t,SEND_T,SEND_T+0.4))
    draw_composer(cd,dr,t,comp_a)
    sa=1-ramp(t,SEND_T,SEND_T+0.4)
    if sa>0.01:
        r=selfie_rect(t); pimg(cd,selfie,r[0],r[1],r[2],r[3],28 if t<7.6 else 16,sa)
        if t<7.3:
            al=(1-ramp(t,6.9,7.3))*ramp(t,0.0,0.15); pill(cd,dr,int(r[0])+16,int(r[1])+16,'ANTES',F(24,True),(0,0,0),WHITE,0.7*al,16,42)
    draw_chat(cd,dr,t,ramp(t,17.5,17.95)*(1-ramp(t,23.15,23.55)))
    draw_result(cd,dr,t,1-ramp(t,27.4,27.8))
    draw_end(cd,dr,t,ramp(t,27.5,28.0))
    world.paste(cd,(CX,CY),CARDM); world.paste((52,58,80),(CX,CY,CX+CW,CY+CH),RING)
    z=zoom(t)
    if abs(z-1)>1e-4:
        fx,fy=600,820; x0=fx-fx/z; y0=fy-fy/z
        world=world.resize((W,H),Image.BICUBIC,box=(x0,y0,x0+W/z,y0+H/z))
    dr=ImageDraw.Draw(world)
    f=F(38,True); txt='1 PROMPT = FOTO DE ESTUDIO'; tw=int(f.getlength(txt))
    rr(world,((W-tw)//2-34,196,(W+tw)//2+34,256),30,(36,40,60),(70,76,110),2)
    dr.text((W//2,227),txt,font=f,fill=YEL,anchor='mm')
    lab='Interfaz ilustrativa' if t<23.0 else 'Resultado: ejemplo generado con IA'
    dr.text((W//2,1196),lab,font=F(28),fill=(140,148,172),anchor='mm')
    draw_caps(world,t)
    return world
if __name__=='__main__':
    mode=sys.argv[1]
    OUT=os.environ.get('OUT','/workspace/out')
    if mode=='stills':
        for ts in sys.argv[2:]:
            frame(float(ts)).save(f"{OUT}/still_{ts}.png")
    elif mode=='sheet':
        ts=[float(x) for x in sys.argv[3:]]; fr=[frame(x).resize((540,960),Image.LANCZOS) for x in ts]
        sh=Image.new('RGB',(540*len(fr),960));
        for i,f_ in enumerate(fr): sh.paste(f_,(i*540,0))
        sh.save(sys.argv[2])
    else:
        n=int(DUR*FPS)
        cmd=['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-i','/workspace/v/mix.wav','-vf','scale=out_color_matrix=bt709:out_range=tv,format=yuv420p','-c:v','libx264','-preset','medium','-crf','18','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-c:a','aac','-b:a','192k','-t',str(DUR),'-movflags','+faststart',OUT+'/video1_selfie_estudio.mp4']
        pr=subprocess.Popen(cmd,stdin=subprocess.PIPE)
        for i in range(n): pr.stdin.write(frame(i/FPS).tobytes())
        pr.stdin.close(); pr.wait()
