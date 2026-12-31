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
def cc(k):return A(k)-.07
def lluv(d):t=tt(d);x=R.normal(size=len(t));return (hp(x,2500)*.5+bp(x,500,1800)*.35)*np.minimum(1,t/.3)*np.minimum(1,(d-t)/.3)
def true(d=1.5,g=1.):
    # trueno: chasquido seco y rodada grave
    t=tt(d);x=R.normal(size=len(t));c=hp(x,1400)*np.exp(-t*26)*(1+.8*np.sign(np.sin(2*np.pi*73*t)));r=lp(x,170)*6*np.exp(-t*2.6)*(.6+.4*np.sin(2*np.pi*5.3*t+1)*np.sin(2*np.pi*2.1*t));return g*(.8*c+r)
def zumb(d,f=60):t=tt(d);return (np.sign(np.sin(2*np.pi*f*t))*.35+hp(R.normal(size=len(t)),2600)*.5*(np.sin(2*np.pi*f*t)>.2))*(.6+.4*np.sin(2*np.pi*13*t))*np.minimum(1,t/.02)*np.minimum(1,(d-t)/.04)
def crep(d,n):
    x=np.zeros(int(d*SR)+SR)
    for k in range(n):
        i=int(R.random()*d*SR);b=chispa(.06)*R.uniform(.4,1);x[i:i+len(b)]+=b
    return x[:int(d*SR)]
def llama(d):t=tt(d);x=R.normal(size=len(t));return (lp(x,500)*1.6+crep(d,int(d*26))[:len(t)]*.6)*np.minimum(1,t/.05)*np.minimum(1,(d-t)/.1)
def pip(f=960,d=.12):t=tt(d);return np.sin(2*np.pi*f*t)*np.minimum(1,t/.004)*np.minimum(1,(d-t)/.01)
def pasos(a,b,s=.105,v=.26):
    k=0
    while a+k*s<b-.05:P(a+k*s,bloop(150,90,.06),v,.25*(-1)**k);P(a+k*s,hoja()[:int(.09*SR)],v*.35,.25*(-1)**k);k+=1
# lluvia solo en los planos de afuera
for a,b in((0,cc(5)+.04),(cc(7),cc(64)),(cc(74),cc(81)),(cc(100),cc(104)),(cc(120),cc(165)),(cc(167),cc(174))):P(a,lluv(b-a),.05)
# L01 electricidad en el pelo
P(0,true(1.1),.62);P(0,crep(cc(5),34),.26);P(0,zumb(cc(5),52),.05)
P(cc(2),rubber(cc(5)-cc(2),420,980),.10)
for k in range(5):P(cc(2)+k*.12,pop(620+90*k),.16,.5*(-1)**k)
n=cc(7)-cc(5);P(cc(5)-.06,whoosh(.4,300,4200),.45);P(cc(5),zumb(n,70),.20);P(cc(5),crep(n,22),.26)
# L02
P(cc(7)+.02,true(1.0),.70);P(cc(7),boom(),.45);P(cc(9)-.10,whoosh(.35),.24);P(cc(9)+.05,crep(.8,12),.14)
for k in range(4):P(cc(9)+.12+k*.2,pip(1250,.06),.11)
P(cc(14),boom(),.32);P(cc(14),pop(380),.24)
# L04 cargas y globo
for k in range(8):P(cc(16)+k*.05,pop(420+40*k),.17,-.6+.17*k)
P(cc(16)+.4,rubber(.5,240,520),.10)
k=0
while cc(20)+.09+k*.185<cc(24)-.08:P(cc(20)+.09+k*.185,rubber(.13,700+120*(k%2),900),.15,.3*(-1)**k);k+=1
P(cc(20)+.7,crep(.45,12),.18)
P(cc(24)+.02,slap(),.55);P(cc(24)+.04,bell(311,.8),.17)
# L05 corre al arbol
pasos(cc(28),cc(31));P(cc(31)+.05,hoja(),.22);P(cc(31)+.12,bloop(420,640,.12),.14)
# L06
P(cc(33)+.02,pip(210,.22),.22);P(cc(33)+.12,slap(),.52)
P(cc(35),sw(np.linspace(900,220,int(.5*SR)))*np.linspace(.2,1,int(.5*SR)),.12)
P(cc(38)+.10,true(1.6),1.0);P(cc(38)+.10,boom(),.7);P(cc(38)+.2,llama(cc(43)-cc(38)-.25),.13)
P(cc(40)+.02,zumb(.9,90),.26);P(cc(40),crep(1.2,26),.26);P(cc(40)+.32,whoosh(.4),.28,.5)
# L07
P(cc(43)+.15,sw(np.linspace(620,200,int(.6*SR)))*np.linspace(1,.4,int(.6*SR)),.10);P(cc(43)+.75,boom(),.55);P(cc(43)+.75,slap(),.42)
P(cc(46)+.05,bell(784,.4),.10)
# L08
for k in range(4):P(cc(48)+.10+k*.16,bloop(210-18*k,120,.10),.26)
P(cc(49)+.02,true(1.2),.70);P(cc(49)+.1,zumb(cc(56)-cc(49)-.25,48),.20);P(cc(49)+.1,crep(cc(56)-cc(49)-.2,30),.22)
P(cc(52)+.42*(cc(56)-cc(52)),bloop(240,900,.22),.32);P(cc(52)+.42*(cc(56)-cc(52)),whoosh(.35),.22)
P(cc(56),sw(np.linspace(90,150,int(.9*SR)))*np.linspace(.2,1,int(.9*SR)),.20)
# L10 le cae
P(cc(60),true(1.8),1.0);P(cc(60),boom(),.75);P(cc(60)+.05,zumb(cc(68)-cc(60)-.1,62),.22);P(cc(60)+.05,crep(cc(68)-cc(60),44),.24)
n=cc(72)-cc(68);P(cc(68),fizz(n,60),.22);P(cc(68)+.1,sw(np.linspace(500,1500,int((n-.12)*SR)))*np.linspace(0,1,int((n-.12)*SR)),.07);P(cc(68)+.03,bloop(300,520,.14),.24)
for k in range(8):P(cc(72)+.08+k*.045,pop(520+R.integers(0,400)),.22,.6*(-1)**k)
P(cc(72)+.1,hp(viento(.6,2500,9000),1800),.30)
P(cc(74)+.12,pop(240),.55);P(cc(74)+.12,whoosh(.7,300,4200),.44,-.3);P(cc(74)+.12,hp(viento(.9,2000,8000),1500),.22)
P(cc(78)+.05,whoosh(.8,260,2200),.26,-.6);P(cc(80),llama(cc(81)-cc(80)),.20);P(cc(80)+.02,bloop(420,130,.35),.22)
# L12 por dentro
n=cc(86)-cc(81);P(cc(81),viento(n,120,1300),.36);P(cc(81),zumb(n,74),.13);P(cc(81),crep(n,20),.18)
per=1/(1.9*1.15);t0=cc(86);k=int(np.ceil(t0/per))
while k*per+.06<cc(90)+.34:P(k*per+.04,beat(),.55);k+=1
P(cc(86)+.4,sw(np.linspace(140,420,int(.65*SR)))*np.linspace(.1,1,int(.65*SR)),.14)
P(cc(90)+.36,true(.9),.85);P(cc(90)+.36,boom(),.8)
P(cc(90)+.62,pip(880,cc(95)-cc(90)-.66),.085)
# L14 vuelve el latido
for k in range(10):P(cc(95)+k*.055,pop(480+55*k),.17,-.6+.13*k)
k=0
while cc(95)+.25+k*.42<cc(100)-.05:P(cc(95)+.25+k*.42,pip(1180,.07),.12);k+=1
for k in range(3):
    if cc(99)+.05+k*.4<cc(100):P(cc(99)+.05+k*.4,beat(),.48)
P(cc(99),bell(1047,.6),.15);P(cc(99)+.09,bell(1319,.6),.15)
# helecho
P(cc(100)+.1,bloop(300,520,.14),.16);n=cc(109)-cc(104);P(cc(104)+.05,crep(n-.1,40),.12)
for k,f in enumerate((523,587,659,784,880,1047)):P(cc(104)+.08+k*.18,bell(f,.4),.13,.5*(-1)**k)
P(cc(109)+.04,pop(320),.38);P(cc(109)+.06,hoja(),.26);P(cc(111),bell(1175,.7),.13);P(cc(111)-.1,whoosh(.28),.15)
n=cc(120)-cc(114)
for k in(1,2,3):P(cc(114)+n*k/4,hoja(),.34);P(cc(114)+n*k/4,tick(),.20)
# L17 dos veces
P(A(125),true(.9),.75,-.6);P(A(125)+.28,true(1.0),.80,.6)
P(cc(127)+.05,silbido(1175,.2),.08);P(cc(127)+.27,silbido(1397,.26),.08)
# L18 siete golpes, el mismo ritmo que en pantalla
for k in range(7):P(cc(130)+k*.19,true(.5 if k<6 else 1.4,1),.62+.05*k,.5*(-1)**k);P(cc(130)+k*.19,boom(),.40);P(cc(130)+k*.19,bell(392*2**(k*2/12),.25),.16)
P(A(131)-.05,llama(cc(136)-A(131)),.24);P(A(131)-.05,whoosh(.4,200,1800),.32)
# L19-L20
P(cc(136),true(1.1),.62,.4)
P(cc(141)+.02,pop(300),.32);P(cc(141)+.05,bell(784,.5),.15);P(cc(141)+.45,true(.9),.34,.5)
n=.45;t=tt(n);P(cc(144),(np.sign(sw(np.linspace(150,85,int(n*SR))))*.3+lp(R.normal(size=int(n*SR)),500))*np.minimum(1,(n-t)/.05),.26,.4);P(cc(144)+.42,rubber(.18,900,600),.14)
P(cc(148)+.05,sw(np.linspace(210,290,int(.65*SR)))*np.minimum(1,(.65-tt(.65))/.04),.11);P(cc(148)+.76,boom(),.30);P(cc(148)+.76,slap(),.26)
# L21-22
P(cc(152)+.03,bloop(180,330,.16),.26);P(cc(155)+.02,pip(210,.24),.22);P(cc(155)+.10,slap(),.52)
P(cc(156)+.05,bell(1568,.8),.18);P(cc(156)+.14,bell(2093,.8),.13)
P(cc(159),sw(np.linspace(900,240,int(.32*SR)))*np.linspace(.2,1,int(.32*SR)),.12)
P(cc(159)+.32,true(1.6),1.0);P(cc(159)+.32,boom(),.7);P(cc(159)+.32,zumb(cc(164)-cc(159)-.35,66),.18);P(cc(159)+.32,crep(cc(164)-cc(159)-.3,24),.22)
P(cc(164)+.1,bloop(300,140,.3),.26);P(cc(164)+.3,hp(viento(.6,2000,7000),1500),.12)
# L23-L25
for k,f in enumerate((784,988,1175)):P(cc(165)+.04+k*.08,bell(f,.4),.14)
P(cc(167)+.2,crep(1.0,16),.18);P(cc(167)+.25,rubber(.7,380,820),.09);pasos(cc(171),cc(174))
P(cc(174)+.35,crep(T-cc(174)-.38,34),.20);n=T-cc(174)-.1;P(cc(174)+.05,sw(np.linspace(110,210,int(n*SR)))*np.linspace(.1,1,int(n*SR)),.15)
P(cc(175)+.55,pop(260),.36);P(cc(175)+.55,boom(),.42);P(cc(175)+.60,bell(311,1.),.17)
# musica: marimba y bajo juguetones, 125 bpm, en do
b=60/134;ch=[[57,60,64],[57,60,65],[55,59,62],[52,56,59]];mf=lambda m:440*2**((m-69)/12)
def mar(f):t=tt(.5);return (np.sin(2*np.pi*f*t)+.35*np.sin(2*np.pi*f*4*t)*np.exp(-t*22))*np.exp(-t*9)*np.minimum(1,t/.003)
def bas(f):t=tt(.42);return np.tanh(1.6*np.sin(2*np.pi*f*t))*np.exp(-t*5)*np.minimum(1,t/.005)
k=0;t=0
while t<T:
    c=ch[(k//8)%4];thin=cc(91)<=t<cc(95) or cc(127)<=t<cc(130);mute=cc(90)+.30<=t<cc(95) or cc(130)-.05<=t<A(131)-.1
    if mute:t+=b/2;k+=1;continue
    if k%2==0 and not(k%8==4 and thin):put(mu,t,bas(mf(c[0]-24+(7 if k%8==6 else 0))),.20)
    if k%8 in(0,3,5,6) and not thin:put(mu,t,mar(mf(c[[0,2,1,2,0,1,2,1][k%8]]+12)),.13,.35*(-1)**k)
    if k%4==2 and t>C[2]:put(mu,t,tick(),.07,.2)
    if k%8==0:put(mu,t,lp(boom(),200),.13)
    t+=b/2;k+=1
rev=R.normal(size=(int(.7*SR),2))*np.exp(-np.arange(int(.7*SR))/SR*7)[:,None];
inside=np.zeros(N);
for a_,b_ in((2,3),(28,31)):inside[int(C[a_]*SR):int(C[b_]*SR)]=1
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
