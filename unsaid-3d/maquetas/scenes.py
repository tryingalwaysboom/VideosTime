import sys;sys.path.insert(0,'.')
from lib import *
import random
YOU=(.10,.25,.38);FR=(.78,.36,.05);HY=(.09,.045,.02);HF=(.33,.10,.03)
def brass():return mat('brass',(.78,.52,.2),.28,1)
def wallD(x0,x1,z0,z1,y=2.6,seed=1,skip=None,W=.92,H=.5,rx=0):
    r=random.Random(seed);wd=mat('wdark',(1,1,1),.42,tex='wdark',scale=.6,coat=.25);wm=mat('wmid',(1,1,1),.4,tex='wmid',scale=.7,coat=.3)
    root=empty((0,y,0),(0,0,rx));box(((x0+x1)/2,.35,(z0+z1)/2),(x1-x0+.3,.5,z1-z0+.3),wd,.01,par=root)
    nx=int((x1-x0)/W);nz=int((z1-z0)/H);bm=None;kn=None
    for i in range(nx):
        for j in range(nz):
            if skip and (i,j) in skip:continue
            X=x0+(i+.5)*W;Z=z0+(j+.5)*H
            if bm is None:
                b=box((X,.06,Z),(W-.07,.12,H-.07),wm,.018,par=root);bm=b;f=box((X,-.012,Z+.06),(.44,.02,.2),brass(),.008,par=root);kf=f;k=lathe((X,0,Z-.12),[(.018,0),(.018,.05),(.045,.07),(.05,.09),(.03,.11)],brass(),24,par=root);k.rotation_euler=(math.pi/2,0,0);kn=k
            else:
                for src,loc in((bm,(X,.06,Z)),(kf,(X,-.012,Z+.06)),(kn,(X,0,Z-.12))):
                    o=src.copy();bpy.context.collection.objects.link(o);o.location=loc
            q=(i*5+j*3+seed)%16;plane((X,-.0235,Z+.06),.40,.16,mat(f'lab{q}',(1,1,1),.8,tex=f'lab{q}'),(math.pi/2,0,0),par=root)
    return root
def lamp(loc,e=60,rz=0):
    r=empty(loc,(0,0,rz));b=brass();lathe((0,0,0),[(.3,0),(.3,.04),(.22,.07),(.05,.1),(.035,.14)],b,par=r);cyl((0,0,.62),.03,1.1,b,par=r)
    g=mat('green',(.01,.16,.07),.12,coat=1);bpy.ops.mesh.primitive_cylinder_add(vertices=48,radius=.2,depth=.95,rotation=(0,math.pi/2,0));o=bpy.context.object
    o.location=(0,-.08,1.2);import bmesh;bm=bmesh.new();bm.from_mesh(o.data)
    bmesh.ops.bisect_plane(bm,geom=bm.verts[:]+bm.edges[:]+bm.faces[:],plane_co=(0,0,0),plane_no=(1,0,0),clear_outer=False,clear_inner=False)
    dl=[f for f in bm.faces if f.calc_center_median().x>.02 and len(f.verts)<10] ;bmesh.ops.delete(bm,geom=dl,context='FACES');bm.to_mesh(o.data)
    fin(o,g,0,True,r);so=o.modifiers.new('s','SOLIDIFY');so.thickness=.012
    cyl((0,-.08,1.17),.045,.7,mat('bulb',(1,.72,.38),.3,emit=14),(0,math.pi/2,0),par=r)
    c,s=math.cos(rz),math.sin(rz);area((loc[0]+.1*s,loc[1]-.1*c,loc[2]+1.1),(loc[0]+.35*s,loc[1]-.5*c,loc[2]),.7,e,(1,.70,.38),.2);return r
def desk(t='env',letter=False):
    world((.10,.14,.24),.35);box((0,.4,-.1),(9,9,.2),mat('wdesk',(1,1,1),.5,tex='wdesk',scale=.5,coat=.12),.03)
    wallD(-4.6,4.6,.0,5.5,3.0);lamp((1.02,1.05,0),75,-.25)
    area((-4,-2,4),(0,0,.4),2.5,55,(.55,.70,1))
    for k,(w,h,c) in enumerate(((1.5,.2,(.28,.06,.05)),(1.35,.16,(.05,.13,.17)),(1.4,.18,(.36,.24,.08)))):
        z=[0,.2,.36][k];box((-1.0,1.3,z+h/2),(w,1.0,h),mat('bk%d'%k,c,.55),.02,(0,0,.06*(k-1)));box((-1.0,1.29,z+h/2),(w-.02,1.01,h-.05),mat('pg',(.82,.76,.62),.8),.01,(0,0,.06*(k-1)))
    cyl((-1.05,1.25,.66),.13,.22,mat('mug',(.55,.12,.08),.25,coat=1))
    if not letter:
        e=envelope((0,.42,.432),(1.16,0,.0),1.40,t);area((-1.3,-2.6,2.6),(0,.42,.5),1.0,62,(1,.80,.55));box((0,.80,.3),(.9,.35,.6),mat('wdark',(1,1,1),.42,tex='wdark',scale=.6,coat=.25),.03)
        # sello de goma
        cyl((-.72,-.25,.045),.13,.09,mat('rub',(.35,.03,.03),.5));lathe((-.72,-.25,.09),[(.11,0),(.1,.05),(.05,.1),(.045,.2),(.09,.28),(.085,.36),(.03,.4)],mat('wlight',(1,1,1),.35,tex='wlight',scale=1.2,coat=.4));
        box((.72,-.18,.035),(.42,.3,.07),mat('tin',(.05,.06,.07),.35,.7),.02,(0,0,-.3));box((.72,-.18,.072),(.34,.22,.01),mat('ink',(.4,.02,.02),.9),.002,(0,0,-.3))
        return e
def window(x,y,z,w,h,rot=0):
    f=mat('white',(.85,.82,.76),.5)
    for a,b,c,d in((0,h/2,w+.12,.1),(0,-h/2,w+.12,.1),(-w/2,0,.1,h),(w/2,0,.1,h),(0,0,.05,h),(0,0,w,.05)):box((x+a,y,z+b),(c,.12,d),f,.01)
    plane((x,y+.06,z),w,h,mat('sky',(.62,.80,1),.5,emit=2.2),(math.pi/2,0,0))
def room(wall,floor='wlight',W=7,D=4,H=5):
    box((0,-4,-.1),(W,D+8,.2),mat(floor,(1,1,1),.45,tex=floor,scale=.6,coat=.15),.02);m=mat(wall,(1,1,1),.8,tex=wall,scale=1)
    w=plane((0,D/2,H/2),W,H,m,(math.pi/2,0,0));box((0,D/2-.04,.12),(W,.08,.24),mat('white',(.85,.82,.76),.5),.02);return w
def back(t,y,w,h,z,e=1.0):plane((0,y,z),w,h,mat('B'+t,(1,1,1),1,tex=t,emit=e),(math.pi/2,0,0))
S={}
def sc(f):S[f.__name__]=f;return f
@sc
def s1():
    e=desk('env');bpy.context.view_layer.update()
    return [('a',cam('a',(.16,-3.9,1.75),(.02,.42,.27),50,4)),('b',cam('b',(-.04,-3.45,1.45),(.0,.42,.33),50,4))],{'env':quad(e,1.40,.91,(0,0,.017))},{}
@sc
def s2():   # dos amigos en un banco, bajo un arbol
    world((.55,.72,.95),.55);back('sky1',13,26,14,3.4,.55);sun((.95,.25,-.7),4.2,(1,.80,.52));g=mat('grass',(.20,.34,.08),.9,bump=14)
    lathe((0,1,-1.02),[(7,0),(6.6,.6),(5,.92),(2.5,1.0),(.01,1.02)],g,96)
    r=random.Random(5);gm=mat('gr2',(.30,.44,.10),.8)
    base=bpy.data.meshes.new('blade');base.from_pydata([(-.012,0,0),(.012,0,0),(0,.02,.13)],[],[(0,1,2)]);base.materials.append(gm)
    for i in range(2600):
        a=r.random()*6.28;R=3.6*math.sqrt(r.random());o=bpy.data.objects.new('g',base);bpy.context.collection.objects.link(o);o.location=(R*math.cos(a),.6+R*math.sin(a),-.05);o.rotation_euler=(r.uniform(-.4,.4),0,r.random()*6.28);o.scale=(1,1,r.uniform(.6,1.5))
    w=mat('wlight',(1,1,1),.5,tex='wlight',scale=.8)
    for k in range(3):box((0,.02+.22*k-.2,.45),(2.1,.19,.07),w)
    for k in range(2):box((0,.42,.72+.24*k),(2.1,.06,.18),w)
    for s in(-1,1):box((s*.85,.05,.2),(.09,.55,.44),mat('iron',(.03,.03,.03),.4,.8));box((s*.85,.47,.7),(.08,.06,.7),mat('iron'))
    doll((-.36,-.02,.485),YOU,HY,.22,.82,(0,.06),mood=1.6);doll((.36,-.02,.485),FR,HF,-.22,.82,(0,-.06),True,mood=1.6)
    tube([(1.55,1.5,-.1),(1.5,1.5,1.0),(1.35,1.5,2.1),(1.0,1.45,3.0)],.17,mat('bark',(.16,.09,.05),.9,bump=9))
    lf=[mat('lf%d'%i,c,.7) for i,c in enumerate(((.62,.26,.03),(.74,.38,.05),(.50,.16,.03)))]
    lm=[]
    for m in lf:
        me=bpy.data.meshes.new('leaf');me.from_pydata([(0,-.09,0),(.055,0,.012),(0,.1,0),(-.055,0,.012)],[],[(0,1,2,3)]);me.materials.append(m);lm.append(me)
    for i in range(4200):
        c=r.choice([(1.0,1.4,3.3,1.05),(.1,1.5,3.55,.95),(1.8,1.6,3.1,.9),(-.7,1.6,3.2,.7)]);v=Vector((r.gauss(0,1),r.gauss(0,1),r.gauss(0,1))).normalized()*c[3]*r.uniform(.72,1.02);o=bpy.data.objects.new('l',r.choice(lm));bpy.context.collection.objects.link(o);o.location=(c[0]+v.x,c[1]+v.y,c[2]+v.z*.72);o.rotation_euler=(r.random()*6,r.random()*6,r.random()*6);o.scale=(1.3,)*3
    for i in range(90):
        o=bpy.data.objects.new('l',r.choice(lm));bpy.context.collection.objects.link(o);o.location=(r.uniform(-2.4,2.6),r.uniform(-1.6,2.2),.07);o.rotation_euler=(r.uniform(-.3,.3),r.uniform(-.3,.3),r.random()*6)
    return [('a',cam('a',(-.20,-6.5,1.70),(.0,.1,.74),50,3.2)),('b',cam('b',(.10,-5.7,1.55),(.0,.1,.80),50,3.2))],{},{}
@sc
def s3():   # la mudanza
    world((.60,.74,.95),.5);back('sky2',13,26,14,3.4,.55);sun((.9,.3,.6),3.6,(1,.82,.58));box((0,2,-.1),(16,14,.2),mat('road',(.20,.20,.21),.9,bump=30),.02);box((-1.3,1.6,.04),(3.0,14,.1),mat('side',(.55,.52,.47),.85,bump=12),.02)
    # casa
    box((-1.7,4.2,1.4),(2.6,2,2.8),mat('hs',(.72,.60,.42),.8),.03);
    for s in(-1,1):box((-1.7,4.2+s*.62,3.15),(2.9,1.7,.12),mat('roof',(.36,.10,.06),.7),.02,(s*-.62,0,0))
    box((-1.7,3.17,.75),(.62,.06,1.3),mat('door',(.10,.24,.22),.5));sph((-1.5,3.12,.75),.035,brass())
    for x in(-2.5,-.9):box((x,3.18,1.55),(.5,.05,.6),mat('win',(1,.75,.4),.3,emit=1.2))
    # camion
    t=empty((.95,2.3,0),(0,0,.0));tr=mat('truck',(.80,.74,.62),.4,coat=.4);cb=mat('cab',(.62,.13,.07),.3,coat=.7)
    box((0,0,1.15),(1.35,2.4,1.6),tr,.05,par=t);box((0,1.75,.85),(1.3,.9,1.0),cb,.12,par=t);box((0,-1.21,1.15),(1.2,.03,1.42),mat('dk',(.05,.04,.035),.9),.01,par=t)
    for x in(-.66,.66):
        for y in(-.75,1.6):cyl((x,y,.28),.28,.18,mat('tire',(.02,.02,.02),.8),(0,math.pi/2,0),.03,par=t)
    cd=mat('card',(.55,.36,.18),.85);tp=mat('tape',(.75,.62,.42),.4)
    for x,y,z,s,rz in((.65,.98,.63,.5,.1),(1.2,1.0,.60,.44,-.15),(.72,1.0,1.1,.42,.25),(1.3,.35,.25,.5,.2),(.5,.2,.22,.42,-.2)):box((x,y,z),(s,s,s*.9),cd,.012,(0,0,rz));box((x,y,z),(s*1.004,s*.16,s*.904),tp,.004,(0,0,rz))
    doll((.98,-.42,0),FR,HF,-.55,.8,(0,0),True,mood=-1);doll((-.42,-.35,.09),YOU,HY,.55,.8,mood=-1.4)
    return [('a',cam('a',(.22,-6.5,1.9),(.27,.3,.72),50,3.5)),('b',cam('b',(.12,-6.0,1.75),(.27,.3,.75),50,3.5))],{},{}
@sc
def s4():   # el bebe
    world((.10,.13,.28),.5);room('wallblue','wmid');window(-.95,1.95,2.35,1.0,1.4);area((-.95,1.7,2.4),(0,0,.5),1,38,(.55,.72,1));point((1.25,1.2,1.62),26,(1,.62,.3),.14)
    cyl((1.25,1.2,.45),.3,.9,mat('wlight',(1,1,1),.4,tex='wlight',scale=.8));lathe((1.25,1.2,1.38),[(.3,0),(.17,.42)],mat('shade',(1,.72,.42),.8,emit=1.6));cyl((1.25,1.2,1.12),.04,.5,brass())
    cyl((0,.1,.008),1.35,.016,mat('rug',(.70,.52,.42),.95,bump=30))
    w=mat('white',(.85,.82,.76),.5);x0,y0=.42,.55
    for z in(.35,1.02):
        for s in(-1,1):box((x0,y0+s*.4,z),(1.3,.06,.06),w);box((x0+s*.65,y0,z),(.06,.8,.06),w)
    for i in range(11):
        for s in(-1,1):cyl((x0-.6+i*.12,y0+s*.4,.68),.016,.66,w)
    for a in(-1,1):
        for b in(-1,1):cyl((x0+a*.65,y0+b*.4,.55),.035,1.1,w)
    box((x0,y0,.42),(1.24,.76,.14),mat('mat',(.8,.8,.82),.9),.05);box((x0+.1,y0,.52),(.8,.66,.12),mat('blk2',(.72,.42,.2),.95),.05);sph((x0-.38,y0-.05,.62),.13,mat('sk',(.86,.62,.45),.5,sss=.1))
    # movil
    hub=(x0-.05,y0,1.95);tube([(x0+.65,y0+.4,1.05),(x0+.66,y0+.4,2.2),(x0+.3,y0+.2,2.38),(hub[0],hub[1],2.3)],.018,w);cyl((hub[0],hub[1],2.12),.006,.36,w)
    m=empty(hub);tor((0,0,0),.36,.014,w,par=m)
    for i in range(5):
        a=i*1.2566;p=(.36*math.cos(a),.36*math.sin(a));cyl((p[0],p[1],-.13),.004,.26,w,par=m)
        c=[(.85,.62,.15),(.75,.25,.18),(.25,.5,.62)][i%3];(sph((p[0],p[1],-.32),.085,mat('mb%d'%(i%3),c,.4),(1,.4,1),par=m) if i%2 else box((p[0],p[1],-.32),(.13,.05,.13),mat('mb%d'%(i%3),c,.4),.02,(0,.785,0),par=m))
    doll((-.62,-.1,0),YOU,HY,.75,.95,(.05,0),mood=1);
    return [('a',cam('a',(-.35,-6.0,2.3),(.02,.3,.72),50,3.2)),('b',cam('b',(.1,-5.3,2.0),(.02,.3,.76),50,3.2))],{},{}
@sc
def s5():   # un padre enfermo
    world((.30,.42,.50),.45);room('wallgreen','wlight');window(.2,1.95,2.5,1.5,1.3);area((.2,1.7,2.6),(0,-.2,.5),1.5,85,(.75,.88,1));area((-3,-3,3),(0,0,.7),1.5,45,(1,.78,.55))
    w=mat('white',(.85,.82,.76),.4);me=mat('steel',(.6,.62,.64),.3,1)
    box((.3,.45,.42),(1.95,1.0,.12),me);box((.3,.45,.56),(1.9,.96,.2),mat('mat',(.8,.8,.82),.9),.07);box((.52,.45,.70),(1.45,1.0,.16),mat('bl3',(.28,.46,.50),.95,bump=20),.07)
    for x in(-.68,1.28):box((x,.45,.75),(.05,1.0,.72),me,.02);[cyl((x,.45+s*.45,.2),.035,.4,me) for s in(-1,1)]
    box((-.42,.45,.74),(.46,.66,.16),w,.08,(0,-.28,0))
    e=doll((.42,.45,.70),(.62,.70,.72),(.62,.60,.57),0,.8,sleep=True);e.rotation_euler=(-math.pi/2+.62,0,math.pi/2+.0);e.rotation_euler=Matrix.Rotation(0,3,'X').to_euler()
    R=Matrix.Rotation(-math.radians(72),3,'Y')@Matrix.Rotation(-.15,3,'Z');e.rotation_euler=R.to_euler();e.location=(.40,.42,.72)
    cyl((1.0,1.25,1.2),.02,2.4,me);cyl((1.0,1.25,.03),.25,.04,me);box((1.0,1.2,2.2),(.26,.08,.4),mat('bag',(.75,.85,.9),.15,trans=.5),.04);tube([(1.0,1.2,2.0),(1.0,1.1,1.4),(.6,.9,1.0),(.35,.6,.86)],.01,mat('bag'))
    doll((.42,-.62,0),YOU,HY,-.85,.86,(.04,0),mood=-1.5)
    return [('a',cam('a',(-.3,-6.0,2.35),(.12,.2,.72),50,3.2)),('b',cam('b',(.2,-5.4,2.05),(.12,.2,.76),50,3.2))],{},{}
@sc
def s6():   # movil + calendario de anos
    world((.10,.14,.26),.5);room('wallred','wmid',7,4,5);w=mat('wdark',(1,1,1),.42,tex='wdark',scale=.6,coat=.3);box((0,.5,.45),(2.6,1.6,.9),w,.04);T=.9
    area((-3,-2,3.6),(0,.4,1),1.5,70,(1,.74,.46));area((2.5,-3,3),(0,.4,1),1.5,22,(.5,.68,1))
    b=empty((0,.62,T+.62),(.12*-1,0,0));box((0,.1,-.55),(1.5,.5,.14),mat('wlight',(1,1,1),.4,tex='wlight',scale=.8,coat=.3),.03,par=b);box((0,.1,0),(1.5,.2,1.0),mat('cal',(.06,.065,.075),.3,.3,coat=.5),.05,par=b);tor((-.45,-.02,.5),.06,.014,brass(),(0,math.pi/2,0),par=b);tor((.45,-.02,.5),.06,.014,brass(),(0,math.pi/2,0),par=b)
    p=plane((0,-.004,0),1.34,.8,mat('calp',(.88,.82,.68),.7),(math.pi/2,0,0),par=b)
    ph=phone((-.02,-.12,T+.09),(.35,0,.0),.52,(.5,.62,.9),.5);box((0,.02,T+.03),(.3,.5,.06),w,.02)
    cyl((.88,.35,T+.2),.15,.4,mat('gl',(.8,.9,.95),.05,trans=.95));cyl((-.9,.45,T+.11),.17,.2,mat('pot',(.62,.27,.14),.8),r2=.21)
    r=random.Random(2)
    for i in range(9):
        a=i*.7;tube([(-.9,.45,T+.2),(-.9+.1*math.cos(a),.45+.1*math.sin(a),T+.45),(-.9+.26*math.cos(a),.45+.22*math.sin(a),T+.5+.1*r.random())],.028,mat('lv',(.12,.26,.10),.5))
    bpy.context.view_layer.update()
    return [('a',cam('a',(-.18,-3.3,2.25),(0,.45,1.12),50,4)),('b',cam('b',(.05,-2.7,2.05),(0,.5,1.2),50,4))],{'cal':quad(p,1.34,.8),'scr':quad(ph,.74,1.56,(0,0,.037))},{}
@sc
def s7():   # pasillo infinito
    world((.06,.09,.17),.3);box((0,6,-.1),(4,24,.2),mat('wmid',(1,1,1),.3,tex='wmid',scale=.7,coat=.6),.01)
    a=wallD(-10,10,0,5,0,3,rx=math.pi/2);a.location=(-1.5,6,0);a.rotation_euler=(0,0,math.pi/2)
    b=wallD(-10,10,0,5,0,4,rx=-math.pi/2);b.location=(1.5,6,0);b.rotation_euler=(0,0,-math.pi/2)
    for y in range(-1,16,3):
        cyl((0,y,4.6),.012,1.2,brass());lathe((0,y,3.9),[(.32,0),(.1,.18),(.05,.22)],mat('green',(.01,.16,.07),.2,coat=1));sph((0,y,3.93),.09,mat('bulb',(1,.72,.38),.3,emit=22));point((0,y,3.75),65,(1,.66,.34),.1)
    area((0,17,2.5),(0,0,1.5),2.5,55,(.5,.7,1))
    doll((0,1.4,0),YOU,HY,math.pi,1.05);area((-1.2,-3,3.2),(0,1.4,.8),1.0,60,(1,.78,.55))
    return [('a',cam('a',(.0,-5.6,1.75),(0,2.5,1.35),42,4,7)),('b',cam('b',(.0,-3.6,1.6),(0,2.5,1.42),42,4,5))],{},{}
def drawerscene(k=1.0):
    world((.08,.11,.2),.35);wallD(-3.22,3.22,0,5,0,9,skip={(3,4)})
    wm=mat('wmid');d=empty((0,-k*1.15,2.25));box((0,.06,0),(.85,.12,.43),wm,.018,par=d);box((0,-.012,.06),(.44,.02,.2),brass(),.008,par=d);plane((0,-.0235,.06),.40,.16,mat('lab16',(1,1,1),.8,tex='lab16'),(math.pi/2,0,0),par=d)
    q=lathe((0,0,-.12),[(.018,0),(.018,.05),(.045,.07),(.05,.09),(.03,.11)],brass(),24,par=d);q.rotation_euler=(math.pi/2,0,0)
    wd=mat('wdark');box((0,.72,-.17),(.8,1.25,.03),wd,.005,par=d);[box((s*.4,.72,-.03),(.03,1.25,.3),wd,.005,par=d) for s in(-1,1)]
    r=random.Random(4);S['d']=d
    for i in range(24):
        y=.17+i*.045;box((r.uniform(-.02,.02),y,.02+r.uniform(-.02,.05)),(.70,.012,.36),mat('ev%d'%(i%3),[(.80,.70,.50),(.72,.62,.44),(.84,.77,.62)][i%3],.85),.004,(r.uniform(-.22,-.05),r.uniform(-.04,.04),0),par=d)
    if 1:S['l']=point((0,-k*.55,2.62),9*k,(1,.62,.28),.12)
    area((-2,-4,4),(0,0,2.2),1.3,150,(1,.74,.46));area((3,-3,2),(0,0,2.2),1.5,30,(.45,.62,1))
@sc
def s8():
    k=float(os.environ.get('K','1'));drawerscene(k)
    return [('a',cam('a',(.0,-4.3,3.6),(0,-.25,2.12),50,5,4.0))],{},{'anim':44}
def tower(n):
    world((.10,.14,.26),.4);box((0,.4,-.1),(9,9,.2),mat('wdesk',(1,1,1),.5,tex='wdesk',scale=.5,coat=.12),.03);wallD(-4.6,4.6,0,7.5,3.2,6);lamp((-1.15,.9,0),70,.5);area((3.5,-2.5,4.5),(0,.3,1),2,75,(.6,.74,1))
    r=random.Random(8);pm=[mat('pp%d'%i,c,.85) for i,c in enumerate(((.86,.82,.72),(.80,.74,.62),(.88,.85,.78)))]
    S['t']=[]
    for i in range(n):S['t']+=[box((.28+r.uniform(-.045,.045)+.05*math.sin(i*.16),.45+r.uniform(-.04,.04),.0+.0405*(i+.5)),(.98,.72,.036),pm[i%3],.004,(0,0,r.uniform(-.12,.12)))]
    doll((-.62,-.12,0),YOU,HY,.95,.62,(-.12,0),mood=-1)
@sc
def s9():
    n=int(os.environ.get('N','62'));tower(n)
    return [('a',cam('a',(-.05,-6.2,1.75),(.0,.3,.98),50,5))],{},{'anim':62}
@sc
def s10():   # chat + vela
    lit=os.environ.get('LIT','1')=='1';world((.07,.10,.22),.4);room('wallblue','wmid');w=mat('wmid');box((0,.3,.9),(4,2,.16),w,.04);T=.98
    area((-3,-1.5,3.6),(0,.2,1),1.5,34 if lit else 24,(.62,.74,1));area((0,-1.2,2.2),(0,.3,1),.5,3,(.6,.75,1))
    ph=phone((-.33,.10,T+.72),(math.radians(76),0,.12),.88,(.55,.65,.9),.35);box((-.33,.34,T+.05),(.5,.4,.1),mat('wdark',(1,1,1),.4,tex='wdark',scale=.6),.02)
    X,Y=.52,.02;cyl((X,Y,T+.01),.36,.02,mat('plate',(.85,.84,.8),.2,coat=1));lathe((X,Y,T+.02),[(.17,0),(.235,.26)],mat('cup',(.62,.14,.12),.7),40);lathe((X,Y,T+.27),[(.25,0),(.27,.05),(.22,.12),(.23,.15),(.16,.21),(.16,.23),(.07,.29),(.02,.31)],mat('fro',(.90,.80,.66),.6,sss=.1))
    r=random.Random(1)
    for i in range(26):a=r.random()*6.28;R=r.uniform(.1,.23);cyl((X+R*math.cos(a),Y+R*math.sin(a),T+.27+.29*(1-R/.27)+.02),.008,.05,mat('sp%d'%(i%4),[(.8,.2,.15),(.15,.4,.6),(.9,.65,.1),(.3,.55,.25)][i%4],.4),(r.random()*3,r.random()*3,0))
    cyl((X,Y,T+.72),.026,.34,mat('cand',(.25,.48,.62),.4,sss=.2));cyl((X,Y,T+.91),.005,.05,mat('blk',(.02,.015,.015),.3))
    if lit:sph((X,Y,T+.985),.03,mat('flame',(1,.55,.16),.4,emit=24),(1,1,2.0));point((X,Y-.03,T+1.0),13,(1,.55,.2),.05)
    bpy.context.view_layer.update();f=empty((X,Y,T+.99),(math.pi/2,0,0));bpy.context.view_layer.update()
    return [('a',cam('a',(.0,-3.9,2.35),(.03,.1,1.42),50,4.5)),('b',cam('b',(-.1,-3.3,2.1),(-.02,.1,1.48),50,4.5))],{'scr':quad(ph,.74,1.56,(0,0,.037)),'fl':quad(f,.36,.5)},{}
@sc
def s11():  # casa de munecas: dos cuartos
    world((.05,.08,.18),.5);back('night',9,16,20,3,.9);wd=mat('white',(.85,.82,.76),.5)
    box((0,-3,-.1),(14,14,.2),mat('tb',(.10,.06,.04),.5,tex='wdark',scale=.5,coat=.4),.03)
    for sx,wl,b,h,L,c in((-1,'wallblue',YOU,HY,False,(.10,.2,.28)),(1,'wallred',FR,HF,True,(.42,.13,.08))):
        X=sx*1.32;plane((X,1.5,1.35),2.5,2.6,mat(wl,(1,1,1),.8,tex=wl,scale=1),(math.pi/2,0,0));box((X,.6,.05),(2.5,1.8,.06),mat('wlight',(1,1,1),.45,tex='wlight',scale=.7),.01)
        box((sx*2.62,.6,1.35),(.1,1.9,2.7),wd,.02);cyl((X-sx*.1,.45,.09),.72,.015,mat('rg%d'%sx,(.62,.52,.40) if sx<0 else (.24,.34,.40),.95,bump=30))
        u=mat('ch%d'%sx,c,.85,bump=40);ch=empty((X+sx*.08,.72,.08),(0,0,sx*-.42))
        box((0,0,.25),(.95,.85,.3),u,.09,par=ch);box((0,.38,.72),(.95,.24,1.0),u,.1,par=ch);[box((s*.46,0,.42),(.2,.85,.45),u,.09,par=ch) for s in(-1,1)]
        doll((X+sx*.08-sx*.02,.60,.42),b,h,sx*-.42,.72,(.0,0),L,mood=-1.2)
        p=phone((X+sx*.08-sx*.17,.60-.38,.76),(.95,0,sx*-.42),.23,(.6,.75,1),9);point((X+sx*.08-sx*.15,.60-.36,.92),3.0,(.5,.68,1),.08)
        cyl((X+sx*.85,1.15,.75),.02,1.4,brass());lathe((X+sx*.85,1.15,1.4),[(.25,0),(.14,.34)],mat('shade',(1,.72,.42),.8,emit=1.4));point((X+sx*.85,1.1,1.5),17,(1,.62,.32),.12)
        window(X-sx*.35,1.46,1.75,.62,.8)
    box((0,.6,1.35),(.12,1.9,2.7),wd,.02);box((0,.6,2.72),(5.5,2.0,.1),wd,.02)
    for s in(-1,1):box((s*1.42,.6,3.42),(3.2,2.2,.12),mat('roof',(.36,.10,.06),.7),.02,(0,s*.46,0))
    me=bpy.data.meshes.new('tri');me.from_pydata([(-2.65,1.4,2.75),(2.65,1.4,2.75),(0,1.4,4.05)],[],[(0,1,2)]);me.materials.append(mat('hs',(.72,.60,.42),.8));o=bpy.data.objects.new('tri',me);bpy.context.collection.objects.link(o)
    area((-3,-5,5),(0,0,1.2),2,120,(.6,.72,1))
    return [('L',cam('L',(-1.25,-4.4,1.95),(-1.25,.5,.72),50,4)),('L2',cam('L2',(-1.1,-4.0,1.8),(-1.2,.5,.76),50,4)),('R',cam('R',(1.1,-4.0,1.8),(1.2,.5,.76),50,4)),('R2',cam('R2',(1.25,-4.4,1.95),(1.25,.5,.72),50,4)),('a',cam('a',(0,-11.0,2.7),(0,.5,1.05),45,6)),('b',cam('b',(0,-12.2,2.9),(0,.5,1.05),45,6))],{},{}
@sc
def s12():   # carta
    desk(letter=True);p=plane((0,-.15,.012),1.35,1.8,mat('sheet',(1,1,1),.85,tex='sheet'),(0,0,.0));box((0,-.15,.004),(1.36,1.81,.006),mat('envp',(.82,.72,.52),.8),.002)
    k=mat('pen',(.02,.03,.05),.2,coat=1);e=empty((.86,-.3,.05),(math.pi/2,0,.25));cyl((0,0,0),.035,.95,k,par=e,bev=.01);cyl((0,0,.2),.037,.05,brass(),par=e);cyl((0,0,-.53),.03,.14,brass(),r2=.004,rot=(math.pi,0,0),par=e)
    bpy.context.view_layer.update()
    return [('a',cam('a',(-.15,-2.55,2.75),(0,-.32,.0),50,6)),('b',cam('b',(.05,-2.15,2.5),(0,-.25,.0),50,6))],{'sheet':quad(p,1.35,1.8)},{}
@sc
def s13():
    e=desk('envblank');bpy.context.view_layer.update()
    return [('a',cam('a',(-.24,-3.85,1.7),(.0,.42,.28),50,4)),('b',cam('b',(.0,-3.35,1.4),(.0,.42,.34),50,4))],{'env':quad(e,1.40,.91,(0,0,.017))},{}
@sc
def s14():
    e=desk('env');bpy.context.view_layer.update()
    return [('a',cam('a',(-.12,-3.6,1.5),(.0,.42,.32),50,4)),('b',cam('b',(.05,-3.15,1.3),(.0,.42,.36),50,4))],{'env':quad(e,1.40,.91,(0,0,.017))},{}
if __name__=='__main__':
    names=sys.argv[1].split(',');res=float(sys.argv[2]);spp=int(sys.argv[3]);d=sys.argv[4];only=sys.argv[5].split(',') if len(sys.argv)>5 else None;import time
    for n in names:
        reset();t=time.time();cams,q,ex=S[n]();s=setup(res,spp)
        for v,c in cams:
            if only and v not in only:continue
            shoot(s,c,f'{d}/{n}_{v}',spp,depth=res>.6)
        json.dump(q,open(f'{d}/{n}_q.json','w'));print('HECHO',n,round(time.time()-t,1),flush=True)
