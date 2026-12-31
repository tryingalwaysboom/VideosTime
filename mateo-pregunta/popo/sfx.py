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
# 0 retortijon y apreton
P(.0,boom(),.60);P(.0,tripa_(C[2]-.05),.62);P(.0,rubber(C[1],170,320),.16);P(C[1],tronido(),.32);P(C[1],creak(C[2]-C[1]),.22);P(C[1]+.02,rubber(C[2]-C[1]-.03,300,620),.15)
for i in(5,8,9,12,14):P(C[i]-.12,whoosh(.28),.17,(-.4 if i%2 else .4))
# 2 toca la puerta: tres golpes al ritmo de los saltos
P(C[2]-.04,squish(.3),.30)
for k in range(3):P(C[2]+.06+k*.2,pop(230),.42);P(C[2]+.06+k*.2,slap(),.26)
# 3 reloj y pie
k=0
while C[3]+.12+k*.2<C[4]-.1:P(C[3]+.12+k*.2,tick(),.40,.3*(-1)**k);k+=1
P(C[3]+.05,bloop(420,250,.2),.18)
# 4 se va: pasitos cada vez mas lejos
for k in range(5):P(C[4]+.06+k*.21,bloop(300-20*k,420-20*k,.07),.40*(1-.16*k),.25*(-1)**k)
P(C[4]+.02,pop(520),.26)
# 5 el bulto sube
n=C[6]-C[5];P(C[5]+.06,rubber(n-.12,190,560),.28);P(C[5]+.05,tripa_(n-.1),.22)
# 6 se seca, 7 se vuelve piedra y cae
for k in range(6):P(C[6]+.08+k*.13,bloop(700+90*(k%3),1250,.06),.17,.5*(-1)**k)
P(C[6]+.3,creak(.6),.16)
for k in range(5):P(C[7]+.08+k*.10,crack()[:int(.1*SR)],.18,.4*(-1)**k)
P(A(21),tronido(),.85);P(A(21),boom(),.80);P(A(21)+.05,crack(),.30)
# 8 panza que se infla
P(C[8]+.02,rubber(.62,140,520),.30);P(C[8]+.1,creak(.5),.14)
# 9 piedras a la bascula, al mismo tiempo que caen
for k in range(5):P(C[9]+.10+k*.24+.18,tronido(),.42,.35*(-1)**k);P(C[9]+.10+k*.24+.18,bell(300+40*k,.25),.12)
for k in range(8):P(C[10]+k*.045,tick(),.22)
P(A(32),vidrio(),.52);P(A(32),boom(),.60);P(A(32),bell(233,1.0),.20)
P(C[11]+.02,boom(),.30)
# 12 panzota: tuba comica / 13 ultrasonido
for k,f in enumerate((98,78,98)):P(C[12]+.04+k*.26,np.sign(sw(np.full(int(.2*SR),float(f))))*.35*np.exp(-tt(.2)*7),.22)
P(C[13],bell(1320,.4),.20)
t_=C[13]+.12
while t_<C[14]-.15:P(t_,beat(),.42);t_+=.34
P(C[13]+.62,bloop(900,620,.08),.16);P(C[13]+.74,bloop(900,620,.08),.14)
# 14 ocupado
P(C[14],slap(),.60);P(C[14],boom(),.55);P(C[14]+.05,creak(.35),.24)
P(C[15],tripa_(T-C[15]-.02),.62);P(C[15],rubber(T-C[15]-.02,200,330),.16)
# musica: marimba y bajo juguetones, 125 bpm, en do
b=60/138;ch=[[55,59,62],[60,64,67],[62,66,69],[57,60,64]];mf=lambda m:440*2**((m-69)/12)
def mar(f):t=tt(.5);return (np.sin(2*np.pi*f*t)+.35*np.sin(2*np.pi*f*4*t)*np.exp(-t*22))*np.exp(-t*9)*np.minimum(1,t/.003)
def bas(f):t=tt(.42);return np.tanh(1.6*np.sin(2*np.pi*f*t))*np.exp(-t*5)*np.minimum(1,t/.005)
k=0;t=0
while t<T:
    c=ch[(k//8)%4];thin=C[10]<=t<C[11];mute=C[11]+.45<=t<C[12]+.02
    if mute:t+=b/2;k+=1;continue
    if k%2==0 and not(k%8==4 and thin):put(mu,t,bas(mf(c[0]-24+(7 if k%8==6 else 0))),.20)
    if k%8 in(0,3,5,6) and not thin:put(mu,t,mar(mf(c[[0,2,1,2,0,1,2,1][k%8]]+12)),.13,.35*(-1)**k)
    if k%4==2 and t>C[2]:put(mu,t,tick(),.07,.2)
    if k%8==0:put(mu,t,lp(boom(),200),.13)
    t+=b/2;k+=1
rev=R.normal(size=(int(.7*SR),2))*np.exp(-np.arange(int(.7*SR))/SR*7)[:,None];
inside=np.zeros(N);
for a_,b_ in((2,5),(6,8),(9,11)):inside[int(C[a_]*SR):int(C[b_]*SR)]=1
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
subprocess.run(['ffmpeg','-v','error','-y','-i','mix.wav','-af','loudnorm=I=-14:TP=-1.5:LRA=11','-ar','48000','final.wav'])
