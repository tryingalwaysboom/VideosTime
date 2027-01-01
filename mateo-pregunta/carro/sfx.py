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
T3=A(141)+.05;PASO=T3/57
# reloj: un tic por segundo del contador de pantalla
for n in range(1,58):
    f=1500 if n<40 else 1900;P(n*PASO,pip(f,.035),(.07 if n<40 else .13) if n!=57 else .0)
    if n>=47 and n<57:P(n*PASO,beat(),.26)
for a,b in((0,26),(27,56)):P(X_(a),mar_(X_(b)-X_(a)),.06)
# L01-L03
P(0,metal(150,.5),.30);P(0,chapo(.5),.34)
for k in(0,1,2):P(.08+k*.17,metal(210,.2),.20)
P(X_(1),whoosh(.4,160,1200),.26);P(X_(1)+.1,bloop(200,90,.3),.26)
for k in range(4):P(X_(2)+.06+k*.24,tick(),.5,-.4);P(X_(2)+.07+k*.24,metal(240,.15),.13,-.4)
P(X_(3)+.02,bell(392,.9),.24);P(X_(3)+.02,boom(),.3);P(X_(4)+.02,pop(330),.28)
# L04 el agua es un caballo
P(X_(5),bajo(X_(6)-X_(5)),.18);P(X_(5)+.1,creak(.6),.12);P(X_(6)+.05,whoosh(.35,200,1600),.32,.5)
for k in range(4):P(X_(6)+.05+k*.11,bloop(170,80,.07),.34,.4-.1*k)
P(X_(6)+.28,metal(95,.6),.34);P(X_(6)+.28,boom(),.4)
for k in range(3):P(X_(7)+.06+k*.25,creak(.22),.16);P(X_(7)+.1+k*.25,metal(110,.25),.14)
# L05 patadas
P(X_(8)+.1,rubber(.3,260,420),.10)
k=0
while X_(9)+k*.30+.105<X_(10)-.03:P(X_(9)+k*.30+.105,metal(120+14*k,.35),.46);P(X_(9)+k*.30+.105,slap(),.42);k+=1
# L06
for k in range(3):P(X_(10)+.08+k*.27,creak(.24),.18,.3)
P(X_(11)+.05,crack(),.14);P(X_(11)+.05,metal(520,.4),.24);P(X_(11)+.12,bloop(420,640,.12),.16)
P(X_(12)+.03,bell(311,.6),.18)
for k in range(11):P(X_(12)+.1+k*.062,pip(1700-50*k,.03),.13)
# L07-L08
for k in range(2):P(X_(13)+.05+k*.42,pip(440,.26),.07,.4)
P(X_(14)+.05,pop(420),.2);P(X_(15)+.06,pip(190,.24),.24);P(X_(15)+.12,slap(),.52)
for k in range(5):P(X_(16)+k*.34,pip(700 if k%2 else 930,.30),.035,.6)
P(X_(16)+.47,bloop(300,130,.3),.24)
# L09-L10
P(X_(17),chapo(.7),.46);P(X_(17)+.2,jala(1.3),.24)
for k in range(6):P(X_(17)+.3+k*.2,bell(2100+R.integers(0,900),.2),.06,.5*(-1)**k)
for k in range(5):P(X_(18)+.05+k*.31,inhala(.2),.24)
P(X_(19),bell(1760,1.),.10)
for a,b,rr in((19,20,2.6),(20,21,2.9)):
    k=0
    while X_(a)+k/rr<X_(b)-.12:P(X_(a)+k/rr,inhala(.20),.36);P(X_(a)+k/rr,beat(),.30);k+=1
P(X_(21)+.15,pub_(.9),.16);P(X_(22),viento(X_(23)-X_(22),250,1400),.24);P(X_(22)+.25,beat(),.3)
# L11-L12
for k,t0 in enumerate((.42,.52,.62)):P(X_(23)+t0-.1,pop(480+110*k),.20,.3)
for k,f in enumerate((392,523,659,784)):P(X_(24)+.04+k*.07,bell(f,.5),.14)
P(X_(25),sw(np.linspace(300,55,int(.85*SR))),.20);P(X_(25),bajo(.9),.3);brr(X_(25),X_(26),9,.2)
P(X_(26)+.02,bajo(X_(27)-X_(26)-.05),.24)
for q_ in(.15,.72,1.22):P(X_(26)+q_,beat(),.44)
P(X_(26)+.45,bloop(240,720,.3),.3)
P(X_(27)+.03,chapo(.4),.32);P(X_(27)+.2,bloop(260,520,.2),.16);P(X_(28)+.04,pop(340),.2)
# L14
t1=A(89)+.12;P(t1,tick(),.9);P(t1,metal(620,.2),.34);P(t1+.03,tela(.3),.3);P(t1,slap(),.24)
P(X_(30)+.28,tick(),.8);P(X_(30)+.30,motor(X_(31)-X_(30)-.3),.14);P(X_(31),motor(1.15,185,215),.17);P(X_(31)+.05,bell(784,.5),.12)
# L15-L16
P(X_(32)+.04,pop(330),.22);P(X_(33),jala(X_(34)-X_(33)),.52);P(X_(33),chapo(.6),.44)
for k,f in enumerate((659,880)):P(X_(34)+.05+k*.1,bell(f,.5),.15)
P(X_(34)+.1,whoosh(.5,300,2600),.24);P(X_(35)+.05,boom(),.28)
# L17
P(X_(36),motor(.35,185,120),.18);P(X_(36)+.34,metal(140,.3),.34)
for k in range(2):P(X_(36)+.05+k*.45,pip(620,.2),.08)
k=0
while X_(37)+k*.196<X_(38)-.05:P(X_(37)+k*.196,tick(),.7);P(X_(37)+k*.196+.02,motor(.09,150,110),.14);k+=1
# L18
P(X_(38)+.04,whoosh(.3,400,3200),.3);P(X_(38)+.12,bell(988,.5),.16);P(X_(39)+.06,pip(1320,.07),.12);P(X_(39)+.22,pip(1320,.07),.12)
for t_ in(X_(40)+.48,A(116)+.06-.07+.0):P(t_,crack(),.30);P(t_,metal(330,.3),.34);P(t_,boom(),.42)
P(X_(41)+.37,pip(190,.24),.22);P(X_(41)+.42,slap(),.44)
P(X_(42)+.10,whoosh(.26,300,2600),.34);P(X_(42)+.34,cristal(1.0,80),.50);P(X_(42)+.34,boom(),.62)
P(X_(43),jala(X_(44)-X_(43)+.2),.60);P(X_(43),chapo(.8),.5)
# L19-L20
P(X_(44),jala(X_(46)-X_(44)),.20);P(X_(44)+.1,rubber(.2,300,240),.14);P(X_(45)+.03,boom(),.36)
P(X_(46)+.1,rubber(.5,220,620),.20);P(X_(47),whoosh(.5,260,2400),.34);P(X_(47)+.58,chapo(.9),.62);P(X_(47)+.58,bloop(260,90,.3),.3)
# L21 y silencio
P(X_(48)+.1,bloop(200,90,.3),.2);P(X_(50),bajo(X_(51)-X_(50)),.34);brr(X_(50),X_(51),8,.24);P(X_(50),sw(np.linspace(150,60,int(.65*SR))),.16)
P(X_(51)+.02,bell(196,1.),.26);P(X_(52),sw(np.linspace(80,130,int(.7*SR)))*np.linspace(.1,1,int(.7*SR)),.16)
# L22
P(X_(53),sw(np.linspace(200,900,int(.14*SR))),.2);P(X_(53)+.10,splash(),.60);P(X_(53)+.10,chapo(.8),.46);P(X_(53)+.12,boom(),.4)
for k,f in enumerate((523,659,784,1047)):P(X_(54)+.04+k*.08,bell(f,.6),.15,.3*(-1)**k)
P(T3,bell(1319,1.2),.26);P(T3,slap(),.36)
# L23
P(X_(56)+.05,silbido(700,.3),.05);P(X_(57)+.12,pop(300),.28);P(X_(57)+.14,bloop(190,120,.4),.2);P(X_(58)+.05,boom(),.4);P(X_(58)+.08,bell(311,.8),.18)
n=T-X_(59);P(X_(58)+.25,creak(.35),.18);P(X_(59),rumble(n),.34);P(X_(59),sw(np.linspace(190,720,int((n-.02)*SR)))*np.linspace(.2,1,int((n-.02)*SR)),.10);P(X_(59)+.1,whoosh(n-.12,200,3000),.34)
# musica: marimba y bajo juguetones, 125 bpm, en do
b=60/138;ch=[[57,60,64],[53,57,60],[50,53,57],[52,56,59]];mf=lambda m:440*2**((m-69)/12)
def mar(f):t=tt(.5);return (np.sin(2*np.pi*f*t)+.35*np.sin(2*np.pi*f*4*t)*np.exp(-t*22))*np.exp(-t*9)*np.minimum(1,t/.003)
def bas(f):t=tt(.42);return np.tanh(1.6*np.sin(2*np.pi*f*t))*np.exp(-t*5)*np.minimum(1,t/.005)
k=0;t=0
while t<T:
    c=ch[(k//8)%4];thin=C[19]<=t<C[23] or C[49]<=t<C[50];mute=C[26]-.05<=t<C[27] or C[50]-.05<=t<C[53] or C[56]<=t<C[56]+.3
    if mute:t+=b/2;k+=1;continue
    if k%2==0 and not(k%8==4 and thin):put(mu,t,bas(mf(c[0]-24+(7 if k%8==6 else 0))),.20)
    if k%8 in(0,3,5,6) and not thin:put(mu,t,mar(mf(c[[0,2,1,2,0,1,2,1][k%8]]+12)),.13,.35*(-1)**k)
    if k%4==2 and t>C[2]:put(mu,t,tick(),.07,.2)
    if k%8==0:put(mu,t,lp(boom(),200),.13)
    t+=b/2;k+=1
rev=R.normal(size=(int(.7*SR),2))*np.exp(-np.arange(int(.7*SR))/SR*7)[:,None];
inside=np.zeros(N);
for a_,b_ in((19,21),(22,23),(26,27)):inside[int(C[a_]*SR):int(C[b_]*SR)]=1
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
