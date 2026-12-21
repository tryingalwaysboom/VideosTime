import math, os, sys, subprocess, random
from render import *
import render as R
rnd=random.Random(11)
PART=[(rnd.uniform(0,W),rnd.uniform(0,H+200),rnd.choice([5,8,12]),rnd.uniform(15,45),rnd.uniform(0,6.28),rnd.uniform(.12,.3)) for _ in range(38)]
def draw_parts(world,t):
    for x0,y0,r,sp,ph,al in PART:
        y=(y0-sp*t)%(H+200)-100; x=x0+25*math.sin(t*0.6+ph)
        circ(world,int(x),int(y),r,(255,255,255),al=al*(0.7+0.3*math.sin(t*2+ph)))
def ring(img,cx,cy,r,wd,col,al):
    r=int(r)
    if r<4 or al<=0.02: return
    s=int(2*(r+wd+3)); x0=int(cx-s/2); y0=int(cy-s/2)
    m=Image.new('L',(s*SS,s*SS),0); c=s*SS/2; q=(r+wd/2)*SS
    ImageDraw.Draw(m).ellipse((c-q,c-q,c+q,c+q),outline=255,width=int(wd*SS))
    img.paste(col,(x0,y0,x0+s,y0+s),am(m.resize((s,s),Image.BOX),al))
BURST=[(rnd.uniform(0,6.283),rnd.uniform(260,560),rnd.choice([5,7,9]),rnd.choice([YEL,ACC2,(255,255,255),ACC])) for _ in range(30)]
def burst(cd,t,t0,cx,cy):
    dt=t-t0
    if dt<0 or dt>1.0: return
    ring(cd,cx,cy,40+330*eo3(dt/0.8),6*(1-dt),(255,255,255),0.7*(1-ramp(dt,0.05,0.7)))
    ring(cd,cx,cy,20+240*eo3(dt/0.8),4,ACC2,0.7*(1-ramp(dt,0.1,0.8)))
    for an,sp,r,col in BURST:
        d=170+sp*dt*(1-0.45*dt)*0.8; circ(cd,int(cx+d*math.cos(an)),int(cy+d*math.sin(an)),r,col,al=1-ramp(dt,0.25,1.0))
def sparks(cd,t,a):
    x,y,w,h=PH; per=2*(w+h)
    for i in range(16):
        s=((t*0.42+i/16)%1.0)*per
        if s<w: px,py=x+s,y
        elif s<w+h: px,py=x+w,y+s-w
        elif s<2*w+h: px,py=x+w-(s-w-h),y+h
        else: px,py=x,y+h-(s-2*w-h)
        circ(cd,int(px),int(py),5 if i%2 else 3,ACC2 if i%3 else (255,255,255),al=0.9*a)
def selfie_rect2(t):
    cx=BIGR[0]+BIGR[2]/2+8*math.sin(t*0.9); cy=BIGR[1]+BIGR[3]/2
    sc=(0.88+0.12*eob(ramp(t,0,0.5)))*(1+0.09*ramp(t,0,7.3))
    big=(cx-BIGR[2]*sc/2,cy-BIGR[3]*sc/2,BIGR[2]*sc,BIGR[3]*sc)
    if t<7.3: return big
    if t<8.0: return lrect(big,THUMB,ease(ramp(t,7.3,8.0)))
    return THUMB
def draw_end2(cd,dr,t,a):
    if a<=0.01: return
    pimg(cd,selfie,40,104,110,147,16,a); pimg(cd,studio,196,104,110,147,16,a)
    poly(cd,[(160,168),(160,188),(184,178)],Lc(GRAY,a,CARD))
    dr.text((330,150),'Resultado',font=F(34,True),fill=Lc(WHITE,a,CARD),anchor='lm')
    dr.text((330,192),'ejemplo generado con IA',font=F(26),fill=Lc(GRAY,a,CARD),anchor='lm')
    pa=a*(1-ramp(t,29.9,30.2))
    if pa>0.01:
        dr.text((34,284),'PROMPT',font=F(22,True),fill=Lc(ACC2,pa,CARD),anchor='lm')
        rr(cd,(30,306,810,642),26,Lc(BOX,pa,CARD),Lc(OUTC,pa,CARD),2)
        li=int(((t-27.8)*2.4)%len(PL))
        if t>27.8: rr(cd,(48,326+li*46,792,326+li*46+44),9,Lc(YEL,0.2*pa,BOX))
        for i,l in enumerate(PL): dr.text((58,328+i*46),l,font=PF,fill=Lc(WHITE,pa,BOX))
        s=1+0.2*abs(math.sin((t-27.8)*4.2))*(1 if 27.8<t<29.9 else 0)
        bx,by=44,668; bw,bh=30*s,44*s
        poly(cd,[(bx,by-(bh-44)),(bx+bw,by-(bh-44)),(bx+bw,by+44),(bx+bw/2,by+44-bh*0.28),(bx,by+44)],Lc(YEL,pa,CARD))
        dr.text((96,by+24),'Guárdalo para copiar el prompt',font=F(28),fill=Lc(WHITE,pa,CARD),anchor='lm')
    ca=a*ramp(t,30.25,30.5)
    if ca>0.01:
        sc=max(0.01,eob(ramp(t,30.25,30.8))*(1+0.04*math.sin((t-30.8)*5)))
        cx,cy=420,385; bw,bh=320*sc,210*sc
        rr(cd,(cx-bw/2,cy-bh/2,cx+bw/2,cy+bh/2),int(56*sc),ACC)
        poly(cd,[(cx-70*sc,cy+bh/2-6),(cx-112*sc,cy+bh/2+52*sc),(cx-14*sc,cy+bh/2-6)],ACC)
        for i in range(3):
            dy=-16*max(0.0,math.sin((t-30.8)*7-i*0.9))
            circ(cd,int(cx-64*sc+i*64*sc),int(cy+dy*sc),max(2,int(15*sc)),(255,255,255))
        dr.text((420,610),'¿Qué foto pruebo?',font=F(58,True),fill=Lc(WHITE,ca,CARD),anchor='mm')
        dr.text((420,676),'Dímelo en los comentarios',font=F(32),fill=Lc(GRAY,ca,CARD),anchor='mm')
CF2={}
def caps2(img,t):
    dr=ImageDraw.Draw(img)
    for i,p in enumerate(CAPS):
        t0=p[0][1]-0.03; t1=p[-1][2]+0.28
        if i+1<len(CAPS): t1=min(t1,CAPS[i+1][0][1]-0.03)
        if not(t0<=t<t1): continue
        j=' '.join(x[0] for x in p); tw=CF.getlength(j); x=(W-tw)/2; y=1330+int(26*(1-eo3((t-t0)/0.14)))
        sp=CF.getlength(' ')
        for k,(w,a,b) in enumerate(p):
            nxt=p[k+1][1] if k+1<len(p) else b+0.28
            act=a<=t<nxt; ww=CF.getlength(w)
            if act:
                sz=84+int(9*(1-eo3((t-a)/0.12))); f=F(sz,True)
                dr.text((x+ww/2,y),w,font=f,fill=YEL,stroke_width=9,stroke_fill=(8,8,14),anchor='mm')
            else:
                dr.text((x,y),w,font=CF,fill=(255,255,255),stroke_width=9,stroke_fill=(8,8,14),anchor='lm')
            x+=ww+sp
        return
def punches(t):
    z=0.0
    for t0,a in [(5.1,0.025),(SEND_T,0.03),(23.0,0.045),(27.4,0.03)]:
        if t>=t0: z+=a*math.exp(-(t-t0)*7)
    return z
def cam(t):
    z=1.03+0.04*ease(ramp(t,8.8,10.5))*(1-ease(ramp(t,16.7,17.5)))+0.02*ease(ramp(t,25.5,27.4))*(1-ease(ramp(t,27.4,28.0)))+punches(t)+0.045*(1-eo3(ramp(t,0,0.9)))+0.012*math.sin(t*0.5)
    return z,math.radians(0.55)*math.sin(t*0.8)

def cover(im,zoom,cx,cy):
    # full-bleed crop of a 768x1024 image to 1080x1920 with zoom and focus (cx,cy in 0..1)
    base=1920/1024*zoom; vw=W/base; vh=H/base
    x0=min(max(cx*768-vw/2,0),768-vw); y0=min(max(cy*1024-vh/2,0),1024-vh)
    return im.resize((W,H),Image.BICUBIC,box=(x0,y0,x0+vw,y0+vh))
def slider_x(t):
    if t<2.2: return W+10
    if t<2.62: return int(W+10-(W+10)*eo3(ramp(t,2.2,2.62)))
    if t<3.3: return int(lerp(0,W*0.82,ease(ramp(t,2.62,3.3))))
    if t<4.0: return int(lerp(W*0.82,W*0.18,ease(ramp(t,3.3,4.0))))
    return int(lerp(W*0.18,W*0.5,ease(ramp(t,4.0,4.7))))
def hook_layer(t):
    zz=1.0+0.16*(1-eo3(ramp(t,0,0.45)))+0.07*ramp(t,0,5.1)
    sh=int(10*math.sin(t*38)*max(0,1-ramp(t,2.2,2.7))*(1 if t>2.2 else 0))
    A=cover(selfie,zz,0.5+0.01*math.sin(t*1.3),0.46)
    B=cover(studio,zz,0.5,0.42)
    sx=slider_x(t); img=A.copy()
    if sx<W: img.paste(B.crop((0,0,max(sx,1),H)),(0,0))
    dr=ImageDraw.Draw(img)
    if 2.1<t and sx<W:
        a=1.0
        dr.rectangle((sx-3,0,sx+3,H),fill=(255,255,255))
        circ(img,sx,980,44,(255,255,255)); poly(img,[(sx-22,980),(sx-8,966),(sx-8,994)],(30,30,40)); poly(img,[(sx+22,980),(sx+8,966),(sx+8,994)],(30,30,40))
    # vignette bottom for captions
    pill(img,dr,40,300,'ANTES',F(30,True),(0,0,0),WHITE,0.78*(1-ramp(t,2.1,2.3)) if sx>=300 else 0.78*ramp(sx,300,500) if False else (0.78 if sx>260 else 0.0),20,50) if False else None
    if sx>300: pill(img,dr,40,300,'ANTES' if sx>=W else 'DESPUÉS',F(30,True),(0,0,0),WHITE,0.8,20,50) if sx>=W else None
    pill(img,dr,40,300,'ANTES',F(30,True),(0,0,0),WHITE,0.8,20,50) if sx>200 and t<4.5 else None
    pill(img,dr,W-230,300,'DESPUÉS',F(30,True),YEL,(20,20,20),0.95,20,50) if sx<W-260 and t<4.5 else None
    return img
def frame(t):
    ox=int(60+40*math.sin(t*0.45)); oy=int(60+40*math.cos(t*0.33))
    world=BG.crop((ox,oy,ox+W,oy+H))
    draw_parts(world,t)
    fdx=int(4*math.sin(t*1.1)); fdy=int(7*math.sin(t*1.6))
    world.paste((0,0,0),(CX-90+fdx,CY-50+fdy,CX-90+fdx+CW+180,CY-50+fdy+CH+180),SHADOW)
    cd=CB.copy(); dr=ImageDraw.Draw(cd)
    comp_a=(0.35*ramp(t,5.2,5.8)+0.65*ramp(t,7.4,8.0))*(1-ramp(t,SEND_T,SEND_T+0.3))
    draw_composer(cd,dr,t,comp_a)
    sa=1-ramp(t,SEND_T,SEND_T+0.3)
    if sa>0.01:
        r=selfie_rect2(t); pimg(cd,selfie,r[0],r[1],r[2],r[3],28 if t<7.6 else 16,sa)
        if t<7.3:
            al=(1-ramp(t,6.9,7.3))*ramp(t,0.0,0.15); pill(cd,dr,int(r[0])+16,int(r[1])+16,'ANTES',F(24,True),(0,0,0),WHITE,0.7*al,16,42)
    ca_=ramp(t,17.5,17.95)*(1-ramp(t,23.15,23.55))
    draw_chat(cd,dr,t,ca_)
    if 17.9<t<23.0: sparks(cd,t,ca_)
    draw_result(cd,dr,t,1-ramp(t,27.4,27.8))
    burst(cd,t,23.0,227,560)
    draw_end2(cd,dr,t,ramp(t,27.5,28.0))
    world.paste(cd,(CX+fdx,CY+fdy),CARDM); world.paste((52,58,80),(CX+fdx,CY+fdy,CX+fdx+CW,CY+fdy+CH),RING)
    z,th=cam(t); fx=700+12*math.sin(t*0.5); fy=880+10*math.cos(t*0.4)
    c,s_=math.cos(th),math.sin(th)
    world=world.transform((W,H),Image.AFFINE,(c/z,-s_/z,fx-(fx*c-fy*s_)/z,s_/z,c/z,fy-(fx*s_+fy*c)/z),Image.BICUBIC)
    if t<5.1:
        world=Image.blend(world,hook_layer(t),1-ramp(t,4.7,5.1))
    dr=ImageDraw.Draw(world)
    f=F(38,True); txt='1 PROMPT = FOTO DE ESTUDIO'; tw=int(f.getlength(txt))
    rr(world,((W-tw)//2-34,176,(W+tw)//2+34,236),30,(36,40,60),(70,76,110),2)
    dr.text((W//2,207),txt,font=f,fill=YEL,anchor='mm')
    lab='' if t<5.0 else 'Interfaz ilustrativa' if t<23.0 else 'Resultado: ejemplo generado con IA'
    dr.text((W//2,1196),lab,font=F(28),fill=(140,148,172),anchor='mm')
    caps2(world,t)
    return world
if __name__=='__main__':
    mode=sys.argv[1]; OUT=os.environ.get('OUT','/workspace/out')
    if mode=='sheet':
        ts=[float(x) for x in sys.argv[3:]]; fr=[frame(x).resize((540,960),Image.LANCZOS) for x in ts]
        sh=Image.new('RGB',(540*len(fr),960))
        for i,f_ in enumerate(fr): sh.paste(f_,(i*540,0))
        sh.save(sys.argv[2])
    else:
        n=int(DUR*FPS)
        cmd=['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-i',os.environ.get('WORK','/tmp/w')+'/mix.wav','-vf','scale=out_color_matrix=bt709:out_range=tv,format=yuv420p','-c:v','libx264','-preset','medium','-crf','18','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-c:a','aac','-b:a','192k','-t',str(DUR),'-movflags','+faststart',OUT+'/video1_ia_v3.mp4']
        pr=subprocess.Popen(cmd,stdin=subprocess.PIPE)
        for i in range(n): pr.stdin.write(frame(i/FPS).tobytes())
        pr.stdin.close(); pr.wait()
