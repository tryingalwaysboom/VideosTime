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
DEN=[(13,15),(33,35)]
for a,b in((0,13),(15,18),(19,33),(35,63)):P(X_(a),mar_(C[b]-X_(a)),.085)
# L01-L03
P(0,chapo(.5),.5);P(0,jala(X_(2)),.20);brr(.1,.65,5,.14);P(X_(1),whoosh(.4,200,1500),.30);P(X_(1)+.1,bloop(210,90,.3),.26)
P(X_(2)+.02,pip(210,.22) if 'pip' in globals() else bell(210,.3),.22);P(X_(2)+.24,slap(),.45);brazadas(X_(3),X_(4))
P(X_(4)+.02,pop(360),.3);P(X_(5)+.03,bell(988,.5),.13);P(X_(5)+.12,bell(1319,.5),.12);gaviota(X_(5)+.15,.05);P(X_(6)+.04,whoosh(.35),.18)
# L04
P(X_(7),whoosh(.6,160,1400),.30);P(X_(7)+.2,rubber(.4,160,320),.13);P(X_(8),jala(.5),.34);P(X_(8)+.3,chapo(.6),.5);P(X_(8)+.3,boom(),.45)
P(X_(9),jala(X_(10)-X_(9)),.38);P(X_(9)+.1,whoosh(.6,300,3600),.36);brazadas(X_(10),X_(11),.225,.28);P(X_(11),jala(X_(12)-X_(11)),.30);P(X_(11)+.1,sw(np.linspace(700,260,int(.8*SR)))*np.linspace(.3,1,int(.8*SR)),.09)
# L05
P(X_(12)+.03,bell(784,.4),.14);P(X_(12)+.11,bell(1175,.4),.14);brazadas(X_(12)+.2,X_(13),.31,.18)
# L06 dentro del brazo
P(X_(13)+.3,whoosh(.55,200,2600),.34);P(X_(14),boom(),.36);P(X_(14),bajo(X_(17)-X_(14)),.16)
for k in range(4):P(X_(14)+.12+k*.27,squish(),.24,.3*(-1)**k)
n=C[16]-X_(15)
for k in range(5):P(X_(15)+.06+k*n/5.4,sw(np.linspace(520-50*k,150,int(.16*SR)))*np.hanning(int(.16*SR)),.20,.4*(-1)**k)
P(X_(16)+.42,sw(np.linspace(420,60,int(.3*SR)))*np.linspace(1,0,int(.3*SR)),.30)
# L07 sin musica, latido lento
for k,q_ in enumerate((X_(17)+.15,X_(17)+1.0,X_(18)+.72,X_(19)+.35,X_(19)+1.05)):P(q_,beat(),.50-.04*k)
P(X_(19)+.25,bajo(X_(20)-X_(19)-.3),.22);brr(X_(19)+.45,X_(20)-.1,7,.20)
# L08-L09
brazadas(X_(20),X_(21),.33,.15);P(X_(21),boom(),.40)
for k in range(4):P(X_(21)+.1+k*.15,bloop(190-16*k,100,.11),.28)
P(X_(22),sw(np.linspace(70,150,int(.95*SR)))*np.linspace(.2,1,int(.95*SR)),.24);P(X_(22)+.05,jala(1.0),.30)
# L10
P(X_(23)+.02,pop(420),.28);P(X_(23),whoosh(.7,250,1600),.22,-.5);P(X_(24),jala(C[25]-X_(24)),.28);P(X_(24),sw(np.linspace(520,300,int(.6*SR)))*np.linspace(1,.2,int(.6*SR)),.08)
# L11-L12
for k in range(5):P(X_(25)+.05+k*.17,bloop(150,90,.06),.24,.2*(-1)**k)
P(X_(26)+.04,bell(880,.4),.13);P(X_(27)+.08,slap(),.55);P(X_(27)+.08,boom(),.36);P(X_(27),crack(),.10)
P(X_(28)+.05,bell(196,1.4),.20)
P(X_(29)+.12,silbido(2300,.34),.10,.4);P(X_(30)+.10,whoosh(.6,260,3000),.36);P(X_(31)+.32,chapo(.6),.50,.3);P(X_(31)+.34,bloop(240,420,.16),.22)
P(X_(32)+.05,bloop(330,240,.22),.20)
# L14
P(X_(33)+.1,whoosh(.45,180,1200),.24);P(X_(33)+.5,chapo(.4),.24);n=C[35]-X_(34);P(X_(34),viento(n,300,2600),.36);P(X_(34),sw(np.linspace(160,420,int(n*SR)))*np.linspace(.1,1,int(n*SR)),.11)
for k in(0,1):P(X_(35)+.06+k*.14,rubber(.16,420+160*k,760+160*k),.22,.5*(-1)**(k+1));P(X_(35)+.2+k*.14,pop(520+90*k),.28)
P(X_(36),sw(np.linspace(260,1100,int(.3*SR)))*np.linspace(.2,1,int(.3*SR)),.20);P(X_(36)+.24,chapo(.8),.60);P(X_(36)+.24,pop(300),.40);brr(X_(36),X_(36)+.3,5,.2)
for k,f in enumerate((659,784,988,1319)):P(X_(37)+.05+k*.1,bell(f,.5),.12,.4*(-1)**k)
# L16-L18
P(X_(38)+.1,rubber(.22,300,620),.17);brazadas(X_(38)+.3,X_(40),.32,.19);P(X_(39)+.05,bell(1047,.4),.10);P(X_(40)+.06,bloop(300,480,.16),.2)
P(X_(41)+.45,pop(330),.24);P(X_(42)+.05,whoosh(.35),.2,-.5);P(X_(42)+.1,whoosh(.35),.2,.5);P(X_(42)+.35,tick(),.25)
P(X_(43)+.05,rubber(.35,260,900),.22);P(X_(43)+.42,pop(700),.36);P(X_(43)+.25,chapo(.5),.34);P(X_(43)+.8,bloop(220,110,.3),.24)
P(X_(44)-.1,jala(.95),.55);P(X_(44),whoosh(.7,200,2200),.36);P(X_(45),jala(C[46]-X_(45)),.36);P(X_(45)+.05,sw(np.linspace(300,900,int(.9*SR)))*np.hanning(int(.9*SR)),.10)
# L19-L20
P(X_(46)+.38,bloop(170,80,.3),.32);P(X_(46)+.42,chapo(.3),.22);P(X_(47)+.04,bell(784,.6),.12);P(X_(48)+.03,whoosh(.3,300,1800),.24);P(X_(48)+.2,chapo(.3),.2)
for k in range(3):P(X_(49)+.05+k*.18,silbido(1750,.12),.06)
P(X_(50),jala(.7),.60);P(X_(50)+.62,boom(),.62);P(X_(50)+.62,slap(),.36);P(X_(50)+.64,chapo(.5),.34)
# L21-L22
P(X_(51)+.05,hp(viento(.6,2500,8000),1800),.16);P(X_(51)+.05,bell(1175,.5),.13)
for k in range(3):P(X_(52)+.15+k*.35,pop(820+70*k),.20,.3*(-1)**k)
gaviota(X_(53)+.1,.06,-.5);P(X_(53),bell(294,1.2),.14)
for k in range(3):P(X_(54)+.10+k*.14,pop(430+80*k),.26,.5*(k-1))
P(X_(55)+.05,rubber(.3,300,180),.15);P(X_(55)+.5,tick(),.3);P(X_(56)+.05,boom(),.42);P(X_(56)+.35,jala(.6),.34);P(X_(56)+.4,bloop(120,260,.35),.34)
P(X_(57)+.03,pop(300),.34)
for k,f in enumerate((784,880,988,784)):P(X_(58)+.1+k*.24,silbido(f,.18),.07)
for k in range(5):P(X_(59)+.05+k*.18,bloop(150,95,.06),.20,.3*(-1)**k)
P(X_(60),bajo(C[61]-X_(60)),.24);P(X_(60)+.05,boom(),.36)
for k in range(5):P(X_(60)+.1+k*.16,bloop(200-15*k,100,.11),.28)
# L25
for k in range(3):P(X_(61)+.03+k*.5,bloop(260,520,.12),.36,.3)
for k in range(3):P(X_(62)+k*.2,chapo(.25),.26,.3*(-1)**k)
P(X_(62)+.42,jala(.45),.44);P(X_(62)+.44,bloop(110,240,.3),.36)
# musica: marimba y bajo juguetones, 125 bpm, en do
b=60/128;ch=[[60,64,67],[57,60,64],[53,57,60],[55,59,62]];mf=lambda m:440*2**((m-69)/12)
def mar(f):t=tt(.5);return (np.sin(2*np.pi*f*t)+.35*np.sin(2*np.pi*f*4*t)*np.exp(-t*22))*np.exp(-t*9)*np.minimum(1,t/.003)
def bas(f):t=tt(.42);return np.tanh(1.6*np.sin(2*np.pi*f*t))*np.exp(-t*5)*np.minimum(1,t/.005)
k=0;t=0
while t<T:
    c=ch[(k//8)%4];thin=C[20]<=t<C[21] or C[28]<=t<C[29] or C[53]<=t<C[56];mute=C[17]-.1<=t<C[20] or C[50]<=t<C[50]+.6
    if mute:t+=b/2;k+=1;continue
    if k%2==0 and not(k%8==4 and thin):put(mu,t,bas(mf(c[0]-24+(7 if k%8==6 else 0))),.20)
    if k%8 in(0,3,5,6) and not thin:put(mu,t,mar(mf(c[[0,2,1,2,0,1,2,1][k%8]]+12)),.13,.35*(-1)**k)
    if k%4==2 and t>C[2]:put(mu,t,tick(),.07,.2)
    if k%8==0:put(mu,t,lp(boom(),200),.13)
    t+=b/2;k+=1
rev=R.normal(size=(int(.7*SR),2))*np.exp(-np.arange(int(.7*SR))/SR*7)[:,None];
inside=np.zeros(N);
for a_,b_ in((14,17),(34,36),(60,61)):inside[int(C[a_]*SR):int(C[b_]*SR)]=1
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
