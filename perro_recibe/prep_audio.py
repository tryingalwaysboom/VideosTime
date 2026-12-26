import numpy as np, wave, json, sys
w=wave.open('voz.wav'); sr=w.getframerate(); x=np.frombuffer(w.readframes(w.getnframes()),dtype=np.int16).astype(np.float32)/32768
hop=int(sr*0.01); n=len(x)//hop
rms=np.sqrt((x[:n*hop].reshape(n,hop)**2).mean(1)); db=20*np.log10(rms+1e-6)
sil=db<-38
runs=[];i=0
while i<n:
    if sil[i]:
        j=i
        while j<n and sil[j]: j+=1
        runs.append((i*0.01,j*0.01)); i=j
    else: i+=1
KEEP=float(sys.argv[1])
cuts=[]   # (inicio_corte, fin_corte) en tiempo original
for a,b in runs:
    if a<0.02: cuts.append((0.0,max(0.0,b-0.04))); continue
    if b-a>KEEP+0.06: cuts.append((a+KEEP/2,b-KEEP/2))
print('pausas',len(runs),'recortadas',len(cuts),'quitado',round(sum(b-a for a,b in cuts),2))
keep=np.ones(len(x),bool)
for a,b in cuts: keep[int(a*sr):int(b*sr)]=False
y=x[keep]; d=len(y)/sr; print('dur tras recorte',round(d,2))
ww=wave.open('voz_cut.wav','w'); ww.setnchannels(1); ww.setsampwidth(2); ww.setframerate(sr); ww.writeframes((y*32767).astype(np.int16).tobytes())
json.dump({'cuts':cuts,'dur':d},open('cuts.json','w'))
