import numpy as np, soundfile as sf, subprocess, random, os, sys
from scipy import signal
import pyloudnorm as pyln
from common import *
IND=os.environ['AIN']; OUTD=os.environ['WORK']
SR=44100; N=int(DUR*SR)
rs=np.random.RandomState(3)
voice=np.zeros(N)
for st,f in zip(STARTS,FILES):
    subprocess.run(['ffmpeg','-y','-loglevel','error','-i',f'{IND}/{f}.mp3','-ar',str(SR),'-ac','1',f'{OUTD}/{f}.wav'],check=True)
    y,_=sf.read(f'{OUTD}/{f}.wav'); i=int(st*SR)
    if f=='l06':
        y=y[:int(2.32*SR)].copy(); y[-int(0.06*SR):]*=np.linspace(1,0,int(0.06*SR))
    voice[i:i+len(y)]+=y[:N-i]
m=pyln.Meter(SR); ld=m.integrated_loudness(voice); voice*=10**((-16-ld)/20)
print('voice LUFS before',round(ld,1),'peak',round(np.abs(voice).max(),3))
sfx=np.zeros(N)
def add(t,a):
    i=int(t*SR); a=a[:max(0,N-i)]; sfx[i:i+len(a)]+=a
def whoosh(t,dur,f0,f1,amp):
    n=int(dur*SR); noise=rs.randn(n); out=np.zeros(n); zi=None
    for i in range(0,n,512):
        fc=f0*(f1/f0)**(i/n)
        sos=signal.butter(2,[max(fc*0.6,60),min(fc*1.6,SR/2-200)],btype='band',fs=SR,output='sos')
        if zi is None: zi=np.zeros((sos.shape[0],2))
        seg,zi=signal.sosfilt(sos,noise[i:i+512],zi=zi); out[i:i+512]=seg
    env=np.sin(np.pi*np.arange(n)/n)**1.6; out*=env; out/=np.abs(out).max()+1e-9; add(t,out*amp)
def tick(t,amp):
    n=int(0.014*SR); tt=np.arange(n)/SR
    s=np.sin(2*np.pi*(1700+rs.rand()*900)*tt)*np.exp(-tt*450)+0.6*rs.randn(n)*np.exp(-tt*650); add(t,s*amp)
def pop(t,amp,f0=420,f1=1100):
    n=int(0.13*SR); tt=np.arange(n)/SR; f=f0+(f1-f0)*np.minimum(tt/0.08,1); ph=2*np.pi*np.cumsum(f)/SR
    add(t,np.sin(ph)*np.exp(-tt*32)*amp)
def note(t,f,amp,dec=6):
    n=int(1.0*SR); tt=np.arange(n)/SR; s=(np.sin(2*np.pi*f*tt)+0.3*np.sin(2*np.pi*2*f*tt))*np.exp(-tt*dec)*np.minimum(tt/0.004,1); add(t,s*amp)
def rise(t,dur,f0,f1,amp):
    n=int(dur*SR); tt=np.arange(n)/SR; f=f0*(f1/f0)**(tt/dur); ph=2*np.pi*np.cumsum(f)/SR
    s=np.sin(ph)*(0.6+0.4*np.sin(2*np.pi*7*tt))*np.minimum(tt/0.3,1)*np.minimum((dur-tt)/0.2,1); add(t,s*amp)
# gancho: golpe inicial, barrido de revelado a los 2.2 s y pasadas del deslizador
pop(0.0,0.5,300,900); whoosh(0.0,0.35,500,2500,0.35)
whoosh(2.15,0.5,500,3200,0.45); pop(2.45,0.45,400,1000)
whoosh(2.7,0.6,900,2200,0.2); whoosh(3.35,0.7,2200,900,0.2); whoosh(4.05,0.6,900,2000,0.18)
whoosh(5.1,0.35,700,2500,0.3)
whoosh(7.3,0.55,2200,500,0.4); pop(7.95,0.5,500,900)
for i,ch in enumerate(PROMPT):
    if ch!=' ' and i%2==0: tick(CT[i],0.30)
for k,(ph,t0,t1) in enumerate(HL): pop(t0,0.28,700,1300)
whoosh(SEND_T-0.05,0.45,700,3500,0.45); pop(SEND_T,0.55,350,1000)
rise(17.9,5.0,220,880,0.09)
for th in (0.2,0.5,0.8): note(17.9+th*5.0,1318.5,0.30)
for k,f in enumerate((1046.5,1318.5,1568,2093)): note(23.0+k*0.07,f,0.4,5)
whoosh(22.95,0.5,600,3500,0.4); whoosh(23.35,0.45,900,2800,0.3)
whoosh(24.1,0.8,400,2600,0.4); whoosh(25.0,0.7,2600,500,0.35)
whoosh(27.4,0.4,700,2500,0.3)
pk=np.abs(sfx).max(); sfx*=0.16/pk
mus=np.zeros(N); t=np.arange(N)/SR
chords=[[110,164.81,220,261.63],[87.31,130.81,174.61,220],[130.81,196,261.63,329.63],[98,146.83,196,246.94]]*2
for k,ch in enumerate(chords):
    a=int(k*4*SR); b=min(N,int((k*4+4.6)*SR)); n=b-a; tt=np.arange(n)/SR
    env=np.minimum(tt/0.8,1)*np.minimum((n/SR-tt)/1.0,1)
    for f in ch: mus[a:b]+=(np.sin(2*np.pi*f*tt)+np.sin(2*np.pi*f*1.004*tt)+0.25*np.sin(2*np.pi*2*f*tt))*env*0.2
    for j in range(8):
        tn=k*4+j*0.5; f=ch[j%4]*2
        i=int(tn*SR); nn=int(0.45*SR); ttn=np.arange(nn)/SR
        s=np.sin(2*np.pi*f*ttn)*np.exp(-ttn*7)*0.35; e=min(N,i+nn); mus[i:e]+=s[:e-i]
sos=signal.butter(2,2500,btype='low',fs=SR,output='sos'); mus=signal.sosfilt(sos,mus)
rms=np.sqrt((mus**2).mean()); mus*=10**(-31/20)/rms
mix=voice+sfx+mus
mix*=np.minimum(1,np.minimum(t/0.01+1e-9,1)); mix[-int(0.3*SR):]*=np.linspace(1,0,int(0.3*SR))
pk=np.abs(mix).max()
if pk>0.95: mix*=0.95/pk
print('peaks voice',round(np.abs(voice).max(),3),'sfx',round(np.abs(sfx).max(),3),'music rms dB',round(20*np.log10(np.sqrt((mus**2).mean())),1),'mix peak',round(np.abs(mix).max(),3),'mix LUFS',round(m.integrated_loudness(mix),1))
sf.write(f'{OUTD}/mix.wav',np.stack([mix,mix],1),SR,subtype='PCM_16')
