import lib,json,sys,numpy as np,bpy,os,math
from mathutils import Matrix,Vector
REC={};_m=lib.mat
def mat(name,col=(.8,.8,.8),rough=.6,metal=0,tex=None,scale=1,emit=0,trans=0,sss=0,bump=0,coat=0):
    if name not in lib.M:REC[name]=dict(col=col,rough=rough,metal=metal,tex=tex,scale=scale,emit=emit,trans=trans,coat=coat)
    return _m(name,col,rough,metal,tex,scale,emit,trans,sss,bump,coat)
lib.mat=mat
_f=lib.fin
def fin(o,m,bev=0,smooth=False,par=None):
    o=_f(o,m,bev,smooth,par)
    for q in o.modifiers:
        if q.type=='BEVEL':q.segments=1 if len(o.data.vertices)==8 else 2
    return o
lib.fin=fin
_d=lib.doll;cnt=[0]
def doll(loc,body,hair,*a,**k):
    e=_d(loc,body,hair,*a,**k);cnt[0]+=1;e.name=f'A_doll{cnt[0]}'
    hd=bpy.data.objects.new(f'A_head{cnt[0]}',None);bpy.context.collection.objects.link(hd);hd.parent=e
    for o in list(e.children):
        if o is hd:continue
        ms=[s.material.name for s in o.material_slots if s.material];z=sum(v.co.z for v in o.data.vertices)/max(1,len(o.data.vertices)) if o.type=='MESH' else 1
        if o.location.z>.8 or o.type=='CURVE':o.parent=hd
    return e
lib.doll=doll
import scenes as Z
src=open('scenes.py').read()
C=Matrix(((1,0,0,0),(0,0,1,0),(0,-1,0,0),(0,0,0,1)));Ci=C.inverted()
def tl(M):return [list(r) for r in (C@M@Ci)]
def export(n,out,pre=None,post=None):
    lib.reset();REC.clear();cnt[0]=0;cams,q,ex=Z.S[n]()
    if post:post()
    lights=[]
    bpy.context.view_layer.update()
    for o in bpy.data.objects:
        if o.type=='LIGHT':
            l=o.data;p=C@o.matrix_world.translation;d=C.to_3x3()@(o.matrix_world.to_3x3()@Vector((0,0,-1)));lights.append(dict(t=l.type,p=list(p),d=list(d),e=l.energy,c=list(l.color),s=getattr(l,'size',0)))
    w=bpy.context.scene.world.node_tree.nodes['Background'];wc=list(w.inputs[0].default_value)[:3];ws=w.inputs[1].default_value
    dg=bpy.context.evaluated_depsgraph_get();G={};anch={}
    def anc(o):
        p=o.parent
        while p:
            if p.name.startswith('A_'):return p
            p=p.parent
    for o in bpy.data.objects:
        if o.name.startswith('A_'):
            a=anc(o);M=(a.matrix_world.inverted() if a else Matrix())@o.matrix_world;anch[o.name]=dict(par=a.name if a else None,M=tl(M))
    for o in list(bpy.data.objects):
        if o.type not in('MESH','CURVE') or o.hide_render:continue
        e=o.evaluated_get(dg);me=e.to_mesh();
        if not len(me.polygons):continue
        me.calc_loop_triangles();nv=len(me.vertices);co=np.empty(nv*3,'f4');me.vertices.foreach_get('co',co);co=co.reshape(-1,3);nt=len(me.loop_triangles)
        li=np.empty(nt*3,'i4');me.loop_triangles.foreach_get('loops',li);vi=np.empty(nt*3,'i4');me.loop_triangles.foreach_get('vertices',vi);cn=np.empty(len(me.loops)*3,'f4');me.corner_normals.foreach_get('vector',cn);cn=cn.reshape(-1,3)[li]
        mn=(me.materials[0].name if len(me.materials) and me.materials[0] else 'x');m=REC.get(mn,{});P=co[vi];uv=np.zeros((len(vi),2),'f4')
        if m.get('tex'):
            if m['tex'][0]=='w':
                fn=np.cross(P[1::3]-P[::3],P[2::3]-P[::3]);ax=np.abs(fn).argmax(1).repeat(3);S=P*m['scale'];uv=np.where((ax==0)[:,None],S[:,[1,2]],np.where((ax==1)[:,None],S[:,[0,2]],S[:,[0,1]]))
            elif me.uv_layers:
                u=np.empty(len(me.loops)*2,'f4');me.uv_layers[0].data.foreach_get('uv',u);uv=u.reshape(-1,2)[li]
        a=anc(o);M=(a.matrix_world.inverted() if a else Matrix())@o.matrix_world;A=np.array(M,'f4');P=P@A[:3,:3].T+A[:3,3];N=cn@np.linalg.inv(A[:3,:3]);N/=np.linalg.norm(N,axis=1,keepdims=True)+1e-9
        if np.linalg.det(A[:3,:3])<0:P=P.reshape(-1,3,3)[:,::-1].reshape(-1,3);N=N.reshape(-1,3,3)[:,::-1].reshape(-1,3);uv=uv.reshape(-1,3,2)[:,::-1].reshape(-1,2)
        f=lambda v:np.c_[v[:,0],v[:,2],-v[:,1]].astype('f4')
        G.setdefault((a.name if a else None,mn),[]).append((f(P),f(N),uv.astype('f4')));e.to_mesh_clear()
    off=0;buf=[];ms=[]
    for (a,mn),L in G.items():
        k=sum(len(x[0]) for x in L)
        P,N,U=[np.concatenate([x[i] for x in L]) for i in range(3)]
        V=np.round(np.c_[P*2000,N*60,U*2000]).astype('i4');_,ix,inv=np.unique(V,axis=0,return_index=True,return_inverse=True);ms.append(dict(a=a,m=mn,n=len(ix),i=len(inv),o=off));b=P[ix].tobytes()+N[ix].tobytes()+U[ix].tobytes()+inv.astype('u4').tobytes();buf.append(b);off+=len(b)
    q3={k:[[p[0],p[2],-p[1]] for p in v] for k,v in q.items()}
    json.dump(dict(meshes=ms,anchors=anch,mats=REC,lights=lights,world=[wc,ws],quads=q3),open(f'{out}.json','w'));open(f'{out}.bin','wb').write(b''.join(buf));print('EXP',n,sum(m['i'] for m in ms)//3,'tri',len(ms),'mallas',off//1000,'KB',flush=True)
def name(cond,new,loc=None):pass
W='/home/claude/w/geo/'
def group(nm,objs,loc):
    e=bpy.data.objects.new('A_'+nm,None);bpy.context.collection.objects.link(e);e.location=loc;bpy.context.view_layer.update()
    for o in objs:
        M=o.matrix_world.copy();o.parent=e;o.matrix_parent_inverse=e.matrix_world.inverted()
    return e
def has(o,*m):return o.type in('MESH','CURVE') and any(s.material and s.material.name in m for s in o.material_slots)
def near(o,x,y,r):bpy.context.view_layer.update();p=o.matrix_world.translation;return math.hypot(p.x-x,p.y-y)<r
def ps1():
    group('stamper',[o for o in bpy.data.objects if near(o,-.72,-.25,.05) and has(o,'rub','wlight')],(-.72,-.25,0))
    for o in bpy.data.objects:
        if o.type=='EMPTY' and o.parent is None and any(has(c,'envp') for c in o.children):o.name='A_env'
def ps4():
    for o in bpy.data.objects:
        if o.type=='EMPTY' and o.parent is None and abs(o.location.z-1.95)<.01:o.name='A_mobile'
def ps8():Z.S['d'].name='A_drawer'
def ps9():
    for i,o in enumerate(Z.S['t']):group(f'p{i:02d}',[o],(.28,.45,.0405*i))
def ps3():
    tr=[o for o in bpy.data.objects if o.type=='EMPTY' and abs(o.location.x-.95)<.01 and abs(o.location.y-2.3)<.01][0];tr.name='A_truck'
    group('boxes',[o for o in bpy.data.objects if has(o,'card','tape') and o.matrix_world.translation.y>.8],(1,1,.6))
def ps12():
    p=[o for o in bpy.data.objects if o.type=='EMPTY' and abs(o.location.x-.86)<.01 and abs(o.location.y+.3)<.01][0];p.name='A_pen'
os.environ['K']='0';os.environ['N']='62';os.environ['LIT']='1'
def ps10():group('flame',[o for o in bpy.data.objects if has(o,'flame')],(.52,.02,1.965))
for n,f in (('s1',ps1),('s2',None),('s3',ps3),('s4',ps4),('s5',None),('s6',None),('s7',None),('s8',ps8),('s9',ps9),('s10',ps10),('s11',None),('s12',ps12),('s13',ps1)):
    if len(sys.argv)<2 or n in sys.argv[1].split(','):export(n,W+n,post=f)
