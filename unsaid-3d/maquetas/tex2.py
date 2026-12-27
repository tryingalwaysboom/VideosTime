from PIL import Image,ImageFilter
import numpy as np
def noise(w,h,seed,o=5):
    r=np.random.default_rng(seed);a=0
    for k in range(o):a=a+np.array(Image.fromarray(r.normal(0,1,(3*2**k,5*2**k)).astype('f4')).resize((w,h),3))/1.7**k
    return a
def sky(n,top,bot,cl,seed,am):
    w,h=1400,2000;t=np.linspace(0,1,h)[:,None,None]**.8;a=np.array(top)*(1-t)+np.array(bot)*t+np.zeros((h,w,1))
    c=(noise(w,h//2,seed)-.35).clip(0,1.2)/1.2;c=np.array(Image.fromarray(c.astype('f4')).resize((w,h)))[...,None]*am;a=a*(1-c)+np.array(cl)*c
    Image.fromarray(a.clip(0,255).astype('u1')).save(f'tex/{n}.png')
sky('sky1',(52,124,206),(255,196,120),(255,238,214),3,.4);sky('sky2',(74,132,200),(250,196,150),(250,232,214),8,.4)
r=np.random.default_rng(2);w,h=1800,2400;t=np.linspace(0,1,h)[:,None,None];a=np.array((10,16,40))*(1-t)+np.array((40,56,104))*t+np.zeros((h,w,1))
im=np.zeros((h,w));
for i in range(420):im[r.integers(0,h),r.integers(0,w)]=r.uniform(.3,1)
im=np.array(Image.fromarray((im*255).astype('u1')).filter(ImageFilter.GaussianBlur(1.6)),'f4');a=a+(im/im.max()*230)[...,None]
Image.fromarray(a.clip(0,255).astype('u1')).save('tex/night.png')
