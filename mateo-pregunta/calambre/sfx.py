import json,numpy as np,subprocess
from scipy.signal import butter,sosfilt,fftconvolve
from scipy.io import wavfile
SR=48000;J=json.load(open('words.json'));w=J['w'];T=J['T'];A=lambda i:w[i]['a'];C=json.load(open('cuts.json'));N=T*SR
R=np.random.default_rng(4);fx=np.zeros((N,2));mu=np.zeros((N,2))
bp=lambda x,a,b,o=2:sosfilt(butter(o,[a,b],'band',fs=SR,output='sos'),x);lp=lambda x,a:sosfilt(butter(2,a,'low',fs=SR,output='sos'),x);hp=lambda x,a:sosfilt(butter(2,a,'high',fs=SR,output='sos'),x)
tt=lambda d:np.arange(int(d*SR))/SR
def put(b,t,x,g=1,pan=0):
    i=int(t*SR)
    if i<0:x=x[-i:];i=0
    x=x[:N-i]*g;b[i:i+len(x),0]+=x*np.sqrt((1-pan)/2)*1.2;b[i:i+len(x),1]+=x*np.sqrt((1+pan)/2)*1.2
sw=lambda f:np.sin(2*np.pi*np.cumsum(f)/SR)
def bloop(f0,f1,d=.12):t=tt(d);return sw(f0*(f1/f0)**(t/d))*np.exp(-t*5/d)*np.minimum(1,t/.004)
def gulp():t=tt(.42);x=sw(260-170*np.clip(t/.2,0,1)+90*np.clip((t-.2)/.2,0,1))*np.exp(-((t-.12)/.09)**2);return x+.6*lp(R.normal(size=len(t)),500)*np.exp(-((t-.2)/.07)**2)+np.pad(bloop(180,420,.1),(int(.25*SR),len(t)-int(.25*SR)-int(.1*SR)))*.6
def whoosh(d=.5,a=300,b=2500):t=tt(d);x=R.normal(size=len(t));e=np.sin(np.pi*t/d)**2;return (bp(x,a,b)*e+.6*lp(x,a)*e)
def squish(d=.3):
    t=tt(d);x=bp(R.normal(size=len(t)),350,2200)*(.5+.5*np.sin(2*np.pi*(38+30*t/d)*t))*np.exp(-t*4/d)*np.minimum(1,t/.01);return x+.5*np.pad(bloop(420,150,min(.14,d)),(0,len(t)-int(min(.14,d)*SR)))
def pop(f=700):return bloop(f,f*2.1,.06)
def slap():t=tt(.25);return lp(R.normal(size=len(t)),1800)*np.exp(-t*28)*1.2+sw(150*np.exp(-t*9)+50)*np.exp(-t*16)
def splash():t=tt(.9);x=R.normal(size=len(t));y=bp(x,500,5000)*np.exp(-t*5)*np.minimum(1,t/.02)+lp(x,300)*np.exp(-t*9)*1.4;return y
def fizz(d):t=tt(d);x=np.zeros(len(t));
def fizz(d,dens=70):
    x=np.zeros(int(d*SR)+SR)
    for _ in range(int(d*dens)):
        i=int(R.random()*d*SR);b=bloop(R.uniform(500,2600),R.uniform(1400,4200),R.uniform(.012,.04))*R.uniform(.1,.6);x[i:i+len(b)]+=b
    x=x[:int(d*SR)];n=hp(R.normal(size=len(x)),4000)*.05;return (x+n)*np.minimum(1,np.arange(len(x))/2400)*np.minimum(1,np.arange(len(x))[::-1]/2400)
def rumble(d):t=tt(d);return lp(R.normal(size=len(t)),170)*2*(.6+.4*np.sin(2*np.pi*1.3*t))*np.minimum(1,t/.1)*np.minimum(1,(d-t)/.1)
def bell(f,d=.8):t=tt(d);return (np.sin(2*np.pi*f*t)+.4*np.sin(2*np.pi*f*2.01*t)*np.exp(-t*6)+.2*np.sin(2*np.pi*f*3.9*t)*np.exp(-t*12))*np.exp(-t*5)
def tick():t=tt(.03);return bp(R.normal(size=len(t)),1800,6000)*np.exp(-t*180)
def boom():t=tt(.7);return sw(95*np.exp(-t*5)+38)*np.exp(-t*5)
def crack():t=tt(.5);x=hp(R.normal(size=len(t)),900)*np.exp(-t*26);
def crack():
    x=np.zeros(int(.6*SR))
    for k in range(26):
        i=int(R.random()**2*.4*SR);b=hp(R.normal(size=900),1500)*np.exp(-np.arange(900)/120)*R.uniform(.3,1);x[i:i+900]+=b
    x[:int(.25*SR)]+=slap()[:int(.25*SR)];return x
P=lambda t,x,g=1,pan=0:put(fx,t,x/(np.abs(x).max()+1e-9),g,pan)
def creak(d=.6):t=tt(d);return np.sign(np.sin(2*np.pi*np.cumsum(55+40*np.sin(9*t)+30*t/d)/SR))*bp(R.normal(size=len(t)),500,2400)*np.sin(np.pi*t/d)
def rubber(d,a,b):t=tt(d);return sw(a+(b-a)*(t/d)**1.4+18*np.sin(2*np.pi*13*t))*np.minimum(1,t/.05)*np.minimum(1,(d-t)/.05)*(.6+.4*np.sin(2*np.pi*26*t))
def beat():a=boom();return a+np.pad(boom()*.7,(int(.2*SR),0))[:len(a)]
def tronido(s=1):
    t=tt(.22);x=hp(R.normal(size=len(t)),1200)*np.exp(-t*95)+sw(420*np.exp(-t*30)+120)*np.exp(-t*42)*.9;y=np.zeros(int(.3*SR));y[:len(t)]+=x;y[int(.022*SR):int(.022*SR)+len(t)]+=x*.55;return y*s
def grillo():
    t=tt(.5);return np.sin(2*np.pi*4300*t)*(np.sin(2*np.pi*26*t)>.1)*np.exp(-((t%.25)-.06)**2/.002)
def viento(d,a=300,b=2600):t=tt(d);x=R.normal(size=len(t));return (bp(x,a,b)*(.6+.4*np.sin(2*np.pi*3.1*t+1)*np.sin(2*np.pi*1.3*t))+.7*lp(x,220))*np.minimum(1,t/.05)*np.minimum(1,(d-t)/.05)
def chillido(d,f=900):t=tt(d);return np.sin(2*np.pi*np.cumsum(f+260*np.sin(2*np.pi*7*t)+500*t/d)/SR)*np.minimum(1,t/.03)*np.minimum(1,(d-t)/.05)*(.6+.4*np.sin(2*np.pi*31*t))
def boing():t=tt(.7);return np.sin(2*np.pi*np.cumsum(190+120*np.exp(-t*3)*np.sin(2*np.pi*11*t)+120*t)/SR)*np.exp(-t*4.5)
def vidrio():
    t=tt(.7);x=hp(R.normal(size=len(t)),3000)*np.exp(-t*22)
    for k in range(14):
        a=int(R.random()**1.6*.4*SR);b=bell(R.uniform(2200,6200),.25)*R.uniform(.15,.5);x[a:a+len(b)]+=b[:len(x)-a]
    return x
def inhala(d):t=tt(d);x=R.normal(size=len(t));u=t/d;return (bp(x,500,2600)*u**1.3+hp(x,3500)*.3*u**2)*np.minimum(1,(d-t)/.02)
def rasca(d):
    t=tt(d);return bp(R.normal(size=len(t)),1800,6500)*(np.sin(2*np.pi*11*t)**2)**1.5*np.minimum(1,t/.02)*np.minimum(1,(d-t)/.03)
def tela(d):t=tt(d);return bp(R.normal(size=len(t)),2500,8000)*(np.sin(2*np.pi*6*t)**8)
def glu(n,d):
    x=np.zeros(int(d*SR)+SR)
    for k in range(n):
        i=int(R.random()*d*SR);b=bloop(R.uniform(140,330),R.uniform(380,800),R.uniform(.07,.14))*R.uniform(.4,1);x[i:i+len(b)]+=b
    return x[:int(d*SR)]
def tripa_(d):
    t=tt(d);f=70+38*np.sin(2*np.pi*3.3*t)+22*np.sin(2*np.pi*7.1*t+1);return np.sin(2*np.pi*np.cumsum(f)/SR)*(.5+.5*np.sin(2*np.pi*11*t))*np.minimum(1,t/.04)*np.minimum(1,(d-t)/.08)
def silbido(f,d=.32):t=tt(d);return np.sin(2*np.pi*np.cumsum(f+60*np.sin(2*np.pi*3*t))/SR)*np.sin(np.pi*t/d)
def grillo(d):t=tt(d);return np.sin(2*np.pi*4300*t)*(np.sin(2*np.pi*28*t)>0)*((t*1.7)%1<.32)
def ronca(d=.55):
    t=tt(d);return (bp(R.normal(size=len(t)),120,620)*(.5+.5*np.sign(np.sin(2*np.pi*34*t)))+.6*np.sin(2*np.pi*78*t))*np.sin(np.pi*t/d)**1.4
def chispa(d=.09):t=tt(d);return hp(R.normal(size=len(t)),2600)*np.exp(-t*38)*(np.sin(2*np.pi*90*t)>0)
def apaga():t=tt(.42);return np.sin(2*np.pi*np.cumsum(620*np.exp(-t*5)+60)/SR)*np.exp(-t*5)
def hoja():t=tt(.2);return bp(R.normal(size=len(t)),1500,7000)*np.exp(-((t-.05)/.045)**2)
def pub_(d):t=tt(d);return bp(R.normal(size=len(t)),350,2400)*np.minimum(1,t/.12)*np.minimum(1,(d-t)/.15)*(.8+.2*np.sin(2*np.pi*5*t))
def pip(f=960,d=.12):t=tt(d);return np.sin(2*np.pi*f*t)*np.minimum(1,t/.004)*np.minimum(1,(d-t)/.01)
def cc(k):return A(k)-.07
def mar_(d):t=tt(d);x=R.normal(size=len(t));return (lp(x,900)*1.3+bp(x,900,3500)*.35)*(.55+.45*np.sin(2*np.pi*.33*t+1.2))*np.minimum(1,t/.05)*np.minimum(1,(d-t)/.06)
def chapo(d=.35,g=1.):t=tt(d);x=R.normal(size=len(t));return g*(bp(x,700,4200)*.9+lp(x,400)*1.2)*np.minimum(1,t/.008)*np.exp(-t*11)
def jala(d):t=tt(d);x=R.normal(size=len(t));return (bp(x,200,1400)*1.1+lp(x,160)*2.2)*(.4+.6*t/d)*np.minimum(1,t/.05)*np.minimum(1,(d-t)/.05)
def bajo(d):t=tt(d);return lp(R.normal(size=len(t)),240)*3*np.minimum(1,t/.08)*np.minimum(1,(d-t)/.1)
def brr(a,b,n,v=.2):
    for k in range(n):P(a+(b-a)*k/n,bloop(260+R.integers(0,300),620+R.integers(0,300),.07),v,.5*(-1)**k)
def brazadas(a,b,s=.285,v=.24):
    k=0
    while a+k*s<b-.08:P(a+k*s,chapo(.3),v,.45*(-1)**k);k+=1
def gaviota(t0,v=.07,p=.4):
    for k in range(3):P(t0+k*.2,sw(np.concatenate([np.linspace(1500,2100,int(.05*SR)),np.linspace(2100,1250,int(.10*SR))]))*np.hanning(int(.05*SR)+int(.10*SR)),v,p)
X_=lambda i:C[i]
def metal(f=180,d=.5,g=1.):t=tt(d);return g*sum(np.sin(2*np.pi*f*k*t)*np.exp(-t*(7+4*k))/k for k in(1,2.76,5.4,8.9))*np.minimum(1,t/.002)
def motor(d,a=180,b=210):t=tt(d);return (np.sign(sw(np.linspace(a,b,len(t))))*.3+bp(R.normal(size=len(t)),800,2500)*.25)*np.minimum(1,t/.02)*np.minimum(1,(d-t)/.03)
def cristal(d=1.2,n=60):
    x=np.zeros(int((d+.3)*SR))
    for k in range(n):
        i=int(abs(R.normal())*.35*d*SR);f=R.uniform(2400,7200);t=tt(.09);b=np.sin(2*np.pi*f*t)*np.exp(-t*R.uniform(30,70))*R.uniform(.2,1)
        if i+len(b)<len(x):x[i:i+len(b)]+=b
    z=slap();x[:len(z)]+=z*1.6;return x
def grito_m(d,f=420):
    # megafono del nervio: graznido corto, sin palabras
    t=tt(d);y=np.sign(np.sin(2*np.pi*f*t+2.5*np.sin(2*np.pi*31*t)));return bp(y,600,2600)*np.minimum(1,t/.01)*np.minimum(1,(d-t)/.03)
def crep(d,n):
    x=np.zeros(int(d*SR)+SR)
    for k in range(n):
        i=int(R.random()*d*SR);b=chispa(.06)*R.uniform(.4,1);x[i:i+len(b)]+=b
    return x[:int(d*SR)]
def moscaz(d):t=tt(d);return np.sign(np.sin(2*np.pi*(190+26*np.sin(2*np.pi*2.3*t))*t))*.4*np.minimum(1,t/.05)*np.minimum(1,(d-t)/.05)
def grillos(a,b):
    k=0
    while a+k*.62<b-.2:
        for m in range(3):P(a+k*.62+m*.055,pip(4200,.03),.022,.5*(-1)**k)
        k+=1
# L01
P(0,boom(),.5);P(0,slap(),.40);P(0,rubber(.4,300,820),.20)
P(X_(1),rubber(.14,300,900),.3);P(X_(1),boom(),.36);P(X_(2)+.05,pop(420),.2)
P(X_(3)+.15,crack(),.30);P(X_(3)+.22,crack(),.34);P(X_(3)+.25,boom(),.42);P(X_(3)+.3,crep(.5,14),.16)
# L02-L03
P(X_(4)+.1,rubber(.5,260,620),.22);P(X_(5)+.05,pip(190,.24),.22);P(X_(5)+.13,slap(),.48);P(X_(6)+.05,bloop(420,300,.18),.2)
P(X_(7),rubber(.36,420,1000),.26);P(X_(7)+.1,creak(.4),.20);P(X_(7)+.05,boom(),.4)
# L04
for k in range(3):P(X_(8)+.05+k*.27,bell(1100+180*k,.25),.10,.4*(-1)**k)
P(X_(9)+.04,pop(260),.3);P(X_(10)+.15,whoosh(.45,200,2600),.34);P(X_(11),boom(),.30)
P(X_(11)+.05,bajo(X_(13)-X_(11)),.14);P(X_(12)+.05,rubber(.5,220,780),.34);P(X_(12)+.45,creak(.35),.28);P(X_(12)+.55,slap(),.34)
# L05-L06
P(X_(13)+.05,pop(520),.2)
for k in range(3):P(X_(14)+k*.224,rubber(.14,380+60*k,300),.24)
P(X_(15),squish(),.28);P(X_(15)+.3,squish(),.26);P(X_(16)+.06,bloop(260,720,.16),.34,.5)
for k in range(3):P(X_(17)+.05+k*.22,grito_m(.13,430+40*k),.13,.3)
k=0
while X_(18)+k/2.9<X_(19)-.05:P(X_(18)+k/2.9,boom(),.5);P(X_(18)+k/2.9,rubber(.16,500,900),.2);k+=1
for k in range(2):P(X_(19)+k/2.9,grito_m(.2,520),.16);P(X_(19)+k/2.9,boom(),.4)
k=0
while X_(20)+k/3.1<X_(21)-.05:P(X_(20)+k/3.1,boom(),.42);P(X_(20)+k/3.1,grito_m(.14,500),.11,.5);k+=1
# L07-L08
P(X_(21)+.03,slap(),.26);P(X_(22)+.03,bell(523,1.),.14)
for k in range(4):P(X_(22)+.1+k*.36,tick(),.7,.2*(-1)**k)
P(0,lp(R.normal(size=int((T-.02)*SR)),420)*np.minimum(1,tt(T-.02)/.05),.045)  # aire de cuarto: sin huecos de silencio total
grillos(X_(22),X_(25));P(X_(23)+.1,sw(np.linspace(120,90,int(.6*SR)))*np.hanning(int(.6*SR)),.12)
P(X_(24)+.1,tela(.6) if 'tela' in globals() else hoja(),.4);P(X_(24)+.15,rubber(.5,420,260),.16)
P(X_(25),rubber(.5,520,300),.22);P(X_(26)+.2,rubber(.55,260,820),.30);P(X_(26)+.5,grito_m(.16,470),.12,.4);P(X_(26)+.72,grito_m(.16,500),.12,.4)
# L09-L10
P(X_(27)+.05,pop(460),.22)
for k,f in enumerate((523,659,784,1047)):P(X_(28)+.02+k*.07,bell(f,.6),.16)
P(X_(28),whoosh(.35),.26)
for k in range(3):P(X_(29)+.06+k*.14,pop(360+70*k),.26,-.5+.5*k)
P(X_(30)+.05,bloop(400,250,.2),.18)
k=0
while X_(31)+.06+k*.209<X_(32)+.9:P(X_(31)+.06+k*.209,squish(),.24,.25*(-1)**k);k+=1
for k in range(6):P(X_(32)+k/9,bloop(300+30*k,190,.10),.22,.5)
# L11-L13
P(X_(33)+.04,pop(330),.18);P(X_(34),moscaz(.62),.10);P(X_(34)+.58,tick(),.5)
n=X_(36)-X_(35)
for k in range(9):P(X_(35)+.04+(1-(1-k/9)**(1/2.2))*n*.9,tick(),.75,.2*(-1)**k)
P(X_(36)+.03,bell(262,1.1),.18);P(X_(36)+.2,creak(.5),.14);P(X_(37)+.03,boom(),.32);P(X_(37)+.03,pop(300),.28)
# L14-L15
P(X_(38)+.05,rubber(.45,300,620),.22);P(X_(38)+.1,whoosh(.4,300,2400),.2);P(X_(39)+.1,rubber(.45,360,760),.22);P(X_(39)+.5,bell(988,.5),.13)
P(X_(40)+.05,creak(.5),.14);P(X_(41)+.05,rubber(1.0,420,900),.12)
for k in range(4):P(X_(41)+.15+k*.26,pip(880+60*k,.05),.09)
P(X_(42)+.03,bloop(460,180,.3),.22)
# L16
P(X_(43),tela(.5) if 'tela' in globals() else whoosh(.4),.44);P(X_(43)+.1,whoosh(.35,300,2200),.24)
for k,f in enumerate((659,880,1175)):P(X_(43)+.15+k*.08,bell(f,.5),.12)
P(X_(44)+.02,whoosh(.5,260,3200),.42);P(X_(45)+.25,slap(),.34);P(X_(45)+.25,tela(.3) if 'tela' in globals() else hoja(),.3)
P(X_(46)+.1,rubber(.9,240,620),.26);P(X_(47),rubber(.7,480,820),.20);P(X_(47)+.1,creak(.6),.24);P(X_(47),boom(),.3)
# L17-L18
P(X_(48)+.03,boom(),.3);P(X_(49)+.05,creak(.5),.14)
P(X_(50),rubber(.5,700,420),.22);P(X_(50),bajo(X_(53)-X_(50)),.14);P(X_(51),rubber(.9,620,280),.24)
for k in range(8):P(X_(52)+.05+k*.105,pip(700+110*k,.07),.11,-.4+.1*k)
P(X_(53)+.05,grito_m(.16,420),.10);P(X_(53)+.18,sw(np.linspace(520,110,int(.4*SR)))*np.linspace(1,.1,int(.4*SR)),.26);P(X_(53)+.22,bell(784,.6),.15)
P(X_(54),rubber(.5,380,260),.18)
# L19-L20
P(X_(55)+.03,pop(420),.16)
for q_ in(X_(56)+.1,X_(56)+.62,X_(57)+.1,X_(57)+.5,X_(58)+.1,X_(58)+.42):P(q_,beat(),.42)
P(X_(57),creak(.5),.16);P(X_(57)+.1,sw(np.linspace(180,300,int((X_(59)-X_(57)-.15)*SR)))*np.linspace(.1,1,int((X_(59)-X_(57)-.15)*SR)),.10)
# AHORA
P(X_(59)+.05,rubber(.28,1000,140),.44);P(X_(59)+.08,boom(),.72);P(X_(59)+.08,pop(240),.5)
for k,f in enumerate((523,659,784,1047,1319)):P(X_(59)+.14+k*.06,bell(f,1.),.15,.4*(-1)**k)
P(X_(60),hp(viento(.9,700,4000),600),.34);P(X_(60)+.05,sw(np.linspace(420,120,int(.7*SR)))*np.linspace(1,.1,int(.7*SR)),.14)
P(X_(61)+.15,tela(.5) if 'tela' in globals() else hoja(),.3)
for k in range(3):P(X_(62)+.15+k*.3,pop(760+80*k),.12,.3*(-1)**k)
# L22
for k in range(3):P(X_(63)+.1+k*.5,bloop(150,90,.08),.3,.2*(-1)**k);P(X_(63)+.16+k*.5,creak(.2),.12)
for k in range(8):P(X_(64)+.03+k*.175,bloop(160,90,.06),.28,.25*(-1)**k)
P(X_(64),bp(R.normal(size=int(1.5*SR)),500,2600)*np.hanning(int(1.5*SR)),.10)
# L23
grillos(X_(65),X_(67));P(X_(65)+.1,bell(1047,.8),.10)
P(X_(66)+.0,boom(),.46);P(X_(66)+.385,boom(),.5);P(X_(66)+.385,rubber(.2,260,520),.22)
P(X_(67),sw(np.linspace(90,160,int(.7*SR)))*np.linspace(.1,1,int(.7*SR)),.18)
P(X_(68),boom(),.5);P(X_(68),rubber(.3,300,900),.28);P(X_(68)+.35,slap(),.3);P(X_(68)+.7,rubber(.28,420,1000),.24);P(X_(68)+.7,boom(),.4)
# musica: marimba y bajo juguetones, 125 bpm, en do
b=60/132;ch=[[60,64,67],[57,60,64],[62,65,69],[55,59,62]];mf=lambda m:440*2**((m-69)/12)
def mar(f):t=tt(.5);return (np.sin(2*np.pi*f*t)+.35*np.sin(2*np.pi*f*4*t)*np.exp(-t*22))*np.exp(-t*9)*np.minimum(1,t/.003)
def bas(f):t=tt(.42);return np.tanh(1.6*np.sin(2*np.pi*f*t))*np.exp(-t*5)*np.minimum(1,t/.005)
k=0;t=0
while t<T:
    c=ch[(k//8)%4];thin=C[22]<=t<C[25] or C[33]<=t<C[37] or C[55]<=t<C[57] or C[65]<=t<C[67];mute=C[57]<=t<C[59] or C[67]<=t<C[68]
    if mute:t+=b/2;k+=1;continue
    if k%2==0 and not(k%8==4 and thin):put(mu,t,bas(mf(c[0]-24+(7 if k%8==6 else 0))),.20)
    if k%8 in(0,3,5,6) and not thin:put(mu,t,mar(mf(c[[0,2,1,2,0,1,2,1][k%8]]+12)),.13,.35*(-1)**k)
    if k%4==2 and t>C[2]:put(mu,t,tick(),.07,.2)
    if k%8==0:put(mu,t,lp(boom(),200),.13)
    t+=b/2;k+=1
rev=R.normal(size=(int(.7*SR),2))*np.exp(-np.arange(int(.7*SR))/SR*7)[:,None];
inside=np.zeros(N);
for a_,b_ in((1,2),(7,8),(11,13),(15,19),(25,27),(50,53),(54,55),(57,58)):inside[int(C[a_]*SR):int(C[b_]*SR)]=1
for q in(0,1):
    wet=fftconvolve(fx[:,q]*inside,rev[:,q])[:N];fx[:,q]+=wet*.020
sr,v=wavfile.read('voz.wav');v=v.astype(float)/(32768 if v.dtype==np.int16 else 1);v=np.pad(v,(0,max(0,N-len(v))))[:N]
# reverb leve a Mateo dentro del cuerpo
who=np.zeros(N)
for q in w:
    if q['s']=='M' and False:who[int((q['a']-.05)*SR):int((q['b']+.1)*SR)]=1
wet=fftconvolve(v*who,rev[:,0])[:N];v=v+wet*.0065
e=np.sqrt(np.convolve(v**2,np.ones(4800)/4800,'same'));dk=1/(1+(e/.05)**1.2*.9);dk=np.convolve(dk,np.ones(3600)/3600,'same')
mu*=(.35+.65*dk)[:,None];fx*=(.45+.55*dk)[:,None]
bed=fx*.55+mu*.75
be=np.sqrt(np.convolve((bed**2).mean(1),np.ones(4800)/4800,'same'));lim=np.where(e>.02,np.minimum(1,e*.33/(be+1e-6)),1);from scipy.ndimage import minimum_filter1d
lim=np.convolve(minimum_filter1d(lim,2400),np.ones(2400)/2400,'same');bed*=lim[:,None];m=v[:,None]*np.array([1,1])+bed
wavfile.write('mix.wav',SR,(m/np.abs(m).max()*.95).astype(np.float32))
rm=lambda x:20*np.log10(np.sqrt((x**2).mean())+1e-9);on=e>.03
print('voz',rm(v[on]),'fx+mus en voz',rm(bed[on].mean(1)));n=SR//5
wr=[(i/5,rm(bed[i*n:(i+1)*n])-rm(v[i*n:(i+1)*n])) for i in range(T*5) if on[i*n:(i+1)*n].mean()>.8];print('peores',sorted(wr,key=lambda q:-q[1])[:6])
subprocess.run(['ffmpeg','-v','error','-y','-i','mix.wav','-af','loudnorm=I=-14:TP=-2:LRA=11,alimiter=limit=0.78:level=false:attack=2:release=40','-ar','48000','final.wav'])
