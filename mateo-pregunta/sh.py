import br,sys,io,base64,time
from PIL import Image
m=sys.argv[1];A=[float(a) for a in sys.argv[2:]];t0=time.time();b,g=br.start(m)
e=g.evaluate('window.err')
if e:print(e);sys.exit()
print('carga',round(time.time()-t0,1));F=[];t0=time.time()
for a in A:F.append(Image.open(io.BytesIO(base64.b64decode(g.evaluate(f'M.frame({a})').split(',')[1]))))
print('s/f',round((time.time()-t0)/len(A),2));n=min(5,len(A));w,h=(400,711) if len(A)<=5 else (330,587);W=Image.new('RGB',(w*n,h*(-(-len(A)//n))))
for i,f in enumerate(F):W.paste(f.resize((w,h),Image.LANCZOS),(i%n*w,i//n*h));f.save(f'f{i:02d}.jpg',quality=93)
W.save('c.jpg',quality=90);b.close()
