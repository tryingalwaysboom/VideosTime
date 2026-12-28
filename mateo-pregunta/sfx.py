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
for i in(4,5,7,18,19,22,24,26):P(C[i]-.16,whoosh(.36),.20,(-.4 if i%2 else .4))
P(0.02,gulp(),.55);P(A(4)-.02,squish(.25),.20);P(A(10),boom(),.45);P(A(10),bell(330,.6),.14)
d=C[4]-C[3]
for k in range(7):P(C[3]+max(.0,(k)/8.5*d),tick(),.42,(k-3)/6)
P(C[4]+.2,whoosh(C[5]-C[4]-.15,200,1600),.30)
P(C[5],whoosh(C[6]-C[5],250,2200),.36);P(C[6],whoosh(C[7]-C[6],200,1500),.26)
for i,t in enumerate(np.arange(C[5]+.1,C[7]-.2,.34)):P(t,squish(.22),.17,.5*(-1)**i)
P(A(27)-.07+.8,splash(),.40,.4);P(A(27)-.07+1.0,splash(),.55,-.2);P(C[7]+1.05,boom(),.4)
P(C[7],rumble(C[13]-C[7]),.16);P(C[8],fizz(C[10]-C[8],95),.32);P(C[10],fizz(C[13]-C[10],30),.15)
for i,t in enumerate(np.linspace(A(43)+.35,A(48)+.4,8)):P(t,pop(900+110*i),.17,R.uniform(-.6,.6))
P(A(53),squish(.25),.30);P(A(53)+.02,bloop(180,90,.2),.3);P(A(54)-.05,boom(),.35)
P(C[14]+.42,slap(),.6,.3);P(C[14]+.44,squish(.35),.4,.3);P(C[15],squish(.6),.24)
x=tt(.95);P(C[16]+.05,sw(900-620*(x/.95))*np.sin(np.pi*x/.95)*(1+.3*np.sin(2*np.pi*22*x)),.20);P(C[16]+.1,squish(.8),.30)
P(A(69)-.03,squish(.45),.36);P(A(69)+.45,pop(300),.2);P(A(72)+.1,bloop(300,700,.12),.2)
P(C[19],whoosh(C[20]-C[19],200,2400),.36)
for i,t in enumerate(np.arange(C[19]+.15,C[20]-.1,.26)):P(t,squish(.18),.14,.5*(-1)**i)
P(A(84)-.05,squish(.5),.45);P(A(84),rumble(.7),.35);P(A(86),bloop(220,500,.18),.3)
t0=C[21];x=tt(C[24]-t0);P(t0,(np.sin(2*np.pi*110*x)*.5+np.sin(2*np.pi*165*x)*.3)*np.minimum(1,x/.2)*np.minimum(1,(x[-1]-x)/.2),.07)
for t in np.arange(t0+.1,C[23],.42):P(t,bell(1320,.22),.075)
P(A(90),crack(),.62);P(A(91)+.0,bell(784),.24);P(A(91)+.10,bell(1175),.24)
for i,t in enumerate(np.linspace(C[23]+.25,A(94)+.35,5)):P(t,bloop(260+40*i,500+70*i,.09),.18)
P(A(94)+.40,pop(500),.34);P(A(95)-.05,pop(650),.22)
P(A(100)-.05,whoosh(.35,500,4000),.45,.5);P(A(103),boom(),.3)
for i in range(9):P(C[26]+.12+i*.11,slap(),.20,[-.5,.5][i%2]);P(C[26]+.13+i*.11,pop(350+40*i),.12)
P(A(111),slap(),.55);P(A(111)+.03,boom(),.5);P(A(111)+.05,squish(.4),.35)
P(A(112)-.05,bell(660,.5),.15);P(C[29]+.55,bloop(300,900,.5),.20);P(A(120),pop(600),.3);P(41.62,whoosh(.36,300,3500),.35)
# musica: marimba y bajo juguetones, 112 bpm
b=60/112;ch=[[57,60,64],[53,57,60],[55,59,62],[52,56,59]];mf=lambda m:440*2**((m-69)/12)
def mar(f):t=tt(.5);return (np.sin(2*np.pi*f*t)+.35*np.sin(2*np.pi*f*4*t)*np.exp(-t*22))*np.exp(-t*9)*np.minimum(1,t/.003)
def bas(f):t=tt(.42);return np.tanh(1.6*np.sin(2*np.pi*f*t))*np.exp(-t*5)*np.minimum(1,t/.005)
k=0;t=0
while t<T:
    c=ch[(k//8)%4];thin=A(100)<=t<A(112) or t<0
    if k%2==0 and not(k%8==4 and thin):put(mu,t,bas(mf(c[0]-24+(7 if k%8==6 else 0))),.20)
    if k%8 in(0,3,5,6) and not thin:put(mu,t,mar(mf(c[[0,2,1,2,0,1,2,1][k%8]]+12)),.13,.35*(-1)**k)
    if k%4==2 and t>A(22):put(mu,t,tick(),.07,.2)
    if k%8==0:put(mu,t,lp(boom(),200),.13)
    t+=b/2;k+=1
rev=R.normal(size=(int(.7*SR),2))*np.exp(-np.arange(int(.7*SR))/SR*7)[:,None];
inside=np.zeros(N);inside[int(C[5]*SR):int(C[24]*SR)]=1;inside[int(C[26]*SR):int(C[28]*SR)]=1
for q in(0,1):
    wet=fftconvolve(fx[:,q]*inside,rev[:,q])[:N];fx[:,q]+=wet*.020
sr,v=wavfile.read('voz.wav');v=v.astype(float)/(32768 if v.dtype==np.int16 else 1);v=np.pad(v,(0,max(0,N-len(v))))[:N]
# reverb leve a Mateo dentro del cuerpo
who=np.zeros(N)
for q in w:
    if q['s']=='M' and C[5]<q['a']<C[24]:who[int((q['a']-.05)*SR):int((q['b']+.1)*SR)]=1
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
