import br,sys,base64,time
from PIL import Image
import io
b,g=br.start('main.js');ts=[float(a) for a in sys.argv[1:]] or None
if g.evaluate('window.err'):print(g.evaluate('window.err'));sys.exit()
c=g.evaluate('M.cuts')+[63]
print([round(x,2) for x in c]);
if not ts:ts=[(a*.45+d*.55) for a,d in zip(c,c[1:])]
t0=time.time();F=[]
for t in ts:F.append(Image.open(io.BytesIO(base64.b64decode(g.evaluate(f'M.frame({t})').split(',')[1]))))
print((time.time()-t0)/len(ts),'s/fotograma')
n=9 if len(ts)>12 else min(6,len(ts));w,h=(270,480) if len(ts)>12 else (430,764);W=Image.new('RGB',(w*n,h*(-(-len(F)//n))))
for i,f in enumerate(F):W.paste(f.resize((w,h)),(i%n*w,i//n*h));f.save(f'/home/claude/w/f{i:02d}.jpg')
W.save('/home/claude/w/c.jpg',quality=88);b.close()
