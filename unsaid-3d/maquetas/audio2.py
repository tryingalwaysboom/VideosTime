import numpy as np,subprocess,os,math
from scipy.signal import butter,sosfilt,fftconvolve
from tl import P,SEG,TOT,words,CUT,STAMP_T,SEQ
SR=48000;N=int(TOT*SR);V='/home/claude/videostime/descargas/'
def load(p):
    r=subprocess.run(['ffmpeg','-v','error','-i',p,'-ac','1','-ar',str(SR),'-f','f32le','-'],capture_output=True).stdout;return np.frombuffer(r,'f4').astype('f8').copy()
def filt(x,lo=None,hi=None,o=2):
    if lo:x=sosfilt(butter(o,lo,'hp',fs=SR,output='sos'),x)
    if hi:x=sosfilt(butter(o,hi,'lp',fs=SR,output='sos'),x)
    return x
rng=np.random.default_rng(5)
A={k:load(V+f'unsaid_c1/{k}.mp3') for k in'AB'}
vo=np.zeros(N)
rm=lambda x:np.sqrt(np.mean(x[np.abs(x)>.01]**2));gB=rm(A['A'])/rm(A['B'])
for s,a,b,_,i in P:
    x=A[s][int(a*SR):int(b*SR)].copy()*(gB if s=='B' else 1);f=int(.018*SR);x[:f]*=np.linspace(0,1,f);x[-f:]*=np.linspace(1,0,f);j=int(SEG[i][0]*SR);vo[j:j+len(x)]+=x[:N-j]
vo=filt(vo,75);env=np.sqrt(np.maximum(sosfilt(butter(1,12,'lp',fs=SR,output='sos'),vo**2),1e-9));th=.10;vo*=np.where(env>th,(env/th)**(-.35),1);vo*=.105/rm(vo)
fx=np.zeros((N,2));mu=np.zeros((N,2))
def add(b,x,t,g=1,pan=0):
    j=int(t*SR)
    if j<0:x=x[-j:];j=0
    x=x[:N-j]
    b[j:j+len(x),0]+=x*g*math.cos((pan+1)*math.pi/4)*1.2;b[j:j+len(x),1]+=x*g*math.sin((pan+1)*math.pi/4)*1.2
def nrm(x):return x/np.abs(x).max()
T=lambda d:np.arange(int(d*SR))/SR
def cl(f=2400,d=.03,q=.006):t=T(d);return nrm((np.sin(2*np.pi*f*t)+.7*rng.normal(0,1,len(t)))*np.exp(-t/q))
def whoosh(d=.45,lo=300,hi=2600):t=T(d);return nrm(filt(rng.normal(0,1,len(t)),lo,hi)*np.sin(np.pi*t/d)**2)
def thud(f=85,d=.35):t=T(d);return nrm(np.sin(2*np.pi*(f*t+18*np.exp(-t*30)/30))*np.exp(-t*14)+.25*filt(rng.normal(0,1,len(t)),200,1800)*np.exp(-t*60))
def pno(m,d=3.2,v=1):
    t=T(d);f=440*2**((m-69)/12);x=sum(a*np.sin(2*np.pi*f*h*(1+.0004*h*h)*t+h)*np.exp(-t*(1.1+.75*h)) for h,a in enumerate((1,.42,.16,.07,.03),1));x*=np.minimum(1,t/.008);x+=.03*filt(rng.normal(0,1,len(t)),300,1500)*np.exp(-t*45);x[-2400:]*=np.linspace(1,0,2400);return x*v
# musica: piano de fieltro + colchon
bar=3.0;prog=[(57,[61,64,69]),(54,[61,66,69]),(50,[57,62,66]),(52,[59,64,68])];q0=0
for k in range(21):
    r,ch=prog[k%4];t0=k*bar
    if t0>TOT-1:break
    late=t0>47;add(mu,pno(r-12 if r>52 else r,4.5),t0,.30,-.1)
    for i,(m,o) in enumerate(((ch[0],.75),(ch[1],1.5),(ch[2],2.25 if k%2 else 1.875))):add(mu,pno(m+(12 if late and i==2 else 0),3.4),t0+o,.20-.02*i,(-.4,.1,.4)[i])
    if late or k%4==3:add(mu,pno(ch[1]+12,3),t0+2.6,.10,.5)
    t=T(bar+1.6);e=np.minimum(1,t/1.2)*np.minimum(1,(bar+1.6-t)/1.6)
    for m in [r]+ch:
        f=440*2**((m-69)/12);
        for p,dt in((-.6,-.9),(.6,.9)):add(mu,sum(np.sin(2*np.pi*(f*2**(dt/200))*h*t+rng.random()*6)/h**2.1 for h in(1,2,3))*e,t0-.0,(.030 if late else .021),p)
ir=rng.normal(0,1,(int(2.4*SR),2))*np.exp(-np.arange(int(2.4*SR))/SR*2.6)[:,None]
for c in(0,1):ir[:,c]=filt(ir[:,c],180,4200)
ir/=np.sqrt((ir**2).sum(0));wet=np.stack([fftconvolve(mu[:,c],ir[:,c])[:N] for c in(0,1)],1);mu=mu*.75+wet*.45
# efectos
for t in[2.23, 4.2, 6.97, 8.23, 10.23, 11.7, 12.93, 14.8, 16.17, 17.47, 19.8, 21.27, 23.93, 29.67, 32.73, 35.27, 38.6, 40.2, 42.03, 45.4, 48.2, 50.6, 55.47, 57, 58.77, 59.87, 61.23]:add(fx,whoosh(.30),t-.17,.036)
NS=STAMP_T-.10+.03
se=nrm(load(V+'casa_sfx/sello.mp3'));k=int(np.argmax(np.abs(se)));se=se[max(0,k-int(.03*SR)):k+int(.6*SR)];add(fx,se,NS+.10-.03,.30);add(fx,thud(70),NS+.10,.34)
for i in range(7):  # pajaros
    t=T(.13);f=3100+500*rng.random();add(fx,np.sin(2*np.pi*(f*t+900*t*t*(1 if i%2 else -1)))*np.sin(np.pi*t/.13)**2,CUT['s2']+.25+i*.42+.15*rng.random(),.028,rng.uniform(-.8,.8))
for i,m in enumerate((88,85,81,85,88)):t=T(1.0);f=440*2**((m-69)/12);add(fx,(np.sin(2*np.pi*f*t)+.3*np.sin(2*np.pi*f*3.01*t))*np.exp(-t*5),CUT['s4']+.06+i*.23,.045,.2)
for tt in[CUT['s5']+x for x in(.2,1.0)]:t=T(.14);add(fx,np.sin(2*np.pi*880*t)*np.minimum(1,(.14-t)/.03)*np.minimum(1,t/.01),tt,.030,.4)
seq=[s[0] for s in SEQ[1:]]
for i,t in enumerate(seq):add(fx,cl(1500+rng.uniform(-150,150),.05,.010),t+.10,.10 if i<12 else .13);add(fx,whoosh(.09,900,5000),t+.02,.035)
for i in range(4):add(fx,filt(thud(120,.25),60,900),CUT['s7']+.25+i*.68,.05)
# cajon
t=T(1.15);d=filt(rng.normal(0,1,len(t)),140,1300)*np.sin(np.pi*np.clip(t/1.15,0,1))**1.2*(.75+.25*np.sin(2*np.pi*23*t));add(fx,nrm(d),SEG['n2'][0]-.15,.13);add(fx,thud(105,.3),SEG['n2'][0]+.74,.20)
pg=nrm(load(V+'cuaderno_sfx/pagina.mp3'));add(fx,pg[:int(1.2*SR)],SEG['n2'][0]+.80,.06)
for i in range(62):
    u=((i+.5)/62)**.8*5.0;add(fx,filt(cl(700,.05,.012),200,3000)*rng.uniform(.6,1),SEG['p1'][0]-.1+u,.060,rng.uniform(-.1,.3))
tb=SEG['b2'][0]-.02;te=SEG['b3'][0]-.04
for i in range(23):add(fx,cl(rng.uniform(1700,2300),.03,.005),tb+i*1.35/23,.055)
for i in range(23):add(fx,cl(1250,.03,.005),te+i*.85/23,.045)
t=T(.5);add(fx,nrm(filt(rng.normal(0,1,len(t)),350,2600)*np.minimum(1,t/.05)*np.exp(-t*8)),SEG['b3'][0]+.90,.13,.3)
def pop(f=520):t=T(.10);return np.sin(2*np.pi*(f*t+900*t*t))*np.exp(-t*38)
add(fx,pop(),38.72,.11,-.3);add(fx,pop(600),40.32,.11,.3)
for k in range(3):
    if 42.03+2.7*k+.25<45.2:add(fx,pop(480),42.03+2.7*k+.25,.07,-.5)
    if 42.03+2.7*k+1.6<45.2:add(fx,pop(580),42.03+2.7*k+1.6,.07,.5)
def pen(d):
    t=T(d);e=np.abs(np.sin(2*np.pi*4.6*t+.7*np.sin(9*t)))**.6;return nrm(filt(rng.normal(0,1,len(t)),1700,6200)*e*np.minimum(1,np.minimum(t,d-t)/.03))
add(fx,pen(.72),SEG['r1'][0]-.05,.050);add(fx,pen(1.0),SEG['r2'][0]-.05,.050);add(fx,pen(.62),SEG['s1'][0]+.02,.090)
hu=filt(rng.normal(0,1,N),60,420);fx[:,0]+=hu*.004;fx[:,1]+=np.roll(hu,900)*.004
sc=np.sqrt(np.maximum(sosfilt(butter(1,2.2,'lp',fs=SR,output='sos'),vo**2),0));du=1/(1+(sc/.045))*.55+.45
mu*=.105/np.sqrt((mu**2).mean())*10**(-11/20);mu*=du[:,None]
m=mu+fx+vo[:,None];f=int(.35*SR);m[-f:]*=np.linspace(1,.0,f)[:,None]
def wr(x,p):subprocess.run(['ffmpeg','-v','error','-y','-f','f32le','-ar',str(SR),'-ac','2','-i','-','-c:a','pcm_s24le',p],input=np.ascontiguousarray(x.astype('f4')).tobytes(),check=True)
wr(m,'mix2_raw.wav');subprocess.run('ffmpeg -v error -y -i mix2_raw.wav -af "loudnorm=I=-14.5:TP=-1.5:LRA=11:linear=false,aresample=48000" -c:a pcm_s24le mix2.wav',shell=True,check=True)
r=lambda x:20*np.log10(np.sqrt((x**2).mean())+1e-9);act=np.abs(vo)>.004
print('voz',r(vo[act]),'musica durante voz',r(mu[act]),'efectos pico',20*np.log10(np.abs(fx).max()),'voz pico',20*np.log10(np.abs(vo).max()))
