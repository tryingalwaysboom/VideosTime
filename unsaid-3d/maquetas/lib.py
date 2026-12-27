import bpy,math,json,random,os
from mathutils import Vector,Matrix
from bpy_extras.object_utils import world_to_camera_view
M={}
def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True);M.clear()
def mat(name,col=(.8,.8,.8),rough=.6,metal=0,tex=None,scale=1,emit=0,trans=0,sss=0,bump=0,coat=0):
    if name in M:return M[name]
    m=bpy.data.materials.new(name);m.use_nodes=True;n=m.node_tree;p=n.nodes['Principled BSDF']
    p.inputs['Base Color'].default_value=(*col,1);p.inputs['Roughness'].default_value=rough;p.inputs['Metallic'].default_value=metal
    p.inputs['Transmission Weight'].default_value=trans;p.inputs['Subsurface Weight'].default_value=sss;p.inputs['Coat Weight'].default_value=coat
    if emit:p.inputs['Emission Color'].default_value=(*col,1);p.inputs['Emission Strength'].default_value=emit
    if tex:
        t=n.nodes.new('ShaderNodeTexImage');t.image=bpy.data.images.load(os.path.abspath(f'tex/{tex}.png'),check_existing=True)
        c=n.nodes.new('ShaderNodeTexCoord');mp=n.nodes.new('ShaderNodeMapping');mp.inputs['Scale'].default_value=(scale,)*3
        gen=tex[0]=='w'
        if gen:t.projection='BOX';t.projection_blend=.1;t.extension='MIRROR'
        n.links.new(c.outputs['Object' if gen else 'UV'],mp.inputs[0]);n.links.new(mp.outputs[0],t.inputs[0]);n.links.new(t.outputs[0],p.inputs['Base Color'])
        if emit:n.links.new(t.outputs[0],p.inputs['Emission Color'])
    if bump:
        no=n.nodes.new('ShaderNodeTexNoise');no.inputs['Scale'].default_value=bump;b=n.nodes.new('ShaderNodeBump');b.inputs['Strength'].default_value=.25;b.inputs['Distance'].default_value=.02
        n.links.new(no.outputs[0],b.inputs['Height']);n.links.new(b.outputs[0],p.inputs['Normal'])
    M[name]=m;return m
def fin(o,m,bev=0,smooth=False,par=None):
    if m:o.data.materials.append(m)
    if bev:
        b=o.modifiers.new('b','BEVEL');b.width=bev;b.segments=3;b.limit_method='ANGLE'
    if smooth or bev:
        for f in o.data.polygons:f.use_smooth=True
        if bev:o.modifiers.new('w','WEIGHTED_NORMAL')
    if par:o.parent=par
    return o
def box(loc,size,m,bev=.02,rot=(0,0,0),par=None):
    bpy.ops.mesh.primitive_cube_add(size=1,location=(0,0,0));o=bpy.context.object;o.data.transform(Matrix.Diagonal((*size,1)));o.location=loc;o.rotation_euler=rot
    return fin(o,m,min(bev,min(size)*.45),par=par)
def cyl(loc,r,h,m,rot=(0,0,0),bev=0,seg=48,r2=None,par=None):
    bpy.ops.mesh.primitive_cone_add(vertices=seg,radius1=r,radius2=r if r2 is None else r2,depth=h,location=loc,rotation=rot);return fin(bpy.context.object,m,bev or .004,par=par)
def sph(loc,r,m,sc=(1,1,1),par=None):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=48,ring_count=24,radius=r,location=loc);o=bpy.context.object;o.scale=sc;return fin(o,m,0,True,par)
def tor(loc,R,r,m,rot=(0,0,0),par=None):
    bpy.ops.mesh.primitive_torus_add(major_radius=R,minor_radius=r,location=loc,rotation=rot,major_segments=64,minor_segments=16);return fin(bpy.context.object,m,0,True,par)
def lathe(loc,prof,m,seg=48,par=None):
    vs=[];fs=[]
    for i,(r,z) in enumerate(prof):
        for j in range(seg):a=2*math.pi*j/seg;vs.append((r*math.cos(a),r*math.sin(a),z))
    for i in range(len(prof)-1):
        for j in range(seg):k=(j+1)%seg;fs.append((i*seg+j,i*seg+k,(i+1)*seg+k,(i+1)*seg+j))
    fs+= [tuple(range(seg))[::-1],tuple((len(prof)-1)*seg+j for j in range(seg))]
    me=bpy.data.meshes.new('l');me.from_pydata(vs,[],fs);o=bpy.data.objects.new('l',me);bpy.context.collection.objects.link(o);o.location=loc
    return fin(o,m,0,True,par)
def tube(pts,r,m,par=None):
    c=bpy.data.curves.new('t','CURVE');c.dimensions='3D';c.bevel_depth=r;c.bevel_resolution=6;s=c.splines.new('NURBS');s.points.add(len(pts)-1)
    for p,q in zip(s.points,pts):p.co=(*q,1)
    s.use_endpoint_u=True;s.order_u=3;o=bpy.data.objects.new('t',c);bpy.context.collection.objects.link(o);c.materials.append(m)
    if par:o.parent=par
    return o
def plane(loc,w,h,m,rot=(0,0,0),par=None):
    me=bpy.data.meshes.new('p');x,y=w/2,h/2;me.from_pydata([(-x,-y,0),(x,-y,0),(x,y,0),(-x,y,0)],[],[(0,1,2,3)]);u=me.uv_layers.new()
    for l,uv in zip(u.data,((0,0),(1,0),(1,1),(0,1))):l.uv=uv
    o=bpy.data.objects.new('p',me);bpy.context.collection.objects.link(o);o.location=loc;o.rotation_euler=rot;me.materials.append(m)
    if par:o.parent=par
    return o
def empty(loc,rot=(0,0,0),sc=1):
    o=bpy.data.objects.new('e',None);bpy.context.collection.objects.link(o);o.location=loc;o.rotation_euler=rot;o.scale=(sc,)*3;return o
def area(loc,tgt,size,e,col=(1,1,1),sy=None):
    l=bpy.data.lights.new('a','AREA');l.energy=e;l.color=col;l.size=size
    if sy:l.shape='RECTANGLE';l.size_y=sy
    o=bpy.data.objects.new('a',l);bpy.context.collection.objects.link(o);o.location=loc;o.rotation_euler=(Vector(tgt)-Vector(loc)).to_track_quat('-Z','Y').to_euler();return o
def point(loc,e,col=(1,.75,.45),r=.05):
    l=bpy.data.lights.new('p','POINT');l.energy=e;l.color=col;l.shadow_soft_size=r;o=bpy.data.objects.new('p',l);bpy.context.collection.objects.link(o);o.location=loc;return o
def sun(rot,e,col=(1,.85,.65),ang=.03):
    l=bpy.data.lights.new('s','SUN');l.energy=e;l.color=col;l.angle=ang;o=bpy.data.objects.new('s',l);bpy.context.collection.objects.link(o);o.rotation_euler=rot;return o
def world(col,s):
    w=bpy.data.worlds.new('w');bpy.context.scene.world=w;w.use_nodes=True;b=w.node_tree.nodes.get('Background') or w.node_tree.nodes.new('ShaderNodeBackground');b.inputs[0].default_value=(*col,1);b.inputs[1].default_value=s
def doll(loc,body,hair,rz=0,sc=1,lean=(0,0),long=False,sleep=False,mood=0,skin=(.86,.62,.45)):
    e=empty(loc,(lean[0],lean[1],rz),sc);mb=mat('b%s'%(body,),body,.42,coat=.3);mh=mat('h%s'%(hair,),hair,.5,coat=.2);ms=mat('sk%s'%(skin,),skin,.45,sss=.08,coat=.2);k=mat('blk',(.02,.015,.015),.3)
    lathe((0,0,0),[(.30,0),(.34,.03),(.345,.12),(.32,.35),(.27,.6),(.2,.78),(.13,.86)],mb,par=e)
    sph((0,0,1.08),.30,ms,(1,1,.98),par=e)
    h=sph((0,.045,1.13),.315,mh,(1.02,1,.98),par=e)
    # flequillo: recorta la cara con booleano
    bpy.ops.mesh.primitive_cube_add(size=1,location=(0,-.36,.9));c=bpy.context.object;c.scale=(.9,.62,.56);c.rotation_euler=(-.28,0,0);c.parent=e;c.hide_render=True
    b=h.modifiers.new('c','BOOLEAN');b.object=c;b.operation='DIFFERENCE';b.solver='EXACT'
    if long:sph((0,.13,.93),.27,mh,(1,.72,1.15),par=e)
    for s in(-1,1):
        if sleep:tube([(s*.1-.04,-.285,1.05),(s*.1,-.297,1.035),(s*.1+.04,-.285,1.05)],.008,k,par=e)
        else:sph((s*.1,-.277,1.07),.03,k,(1,.6,1.25),par=e)
        sph((s*.17,-.238,.985),.045,mat('blush',(.85,.36,.28),.6),(1,.3,.7),par=e)
        a=cyl((s*.315,-.06,.5),.065,.36,mb,rot=(.45,s*.22,0),bev=.03,par=e);sph((s*.35,-.15,.33),.068,ms,par=e)
    m=.012*mood;tube([(-.045,-.288,.965+m),(0,-.296,.965-m),(.045,-.288,.965+m)],.007,k,par=e)
    return e
def envelope(loc,rot=(0,0,0),w=1.6,tex='env',par=None):
    e=empty(loc,rot);
    if par:e.parent=par
    h=w*.65;box((0,0,0),(w,h,.03),mat('envp',(.82,.72,.52),.8),.012,par=e);plane((0,0,.0162),w*.996,h*.996,mat('T'+tex,(1,1,1),.75,tex=tex),par=e);return e
def phone(loc,rot=(0,0,0),sc=1,emit=(.55,.7,1),st=1.2):
    e=empty(loc,rot,sc);box((0,0,0),(.8,1.65,.07),mat('ph',(.03,.03,.035),.25,.6),.05,par=e);plane((0,0,.0365),.74,1.56,mat('scr%s'%st,emit,.2,emit=st),par=e);return e
def cam(name,loc,tgt,lens=50,f=None,fd=None,roll=0):
    c=bpy.data.cameras.new(name);c.lens=lens;c.sensor_fit='VERTICAL';c.sensor_height=36;o=bpy.data.objects.new(name,c);bpy.context.collection.objects.link(o);o.location=loc
    o.rotation_euler=(Vector(tgt)-Vector(loc)).to_track_quat('-Z','Y').to_euler()
    if f:c.dof.use_dof=True;c.dof.aperture_fstop=f;c.dof.focus_distance=fd or (Vector(tgt)-Vector(loc)).length
    return o
def setup(res=1,spp=32):
    s=bpy.context.scene;s.render.engine='CYCLES';c=s.cycles;c.device='CPU';c.samples=spp;c.use_adaptive_sampling=True;c.adaptive_threshold=.03;c.use_denoising=True;c.denoiser='OPENIMAGEDENOISE';c.denoising_prefilter='FAST'
    c.max_bounces=6;c.diffuse_bounces=3;c.glossy_bounces=3;c.transmission_bounces=4;c.sample_clamp_indirect=4;c.caustics_reflective=False;c.caustics_refractive=False
    s.render.resolution_x=1080;s.render.resolution_y=1920;s.render.resolution_percentage=int(100*res);s.render.use_persistent_data=True
    s.view_settings.view_transform='AgX';s.view_settings.look='AgX - Medium High Contrast';s.view_layers[0].use_pass_z=True
    return s
def quad(o,w,h,off=(0,0,0)):
    return [list(o.matrix_world@Vector((x*w/2+off[0],y*h/2+off[1],off[2]))) for x,y in((-1,1),(1,1),(1,-1),(-1,-1))]
def shoot(s,c,path,spp,depth=True):
    import OpenEXR,numpy as np
    s.camera=c;s.cycles.samples=spp;s.render.image_settings.file_format='PNG';s.render.filepath=os.path.abspath(path+'.png');bpy.ops.render.render(write_still=True)
    if depth:
        d=c.data.dof.use_dof;c.data.dof.use_dof=False;s.cycles.samples=1;s.cycles.use_denoising=False;ex=[];cy=s.cycles;pf=(cy.pixel_filter_type,cy.filter_width);cy.pixel_filter_type='BOX';cy.filter_width=.01
        m=bpy.data.materials.new('zz');m.use_nodes=True;n=m.node_tree;n.nodes.clear();a=n.nodes.new('ShaderNodeCameraData');e=n.nodes.new('ShaderNodeEmission');o=n.nodes.new('ShaderNodeOutputMaterial');n.links.new(a.outputs['View Z Depth'],e.inputs['Strength']);n.links.new(e.outputs[0],o.inputs[0])
        vl=s.view_layers[0];vl.material_override=m
        for l in bpy.data.objects:
            if l.type=='LIGHT':ex.append((l,l.hide_render));l.hide_render=True
        w=s.world.node_tree.nodes['Background'].inputs[1];w0=w.default_value;w.default_value=0
        s.render.image_settings.file_format='OPEN_EXR';s.render.image_settings.color_depth='32';s.render.filepath=os.path.abspath(path+'.exr');bpy.ops.render.render(write_still=True)
        ch=OpenEXR.File(path+'.exr',separate_channels=True).channels();z=ch['R'].pixels.astype('f4').copy();z[z<.01]=60;np.save(path+'.npy',z);os.remove(path+'.exr')
        vl.material_override=None;w.default_value=w0;c.data.dof.use_dof=d;s.cycles.use_denoising=True;cy.pixel_filter_type,cy.filter_width=pf
        for l,h in ex:l.hide_render=h
        s.render.image_settings.file_format='PNG';s.render.image_settings.color_depth='8'
    json.dump({'M':[list(r) for r in c.matrix_world],'lens':c.data.lens},open(path+'.json','w'))
