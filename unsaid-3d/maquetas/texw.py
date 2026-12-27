import comp as c,cv2,json,numpy as np
from tl import *
o='/home/claude/w/tex/'
w=lambda n,a:cv2.imwrite(o+n+'.png',a)
for k in dict.fromkeys(s[1] for s in SEQ):w('cal_%s%s'%k,cv2.resize(c.calt(k),(670,400),interpolation=cv2.INTER_AREA))
L=len(c.MSG)
for i in range(L+1):w(f'chat{i:02d}',c.chat(c.MSG[:i],i>0))
w('chatcur',c.chat('',True));w('stamp',c.STAMP);w('thL',c.TH['L']);w('thR',c.TH['R'])
h=np.zeros((1600,1200,4),'u1');h[...,:3]=(92,46,36);h[...,3]=c.HAND;w('hand',h)
for i in range(1,13):w(f'scr{i:02d}',c.scrib(i/12))
json.dump(dict(SEG={k:v[:2] for k,v in SEG.items()},words=words,SEQ=SEQ,ST=STAMP_T,TOT=TOT,L=L,EXT=[[int(a),int(b)] for a,b in c.EXT],ROW=c.ROW),open('/home/claude/w/tl.json','w'))
