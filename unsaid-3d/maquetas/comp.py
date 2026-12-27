import numpy as np,cv2,json,ctypes,math,sys,subprocess,os
from PIL import Image,ImageDraw,ImageFont
from tl import SEG,words,TOT,CUT,STAMP_T,SEQ
cv2.setNumThreads(1)
W,H,FPS=1080,1920,30;L=ctypes.CDLL('./warp.so');fp=lambda a:a.ctypes.data_as(ctypes.POINTER(ctypes.c_float));up=lambda a:a.ctypes.data_as(ctypes.POINTER(ctypes.c_ubyte))
F=lambda n,s:ImageFont.truetype(f'f/{n}.ttf',s)
def sysf(name):return subprocess.check_output(['fc-match','-f','%{file}',name]).decode()
MB=sysf('Montserrat:weight=205');IN=sysf('Inter:weight=80');INB=sysf('Inter:weight=180')
def mont(s):
    f=ImageFont.truetype(MB,s)
    try:f.set_variation_by_axes([850])
    except Exception:pass
    return f
_n=list(CUT)+['Z'];_t=list(CUT.values())+[TOT];_v={'L':('s11','L','L2'),'R':('s11','R','R2'),'W':('s11','b','a')}
SH=[(*_v.get(n,(n,'a','b')),_t[i],_t[i+1]) for i,n in enumerate(_n[:-1])]
sm=lambda t:max(0,min(1,t))**2*(3-2*max(0,min(1,t)))
eo=lambda t:1-(1-max(0,min(1,t)))**3
C={}
def view(n,v,pre=''):
    k=(n,v,pre)
    if k not in C:
        if len(C)>5:C.pop(next(iter(C)))
        j=json.load(open(f'out/{n}_{v}.json'));C[k]=(cv2.imread(f'out/{n}{pre}_{v}.png')[:,:,:3].copy(),cv2.erode(np.load(f'out/{n}_{v}.npy'),np.ones((5,5),'u1')),np.array(j['M'],'f8'),j['lens']/36*H)
        if n=='s10' and pre=='L':
            A=C[k];c=proj([np.mean(json.load(open('out/s10_q.json'))['fl'],0)],A[2],A[3])[0].astype(int);x0,y0=c[0]-60,c[1]-90;g=A[0][y0:y0+150,x0:x0+120].max(2)>175;g=cv2.dilate(g.astype('u1'),np.ones((9,9),'u1'))>0;z=A[1][y0:y0+150,x0:x0+120];zz=-(np.linalg.inv(A[2])@np.r_[np.mean(json.load(open('out/s10_q.json'))['fl'],0),1])[2];z[g]=np.minimum(z[g],zz)
    return C[k]
def slerp(A,B,k):
    R=A.T@B;an=math.acos(max(-1,min(1,(np.trace(R)-1)/2)))
    if an<1e-6:return A
    ax=np.array([R[2,1]-R[1,2],R[0,2]-R[2,0],R[1,0]-R[0,1]])/(2*math.sin(an));return A@cv2.Rodrigues(ax*an*k)[0]
def camat(n,a,b,k):
    A,B=view(n,a),view(n,b);M=np.eye(4);M[:3,:3]=slerp(A[2][:3,:3],B[2][:3,:3],k);M[:3,3]=A[2][:3,3]*(1-k)+B[2][:3,3]*k;return M,A[3]*(1-k)+B[3]*k
acA=np.zeros((H,W,4),'f4');acB=acA.copy();zA=np.zeros((H,W),'f4');zB=zA.copy();hole=np.zeros((H,W),'u1');out=np.zeros((H,W,3),'u1')
def warp(n,a,b,k,pre=''):
    M,f=camat(n,a,b,k);Mi=np.linalg.inv(M)
    for v,ac,z in((a,acA,zA),(b,acB,zB)):
        V=view(n,v,pre);T=Mi@V[2];ac[:]=0;L.splat(up(V[0]),fp(V[1]),W,H,fp(T[:3,:3].astype('f4').copy()),fp(T[:3,3].astype('f4').copy()),ctypes.c_float(V[3]),ctypes.c_float(f),fp(ac),fp(z))
    for ac in(acA,acB):
        m=(cv2.blur(ac[...,3],(5,5))>.02).astype('u1');
        if m.min()==0:
            big=cv2.morphologyEx(m,cv2.MORPH_CLOSE,np.ones((41,41),'u1'));big=cv2.copyMakeBorder(big,2,2,2,2,cv2.BORDER_CONSTANT,value=1);fe=np.clip(cv2.distanceTransform(big,cv2.DIST_L2,3)[2:-2,2:-2]/130,.002,1)
        else:fe=None
        if ac is acA:fa=fe
        else:fb=fe
    ka=np.full((H,W),sm(k),'f4')
    if fa is not None or fb is not None:
        wa=(1-ka)*(1 if fa is None else fa);wb=ka*(1 if fb is None else fb);ka=(wb/np.maximum(wa+wb,1e-6)).astype('f4')
    L.mixv(fp(acA),fp(acB),fp(zA),fp(zB),fp(ka),W*H,up(out),up(hole));o=out.copy()
    if hole.any():
        m=(hole==0).astype('f4');s=o.astype('f4')
        for it in range(1,8):
            if m.min()>0:break
            q=2**it+1;mm=cv2.blur(m,(q,q));ss=cv2.blur(s*m[...,None],(q,q));g=(m==0)&(mm>1e-4);s[g]=ss[g]/mm[g][:,None];m[g]=1
        o=s.clip(0,255).astype('u1')
    b1=cv2.GaussianBlur(o,(0,0),1.0);o=cv2.addWeighted(o,1.35,b1,-.35,0);return o,M,f
def proj(q,M,f):
    p=(np.linalg.inv(M)@np.c_[np.array(q),np.ones(len(q))].T).T;return np.c_[p[:,0]/-p[:,2]*f+W/2,-p[:,1]/-p[:,2]*f+H/2].astype('f4')
def put(im,tex,q,mode='over',al=1,gain=1):  # tex BGRA u8, q 4 esquinas en px
    h,w=tex.shape[:2];x0,y0=np.floor(q.min(0)).astype(int)-2;x1,y1=np.ceil(q.max(0)).astype(int)+3;x0,y0=max(x0,0),max(y0,0);x1,y1=min(x1,W),min(y1,H)
    if x1<=x0 or y1<=y0:return
    r=max(1,w/max(np.linalg.norm(q[1]-q[0]),1))
    if r>1.4:tex=cv2.GaussianBlur(tex,(0,0),r*.38)
    P=cv2.getPerspectiveTransform(np.float32([[0,0],[w,0],[w,h],[0,h]]),q-np.float32([x0,y0]));t=cv2.warpPerspective(tex,P,(x1-x0,y1-y0),flags=cv2.INTER_LINEAR).astype('f4');a=t[...,3:]/255*al;R=im[y0:y1,x0:x1].astype('f4')
    c=t[...,:3]*gain
    if mode=='mul':res=R*(1-a)+R*(c/255)*a
    elif mode=='add':res=R+c*a
    else:res=R*(1-a)+c*a
    im[y0:y1,x0:x1]=res.clip(0,255).astype('u1')
bgra=lambda i:cv2.cvtColor(np.array(i.convert('RGBA')),cv2.COLOR_RGBA2BGRA)
sub=lambda q,x0,y0,x1,y1:np.float32([(1-v)*((1-u)*q[0]+u*q[1])+v*((1-u)*q[3]+u*q[2]) for u,v in((x0,y0),(x1,y0),(x1,y1),(x0,y1))])
def sub3(q,*b):q=np.array(q,'f8');return [(1-v)*((1-u)*q[0]+u*q[1])+v*((1-u)*q[3]+u*q[2]) for u,v in((b[0],b[1]),(b[2],b[1]),(b[2],b[3]),(b[0],b[3]))]
# ---- texturas
def stamp():
    im=Image.new('RGBA',(1100,330),(0,0,0,0));d=ImageDraw.Draw(im);c=(176,20,20,255);d.rounded_rectangle((14,14,1086,316),26,outline=c,width=17);d.rounded_rectangle((42,42,1058,288),16,outline=c,width=6);d.text((550,172),'NEVER SENT',font=F('special-elite',172),fill=c,anchor='mm')
    a=np.array(im);r=np.random.default_rng(4);n=cv2.resize(r.random((110,366)).astype('f4'),(1100,330),interpolation=cv2.INTER_CUBIC);a[...,3]=(a[...,3]*np.clip((n-.10)*5,.25,1)).astype('u1');return bgra(Image.fromarray(a))
STAMP=stamp()
def cal(t1,t2):
    im=Image.new('RGBA',(1340,800),(238,226,198,255));d=ImageDraw.Draw(im);d.rectangle((0,0,1340,190),fill=(160,40,32,255));d.text((670,108),t1,font=F('special-elite',120),fill=(250,240,220,255),anchor='mm');d.text((670,515),t2,font=mont(470),fill=(40,32,30,255),anchor='mm');return bgra(im)
CAL={}
def calt(k):
    if k not in CAL:CAL[k]=cal(*k)
    return CAL[k]
def flip(im,quadw,M,f,cur,nxt,p,sh):
    put(im,calt(nxt),proj(sub3(quadw,0,0,1,1),M,f),gain=sh)
    if p>=1:return
    c=calt(cur);n=calt(nxt);h2=400;put(im,c[h2:],proj(sub3(quadw,0,.5,1,1),M,f),gain=sh)
    q=np.array(quadw,'f8');nrm=np.cross(q[1]-q[0],q[3]-q[0]);nrm/=-np.linalg.norm(nrm);nrm=nrm if nrm[1]<0 else -nrm;mid0=(q[0]+q[3])/2;mid1=(q[1]+q[2])/2;upv=(q[0]-q[3])/2;l=np.linalg.norm(upv);a=math.pi*p;e=upv*math.cos(a)+nrm*l*math.sin(a)
    if p<.5:put(im,c[:h2],proj([mid0+e,mid1+e,mid1,mid0],M,f),gain=sh*(1-.55*p*2))
    else:put(im,n[h2:],proj([mid0,mid1,mid1+e,mid0+e],M,f),gain=sh*(.45+.55*(p-.5)*2))
def bub(d,xy,t,f,fill,tc,pad=26,right=False,wmax=560):
    ls=[];cur=''
    for w in t.split():
        if d.textlength((cur+' '+w).strip(),font=f)>wmax:ls.append(cur);cur=w
        else:cur=(cur+' '+w).strip()
    ls.append(cur);bw=max(d.textlength(x,font=f) for x in ls)+2*pad;lh=f.size*1.28;bh=lh*len(ls)+2*pad-8;x=xy[0]-bw if right else xy[0];d.rounded_rectangle((x,xy[1],x+bw,xy[1]+bh),38,fill=fill)
    for i,s in enumerate(ls):d.text((x+pad,xy[1]+pad-6+i*lh),s,font=f,fill=tc)
    return xy[1]+bh
def wrap(d,t,f,w):
    ls=[''];
    for x in t.split(' '):
        c=(ls[-1]+' '+x) if ls[-1] else x
        if d.textlength(c,font=f)>w and ls[-1]:ls.append(x)
        else:ls[-1]=c
    return ls
def chat(typed,cur,small=False):
    k=(typed,cur,small)
    if k not in CH:
        if len(CH)>8:CH.clear()
        CH[k]=chat_(*k)
    return CH[k]
CH={}
def chat_(typed,cur,small):
    w,h=740,1560;im=Image.new('RGBA',(w,h),(240,243,248,255));d=ImageDraw.Draw(im);f=ImageFont.truetype(IN,47);fb=ImageFont.truetype(INB,48);fs=ImageFont.truetype(IN,33)
    d.rectangle((0,0,w,190),fill=(255,255,255,255));d.line((0,190,w,190),fill=(214,219,228,255),width=3);d.ellipse((40,62,140,162),fill=(222,122,34,255));d.ellipse((66,80,114,128),fill=(232,184,146,255));d.pieslice((60,70,120,124),180,360,fill=(140,58,26,255));d.text((168,84),'Old friend',font=fb,fill=(28,32,42,255))
    d.text((w/2,250),'MARCH 2015',font=fs,fill=(120,128,142,255),anchor='mm');y=bub(d,(36,300),'Miss you! Call me when you can?',f,(255,255,255,255),(28,32,42,255));d.text((52,y+14),'Not answered',font=fs,fill=(186,62,52,255))
    if small:return bgra(im)
    ls=wrap(d,typed,f,500) if typed else [''];bh=max(110,len(ls)*60+50);y0=h-70-bh;d.rounded_rectangle((36,y0,w-36,h-70),50,fill=(255,255,255,255),outline=(190,198,212,255),width=4)
    if typed:
        for i,s in enumerate(ls):d.text((72,y0+22+i*60),s,font=f,fill=(28,32,42,255))
        cx=74+d.textlength(ls[-1],font=f);cy=y0+24+(len(ls)-1)*60
    else:d.text((84,y0+26),'Message',font=f,fill=(160,168,182,255));cx,cy=74,y0+26
    if cur:d.rectangle((cx,cy,cx+5,cy+54),fill=(30,110,220,255))
    d.ellipse((w-136,h-70-101,w-46,h-70-11),fill=(40,120,230,255) if typed else (196,204,216,255));X,Y=w-91,h-126;d.polygon([(X-18,Y+20),(X+24,Y),(X-18,Y-20),(X-10,Y)],fill=(255,255,255,255));return bgra(im)
MSG="Happy birthday! I know it's been so long and I"
def typing(phase,left):
    im=Image.new('RGBA',(300,220),(0,0,0,0));d=ImageDraw.Draw(im);c=(255,255,255,255);d.rounded_rectangle((10,10,290,150),64,fill=c);d.polygon([(110 if left else 190,140),(150,140),(120 if left else 180,205)],fill=c)
    for i in range(3):
        a=.5+.5*math.sin(phase*6-i*.9);r=15+4*a;g=int(170-90*a);x=85+i*65;d.ellipse((x-r,80-r-6*a,x+r,80+r-6*a),fill=(g,g,g+12,255))
    return bgra(im)
def think(t):
    im=Image.new('RGBA',(700,330),(0,0,0,0));d=ImageDraw.Draw(im);c=(255,252,244,245);d.rounded_rectangle((10,10,690,220),95,fill=c);d.ellipse((330,232,382,276),fill=c);d.ellipse((352,288,380,314),fill=c);d.text((350,120),t,font=F('reenie-beanie',116),fill=(38,48,92,255),anchor='mm');return bgra(im)
TH={'L':think("They're angry."),'R':think("You forgot me.")}
def hand():
    im=Image.new('L',(1200,1600),0);d=ImageDraw.Draw(im);d.text((235,395),'No reason.',font=F('reenie-beanie',205),fill=255);d.text((235,695),'I still think',font=F('reenie-beanie',205),fill=255);d.text((235,995),'of you.',font=F('reenie-beanie',205),fill=255);return np.array(im)
HAND=hand();ROW=[(380,680),(680,980),(980,1300)]
def rowext(i):
    y0,y1=ROW[i];x=np.where(HAND[y0:y1].max(0)>40)[0];return x[0],x[-1]
EXT=[rowext(i) for i in range(3)]
def handt(ps):
    m=np.zeros_like(HAND);xs=np.arange(1200)
    for (y0,y1),(a,b),p in zip(ROW,EXT,ps):
        if p<=0:continue
        e=a-20+(b-a+60)*p;g=np.clip((e-xs)/14,0,1);m[y0:y1]=(HAND[y0:y1]*g[None]).astype('u1')
    t=np.zeros((1600,1200,4),'u1');t[...,:3]=(92,46,36);t[...,3]=m;return t
def scrib(p):
    im=Image.new('RGBA',(560,240),(0,0,0,0));pts=[]
    for i in range(int(90*p)+1):
        u=i/90;k=u*4;s=int(min(k,3));v=k-s;x0,x1=(20,540) if s%2==0 else (540,20);pts.append((x0+(x1-x0)*v,70+34*s+14*math.sin(v*5+s)))
    if len(pts)>1:ImageDraw.Draw(im).line(pts,fill=(24,40,104,255),width=20,joint='curve')
    return bgra(im)
# ---- subtitulos
def groups():
    g=[];cur=[]
    for w in words:
        if cur and (cur[-1][3]!=w[3] or len(cur)>=4 or tmp.textlength(' '.join([x[0] for x in cur]+[w[0]]),font=SF)>850):g.append(cur);cur=[]
        cur.append(w)
    g.append(cur)
    # evita grupos huerfanos de una palabra corta
    i=1
    while i<len(g):
        if len(g[i])==1 and g[i][0][3]==g[i-1][0][3] and len(g[i-1])>2 and tmp.textlength(g[i-1][-1][0]+' '+g[i][0][0],font=SF)<850:g[i].insert(0,g[i-1].pop())
        i+=1
    return g
SF=mont(82);tmp=ImageDraw.Draw(Image.new('L',(4,4)));CC={};G=groups()
def capimg(gi,wi):
    if (gi,wi) in CC:return CC[gi,wi]
    g=G[gi];lines=[[]];mw=850
    for k,w in enumerate(g):
        t=' '.join(x[1] for x in lines[-1]+[(k,w[0])])
        if tmp.textlength(t,font=SF)>mw and lines[-1]:lines.append([])
        lines[-1].append((k,w[0]))
    im=Image.new('RGBA',(W,300),(0,0,0,0));sh=Image.new('L',(W,300),0);ds=ImageDraw.Draw(sh);d=ImageDraw.Draw(im);y=60 if len(lines)>1 else 105
    pos=[]
    for ln in lines:
        tw=tmp.textlength(' '.join(x[1] for x in ln),font=SF);x=W/2-tw/2
        for k,s in ln:pos.append((x,y,k,s));x+=tmp.textlength(s+' ',font=SF)
        y+=98
    for x,y,k,s in pos:ds.text((x,y+4),s,font=SF,fill=255,stroke_width=9)
    s0=cv2.GaussianBlur(np.array(sh),(0,0),5)
    for x,y,k,s in pos:d.text((x,y),s,font=SF,fill=(255,206,84,255) if k==wi else (255,255,255,255),stroke_width=5,stroke_fill=(24,14,10,255))
    a=np.array(im).astype('f4');aa=a[...,3:]/255;b=s0[...,None]/255*.75;al=aa+b*(1-aa);rgb=np.where(al>0,(a[...,:3]*aa+np.array([20,12,8])*b*(1-aa))/np.maximum(al,1e-4),0);r=np.dstack([rgb[...,::-1],al*255]).clip(0,255).astype('u1')
    if len(CC)>12:CC.clear()
    CC[gi,wi]=r;return r
CY=1312
def caption(im,t):
    for gi,g in enumerate(G):
        end=G[gi+1][0][1] if gi+1<len(G) else TOT
        end=min([end,g[-1][2]+.55]+[x for x in CUT.values() if x>g[-1][1]+.1][:1])
        if g[0][1]-.04<=t<end:
            wi=max([k for k,w in enumerate(g) if w[1]-.02<=t] or [0]);c=capimg(gi,wi);p=1 if gi==0 else eo((t-g[0][1]+.04)/.12);s=.9+.1*p;q=np.float32([[W/2-W/2*s,CY+150-150*s],[W/2+W/2*s,CY+150-150*s],[W/2+W/2*s,CY+150+150*s],[W/2-W/2*s,CY+150+150*s]])
            if s>.999:
                R=im[CY:CY+300].astype('f4');a=c[...,3:].astype('f4')/255;im[CY:CY+300]=(R*(1-a)+c[...,:3]*a).astype('u1')
            else:put(im,c,q,al=p)
            return
def tag():
    im=Image.new('RGBA',(640,96),(0,0,0,0));d=ImageDraw.Draw(im);d.rounded_rectangle((8,8,632,88),12,fill=(24,16,12,205),outline=(206,158,78,255),width=3);d.text((320,51),'DEPT. OF UNSAID THINGS',font=F('special-elite',41),fill=(246,232,200,255),anchor='mm');return bgra(im)
TAG=tag()
r_=np.random.default_rng(9);DU=r_.random((46,6))
def dust(im,t,col=(150,205,255),am=1):
    for a in DU:
        x=(a[0]*W+math.sin(t*.5+a[1]*9)*46+t*12*(a[2]-.5))%W;y=(a[3]*1150-t*(9+16*a[4]))%1150;r=1.5+3.5*a[5]*a[5]*1.6;v=am*(.18+.32*(.5+.5*math.sin(t*1.3+a[1]*20)))
        R=int(r*3)+2;x0,y0=int(x)-R,int(y)-R
        if x0<0 or y0<0 or x0+2*R+1>W or y0+2*R+1>H:continue
        yy,xx=np.mgrid[0:2*R+1,0:2*R+1];g=np.exp(-((xx-(x-x0))**2+(yy-(y-y0))**2)/(r*r*1.1))[...,None]*v;s=im[y0:y0+2*R+1,x0:x0+2*R+1];s[:]=(s+(np.array(col)-s*.0)*g).clip(0,255).astype('u1')
yy,xx=np.mgrid[0:H,0:W];VG=(1-.30*np.clip(np.sqrt(((xx-W/2)/(W*.78))**2+((yy-H*.44)/(H*.68))**2)-.42,0,1))
VG=np.repeat((VG*255).astype('u1')[...,None],3,2);GR=[(np.random.default_rng(i).normal(0,2.4,(H+64,W+64,1))).astype('i1') for i in range(3)]
still=lambda p:view_s(p)
VS={}
def view_s(p):
    if p not in VS:
        if len(VS)>6:VS.pop(next(iter(VS)))
        VS[p]=cv2.imread(f'out/{p}.png')[:,:,:3]
    return VS[p]
def zoom(im,s,cx,cy,dx=0,dy=0):
    return cv2.warpAffine(im,np.float32([[s,0,cx-s*cx+dx],[0,s,cy-s*cy+dy]]),(W,H),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REFLECT)
def region(n,k,bd,nf,p0,p1):
    base=cv2.addWeighted(view_s(p0),1-sm(k),view_s(p1),sm(k),0);f=k*(nf-1);i=int(f);x0,x1,y0,y1=bd
    A=view_s(f'{n}_f{i:03d}');fr=f-i
    if fr>.05 and i+1<nf and n=='s8':A=view_s(f'{n}_f{int(round(f)):03d}')
    h,w=A.shape[:2];m=np.ones((h,w),'f4');e=26
    for q in range(e):m[q,:]=np.minimum(m[q,:],q/e);m[-1-q,:]=np.minimum(m[-1-q,:],q/e);m[:,q]=np.minimum(m[:,q],q/e);m[:,-1-q]=np.minimum(m[:,-1-q],q/e)
    R=base[y0:y0+h,x0:x0+w];R[:]=(R*(1-m[...,None])+A*m[...,None]).astype('u1');return base
def pila(k):
    A=view_s('s9_0');B=view_s('s9_a');b=cv2.addWeighted(A,1-sm(k),B,sm(k),0);y1=1310;y0=300;n=int(62*k+.5);y=int(y1-(y1-y0)*n/62) if n<62 else 0
    m=np.zeros((H,W),'f4');m[y:1400,440:1000]=1;m=cv2.GaussianBlur(m,(0,0),2.2)[...,None];lo=np.zeros((H,W),'f4');lo[max(0,y-40):,380:1060]=1;return np.where(m>.999,B,(A*(1-m)+B*m)).astype('u1') if k<1 else B.copy()
Q={}
def quads(n):
    if n not in Q:Q[n]=json.load(open(f'out/{n}_q.json'))
    return Q[n]
STQ=lambda q,s=1.0:(lambda c,u,v:[c-u*s+v*s,c+u*s+v*s,c+u*s-v*s,c-u*s-v*s])(*stax(q))
def stax(q):
    q=np.array(q,'f8');ex=(q[1]-q[0]);ey=(q[0]-q[3]);c=q[0]+ex*.50-ey*.275;an=math.radians(5);ux=ex/np.linalg.norm(ex);uy=ey/np.linalg.norm(ey);d1=ux*math.cos(an)+uy*math.sin(an);d2=-ux*math.sin(an)+uy*math.cos(an);hw=np.linalg.norm(ex)*.235;return c,d1*hw,d2*hw*.30
NS=STAMP_T
KR={'s2':.22,'s3':.6,'s5':.5,'s7':.55,'s6':.7,'s10':.42,'s12':.6}
def frame(t):
    for n,a,b,t0,t1 in SH:
        if t0<=t<t1:break
    u=(t-t0)/(t1-t0);lt=t-t0
    if n=='s8':
        k=sm((lt-.05)/1.15);im=region('s8',min(1,k*36/33) if k*35<32 else 1,(150,930,560,1420),33,'s8_0','s8_a') if k*35<32 else view_s('s8_a').copy();z=1.0+.10*u;im=zoom(im,z,540,900);dust(im,t)
    elif n=='s9':
        k=max(0,min(1,(lt-.15)/5.4));k=k**1.25;im=pila(k);im=zoom(im,1.04+.05*(1-u),540,1000,math.sin(t*1.7)*2*k);dust(im,t,am=.8)
    else:
        k=u if n!='s11' else sm(u)*.6+u*.4
        k*=KR.get(n,1);im,M,f=warp(n,a,b,k)
        if n=='s1':
            p=(t-NS+.10)/.13;q=quads(n)['env']
            if p>0:
                s=1+.9*(1-min(p,1))**2;put(im,STAMP,proj(STQ(q,s),M,f),'mul',al=min(1,p*1.2)*.93)
                if 1<=p<4:a_=9*math.exp(-(p-1)*1.1);im=zoom(im,1.012,540,900,a_*math.sin(p*9),a_*math.cos(p*11))
            dust(im,t)
        if n=='s2':
            for i in range(7):
                a_=DU[i];x=(a_[0]*W+80*math.sin(lt*1.6+a_[1]*6)+lt*50);y=(a_[3]*900+lt*(130+80*a_[4]))-150;c,s=math.cos(lt*2+i),math.sin(lt*2+i);r=17+8*a_[5];sq=.45+.5*abs(math.sin(lt*3+i))
                cv2.fillPoly(im,[np.int32([[x+(c*px-s*py*sq)*r,y+(s*px+c*py*sq)*r] for px,py in((-1,0),(0,-.55),(1,0),(0,.55))]*1)*1],((20,96,206),(26,70,190),(30,120,214))[i%3],cv2.LINE_AA)
        if n=='s6':
            q=quads(n);seq=SEQ
            j=max([i for i,s in enumerate(seq) if s[0]<=t] or [0]);d=.115 if j<13 else .15
            if j==0:put(im,calt(seq[0][1]),proj(q['cal'],M,f),gain=.80)
            else:flip(im,q['cal'],M,f,seq[j-1][1],seq[j][1],min(1,(t-seq[j][0])/(d*.95 if j<len(seq)-1 else .3)),.80)
            put(im,chat('',False,True),proj(q['scr'],M,f),gain=.93);dust(im,t,am=.7)
        if n in('s7','s13'):dust(im,t)
        if n=='s10':
            tb=SEG['b2'][0]-.02;te=SEG['b3'][0]-.04;L0=len(MSG);nch=0
            if t>tb:nch=min(L0,int((t-tb)/1.35*L0))
            if t>te:nch=max(0,int(L0*(1-(t-te)/.85)))
            off=sm((t-te-.85)/.22);
            im=im.copy()
            if True:
                iL,_,_=warp(n,a,b,k,'L');fl=.93+.07*math.sin(t*17)*math.sin(t*7.3);im=cv2.addWeighted(iL,1-off,im,off,0) if off>0 else iL
                if off<.05:
                    c=proj([np.mean(quads(n)['fl'],0)],M,f)[0].astype(int);R=300;x0,y0=max(c[0]-R,0),max(c[1]-R,0);x1,y1=min(c[0]+R,W),min(c[1]+R,H);yy_,xx_=np.mgrid[y0:y1,x0:x1];g=np.exp(-((xx_-c[0])**2+(yy_-c[1])**2)/(2*105**2))[...,None]*(fl-.80)*1.5;S=im[y0:y1,x0:x1].astype('f4');im[y0:y1,x0:x1]=(S+np.array((40,115,215))*g).clip(0,255).astype('u1')
                elif t-te-.85<2:  # humo
                    c=proj([np.mean(quads(n)['fl'],0)],M,f)[0];st=t-te-.95;lay=np.zeros((520,300),'f4')
                    for i in range(34):
                        h=i/34*min(1,st*1.1)*430;x=150+math.sin(h*.022+st*2.4)*h*.09;cv2.circle(lay,(int(x*4),int((500-h)*4)),int((4+h*.05)*4),.30*(1-h/470)*max(0,1-st*.45),-1,cv2.LINE_AA,2) if 0 else cv2.circle(lay,(int(x),int(500-h)),int(4+h*.045),float(.34*(1-h/470)*max(0,1-st*.4)),-1,cv2.LINE_AA)
                    lay=cv2.GaussianBlur(lay,(0,0),5)[...,None];x0,y0=int(c[0]-150),int(c[1]-485);x1=min(W,x0+300);lay=lay[:,:x1-x0];S=im[y0:y0+520,x0:x1].astype('f4');im[y0:y0+520,x0:x1]=(S*(1-lay)+np.array((225,214,205))*lay).astype('u1')
            put(im,chat(MSG[:nch],(t*1.9%1<.55) or nch>0),proj(quads(n)['scr'],M,f),gain=.97)
        if n=='s11':
            im[1560:]=(im[1560:].astype('f4')*(1-.86*np.clip(np.arange(360)/170,0,1)**.8)[:,None,None]).astype('u1')
            for sg in(-1,1):
                if (a=='L' and sg>0) or (a=='R' and sg<0):continue
                rx,rz=.95,sg*-.42;Rz=np.array([[math.cos(rz),-math.sin(rz),0],[math.sin(rz),math.cos(rz),0],[0,0,1]]);Rx=np.array([[1,0,0],[0,math.cos(rx),-math.sin(rx)],[0,math.sin(rx),math.cos(rx)]]);o_=np.array((sg*1.32+sg*.08-sg*.17,.22,.76))
                pq=[o_+Rz@Rx@(np.array((x*.37,y*.78,.0375))*.23) for x,y in((-1,1),(1,1),(1,-1),(-1,-1))];put(im,chat('',False),proj(pq,M,f),gain=1.02)
            if a in'LR':
                sg=-1 if a=='L' else 1;p=eo((lt-.12)/.3);c=proj([(sg*1.24,.6,1.72)],M,f)[0];c[0]=540;c[1]=572;s=.86*p*(1+.02*math.sin(t*4));w,h=330*s,156*s
                if p>0:put(im,TH[a],np.float32([[c[0]-w,c[1]-h*2],[c[0]+w,c[1]-h*2],[c[0]+w,c[1]],[c[0]-w,c[1]]]),al=min(1,p*1.3))
            else:
                for sg in(-1,1):
                    ph=(lt+(0 if sg<0 else 1.35))%2.7;p=min(eo((ph-.25)/.25),1-eo((ph-1.75)/.2))
                    if p>.01:
                        c=proj([(sg*1.24,.6,1.66)],M,f)[0];w,h=78*p,57*p;put(im,typing(t,sg<0),np.float32([[c[0]-w,c[1]-h*2],[c[0]+w,c[1]-h*2],[c[0]+w,c[1]],[c[0]-w,c[1]]]))
        if n=='s12':
            r1,r2=SEG['r1'],SEG['r2'];ps=[(t-r1[0]+.05)/.75,(t-r2[0]+.05)/.62,(t-r2[0]-.57)/.42];ps=[max(0,min(1,x)) for x in ps]
            if ps[0]>0:put(im,handt(ps),proj(quads(n)['sheet'],M,f),'mul',al=.95)
            dust(im,t,am=.6)
        if n=='s13':
            t_=SEG['u1'][0]
            if t>t_-.05:
                p=eo((t-t_+.05)/.25);q=quads(n)['env'];im[:]=cv2.convertScaleAbs(im,alpha=1+.10*p,beta=2*p)
        if n=='s14':
            q=quads(n)['env'];sq=STQ(q);put(im,STAMP,proj(sq,M,f),'mul',al=.93);p=max(0,min(1,(t-SEG['s1'][0]-.02)/.62))
            if p>0:put(im,scrib(p),proj(sub3(sq,.045,.20,.555,.86),M,f),'mul',al=.96)
            dust(im,t)
    g_=cv2.cvtColor(cv2.cvtColor(im,cv2.COLOR_BGR2GRAY),cv2.COLOR_GRAY2BGR);im=cv2.addWeighted(im,1.20,g_,-.20,0)
    im=cv2.multiply(im,VG,scale=1/255);i=int(t*30);g=GR[i%3][(i*7)%64:(i*7)%64+H,(i*13)%64:(i*13)%64+W];im=np.clip(im.astype('i2')+g,0,255).astype('u1')
    x=220;R=im[176:272,x:x+640].astype('f4');al=TAG[...,3:].astype('f4')/255;im[176:272,x:x+640]=(R*(1-al)+TAG[...,:3]*al).astype('u1')
    caption(im,t);return im
if __name__=='__main__':
    if sys.argv[1]=='f':
        for x in sys.argv[2:]:cv2.imwrite(f'low/t{float(x):05.2f}.jpg',frame(float(x)),[1,92])
    else:
        i0,i1,o=int(sys.argv[2]),int(sys.argv[3]),sys.argv[4]
        p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s','1080x1920','-r','30','-i','-','-vf','scale=in_range=pc:out_range=tv:out_color_matrix=bt709,format=yuv420p','-c:v','libx264','-crf','16','-preset','medium','-g','60','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-threads','1',o+'.tmp.mp4'],stdin=subprocess.PIPE)
        for i in range(i0,i1):p.stdin.write(frame(i/30+1e-4).tobytes())
        p.stdin.close();assert p.wait()==0;os.rename(o+'.tmp.mp4',o);print('OK',o,flush=True)
