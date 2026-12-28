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
# cortes suaves
for i in(1,2,7,8,10,13,16,18,21):P(C[i]-.14,whoosh(.32),.17,(-.4 if i%2 else .4))
def creak(d=.6):t=tt(d);return np.sign(np.sin(2*np.pi*np.cumsum(55+40*np.sin(9*t)+30*t/d)/SR))*bp(R.normal(size=len(t)),500,2400)*np.sin(np.pi*t/d)
def rubber(d,a,b):t=tt(d);return sw(a+(b-a)*(t/d)**1.4+18*np.sin(2*np.pi*13*t))*np.minimum(1,t/.05)*np.minimum(1,(d-t)/.05)*(.6+.4*np.sin(2*np.pi*26*t))
def beat():a=boom();return a+np.pad(boom()*.7,(int(.2*SR),0))[:len(a)]
# tripa que cruje mientras aguanta + gotas de sudor
P(.02,creak(.7),.20);P(.75,rumble(.9),.40);P(.30,bloop(900,1500,.07),.16,.4);P(1.2,bloop(1000,1600,.07),.16,-.4);P(C[1]+.02,creak(.7),.26)
# la nube golpea la puerta: |sin(7.5 d)| toca en d=k*pi/7.5
for k in range(4):
    t=C[2]+k*np.pi/7.5
    if t<C[3]-.05:P(t,slap(),.50);P(t+.01,boom(),.42);P(t+.04,creak(.18),.14)
P(C[3]+.02,pop(520),.42);P(C[3]+.10,squish(.22),.16);P(C[4]+.02,squish(.35),.26);P(C[4]+.45,bloop(300,190,.14),.2)
x=tt(C[6]-C[5]);P(C[5],(np.sin(2*np.pi*110*x)*.5+np.sin(2*np.pi*165*x)*.3)*np.minimum(1,x/.1)*np.minimum(1,(x[-1]-x)/.1),.08)
for i in range(6):P(C[5]+.06+i*.08,bloop(260+40*i,430+60*i,.08),.17)
P(C[5]+.55,slap(),.30)
for i in range(7):P(C[6]+.02+i*.05,pop(380+55*i),.20,[-.6,.6][i%2])
P(C[7]+.05,rubber(1.15,150,430),.34);P(C[7]+1.2,creak(.3),.2)
P(C[8],rumble(C[10]-C[8]),.18)
for i in range(9):P(C[8]+.30+i*.17,bloop(500+70*(i%4),260,.09),.16,.6*np.sin(i*2))
for i in range(8):P(C[9]+.25+i*.08,squish(.12),.13,.5*(-1)**i)
P(C[10]-.30,whoosh(.55,200,3000),.42);P(C[10],boom(),.40)
for t in np.arange(C[10]+.35,C[14],.86):P(t,beat(),.26)
P(C[10],whoosh(C[11]-C[10],250,1600),.24);P(C[11]+.03,squish(.3),.2);P(A(34)-.02,boom(),.45);P(A(34),bell(330,.6),.13)
P(C[14]-.05,whoosh(.55,400,4000),.42);P(C[15],bell(784,.5),.10)
for i in range(7):P(C[15]+.05+i*.08,bloop(420+50*i,760+60*i,.08),.15,.5*(-1)**i)
P(C[15]+.55,whoosh(.5,200,900),.22)
for t in(C[16]+.1,C[16]+.95,C[17]+.75):P(t,beat(),.24)
P(C[18],boom(),.42);P(C[18]+.02,rubber(.45,190,260),.20)
P(C[19],whoosh(C[20]-C[19]+.1,300,4200),.42)
P(C[20]+.03,pop(300),.45);x=tt(.75);P(C[20]+.05,sw(210-90*(x/.75)+25*np.sin(2*np.pi*19*x))*np.exp(-x*3.2)*np.minimum(1,x/.02)+.5*lp(R.normal(size=len(x)),900)*np.exp(-x*4),.42)
for i in range(3):P(C[20]+.25+i*.12,pop(480+120*i),.2,[-.5,.5,0][i])
P(C[21]+.35,squish(.3),.14,-.3);P(C[22]+.03,rubber(.5,170,330),.24,-.2);P(C[23]+.05,bloop(700,420,.12),.16)
# remate
e=C[24];P(e+.12,bell(1175,1.0),.62);P(e+.24,whoosh(.3,300,1400),.34);P(e+.50,slap(),.22)
for i in range(16):P(e+.42+i*.092,lp(slap(),900),.30*(1-i/22),.6*np.sin(i*1.9))
P(e+.45,whoosh(.6,400,2600),.30,.4);P(e+.70,whoosh(.6,400,2600),.28,-.4);P(e+.95,whoosh(.6,400,2600),.28,.4);P(T-.42,pop(620),.30)
# musica: marimba y bajo juguetones, 120 bpm, en sol
b=60/120;ch=[[55,59,62],[52,55,59],[57,60,64],[50,54,57]];mf=lambda m:440*2**((m-69)/12)
def mar(f):t=tt(.5);return (np.sin(2*np.pi*f*t)+.35*np.sin(2*np.pi*f*4*t)*np.exp(-t*22))*np.exp(-t*9)*np.minimum(1,t/.003)
def bas(f):t=tt(.42);return np.tanh(1.6*np.sin(2*np.pi*f*t))*np.exp(-t*5)*np.minimum(1,t/.005)
k=0;t=0
while t<T:
    c=ch[(k//8)%4];thin=C[17]+.6<=t<C[18]
    if k%2==0 and not(k%8==4 and thin):put(mu,t,bas(mf(c[0]-24+(7 if k%8==6 else 0))),.20)
    if k%8 in(0,3,5,6) and not thin:put(mu,t,mar(mf(c[[0,2,1,2,0,1,2,1][k%8]]+12)),.13,.35*(-1)**k)
    if k%4==2 and t>C[2]:put(mu,t,tick(),.07,.2)
    if k%8==0:put(mu,t,lp(boom(),200),.13)
    t+=b/2;k+=1
rev=R.normal(size=(int(.7*SR),2))*np.exp(-np.arange(int(.7*SR))/SR*7)[:,None];
inside=np.zeros(N);
for a_,b_ in((2,7),(8,18),(19,20)):inside[int(C[a_]*SR):int(C[b_]*SR)]=1
for q in(0,1):
    wet=fftconvolve(fx[:,q]*inside,rev[:,q])[:N];fx[:,q]+=wet*.020
sr,v=wavfile.read('voz.wav');v=v.astype(float)/(32768 if v.dtype==np.int16 else 1);v=np.pad(v,(0,max(0,N-len(v))))[:N]
# reverb leve a Mateo dentro del cuerpo
who=np.zeros(N)
for q in w:
    if q['s']=='M' and (C[2]-.1<q['a']<C[3] or C[12]-.1<q['a']<C[18]):who[int((q['a']-.05)*SR):int((q['b']+.1)*SR)]=1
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
