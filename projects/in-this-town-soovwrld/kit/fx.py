"""Materials, meshes and per-frame effect objects for Ember Tide V2."""
import bpy,math
import numpy as np
from mathutils import Vector as V,Matrix
from water import ss,normals
S=bpy.context.scene
def lin(h):
    c=[int(h[i:i+2],16)/255 for i in (0,2,4)];return tuple(x/12.92 if x<=.04045 else ((x+.055)/1.055)**2.4 for x in c)+(1,)
class NT:
    def __init__(s,tree,clear=True):
        s.t=tree
        if clear:tree.nodes.clear()
    def __call__(s,kind,_in=None,**kw):
        n=s.t.nodes.new(kind)
        for k,v in kw.items():setattr(n,k,v)
        for k,v in (_in or {}).items():
            sock=n.inputs[k]
            if isinstance(v,bpy.types.NodeSocket):s.t.links.new(v,sock)
            elif isinstance(v,bpy.types.Node):s.t.links.new(v.outputs[0],sock)
            else:sock.default_value=v
        return n
    def math(s,op,a,b=0.,c=0.,clamp=False):return s('ShaderNodeMath',{0:a,1:b,2:c},operation=op,use_clamp=clamp).outputs[0]
    def ramp(s,x,stops,interp='EASE'):
        n=s('ShaderNodeValToRGB',{0:x});e=n.color_ramp;e.interpolation=interp
        while len(e.elements)<len(stops):e.elements.new(.5)
        for q,(p,c) in zip(e.elements,stops):q.position=p;q.color=c if len(c)==4 else (*c,1)
        return n.outputs[0]
    def sstep(s,x,a,b):
        n=s('ShaderNodeMapRange',{0:x,1:a,2:b},interpolation_type='SMOOTHSTEP');return n.outputs[0]
    def mix(s,f,a,b,kind='RGBA',blend='MIX'):
        n=s('ShaderNodeMix',data_type=kind,blend_type=blend);i={'RGBA':(0,6,7,2),'FLOAT':(0,2,3,0),'VECTOR':(0,4,5,1)}[kind]
        for k,v in zip(i[:3],(f,a,b)):
            if isinstance(v,bpy.types.NodeSocket):s.t.links.new(v,n.inputs[k])
            else:n.inputs[k].default_value=v
        return n.outputs[i[3]]
    def attr(s,n):return s('ShaderNodeAttribute',attribute_name=n)
CLOCK=[]          # value nodes that follow story time
def clock(n,rate=1.):
    v=n('ShaderNodeValue');CLOCK.append((v.outputs[0],rate));return v.outputs[0]
def mat(name):
    m=bpy.data.materials.new(name);m.use_nodes=True;return m,NT(m.node_tree)
def dim(a,k):return tuple(x*k for x in a[:3])+(1,)

def water_material():
    m,n=mat('Living water');T=clock(n,.55)
    fc=n.attr('fc').outputs['Vector'];foam=n.attr('foam').outputs['Fac'];thick=n.attr('thick').outputs['Fac'];streak=n.attr('streak').outputs['Fac'];clear=n.attr('clear').outputs['Fac']
    # Ripples. Sheets are the same noise pulled long in the direction of flow.
    r1=n('ShaderNodeTexNoise',{'Vector':fc,'W':T,'Scale':1.1,'Detail':5.,'Roughness':.55,'Distortion':.6},noise_dimensions='4D').outputs[0]
    pull=n('ShaderNodeVectorMath',{0:fc,1:(2.6,.20,1)},operation='MULTIPLY').outputs[0]
    sh=n('ShaderNodeTexNoise',{'Vector':pull,'W':T,'Scale':1.,'Detail':6.,'Roughness':.6,'Distortion':.35},noise_dimensions='4D').outputs[0]
    height=n.mix(streak,r1,n.mix(.35,sh,r1,'FLOAT'),'FLOAT')
    bump=n('ShaderNodeBump',{'Strength':.55,'Distance':.22,'Height':height}).outputs[0]
    # Lace foam: cells torn by noise.
    warp=n('ShaderNodeVectorMath',{0:fc,1:n('ShaderNodeVectorMath',{0:n('ShaderNodeTexNoise',{'Vector':fc,'Scale':.8,'Detail':3.}).outputs[1],3:1.5},operation='SCALE').outputs[0]},operation='ADD').outputs[0]
    cell=n('ShaderNodeTexVoronoi',{'Vector':warp,'Scale':1.15,'Detail':2.,'Roughness':.6},feature='DISTANCE_TO_EDGE').outputs[0]
    lace=n.math('SUBTRACT',1.,n.sstep(cell,.0,.34))
    streaky=n.mix(streak,lace,n.sstep(sh,.47,.76),'FLOAT')
    fine=n('ShaderNodeTexNoise',{'Vector':fc,'W':T,'Scale':5.5,'Detail':4.,'Roughness':.7},noise_dimensions='4D').outputs[0]
    cover=n.math('ADD',foam,n.math('MULTIPLY',streak,.46))
    edge=n.math('SUBTRACT',n.math('ADD',n.math('MULTIPLY',streaky,.75),n.math('MULTIPLY',fine,.55)),n.math('SUBTRACT',1.12,n.math('MULTIPLY',cover,1.25)))
    white=n.math('MULTIPLY',n.sstep(edge,.0,.42),n.math('SUBTRACT',1.,n.math('MULTIPLY',clear,.85)))
    # Body colour: abyss, then teal where the water thins and light comes through.
    t=n.math('ADD',thick,n.math('MULTIPLY',n.math('SUBTRACT',height,.5),.55))
    body=n.ramp(t,[(0.,lin('010d18')),(.32,lin('03303f')),(.66,lin('056b78')),(1.,lin('1fb3ab'))])
    glow=n.ramp(t,[(0.,(0,0,0)),(.36,dim(lin('04323f'),.5)),(.7,dim(lin('088a90'),.8)),(1.,dim(lin('4ff0d8'),.9))])
    power=n('ShaderNodeValue');power.label='Glow';power.outputs[0].default_value=.55
    b=n('ShaderNodeBsdfPrincipled',{'Base Color':body,'Roughness':.055,'IOR':1.34,'Specular IOR Level':.62,'Normal':bump,'Emission Color':glow,'Emission Strength':power})
    glass=n('ShaderNodeBsdfRefraction',{'Color':lin('9fe6e2'),'Roughness':.03,'IOR':1.12,'Normal':bump})
    gl=n('ShaderNodeBsdfGlossy',{'Roughness':.05,'Normal':bump});fr=n('ShaderNodeFresnel',{'IOR':1.34,'Normal':bump})
    window=n('ShaderNodeMixShader',{0:fr.outputs[0],1:glass.outputs[0],2:gl.outputs[0]})
    base=n('ShaderNodeMixShader',{0:n.math('MULTIPLY',clear,.93),1:b.outputs[0],2:window.outputs[0]})
    fb=n('ShaderNodeBump',{'Strength':.9,'Distance':.14,'Height':fine,'Normal':bump}).outputs[0]
    fo=n('ShaderNodeBsdfPrincipled',{'Base Color':lin('e4f4f4'),'Roughness':.75,'Normal':fb,'Emission Color':lin('5fc6cf'),'Emission Strength':.10,'Subsurface Weight':0.})
    out=n('ShaderNodeMixShader',{0:white,1:base.outputs[0],2:fo.outputs[0]})
    n('ShaderNodeOutputMaterial',{'Surface':out.outputs[0]})
    return m,power.outputs[0]

def drop_material():
    m,n=mat('Droplets')
    b=n('ShaderNodeBsdfPrincipled',{'Base Color':lin('d9f3f5'),'Roughness':.18,'Emission Color':lin('8fe6ec'),'Emission Strength':.16})
    n('ShaderNodeOutputMaterial',{'Surface':b.outputs[0]});return m
def spark_material(name,hot,cool,k):
    m,n=mat(name);a=n.attr('heat').outputs['Fac']
    c=n.ramp(a,[(0.,dim(cool,.25)),(.5,cool),(1.,hot)])
    e=n('ShaderNodeEmission',{'Color':c,'Strength':n.math('MULTIPLY',n.math('ADD',a,.08),k)})
    n('ShaderNodeOutputMaterial',{'Surface':e.outputs[0]});return m
def mist_material(name,col,k=1.):
    m,n=mat(name);uv=n.attr('uv').outputs['Vector'];al=n.attr('alpha').outputs['Fac'];sd=n.attr('seed').outputs['Fac'];T=clock(n,.35)
    ctr=n('ShaderNodeVectorMath',{0:uv},operation='LENGTH').outputs['Value']
    q=n('ShaderNodeCombineXYZ',{2:n.math('MULTIPLY',sd,37.)}).outputs[0]
    v=n('ShaderNodeVectorMath',{0:uv,1:q},operation='ADD').outputs[0]
    no=n('ShaderNodeTexNoise',{'Vector':v,'W':T,'Scale':1.5,'Detail':5.,'Roughness':.62,'Distortion':.5},noise_dimensions='4D').outputs[0]
    a=n.math('MULTIPLY',n.math('MULTIPLY',n.math('SUBTRACT',1.,n.sstep(ctr,.05,1.)),n.sstep(no,.36,.74)),al)
    d=n('ShaderNodeBsdfDiffuse',{'Color':col});tl=n('ShaderNodeBsdfTranslucent',{'Color':col});em=n('ShaderNodeEmission',{'Color':col,'Strength':.10*k})
    lit=n('ShaderNodeAddShader',{0:n('ShaderNodeMixShader',{0:.5,1:d.outputs[0],2:tl.outputs[0]}).outputs[0],1:em.outputs[0]})
    o=n('ShaderNodeMixShader',{0:a,1:n('ShaderNodeBsdfTransparent').outputs[0],2:lit.outputs[0]})
    n('ShaderNodeOutputMaterial',{'Surface':o.outputs[0]});return m

FIRE=[(0.,(0,0,0)),(.12,(.30,.012,.0)),(.34,(1.,.10,.004)),(.62,(1.,.36,.03)),(.86,(1.,.72,.22)),(1.,(1.,.93,.66))]
BLUE=[(0.,(0,0,0)),(.12,(.0,.02,.16)),(.34,(.0,.12,.8)),(.62,(.02,.45,1.)),(.86,(.3,.86,1.)),(1.,(.85,1.,1.))]
def flame_material(name,pal=FIRE,kind='flame',k=26.):
    """Emission volume in a unit object space. flame: rises along +Z. comet: nose at +Y, tail to -Y. orb: swirling ball."""
    m,n=mat(name);T=clock(n,1.);co=n('ShaderNodeTexCoord').outputs['Object']
    sx=n('ShaderNodeSeparateXYZ',{0:co})
    if kind=='flame':ax,flow,sc=sx.outputs[2],(0,0,-2.1),(1.7,1.7,.85)
    elif kind=='comet':ax,flow,sc=sx.outputs[1],(0,3.4,0),(1.7,.75,1.7)
    else:ax,flow,sc=sx.outputs[2],(0,0,-1.1),(1.6,1.6,1.6)
    mv=n('ShaderNodeVectorMath',{0:flow,3:T},operation='SCALE').outputs[0]
    p=n('ShaderNodeVectorMath',{0:n('ShaderNodeVectorMath',{0:co,1:sc},operation='MULTIPLY').outputs[0],1:mv},operation='ADD').outputs[0]
    big=n('ShaderNodeTexNoise',{'Vector':p,'W':n.math('MULTIPLY',T,.8),'Scale':1.25,'Detail':2.,'Roughness':.5},noise_dimensions='4D')
    off=n('ShaderNodeVectorMath',{0:n('ShaderNodeVectorMath',{0:big.outputs[1],1:(.5,.5,.5)},operation='SUBTRACT').outputs[0],3:.95},operation='SCALE').outputs[0]
    q=n('ShaderNodeVectorMath',{0:co,1:off},operation='ADD').outputs[0];s2=n('ShaderNodeSeparateXYZ',{0:q})
    fine=n('ShaderNodeTexNoise',{'Vector':p,'W':T,'Scale':3.1,'Detail':4.,'Roughness':.62,'Distortion':.8},noise_dimensions='4D').outputs[0]
    if kind=='orb':r=n('ShaderNodeVectorMath',{0:q},operation='LENGTH').outputs['Value'];prof=.62
    else:
        o=(0,1) if kind=='flame' else (0,2)
        r=n.math('SQRT',n.math('ADD',n.math('MULTIPLY',s2.outputs[o[0]],s2.outputs[o[0]]),n.math('MULTIPLY',s2.outputs[o[1]],s2.outputs[o[1]])))
        a=s2.outputs[2 if kind=='flame' else 1]
        if kind=='flame':u=n.math('DIVIDE',n.math('ADD',a,1.),2.8)           # box z -1..1.9
        else:u=n.math('DIVIDE',n.math('SUBTRACT',1.,a),6.8)                    # box y -5.8..1
        u=n.math('MAXIMUM',u,0.)
        prof=n('ShaderNodeFloatCurve',{1:u});c=prof.mapping.curves[0]
        pts=[(0,0),(.10,.50),(.24,.62),(.5,.42),(.8,.16),(1,0)] if kind=='flame' else [(0,0),(.035,.42),(.09,.62),(.2,.60),(.5,.42),(.8,.22),(1,0)]
        for i,(x,y) in enumerate(pts):
            if i in (0,):c.points[0].location=(x,y)
            elif i==len(pts)-1:c.points[-1].location=(x,y)
            else:c.points.new(x,y)
        prof.mapping.update();prof=prof.outputs[0]
    inside=n.math('SUBTRACT',prof,r)
    d=n.math('ADD',n.math('MULTIPLY',inside,2.1),n.math('MULTIPLY',n.math('SUBTRACT',fine,.52),1.25))
    if kind!='orb':d=n.math('MULTIPLY',d,n.sstep(prof,.0,.10))
    heat=n.math('MINIMUM',n.math('MAXIMUM',d,0.),1.)
    gain=n('ShaderNodeValue');gain.outputs[0].default_value=1.
    st=n.math('MULTIPLY',n.math('MULTIPLY',n.math('POWER',heat,1.35),k),gain.outputs[0])
    v=n('ShaderNodeEmission',{'Color':n.ramp(heat,pal,'LINEAR'),'Strength':st})
    ab=n('ShaderNodeVolumeAbsorption',{'Color':(.12,.05,.03,1),'Density':n.math('MULTIPLY',n.sstep(heat,.02,.3),.6)})
    n('ShaderNodeOutputMaterial',{'Volume':n('ShaderNodeAddShader',{0:v.outputs[0],1:ab.outputs[0]}).outputs[0]})
    return m,gain.outputs[0]

def obj(name,data,m=None):
    o=bpy.data.objects.new(name,data);S.collection.objects.link(o)
    if m:data.materials.append(m)
    return o
def grid(name,m,shape):
    a,b=shape;me=bpy.data.meshes.new(name);i=np.arange(a*b).reshape(a,b)
    f=np.stack([i[:-1,:-1],i[1:,:-1],i[1:,1:],i[:-1,1:]],-1).reshape(-1,4)
    me.vertices.add(a*b);me.loops.add(f.size);me.polygons.add(len(f))
    me.polygons.foreach_set('loop_start',np.arange(0,f.size,4,dtype='i'));me.loops.foreach_set('vertex_index',f.ravel().astype('i'))
    me.update(calc_edges=True);me.polygons.foreach_set('use_smooth',np.ones(len(f),bool))
    for k in ('foam','thick','streak','clear'):me.attributes.new(k,'FLOAT','POINT')
    me.attributes.new('fc','FLOAT_VECTOR','POINT')
    return obj(name,me,m)
def put(o,P,A,fc):
    me=o.data;me.vertices.foreach_set('co',P.astype('f').ravel())
    for k,v in A.items():me.attributes[k].data.foreach_set('value',v.astype('f').ravel())
    me.attributes['fc'].data.foreach_set('vector',fc.astype('f').ravel());me.update()
def cloud(name,m):
    d=bpy.data.pointclouds.new(name);return obj(name,d,m)
def points(o,P,r,vel,heat=None):
    d=o.data;n=len(P)
    if len(d.points)!=n:
        d.resize(max(n,1))
    o.hide_render=n==0
    if not n:return
    def at(k,t):return d.attributes.get(k) or d.attributes.new(k,t,'POINT')
    d.attributes['position'].data.foreach_set('vector',P.astype('f').ravel())
    at('radius','FLOAT').data.foreach_set('value',np.asarray(r,'f'))
    at('velocity','FLOAT_VECTOR').data.foreach_set('vector',vel.astype('f').ravel())
    if heat is not None:at('heat','FLOAT').data.foreach_set('value',np.asarray(heat,'f'))
    d.update_tag()
def cards(o,P,size,alpha,seed,cam,spin=None):
    """Camera-facing sheets of vapour, rebuilt each frame."""
    me=o.data;m=me.materials[0] if me.materials else None;n=len(P);me.clear_geometry();o.hide_render=n==0
    if not n:return
    R=np.array(cam.matrix_world.to_3x3());a=np.zeros(n) if spin is None else spin
    e0=np.outer(np.cos(a),R[:,0])+np.outer(np.sin(a),R[:,1]);e1=-np.outer(np.sin(a),R[:,0])+np.outer(np.cos(a),R[:,1])
    q=np.array([(-1,-1),(1,-1),(1,1),(-1,1)],'f');s=np.asarray(size,'f').reshape(n,-1);sx=s[:,:1];sy=s[:,-1:]
    v=(P[:,None]+(e0*sx)[:,None]*q[None,:,:1]+(e1*sy)[:,None]*q[None,:,1:]).reshape(-1,3)
    me.vertices.add(4*n);me.loops.add(4*n);me.polygons.add(n);me.vertices.foreach_set('co',v.astype('f').ravel())
    me.polygons.foreach_set('loop_start',np.arange(0,4*n,4,dtype='i'));me.loops.foreach_set('vertex_index',np.arange(4*n,dtype='i'));me.update(calc_edges=True)
    U=np.zeros((4*n,3),'f');U[:,:2]=np.tile(q,(n,1));me.attributes.new('uv','FLOAT_VECTOR','POINT').data.foreach_set('vector',U.ravel())
    me.attributes.new('alpha','FLOAT','POINT').data.foreach_set('value',np.repeat(np.asarray(alpha,'f'),4))
    me.attributes.new('seed','FLOAT','POINT').data.foreach_set('value',np.repeat(np.asarray(seed,'f'),4))
def box(name,m,lo,hi):
    me=bpy.data.meshes.new(name);x,y,z=zip(lo,hi)
    v=[(a,b,c) for a in x for b in y for c in z];me.from_pydata(v,[],[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)]);return obj(name,me,m)
def lamp(name,kind='POINT',col=(1,1,1),size=.5):
    l=bpy.data.lights.new(name,kind);l.color=col[:3];l.energy=0
    if kind=='AREA':l.shape='DISK';l.size=size
    else:l.shadow_soft_size=size
    return obj(name,l)
def aim(o,p,t):
    o.location=p;o.rotation_euler=(V(t)-V(p)).to_track_quat('-Z','Y').to_euler()

def world():
    w=S.world;w.use_nodes=True;n=NT(w.node_tree);T=clock(n,.012)
    d=n('ShaderNodeTexCoord').outputs['Generated'];z=n('ShaderNodeSeparateXYZ',{0:d}).outputs[2]
    sky=n.ramp(n.math('ADD',n.math('MULTIPLY',z,.5),.5),[(.0,lin('020812')),(.485,lin('2a1c3a')),(.505,lin('ff8a4c')),(.535,lin('c0475f')),(.60,lin('4c2a66')),(.74,lin('141b45')),(1.,lin('050a20'))])
    # Clouds flattened onto a high plane, lit from the horizon.
    inv=n.math('DIVIDE',1.,n.math('MAXIMUM',n.math('ADD',z,.11),.03));pl=n('ShaderNodeVectorMath',{0:d,3:inv},operation='SCALE').outputs[0]
    pl=n('ShaderNodeVectorMath',{0:pl,1:(1,1,0)},operation='MULTIPLY').outputs[0]
    def fbm(vec,s,dt):return n('ShaderNodeTexNoise',{'Vector':vec,'W':T,'Scale':s,'Detail':dt,'Roughness':.58,'Distortion':.4},noise_dimensions='4D').outputs[0]
    c=fbm(pl,.62,8.);c2=fbm(n('ShaderNodeVectorMath',{0:pl,1:(.0,.32,.0)},operation='ADD').outputs[0],.62,5.)
    dens=n.sstep(c,.46,.70);lit=n.math('MAXIMUM',n.math('MULTIPLY',n.math('SUBTRACT',c,c2),4.2),0.)
    low=n.math('SUBTRACT',1.,n.sstep(z,.02,.62))
    cc=n.mix(low,lin('0b1230'),lin('3a2148'));cc=n.mix(n.math('MINIMUM',n.math('MULTIPLY',lit,n.math('ADD',n.math('MULTIPLY',low,1.1),.18)),1.),cc,lin('ff9a68'))
    col=n.mix(n.math('MULTIPLY',dens,.9),sky,cc)
    moon=n('ShaderNodeCombineXYZ');moon.label='Moon';dot=n('ShaderNodeVectorMath',{0:d,1:moon.outputs[0]},operation='DOT_PRODUCT').outputs['Value']
    disc=n.sstep(dot,.9966,.9972);halo=n.math('POWER',n.math('MAXIMUM',dot,0.),220.);halo2=n.math('POWER',n.math('MAXIMUM',dot,0.),14.)
    crater=n('ShaderNodeTexNoise',{'Vector':d,'Scale':26.,'Detail':4.}).outputs[0]
    veil=n.math('SUBTRACT',1.,n.math('MULTIPLY',dens,.75))
    ms=n.math('MULTIPLY',n.math('ADD',n.math('MULTIPLY',disc,n.math('ADD',n.math('MULTIPLY',crater,2.2),1.3)),n.math('MULTIPLY',halo,.8)),veil)
    ms=n.math('ADD',ms,n.math('MULTIPLY',halo2,.10))
    flash=n('ShaderNodeValue');flash.label='Lightning';flash.outputs[0].default_value=0
    b1=n('ShaderNodeBackground',{'Color':col,'Strength':.55});b2=n('ShaderNodeBackground',{'Color':lin('d7ecff'),'Strength':ms})
    b3=n('ShaderNodeBackground',{'Color':n.mix(dens,lin('20306a'),lin('b9d4ff')),'Strength':flash.outputs[0]})
    a=n('ShaderNodeAddShader',{0:b1.outputs[0],1:b2.outputs[0]});a=n('ShaderNodeAddShader',{0:a.outputs[0],1:b3.outputs[0]})
    n('ShaderNodeOutputWorld',{'Surface':a.outputs[0]})
    return dict(moon=moon,flash=flash.outputs[0],sky=b1.inputs[1])

def compositor(fogcol):
    g=bpy.data.node_groups.new('Ember grade','CompositorNodeTree');S.compositing_node_group=g
    g.interface.new_socket('Image',in_out='OUTPUT',socket_type='NodeSocketColor')
    n=NT(g);rl=n('CompositorNodeRLayers');rl.scene=S;S.view_layers[0].use_pass_mist=True
    fog=n('CompositorNodeRGB')
    fog.outputs[0].default_value=fogcol
    amt=n('ShaderNodeMath',{0:rl.outputs['Mist'],1:.5},operation='MULTIPLY')
    mx=n('ShaderNodeMix',data_type='RGBA');g.links.new(amt.outputs[0],mx.inputs[0]);g.links.new(rl.outputs['Image'],mx.inputs[6]);g.links.new(fog.outputs[0],mx.inputs[7])
    gl=n('CompositorNodeGlare',{'Image':mx.outputs[2]});print('GLARE',[(i.name,i.type,getattr(i,'default_value',None)) for i in gl.inputs])
    ld=n('CompositorNodeLensdist',{'Image':gl.outputs[0]});print('LENS',[(i.name,i.type,getattr(i,'default_value',None)) for i in ld.inputs])
    n('NodeGroupOutput',{0:ld.outputs[0]})
    return dict(fog=fog.outputs[0],amt=amt.inputs[1],glare=gl,lens=ld)
