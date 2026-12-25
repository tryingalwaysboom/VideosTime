import json,numpy as np,subprocess
from scipy.signal import butter,sosfilt,fftconvolve
from scipy.io import wavfile
SR=48000;T=81;N=SR*T;w=json.load(open('words.json'));A=lambda i:w[i]['a'];R=np.random.default_rng(4)
def bp(x,a,b,o=2):return sosfilt(butter(o,[a,b],'band',fs=SR,output='sos'),x)
def lp(x,f,o=2):return sosfilt(butter(o,f,'low',fs=SR,output='sos'),x)
def hp(x,f,o=2):return sosfilt(butter(o,f,'high',fs=SR,output='sos'),x)
tt=lambda d:np.arange(int(d*SR))/SR
nz=lambda d:R.standard_normal(int(d*SR))
def norm(x,p=1):return x/(np.abs(x).max()+1e-9)*p
B=np.zeros((N,2))
def add(x,t,g=1,pan=0,rev=0):
    x=norm(x)*g
    if rev:
        e=np.concatenate([x,np.zeros(int(1.6*SR))]);x=e+fftconvolve(e,IR)[:len(e)]*rev
    i=int(t*SR);
    if i<0:x=x[-i:];i=0
    x=x[:max(0,N-i)];B[i:i+len(x),0]+=x*(1-max(0,pan));B[i:i+len(x),1]+=x*(1+min(0,pan))
q=tt(1.5);IR=nz(1.5)*np.exp(-q*4.2);IR=lp(hp(IR,180),4200);IR/=np.sqrt((IR**2).sum())
def boom(f=46,d=1.6):q=tt(d);return np.sin(2*np.pi*(f*q+18*(1-np.exp(-q*14))/14*2))*np.exp(-q*2.6)+.35*lp(nz(d),160)*np.exp(-q*9)+.25*np.sin(2*np.pi*f*2.02*q)*np.exp(-q*5)
def hitm(d=1.8):q=tt(d);return sum(np.sin(2*np.pi*f*q+i)*np.exp(-q*(2+i*.7)) for i,f in enumerate((92,147,233,311,467,622)))+bp(nz(d),200,1800)*np.exp(-q*22)*2
def door(d=1.2):q=tt(d);e=np.minimum(q/.12,1)*np.minimum((d-q)/.15,1);return bp(nz(d),120,900)*e*.8+np.sin(2*np.pi*(74+10*q)*q)*e*.35+bp(nz(d),1800,3600)*e*.12*(1+np.sin(2*np.pi*19*q))
def clunk():q=tt(.35);return (np.sin(2*np.pi*82*q)+.6*bp(nz(.35),300,1600))*np.exp(-q*24)
def ding():q=tt(1.8);return (np.sin(2*np.pi*784*q)+.5*np.sin(2*np.pi*1568*q)*np.exp(-q*3)+.2*np.sin(2*np.pi*2365*q)*np.exp(-q*6))*np.exp(-q*2.6)
def click():q=tt(.09);return bp(nz(.09),1200,5200)*np.exp(-q*75)+.5*np.sin(2*np.pi*210*q)*np.exp(-q*50)
def beep(f=1040,d=.13):q=tt(d);return np.sign(np.sin(2*np.pi*f*q))*np.minimum(q/.004,1)*np.minimum((d-q)/.02,1)
def buzz(d=.3):q=tt(d);return lp(np.sign(np.sin(2*np.pi*100*q))*(R.random(len(q))*.3+.7),3200)*(np.sin(2*np.pi*13*q)>-.3)
def static(d):q=tt(d);return bp(nz(d),700,3400)*(.6+.4*np.sin(2*np.pi*2.7*q))*np.minimum(q/.03,1)*np.minimum((d-q)/.06,1)
def whoosh(d=.5):q=tt(d)/d;return bp(nz(d),250,2600)*np.sin(np.pi*q)**2
def riser(d):q=tt(d);u=q/d;return (bp(nz(d),400,3000)*.4+np.sin(2*np.pi*np.cumsum(140+520*u**2)/SR)*.4+np.sin(2*np.pi*np.cumsum(147+560*u**2)/SR)*.4)*u**2.4*np.minimum((d-q)/.03,1)
def crack():
    x=np.zeros(int(.5*SR))
    for _ in range(5):i=int(R.random()*.36*SR);k=tt(.03);x[i:i+len(k)]+=bp(nz(.03),700,4200)*np.exp(-k*150)*R.uniform(.4,1)
    return x
def scrape(d):
    q=tt(d);x=bp(nz(d),900,3800)*(.35+.65*(np.sin(2*np.pi*6.1*q+3*np.sin(q*4))>.2));return lp(x,3500)*np.sin(np.pi*q/d)
def hair(d):q=tt(d);return bp(nz(d),2500,7000)*np.sin(np.pi*q/d)*(1+.6*np.sin(2*np.pi*3.3*q))
def heart():q=tt(.5);return np.sin(2*np.pi*52*q)*np.exp(-q*16)+.7*np.roll(np.sin(2*np.pi*48*q)*np.exp(-q*18),int(.19*SR))*(q>.19)
def dripS():q=tt(.35);return np.sin(2*np.pi*(520+1500*np.exp(-q*38))*q)*np.exp(-q*22)+.4*bp(nz(.35),800,4000)*np.exp(-q*60)
def breath(d=1.6):q=tt(d);return bp(nz(d),350,1500)*np.sin(np.pi*q/d)**1.5*(1+.35*np.sin(2*np.pi*23*q))
def screech(d=1.1):q=tt(d);return sum(np.sin(2*np.pi*np.cumsum(f*(1+.012*np.sin(2*np.pi*7*q+f))*(1+.05*q))/SR) for f in(620,657,698,741,932))*np.minimum(q/.012,1)*np.exp(-q*2.6)
# ambiente continuo: dron + motor del ascensor
q=np.arange(N)/SR;dr=np.sin(2*np.pi*49*q+.6*np.sin(q*.5))+.7*np.sin(2*np.pi*51.9*q)+.35*np.sin(2*np.pi*98.6*q)*(1+np.sin(q*.33))/2;dr+=lp(R.standard_normal(N),190)*2.2;grow=np.interp(q,[0,30,56,70,81],[.55,.8,1.05,1.2,1.2]);dr=norm(dr)*grow;B+=dr[:,None]*.045
mv=np.zeros(N)
for a,b in((9.4,A(35)),(24.6,49.2),(53.4,A(175))):mv+=np.interp(q,[a,a+.6,b-.35,b],[0,1,1,0])*((q>a)&(q<b))
mot=bp(R.standard_normal(N),60,420)+.8*np.sin(2*np.pi*58*q)+.4*np.sin(2*np.pi*116*q);B+=(norm(mot)*mv)[:,None]*.05
hum=lp(np.sign(np.sin(2*np.pi*100*q)),900)*.5+bp(R.standard_normal(N),3000,6000)*.05;B+=(norm(hum)*np.interp(q,[0,4,80,81],[.7,1,1,1]))[:,None]*.007
# eventos
add(ding(),0,.16,0,.3);add(door(1.2),.03,.13);add(buzz(.2),.75,.035);add(clunk(),1.95,.08);add(clunk(),2.45,.07);add(door(1.0),3.7,.13);add(clunk(),4.55,.13)
add(boom(),A(14)-.02,.42);add(beep(880,.1),A(14)-.02,.06);add(hitm(),A(14),.13,0,.5)
add(whoosh(.5),6.12,.15);add(buzz(.18),7.4,.035);add(click(),A(23)+.04,.26);add(beep(1180,.08),A(23)+.07,.05)
add(beep(700,.06),A(28),.045);add(beep(700,.06),A(30),.045);add(ding(),A(34),.10,0,.3);add(clunk(),A(35),.30);add(boom(40,1.2),A(35),.24)
add(door(1.3),13.72,.15);add(breath(1.5),14.1,.05,.2,.4)
for d in(0,.17):add(buzz(.09),15.05+d,.06)
add(hitm(2),15.02,.16,0,.6);add(boom(44),15.02,.28);add(riser(1.5),15.95,.06);add(crack(),A(50),.09,-.4,.3);add(boom(38,2),A(52),.32);add(scrape(1.4),17.5,.05,.5,.4);add(whoosh(.4),A(55)-.1,.08)
for i in range(3):add(heart(),20.6+i*.8,.20)
add(door(1.5),23.05,.15);add(clunk(),A(66)+1.42,.30)
for d in(0,.42,.84):add(static(.3),24.75+d,.045,.4);add(beep(420,.28),24.75+d,.04,.4)
add(click(),27.25,.12,.4);add(static(3.0),27.3,.012,.4);add(static(1.6),30.4,.011,.4);add(hair(1.2),27.5,.022,-.2);add(riser(1.0),27.6,.05);add(whoosh(.35),28.55,.10)
add(scrape(1.5),30.5,.05,-.5,.4);add(crack(),31.1,.10,.5,.3);add(boom(38,1.6),30.45,.24)
add(whoosh(.3),A(96)-.28,.05);add(dripS(),A(96)+.05,.28,0,.5);add(boom(60,.7),A(96)+.05,.14)
for i in range(2):add(heart(),35.0+i*.9,.18)
add(riser(1.6),A(109)-.9,.06);add(boom(36,2.2),A(110),.36);add(scrape(1.6),38.2,.05,.4,.4);add(crack(),39.0,.11,-.5,.3);add(crack(),39.4,.10,.5,.3)
add(ding(),A(117),.07,0,.3)
for d in(0,.13,.3,.52,.7):add(buzz(.1),A(118)+d,.07)
add(click(),42.6,.16,.4);add(static(.5),42.7,.02,.4);add(static(4.4),44.7,.012,.4);add(breath(2),45.3,.05,-.3,.5);add(scrape(2.3),46.6,.05,.3,.4);add(crack(),47.8,.11,.3,.3);add(crack(),48.6,.10,.2,.3);add(click(),49.15,.12,.4)
add(whoosh(.6),49.0,.12);add(hitm(2.2),50.75,.10,0,.6);add(boom(42),A(147),.26)
add(static(.4),53.45,.03,.4);add(boom(44,1),A(153),.18);add(buzz(.25),54.9,.05,.4)
add(riser(1.3),54.2,.10);add(boom(33,2.6),55.47,.48);add(hitm(2.6),55.47,.17,0,.7);add(crack(),55.7,.13,-.4,.4);add(crack(),56.1,.12,.4,.4);add(breath(1.4),55.9,.08,0,.5)
add(hair(.6),56.75,.05);add(screech(1.2),A(161),.20,0,.6);add(boom(48,1.8),A(161),.42)
add(ding(),A(163)-.05,.07,0,.3);add(clunk(),58.55,.08)
add(scrape(3.0),59.7,.055,-.3,.4)
for i,d in enumerate((59.9,60.5,61.1,61.7,62.3)):add(crack(),d,.12,(-.5,.5)[i%2],.35)
for i in range(4):add(heart(),59.8+i*.75,.18)
add(ding(),A(175)-.02,.13,0,.3);add(clunk(),A(175)+.05,.24);add(door(1.2),A(176),.15);add(breath(1.6),65.4,.05,0,.5);add(riser(1.6),A(190)-1.6,.12);add(boom(40,2.2),A(190),.50);add(beep(660,.22),A(190),.08);add(hitm(2),A(190),.16,0,.6)
add(crack(),69.6,.13,-.5,.4);add(crack(),70.3,.13,.5,.4);add(scrape(1.4),69.2,.05,0,.4)
for d in(0,.1,.2,.28):add(buzz(.06),A(202)-.33+d,.08)
add(boom(34,2.6),A(202),.50);add(screech(1.3),A(202),.09,0,.7);add(hitm(2.4),A(202),.15,0,.7)
add(whoosh(.35),73.05,.10);add(whoosh(.35),73.2,.10);add(click(),A(206)-.08,.12);add(click(),A(213)-.08,.12)
for i in range(7):add(heart(),73.6+i*.72,.20)
add(riser(2.2),78.75,.16);add(crack(),79.3,.12,-.4,.4);add(crack(),80.1,.12,.4,.4);add(breath(1.5),79.4,.09,0,.5)
_,v=wavfile.read('voz.wav');v=(v.astype(float)/(32768 if v.dtype==np.int16 else 1));v=v if v.ndim==1 else v[:,0]
v=np.pad(v,(0,max(0,N-len(v))))[:N];v=hp(v,70)
env=lp(np.abs(v),7);duck=1-.42*np.clip(env/.03,0,1)
B*=duck[:,None];M=B*.95+v[:,None]*1.7
def rms(x):return 20*np.log10(np.sqrt((x**2).mean())+1e-9)
sp=env>.012;print('voz',rms(v[sp]*1.7),'fx bajo voz',rms(B[sp]))
f=np.minimum(1,(N-np.arange(N))/(.04*SR));M*=f[:,None];wavfile.write('mix.wav',SR,(M/max(1,np.abs(M).max())).astype(np.float32))
subprocess.run('ffmpeg -v error -y -i mix.wav -af "loudnorm=I=-14:TP=-1.5:LRA=11" -ar 48000 final.wav && ffmpeg -nostats -i final.wav -af ebur128=peak=true -f null - 2>&1 | tail -12 | grep -E "I:|Peak:"',shell=True)
