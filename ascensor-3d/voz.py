import json,subprocess,numpy as np
from scipy.signal import butter,sosfilt
from scipy.io import wavfile
SR=48000;D='/home/claude/videostime/descargas/ascensor_p1/'
def load(f):
    return np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',D+f,'-ac','1','-ar',str(SR),'-f','f32le','-'],capture_output=True).stdout,np.float32).copy()
N,P=load('N.mp3'),load('P.mp3');jn,jp=[json.load(open(D+f)) for f in('N.json','P.json')]
fix={'3':'tres','6,':'seis,','2.':'dos.','3,':'tres,','4,':'cuatro,','5,':'cinco,','10':'diez','Hola':'O la'}
for w in jn:
    if w['p']=='Piso' and 54.3<w['inicio']<54.5:w['inicio']=54.86
seq=[('N',0,31.95),('P',0,5.25),('N',32.1,46.2),('P',6.4,11.2),('N',46.45,54.36),('P',12.17,13.0),('N',54.5,78.5)]
TEMPO=1.05;GAP=.30;out=[];words=[];t=0
def rms(x):n=480;m=len(x)//n;return np.sqrt((x[:m*n].reshape(m,n)**2).mean(1))
PRE={('P',0):.18,('N',32.1):.42,('P',6.4):.30,('N',46.45):.38,('P',12.17):.55,('N',54.5):.55}
for s,a,b in seq:
    src,js=(N,jn) if s=='N' else (P,jp);x=src[int(a*SR):int(b*SR)];x=x/(np.sqrt((x[np.abs(x)>.02]**2).mean())+1e-9)*.13
    keep=np.ones(len(x),bool);q=rms(x)<.0035;i=0
    while i<len(q):
        if q[i]:
            j=i
            while j<len(q) and q[j]:j+=1
            L=(j-i)*480;lim=int(GAP*SR) if 0<i and j<len(q) else int(.03*SR)
            if L>lim:c=(i*480+j*480)//2;d=(L-lim)//2;keep[c-d:c+d]=False
            i=j
        else:i+=1
    mp=np.cumsum(keep)
    y=x[keep]
    # suavizar uniones
    ed=np.where(np.diff(keep.astype(int))==-1)[0]
    if s=='P' and a<12:
        y=sosfilt(butter(3,[330,3000],'band',fs=SR,output='sos'),y);y=np.tanh(y*5)*.24;y=y+np.random.default_rng(1).normal(0,.0035,len(y))
    if s=='P' and a>12:
        y=np.concatenate([y,np.zeros(int(.35*SR))]);e=y.copy()
        for d,g in((.021,.5),(.043,.4),(.081,.3),(.13,.2)):n=int(d*SR);e[n:]+=y[:-n]*g
        y=e*1.05
    t+=PRE.get((s,a),0)
    for w in js:
        if a-.01<=w['inicio']<b-.05:
            f=lambda v:t+mp[min(len(mp)-1,max(0,int((v-a)*SR)))]/SR
            words.append(dict(w=fix.get(w['p'],w['p']),a=f(w['inicio']),b=f(w['fin']),s=s))
    out.append((t,y));t+=len(y)/SR
T=t+.2;buf=np.zeros(int(T*SR)+SR)
for o,y in out:i=int(o*SR);buf[i:i+len(y)]+=y
buf=buf[:int(T*SR)];wavfile.write('v0.wav',SR,buf.astype(np.float32))
subprocess.run(['ffmpeg','-v','error','-y','-i','v0.wav','-af',f'atempo={TEMPO}','voz.wav'])
for w in words:w['a']=round(w['a']/TEMPO,3);w['b']=round(w['b']/TEMPO,3)
json.dump(words,open('words.json','w'),ensure_ascii=False);print('dur',T/TEMPO)
print(' '.join(f"{i}:{w['w']}@{w['a']:.2f}" for i,w in enumerate(words)))
