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
# 0 chapuzon de entrada y ambiente de alberca (muy bajo)
def agua_(d):t=tt(d);return bp(R.normal(size=len(t)),350,1500)*(.55+.45*np.sin(2*np.pi*.9*t+1)*np.sin(2*np.pi*2.3*t))*np.minimum(1,t/.06)*np.minimum(1,(d-t)/.06)
def globo(d):t=tt(d);return np.sign(sw(300+260*(t/d)**2+30*np.sin(2*np.pi*9*t)))*.4*np.minimum(1,t/.04)*np.minimum(1,(d-t)/.04)*(.5+.5*np.sin(2*np.pi*19*t))
def silbido(f,d=.32):t=tt(d);return np.sin(2*np.pi*np.cumsum(f+60*np.sin(2*np.pi*3*t))/SR)*np.sin(np.pi*t/d)
def sirena(d):t=tt(d);return np.sign(np.where((t*2.4)%1<.5,np.sin(2*np.pi*660*t),np.sin(2*np.pi*520*t)))*np.minimum(1,t/.02)*np.minimum(1,(d-t)/.03)
P(.0,splash(),.95);P(.0,boom(),.45);P(.12,bloop(260,700,.16),.3)
for a,b_ in((0,3),(5,11),(13,15),(18,23)):P(C[a],agua_((C[b_] if b_<23 else T)-C[a]),.07)
for i in(1,5,6,8,13,14,16,18,19,20):P(C[i]-.13,whoosh(.30),.16,(-.4 if i%2 else .4))
for k in range(5):P(.35+k*.32,tick(),.10,.3*(-1)**k)
# 2 bajo el agua: burbujas y vejiga que se estira
P(C[2]-.03,gulp(),.45);P(C[2]+.1,fizz(C[3]-C[2]-.15,26),.13);P(C[2]+.25,rubber(C[3]-C[2]-.3,150,330),.16)
# 3 dentro
P(C[3]-.05,splash(),.42);P(C[3]+.1,bloop(200,700,.2),.25);P(C[3]+.2,fizz(C[5]-C[3]-.3,22),.11)
P(C[4]+.02,rubber(C[5]-C[4]-.1,150,620),.24);P(C[4]+.1,creak(.7),.12)
for k in range(5):P(C[4]+.1+k*.17,bell(880,.14),.12)
# 5 mancha crece / todos senalan
P(C[5]+.1,sw(np.linspace(160,420,int(.75*SR)))*np.minimum(1,tt(.75)/.1)*np.minimum(1,(.75-tt(.75))/.1),.16);P(C[6]+.02,tronido(),.22)
for k in range(3):P(C[6]+.05+k*.06,pop(600+150*k),.2,(-.5,0,.5)[k])
# 7 sello
P(C[7]+.08,slap(),.80);P(C[7]+.08,boom(),.40);P(C[7]+.22,pop(300),.30)
P(C[8]+.1,sw(np.array([1])*np.linspace(130,95,int(1*SR)))*np.minimum(1,tt(1)/.2)*np.minimum(1,(1-tt(1))/.2),.16)
P(C[9]+.02,sirena(C[10]-C[9]-.1),.075);P(C[9],boom(),.35)
P(C[10]+.05,gulp(),.30);P(C[10]+.2,fizz(C[11]-C[10]-.25,30),.13)
# 11 ojo: parpado, parpadeo, venas
P(C[11]+.02,squish(.3),.30);P(C[12]+.33,squish(.16),.26)
for k in range(9):P(C[12]+.50+k*.055,crack()[:int(.12*SR)],.13,.5*(-1)**k)
P(C[12]+.45,rubber(C[13]-C[12]-.5,240,520),.10)
P(C[13]+.05,bloop(300,520,.14),.25);P(C[13]+.18,bloop(260,460,.14),.18);P(C[14]+.02,bell(784,.4),.14)
# 15-17 gotas
P(C[15]+.02,bloop(240,820,.2),.45);P(C[16]+.02,whoosh(.35,400,2600),.22,.5);P(C[16]+.32,pop(420),.42);P(C[16]+.32,squish(.25),.16)
P(C[17]+.0,bloop(420,110,.3),.50);P(C[17]+.0,splash(),.30);P(C[17]+.02,boom(),.40);P(C[17]+.2,fizz(C[18]-C[17]-.25,60),.14)
P(C[18]+.02,tronido(),.35);P(C[18]+.02,boom(),.35)
for k,f in enumerate((1180,1320,1480,1320,1180)):
    if C[19]+.12+k*.2<C[20]-.2:P(C[19]+.12+k*.2,silbido(f,.22),.09,.4*(-1)**k)
# 20 garrafones: uno por golpe, igual que en pantalla
dt=max(.05,(A(66)-C[20])/15)
for k in range(15):P(C[20]+.05+k*dt+.21,bloop(230+22*k,120+12*k,.11)+.35*np.pad(slap()[:int(.08*SR)],(0,int(.11*SR)-int(.08*SR))),.36,.5*(-1)**k)
P(A(66)+.10,bell(1047,.5),.24,-.4);P(A(66)+.20,bell(1319,.6),.24,.4)
# 22 todos lo miran, la mancha crece
P(C[22]+.02,boom(),.45);P(C[22]+.40,sw(np.linspace(150,380,int(1.1*SR)))*np.minimum(1,tt(1.1)/.1)*np.minimum(1,(1.1-tt(1.1))/.1),.15);P(C[22]+.45,fizz(T-C[22]-.5,40),.16)
# musica: marimba y bajo juguetones, 125 bpm, en do
b=60/118;ch=[[65,69,72],[62,65,69],[58,62,65],[60,64,67]];mf=lambda m:440*2**((m-69)/12)
def mar(f):t=tt(.5);return (np.sin(2*np.pi*f*t)+.35*np.sin(2*np.pi*f*4*t)*np.exp(-t*22))*np.exp(-t*9)*np.minimum(1,t/.003)
def bas(f):t=tt(.42);return np.tanh(1.6*np.sin(2*np.pi*f*t))*np.exp(-t*5)*np.minimum(1,t/.005)
k=0;t=0
while t<T:
    c=ch[(k//8)%4];thin=C[10]<=t<C[11];mute=A(52)+.40<=t<C[17]-.02;k+=0
    if mute:t+=b/2;k+=1;continue
    if k%2==0 and not(k%8==4 and thin):put(mu,t,bas(mf(c[0]-24+(7 if k%8==6 else 0))),.20)
    if k%8 in(0,3,5,6) and not thin:put(mu,t,mar(mf(c[[0,2,1,2,0,1,2,1][k%8]]+12)),.13,.35*(-1)**k)
    if k%4==2 and t>C[2]:put(mu,t,tick(),.07,.2)
    if k%8==0:put(mu,t,lp(boom(),200),.13)
    t+=b/2;k+=1
rev=R.normal(size=(int(.7*SR),2))*np.exp(-np.arange(int(.7*SR))/SR*7)[:,None];
inside=np.zeros(N);
for a_,b_ in((2,5),(11,13),(15,18)):inside[int(C[a_]*SR):int(C[b_]*SR)]=1
for q in(0,1):
    wet=fftconvolve(fx[:,q]*inside,rev[:,q])[:N];fx[:,q]+=wet*.020
sr,v=wavfile.read('voz.wav');v=v.astype(float)/(32768 if v.dtype==np.int16 else 1);v=np.pad(v,(0,max(0,N-len(v))))[:N]
# reverb leve a Mateo dentro del cuerpo
who=np.zeros(N)
for q in w:
    if q['s']=='M' and C[2]<=q['a']<C[3]:who[int((q['a']-.05)*SR):int((q['b']+.1)*SR)]=1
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
