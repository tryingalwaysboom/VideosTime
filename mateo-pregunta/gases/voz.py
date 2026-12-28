import json,subprocess,numpy as np
from scipy.io import wavfile
SR=48000;D=__import__('os').path.join(__import__('os').path.dirname(__import__('os').path.abspath(__file__)),'..','..','descargas','gas','')
def load(f):return np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',D+f,'-ac','1','-ar',str(SR),'-f','f32le','-'],capture_output=True).stdout,np.float32).copy()
A={k:load(k+'.mp3') for k in'MN'};W={k:json.load(open(D+k+'_w.json')) for k in'MN'}
def lines(k,starts):
    L=[];cur=None;tag=False
    for w in W[k]:
        if w.get('type')!='word':continue
        t=w['text']
        if t.startswith('['):tag=not t.endswith(']');continue
        if tag:tag=not t.endswith(']');continue
        if t in starts and starts[t]>0:
            starts[t]-=1;cur=[];L.append(cur)
        cur.append(w)
    return L
M=lines('M',{'Me':1,'¡Me':1,'¡¿En':1,'No…':1,'Señor…':1})
N=lines('N',{'Ese':1,'Y':1,'Directo':1,'Sí.':1})
assert (len(M),len(N))==(5,4),(len(M),len(N))
# limites de cada frase: en mitad del silencio real mas largo entre frase y frase (las marcas de tiempo no bastan)
def bordes(k,LL):
    x=A[k];n=240;q=np.sqrt((x[:len(x)//n*n].reshape(-1,n)**2).mean(1));B=[0.0]
    for p_,s_ in zip(LL,LL[1:]):
        a=int(p_[-1]['start']*200);b=int(s_[0]['end']*200);best=(0,0);i=a
        while i<b:
            if q[i]<.0012:
                j=i
                while j<b and q[j]<.0012:j+=1
                best=max(best,(j-i,(i+j)/2/200));i=j
            else:i+=1
        print(k,p_[-1]['text'],'|',s_[0]['text'],'silencio',best[0]*5,'ms en',best[1]);assert best[0]>=8
        B.append(best[1])
    return B+[len(x)/SR]
BD={'M':bordes('M',M),'N':bordes('N',N)}
BD['N'][3]=9.72  # medido: la risita y el «Sí» van de 9,88 a 10,32
for w_,a_,b_ in((N[3][0],9.90,10.33),(N[3][1],10.61,10.88)):w_['start']=a_;w_['end']=b_
# orden: (quien, linea, pausa antes)
O=[('M',0,.0),('N',0,.12),('M',1,.10),('N',1,.12),('M',2,.10),('N',2,.14),('M',3,.12),('N',3,.62),('M',4,.45)]
def rms(x):n=240;m=len(x)//n;return np.sqrt((x[:m*n].reshape(m,n)**2).mean(1))
out=[];words=[];t=.06;G=.17
for li,(k,i,pre) in enumerate(O):
    L=(M if k=='M' else N)[i];x=A[k];a,b=BD[k][i],BD[k][i+1]
    s=x[int(a*SR):int(b*SR)];s=s/(np.sqrt((s[np.abs(s)>.02]**2).mean())+1e-9)*(.125 if k=='N' else .115)
    q=rms(s)<.003;keep=np.ones(len(s),bool);p=0
    while p<len(q):
        if q[p]:
            e=p
            while e<len(q) and q[e]:e+=1
            Ln=(e-p)*240;lim=int((.03 if p==0 or e==len(q) else G)*SR)
            if Ln>lim:
                if p==0:keep[:e*240-lim]=False
                elif e==len(q):keep[p*240+lim:]=False
                else:c=(p+e)*120;d=(Ln-lim)//2;keep[c-d:c+d]=False
            p=e
        else:p+=1
    mp=np.cumsum(keep);y=s[keep].copy();n=int(.008*SR);y[:n]*=np.linspace(0,1,n);y[-n:]*=np.linspace(1,0,n);t+=pre
    f=lambda v:t+mp[min(len(mp)-1,max(0,int((v-a)*SR)))]/SR
    on=a+np.argmax(~q)*.005;L[0]['start']=min(max(on,L[0]['start']-.25),L[0]['end']-.05) if on<L[0]['end'] else L[0]['start']
    for w in L:words.append(dict(w=w['text'],a=f(w['start']),b=f(w['end']),s=k,l=li))
    out.append((t,y));t+=len(y)/SR
T=1.04;TOT=round(t/T+1.95);raw=TOT*T
buf=np.zeros(int(raw*SR)+SR)
for o,y in out:i=int(o*SR);buf[i:i+len(y)]+=y
wavfile.write('v0.wav',SR,buf[:int(raw*SR)].astype(np.float32));subprocess.run(['ffmpeg','-v','error','-y','-i','v0.wav','-af',f'atempo={T}','voz.wav'])
for w in words:w['a']=round(w['a']/T,3);w['b']=round(w['b']/T,3)
sr,v=wavfile.read('voz.wav');v=v.astype(float)/(32768 if v.dtype==np.int16 else 1)
# mismo nivel en todas las frases: ganancia por frase, suave en las pausas
F=[];cur=[]
for w in words:
    cur.append(w)
    if w['w'][-1] in '.!?…:':F.append(cur);cur=[]
if cur:F.append(cur)
def lv(a,b):
    x=v[int(a*SR):int(b*SR)];m=len(x)//960;q=(x[:m*960].reshape(m,960)**2).mean(1);q=q[q>q.max()*.03];return np.sqrt(q.mean())
P=[(f[0]['a'],f[-1]['b'],f[0]['s'],lv(f[0]['a'],f[-1]['b']),' '.join(w['w'] for w in f)) for f in F]
tg=np.median([p[3] for p in P]);X=[];Y=[]
for a_,b_,s_,l,tx in P:
    g=np.clip(tg/l,.4,4);X+=[a_-.03,b_+.02];Y+=[20*np.log10(g)]*2;print(f"{a_:6.2f} {s_} {20*np.log10(l):6.1f} dB -> {20*np.log10(l*g):6.1f}  {tx}")
X=np.maximum.accumulate(X);v=v*10**(np.interp(np.arange(len(v))/SR,X,Y)/20)
# picos sueltos: limitador suave
e0=np.sqrt(np.convolve(v**2,np.ones(1440)/1440,'same'));lim=np.maximum(e0*4.2,.05);v=np.where(np.abs(v)>lim,np.sign(v)*(lim+(np.abs(v)-lim)*.15),v)
v=np.clip(v,-.98,.98);wavfile.write('voz.wav',SR,v.astype(np.float32));n=SR//30
env=[float(np.sqrt((v[i*n:(i+1)*n]**2).mean()+1e-12)) if i*n<len(v) else 0 for i in range(TOT*30)]
json.dump(dict(w=words,env=[round(min(1,e/.16),3) for e in env],T=TOT),open('words.json','w'),ensure_ascii=False)
print('raw',raw,'tot',TOT,'tempo',T)
print(' '.join(f"{i}:{w['w']}@{w['a']:.2f}" for i,w in enumerate(words)))
