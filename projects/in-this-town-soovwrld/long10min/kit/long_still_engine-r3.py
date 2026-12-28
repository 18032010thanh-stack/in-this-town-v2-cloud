"""In This Town 10-minute full shot coverage — STILLS ONLY gate.
This engine intentionally rejects motion/draft/final profiles until per-shot visual and lens approval.
Uses approved representative staging and the supplied exact licensed Blender kit.
"""
from pathlib import Path
CODE=Path('long_still_batch.py').read_text(encoding='utf8').split('# Still-only execution guard.')[0]
# Retain the exact first 30s functions before representative implementation overrides them.
CODE=CODE.replace("exec(compile(SRC,'film.py','exec'))","""exec(compile(SRC,'film.py','exec'))
OPENING_SHOT=shot;OPENING_S=act_s;OPENING_D=act_d;OPENING_M=mom_pose;OPENING_CAMERA=cam_at;OPENING_UPDATE=update;OPENING_CUT=CUT[:]""")
exec(compile(CODE,'long_still_batch.py','exec'))
REP_SHOT=shot;REP_S=act_s;REP_D=act_d;REP_M=mom_pose;REP_P=pip_pose;REP_CAMERA=cam_at;REP_UPDATE=update
DIRECTION=json.loads(Path('long-direction.json').read_text())
assert len(DIRECTION)==76 and len(SHOTLIST)==84
REPS=set(SUPPORTED)
OLD_NAMES={n for n,_ in OPENING_CUT[:-1]}
def shot(f):
    if f<686.5:return OPENING_SHOT(f)
    return REP_SHOT(f)
def groupmark(stage):
    if stage=='momboat':return V((1,-26,0)),{'D':(-1.5,1.65,1.48),'M':(1.25,-.85,1.43)}
    if stage=='pipboat':return V((0,-58,0)),{'P':(0,.5,1.52),'A':(-2.28,-1.88,1.51),'B':(1.88,-1.55,1.51)}
    if stage in ('quay','reunion','dawn'):
        return V((0,-2,0)),{'S':(-1.25,.5,.38),'D':(-2.75,-1.65,.38),'M':(2.75,-1.65,.38),'P':(1.25,.5,.38),'N':(-3.75,-.45,.38),'A':(-4.75,-2.15,.38),'B':(4.55,-2.15,.38)}
    if stage=='exterior':return EXT,{'S':(1.05,4.25,.15),'D':(-2.95,4.75,.15),'M':(3.25,5.30,.15),'N':(0,5.05,5.69)}
    if stage=='attic':return ATT,{'S':(2.10,-1.65,.13),'D':(-2.15,-1.54,.13),'M':(.25,-3.10,.13)}
    if stage=='balcony':return EXT+V((0,4.4,5.68)),{'D':(0,0,.03),'S':(-3.2,-.1,.03),'M':(3.12,-.15,.03)}
    if stage=='stairs':return ST,{'S':(1.2,.72,2.70),'D':(-1.15,-3.1,2.70),'M':(-1.55,2.84,1.8)}
    if stage=='lens':return LENS,{'S':(2.55,.48,.04),'D':(-2.65,.32,.04),'M':(3.6,-2.12,.04)}
    raise ValueError(stage)
# Explicit continuity-specific marks; no character has to teleport within a shot.
MARK_OVERRIDE={
 '05.1':{'D':(-.8,-1.8,.38),'M':(1.7,-1.8,.38)},
 '05.2':{'S':(-.65,.45,.38),'D':(-1.6,-1.10,.38),'M':(2.75,-1.6,.38)},
 '05.4':{'S':(-.95,.8,.38),'D':(2.55,.3,.38),'M':(-3.35,.6,.38)},
 '07.2':{'S':(-1.25,.5,.38),'D':(-2.75,-1.65,.38),'M':(4.2,-1.6,.38)},
 '08.4':{'S':(1.35,4.00,.15)},
 '09.3':{'S':(1.65,-.9,.13),'D':(-1.8,-1.3,.13)},
 '10.1':{'S':(-1.6,.3,.03),'D':(0,0,.03),'M':(2.6,-.5,.03)},
 '12.2':{'N':(0,.45,.38)},
 '12.3':{'N':(-1,.6,.38),'A':(-3.2,-1.3,.38),'B':(2.5,-1.1,.38)},
 '13.2':{'D':(0,.42,.38),'S':(-3.15,-.95,.38),'M':(3.35,-1.0,.38)},
 '14.3':{'D':(-1.05,-.95,2.85),'S':(1.2,.75,2.70)},
 '14.4':{'S':(.55,-.30,2.85),'D':(-1.15,-3.1,2.70)},
 '15.1':{'S':(2.0,1.0,.04)},
 '18.2':{'M':(4.0,-1.7,.38),'N':(-3.35,-1.6,.38)},
 '18.3':{'S':(.75,1.45,.38)},
 '19.1':{'D':(-1.65,-.4,.13),'S':(1.8,-1.65,.13)},
 '19.4':{'M':(1.7,-.6,.13),'S':(-2.0,-1.65,.13),'D':(.0,-3.15,.13)},
 '20.4':{'S':(-.6,1.3,.38),'D':(-2.8,-1.65,.38),'M':(2.8,-1.65,.38)}
}
# Additional procedural, physically modeled props — reuse stage assets where already present.
bookprop=group('Keeper ledger movable')
cube('Ledger navy cover',(0,0,0),(1.35,.22,1.04),navy,.07,bookprop)
cube('Ledger cream paper',(0,.13,0),(1.19,.045,.91),cream,.035,bookprop)
def textmesh(name,body,size,loc,parent,mat=dark):
    cu=bpy.data.curves.new(name,'FONT');cu.body=body;cu.align_x='CENTER';cu.align_y='CENTER';cu.size=size;cu.extrude=.003
    f0='/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
    if os.path.exists(f0):cu.font=bpy.data.fonts.load(f0,check_existing=True)
    ob=bpy.data.objects.new(name,cu);S.collection.objects.link(ob);ob.parent=parent;ob.location=loc;ob.rotation_euler=(pi/2,0,pi);ob.data.materials.append(mat);return ob
txtold=textmesh('Ledger false check','ĐÃ KIỂM TRA',.13,(0,.16,.20),bookprop)
txtnew=textmesh('Ledger honest entry','CHƯA THỬ',.14,(0,.16,-.12),bookprop)
for j in range(3):cube('Ledger check line',(0,.161,-.28+j*.19),(.72,.022,.026),dark,.005,bookprop)
batteryprop=group('Portable battery')
cube('Battery dark case',(0,0,0),(1.55,1.04,.76),navy,.10,batteryprop)
cube('Battery strap',(0,0,.52),(.78,.16,.16),copper,.04,batteryprop)
cube('Positive terminal',(-.43,0,.48),(.22,.22,.22),signalred,.045,batteryprop)
cube('Negative terminal',(.43,0,.48),(.22,.22,.22),copper,.04,batteryprop)
toolsprop=group('Harbor toolbox')
cube('Toolbox body',(0,0,0),(1.45,.94,.65),slate2,.08,toolsprop)
cube('Toolbox open lid',(0,-.48,.56),(1.45,.12,.78),navy,.06,toolsprop)
for xx in (-.35,0,.35):cube('Tool handle',(xx,.02,.40),(.16,.11,.5),copper,.035,toolsprop)
cartprop=group('Two wheel supply cart')
cube('Cart cedar platform',(0,0,.66),(2.9,2.1,.24),deck,.10,cartprop)
for xx in (-1.42,1.42):
    cyl('Cart black wheel',(xx,0,.48),.50,.23,dark,cartprop,(0,pi/2,0))
    cyl('Cart brass hub',(xx,0,.48),.14,.26,copper,cartprop,(0,pi/2,0))
for xx in (-.95,.95):
    cube('Cart handle upright',(xx,.65,1.16),(.16,.17,1.0),wood2,.04,cartprop)
    cube('Cart handle',(xx,1.22,1.59),(.15,1.30,.16),wood2,.04,cartprop)
cube('Cart load strap',(0,0,1.0),(.19,1.5,.22),signalred,.035,cartprop)
flash=group('Portable hand lamp')
cyl('Lamp casing',(0,0,0),.25,.73,navy,flash,(pi/2,0,0))
cyl('Lamp warm lens',(0,-.39,0),.23,.10,orange,flash,(pi/2,0,0))
keyprop=group('Brass spare key')
torus('Key ring',(0,0,.24),.16,.05,copper,keyprop)
cube('Key shaft',(0,0,-.15),(.12,.08,.54),copper,.025,keyprop)
cube('Key teeth',(.12,0,-.35),(.23,.09,.12),copper,.02,keyprop)
phao=group('Red harbor navigation buoy')
cyl('Buoy red base',(0,0,.23),.67,.45,red,phao)
cyl('Buoy cream float',(0,0,.56),.49,.36,cream,phao)
cyl('Buoy red upright',(0,0,.96),.32,.68,red,phao)
cyl('Buoy brass light',(0,0,1.38),.24,.23,orange,phao)
signprop=group('Weather station spare supply sign');signprop.location=EXT+V((-2.75,3.45,3.85))
cube('Sign timber board',(0,0,0),(2.03,.10,.91),slate2,.07,signprop)
textmesh('Sign message','PIN DỰ PHÒNG',.16,(0,.08,.12),signprop,cream)
textmesh('Sign route','LÊN GÁC ↑',.16,(0,.08,-.17),signprop,cream)
# Beam has a true 3D volume and separate warm light. Only where the plot says beacon turns on.
bm,nn=fx.mat('Beacon volume beam')
vol=nn('ShaderNodeVolumeScatter',{'Color':lin('ffb968'),'Density':.00065,'Anisotropy':.35})
vg=nn('ShaderNodeTexCoord').outputs['Generated']
sep=nn('ShaderNodeSeparateXYZ',{0:vg})
dx=nn.math('SUBTRACT',sep.outputs['X'],.5);dy=nn.math('SUBTRACT',sep.outputs['Y'],.5)
rad=nn.math('SQRT',nn.math('ADD',nn.math('MULTIPLY',dx,dx),nn.math('MULTIPLY',dy,dy)))
radius=nn.math('ADD',.030,nn.math('MULTIPLY',sep.outputs['Z'],.47))
ratio=nn.math('DIVIDE',rad,radius)
edge=nn.math('SUBTRACT',1.,nn.sstep(ratio,.05,1.))
longfade=nn.math('MULTIPLY',nn.math('ADD',.12,nn.math('MULTIPLY',nn.math('SUBTRACT',1.,sep.outputs['Z']),.88)),nn.math('SUBTRACT',1.,nn.sstep(sep.outputs['Z'],.80,1.)))
beam_strength=nn('ShaderNodeValue');beam_strength.outputs[0].default_value=.005
emit_str=nn.math('MULTIPLY',beam_strength.outputs[0],nn.math('MULTIPLY',edge,longfade))
beam_emission=nn('ShaderNodeEmission',{'Color':lin('ffe3a7'),'Strength':emit_str})
mixv=nn('ShaderNodeAddShader',{0:vol.outputs[0],1:beam_emission.outputs[0]});nn('ShaderNodeOutputMaterial',{'Volume':mixv.outputs[0]})
bpy.ops.mesh.primitive_cone_add(vertices=40,radius1=.08,radius2=4.0,depth=1);beam_obj=bpy.context.object;beam_obj.name='Beacon physical light cone';beam_obj.data.materials.append(bm);beam_obj.hide_render=True
beamlight=fx.lamp('Beacon direction','SPOT');beamlight.data.spot_size=.24;beamlight.data.spot_blend=.2
lenscarry=group('Father held replacement lens')
torus('Carry lens brass rim',(0,0,0),.55,.105,copper,lenscarry)
cyl('Carry lens actual teal disc',(0,0,0),.48,.16,glass2,lenscarry,(pi/2,0,0))
for rad in (.16,.31):torus('Carry lens etched rim',(0,.11,0),rad,.025,beacon_glow,lenscarry)
GEN_PROPS=[bookprop,batteryprop,toolsprop,cartprop,flash,keyprop,phao,signprop,lenscarry]
doorpivot=group('Weather station door actual hinge');doorpivot.parent=ext;doorpivot.location=(-1.4,3.32,0)
doorparts=[ob for ob in ext.children if ob.name=='Locked timber door' or ob.name.startswith('Door plank groove') or ob.name=='Door latch']
latch=O['Door latch'];latch.location.z=3.30
# Extra real landing supports the hero's early key receive stance. Visible only in 08.4.
doorlanding=group('Unlock front landing');doorlanding.parent=ext
plank_floor(doorlanding,5.4,2.16,.0,(1.0,7.54))
for xx in (-1.25,3.25):
 cube('Unlock landing timber support',(xx,7.6,-1.35),(.42,.42,2.6),wood2,.045,doorlanding)
for ob in doorparts:
    q=ob.location.copy();ob.parent=doorpivot;ob.location=q-doorpivot.location
beacon_bsdf=next(x for x in beacon_unlit.node_tree.nodes if x.type=='BSDF_PRINCIPLED')
def grip_door_contact(f,t,hold=1.,with_key=True):
    # Wrist position comes from deterministic baked root keys. This function only places prop.
    bpy.context.view_layer.update();rw=bone(SR,'R_Wrist',(0,-.1,-.40))
    if with_key:show_prop(keyprop,rw+V((-.52,-.45,0)),(-pi/2,0,0))
    else:gv(keyprop,False)
def base_center(n):
    d=DIRECTION[n];c,marks=groupmark(d['stage']);return c
def local_mark(n,role):
    d=DIRECTION[n];c,m=groupmark(d['stage'])
    return V(MARK_OVERRIDE.get(n,{}).get(role,m.get(role,(0,66,0))))
def wave_level(T):
    # Narrative water burden: private lies, remaining public report, corrected report/community,
    # last Pip lie and his correction. Actual FFT still used for every water shot.
    h=29-11*e(T,35,50)-4*e(T,215,235)+4*e(T,260,280)-11*e(T,322,350)-4*e(T,350,375)
    h=max(4.5,h);h+=25*hit(T,461,472,486);h*=1-.88*e(T,487,508)
    return max(2.8,h)
def actor_info(role,n,t,T):
    d=DIRECTION[n];c=base_center(n);dt=max(.001,(d['end']-d['start']+1)/24);k=e(t,0,dt)
    p=c+local_mark(n,role);primary=role==d['lead'];ac=d['action'] if primary else 'observe';br=1.3*sin(tau*.42*T)
    yaw=166;pitch=-3;turn=0;lean=3+br;tw=0;side=0;l=(-12,14,0);r=(-12,14,0);le=-24;re=-24;lk=8;rk=8;spread=7
    if d['stage']=='lens':yaw=-72 if role=='S' else 80 if role=='D' else 150
    elif d['stage']=='attic':yaw=-145 if role=='S' else 140 if role=='D' else 178
    elif d['stage']=='stairs':yaw=4 if role=='S' else 178 if role=='D' else 160
    elif d['stage']=='exterior' and role=='S' and d['focus'] in ('door','station','sign'):yaw=15
    if n=='05.4':yaw=8;pitch=-13
    if d['stage'] in ('momboat','pipboat'):
        p.z+=.10*sin(tau*.26*T);lean+=2*wob(T,2,.65)
    # Anticipation -> action -> settle, one main action at a time, secondary roles react independently.
    a=e(t,.2,dt*.55);overshoot=.11*hit(t,dt*.48,dt*.62,dt*.85);u=a+overshoot
    react=hit(t,dt*.12,dt*.33,dt*.72)
    if ac in ('fear','brace','react'):
        lean=8+br-8*react;pitch=-10-8*react;turn=9*wob(T,4,.43);l=(-22-25*react,18,0);r=(-22-15*react,20,0);le=-38-20*react;re=-30;lk=14;rk=15;spread=10
    elif ac in ('confess','sad','ask','talk'):
        lean=5+br+8*(1-u);pitch=15*(1-u)-4;turn=-8+12*u;l=(-37 if d['prop'] in ('radio','microphone') else -18,12,0);le=-68 if d['prop']=='radio' else -28;r=(-14-14*react,12,0);re=-28-12*react
    elif ac in ('point','decide','look','discover'):
        lean=3+br+7*react;pitch=-5-15*u;turn=-15+20*u;r=(-24-53*u,7,0);re=-45+28*u;l=(-14,11,0);le=-23
    elif ac in ('radio','test'):
        lean=5+br;pitch=-7+4*u;l=(-22-28*u,12,0);le=-30-42*u;r=(-16,13,0);re=-22-20*react
    elif ac in ('inspect','repair','open','unlock','sign','door_try','install','switch','rotate','holdboard','place','carry','work'):
        lean=8+br+9*react;pitch=12-6*u;turn=7*wob(T,5,.38);l=(-34-18*u,12,0);r=(-24-26*u,11,0);le=-38-30*react;re=-42-22*react;lk=15;rk=13;spread=9
        if ac=='carry':l=(-47,8,0);r=(-47,8,0);le=-60;re=-60
        if ac in ('install','holdboard','rotate'):l=(-54,11,0);r=(-54,11,0);le=-43;re=-45
        if ac=='sign':r=(-50,8,0);re=-62
    elif ac in ('pullrope','dock','steer'):
        lean=14+br+5*react;l=(-45,10,0);r=(-47,10,0);le=-55;re=-49;lk=18;rk=20;spread=12;tw=6*wob(T,7,.7)
    elif ac in ('walk','step','run'):
        walk_speed=.85 if ac=='walk' else 1.1 if ac=='run' else .62
        phase=tau*walk_speed*t;step=15*sin(phase)*sin(pi*k);lean=8+br;lk=8+12*max(0,sin(phase));rk=8+12*max(0,-sin(phase));l=(-12+step,13,0);r=(-12-step,13,0);le=-25;re=-25
        p+=V((0,-1.15*k if d['stage']=='stairs' else .85*k,0))
        if d['stage']=='stairs' and n in ('14.3','14.4'):p.z=max(p.z,2.85)
        A=biped(yaw=yaw,lean=lean,twist=5*sin(phase),pitch=-3,turn=2*wob(T,5,.4),l=l,r=r,le=le,re=re,lk=lk,rk=rk,step=step,spread=spread)
        if role=='S':A=cape(A,T,1.1,.25)
        return A,p,0
    elif ac in ('relief','greet','meet','support'):
        lean=br+3*react;pitch=-6+5*u;r=(-20-35*react,15,0);re=-30-22*u;l=(-16-20*react,14,0);le=-27;spread=8
    else:
        lean=br+2*wob(T,3,.35);turn=6*wob(T,5,.35);pitch=-4
    A=biped(yaw=yaw,lean=lean,twist=tw,side=side,pitch=pitch,turn=turn,l=l,r=r,le=le,re=re,lk=lk,rk=rk,spread=spread)
    if role=='S':A=cape(A,T,.68 if d['stage'] in ('attic','lens') else 1.1,.2*react)
    if role=='D':
        fa=6 if ac in ('sad','confess','fear') else 13 if ac in ('relief','greet','meet') else 1 if ac in ('react','observe','brace') else 17 if ac in ('holdboard','repair','pullrope','rotate','work') else 12
    else:
        fa=5 if ac in ('sad','confess','ask') else 24 if ac in ('relief','greet','meet') else 14 if ac in ('fear','react','brace','observe') else 22 if ac in ('repair','holdboard','pullrope','rotate') else 0
    return A,p,fa
def generic_actor(role,n,t,T):
    if role not in DIRECTION[n]['cast']:return biped(),V((0,66,0)),0
    return actor_info(role,n,t,T)
def act_s(n,t,T):
    if n in OLD_NAMES:return OPENING_S(n,t,T)
    if n in REPS:return REP_S(n,t,T)
    a,p,fa=generic_actor('S',n,t,T);return a,p,fa,0
def act_d(n,t,T):
    if n in OLD_NAMES:return OPENING_D(n,t,T)
    if n in REPS:return REP_D(n,t,T)
    return generic_actor('D',n,t,T)
def mom_pose(n,t,T):
    if n in OLD_NAMES:return OPENING_M(n,t,T)
    if n in REPS:return REP_M(n,t,T)
    return generic_actor('M',n,t,T)
def pip_pose(n,t,T):
    if n in OLD_NAMES:return biped(),V((0,66,0)),0
    if n in REPS:return REP_P(n,t,T)
    return generic_actor('P',n,t,T)
def prop_point(n,focus):
    d=DIRECTION[n];c=base_center(n);g=d['stage']
    if focus=='lighthouse':return V((0,12.5,16.7))
    if focus=='wave':return V((c.x,c.y-18,min(16,wave_level((d['start']-1)/24)*.54)))
    if focus=='station':return V((0,-15,5.7)) if n=='05.4' else EXT+V((0,3.4,5.1))
    if focus=='door':return EXT+V((1.0,3.6,2.2))
    if focus=='sign':return EXT+V((-2.75,3.45,3.85))
    if focus=='stair_gap':return ST+V((0,-.9,3.35))
    if focus in ('beam','lens') and g=='lens':return LENS+V((0,.2,3.82))
    if focus=='logbook' and g=='attic':return ATT+V((.9,.85,3.16))
    if focus in ('battery','lens','tools') and g=='attic':return ATT+V((0,0,3.1))
    if focus in ('receiver','microphone') and g=='balcony':return EXT+V((0,5.55,8.65))
    if focus=='phao':return c+V((0,-.6,1.3))
    if focus=='cart':return c+V((0,.9,2.75))
    if focus=='receiver':return c+V((.2,1.1,2.4))
    if focus=='logbook' and g=='momboat':return c+V((-1.3,1.7,4.4))
    if focus=='shard' and g=='lens':return LENS+V((1.4,.8,.9))
    lead=d['lead'];return c+local_mark(n,lead)+V((0,0,3.4 if lead!='P' else 2.8))
def cam_at(n,t,T,dur):
    if n in OLD_NAMES:return OPENING_CAMERA(n,t,T,dur)
    if n=='08.2' and t>4.30:
        k=e(t,4.3,5.2);p=EXT+L3((2.65,15.75,5.1),(-1.0,6.7,3.3),k);q=EXT+L3((0,3.9,6.15),(1.30,3.65,3.15),k);return p,q,lerp(26,35,k),-2,2.1,q,.040,0
    if n in REPS:return REP_CAMERA(n,t,T,dur)
    q=DIRECTION[n];g=q['stage'];c=base_center(n);k=e(t,0,dur);focus=q['focus'];lead=q['lead'];pmark=c+local_mark(n,lead)
    import re
    nums=re.search(r'(\d+)(?:[–-](\d+))?mm',q['camera'])
    l0=float(nums.group(1)) if nums else 30.;l1=float(nums.group(2) or nums.group(1)) if nums else 32.;lens=lerp(l0,l1,k)
    target=prop_point(n,focus)
    if n=='05.4':
        return V((1.3,10.5,6.5)),V((0,-15,5.7)),23,-2,3.2,V((0,-14,5.4)),.065,.03
    if n=='08.4':
        q0=EXT+V((1.30,3.85,3.30));p0=EXT+L3((.50,7.4,4.95),(.50,6.7,4.8),k)
        # Early held key reveal, contact insert at t=3.75, then motivated pull out as door opens.
        early=1-e(t,1.85,3.40);late=e(t,5.05,6.75)
        p0=p0.lerp(EXT+V((2.0,11.4,4.7)),early).lerp(EXT+V((3.25,12.3,5.4)),late)
        q0=q0.lerp(EXT+V((1.4,5.3,3.45)),early).lerp(EXT+V((0.3,3.2,3.4)),late)
        lens=lerp(lerp(32,35,k),26,max(early,late))
        return p0,q0,lens,-2,lerp(2.1,2.35,max(early,late)),q0,.040,0.
    if n=='09.3':
        q0=ATT+V((.9,.85,3.16));p0=q0+L3((.65,4.5,1.15),(.35,4.05,.95),k)
        return p0,q0,lerp(45,49,k),0.,1.3,q0,.055,0.
    if n=='13.2':
        q0=c+V((.0,.65,2.80));p0=c+L3((.90,14.5,4.2),(.3,13.7,4.0),k)
        return p0,q0,lerp(24,26,k),-2,2.6,q0,.06,0
    if n=='15.4':
        if t<=4.6:
            q0=c+V((0,-.5,3.65));p0=c+L3((8.5,7.2,4.1),(8.0,6.6,4.5),k)
            return p0,q0,lerp(25,28,k),-3,2.1,c+V((0,0,3.82)),.06,.035
        h=e(t,4.6,7.1);p0=c+path([(4.6,(8.1,6.7,4.4)),(5.5,(5.0,-.8,6.45)),(6.35,(3.5,-5.9,6.5)),(7.4,(5.2,-9.5,6.7))],t);q0=c+L3((0,-.5,3.65),(0,-27,3.0),h)
        return p0,q0,lerp(27,22,h),-2,3.3,c+V((0,-24,3.0)),.05,.015
    if n=='17.3':
        return c+L3((4.8,1.9,4.8),(4.0,.85,4.55),k),c+L3((2,-20,2.2),(6,-28,.8),k),lerp(28,32,k),-2,3.2,c+V((6,-28,1.0)),.06,.0
    # Lens classes and documented shot move; camera/focal path keyed per-frame by original bake.
    if focus in ('wave','lighthouse','beam') and g!='lens':
        if focus=='lighthouse':
            pos=c+L3((4,-10,4),(3,-8,5),k);target=V((0,12.5,16.2));return pos,target,lens,-3,3.2,target,.07,.035
        pos=c+L3((7,9,4.4),(8,15,7.2),k);target=target.lerp(c+V((0,-12,7.5)),.18*k)
        return pos,target,lens,-4,2.8,c+V((0,0,3.5)),.07,.04
    if q['move']=='insert':
        target=prop_point(n,focus);pos=target+L3((2.8,5.1,2.1),(1.8,4.1,1.55),k);return pos,target,lens,1.5,1.25,target,.055,0.
    if g=='attic':dist=8.7 if lens<32 else 7.4
    elif g=='lens':dist=11.8 if lens<35 else 8.1
    elif lens>=38:dist=7.6
    elif lens>=30:dist=10.0
    else:dist=13.0
    # For actor/prop close-ups focus the action, for wide scenes preserve visible group and depth.
    actorfocus=focus in ('S','D','M','P','N','A','B')
    if not actorfocus and focus not in ('station','stair_gap','sign','door','cart','rope','phao','beam'):
        target=target.lerp(c+V((0,0,3.35)),.18 if lens<35 else .03)
    if lens<30 and focus not in ('door','station','stair_gap','sign','phao','cart','rope'):target=target.lerp(c+V((0,0,3.2)),.50)
    if g=='stairs':
        pos=c+V((12.4,3.2,7.3));target=ST+V((0,-.65,3.75)) if lens<33 else pmark+V((0,0,3.3))
    elif g=='exterior' and focus in ('station','door','sign','N'):pos=c+V((3.3,16.4,5.0));target=EXT+V((0,3.7,5.6)) if focus=='station' else target
    else:
        off=V((.11*dist,dist,lerp(1.0,.1,min(1,lens/45))))
        pos=target+off
        pos.z=max(pos.z,c.z+2.8)
        if g=='attic':pos.y=min(pos.y,ATT.y+9.4)
        if g=='lens':pos.y=min(pos.y,LENS.y+13.0)
    move=q['move'];v=pos-target
    if move in ('push','rack','reveal'):pos=target+v*(1-.14*k)
    elif move=='pull':pos=target+v*(.9+.23*k)
    elif move=='crane':pos+=V((0,0,2.2*k));target+=V((0,0,.7*k))
    elif move in ('orbit','pan'):pos=target+Euler((0,0,math.radians(12)*(k-.5))).to_matrix()@v
    elif move=='track':
        delta=V((-.55+1.1*k,.3*k,0));pos+=delta;target+=delta*.65
    elif move=='tilt':target.z+=lerp(-.7,.75,k)
    stop=1.25 if lens>=35 else 1.8 if lens>=28 else 2.7
    foc=target.lerp(pmark+V((0,0,3.4)),.10 if move!='rack' else .75*k)
    return pos,target,lens,-2.5+1.5*k,stop,foc,.065,.02
def show_prop(g,p,rot=None):
    gv(g,True);g.location=p
    if rot is not None:g.rotation_euler=rot
def place_beam(origin,target,on=1.):
    visible(beam_obj,True);v=V(target)-V(origin);beam_obj.location=(V(origin)+V(target))*.5
    beam_obj.rotation_euler=v.to_track_quat('Z','Y').to_euler();beam_obj.scale=(1,1,v.length)
    fx.aim(beamlight,origin,target);beamlight.data.energy=1900*on;beamlight.data.color=(1,.52,.17)
def hide_extra():
    ext.location=EXT;doorpivot.rotation_euler.z=0;beacon_bsdf.inputs['Emission Strength'].default_value=0;beam_strength.outputs[0].default_value=.005
    for g in GEN_PROPS:gv(g,False)
    visible(beam_obj,False);beamlight.data.energy=0
    for rr in CLONES:
        for ob in rr.children_recursive:ob.hide_render=True
    for g in STAGES:gv(g,False)
    visible(ROPE_STAIR,False)
def generic_update(f):
    n,s0,s1=shot(f);t=(f-s0)/FPS;T=(f-1)/FPS;d=DIRECTION[n];g=d['stage'];c=base_center(n)
    W.tick(T)
    for val,k in fx.CLOCK:val.default_value=T*k
    for o in(SEA,WAVE,CL,CR,BW,DROP,SPARK,COLD,MIST,SMOKE,CORE,EYE,*RING,*[v[0] for v in FL.values()]):o.hide_render=True
    for l in(RIM,FILL,WARM,P1,P2,P3,BEACON,KEY,beamlight):l.data.energy=0
    hide_extra();visible(frag,False)
    for o in CROWD:o.hide_render=True
    for o in TOWN:o.hide_render=g in ('quay','reunion','dawn','momboat')
    BED.hide_render=True;FARP.hide_render=g not in ('quay','reunion','dawn','momboat')
    for o in FERRY:
        o.hide_render=True
        for ch in o.children_recursive:ch.hide_render=True
    for prop in(house,ped,radio_stand,radio,mr,boat):gv(prop,False)
    for r,role in((SR,'S'),(DR,'D'),(MOM,'M'),(PIP,'P')):
        show=role in d['cast']
        for ob in r.children_recursive:ob.hide_render=not show
        fa=actor_info(role,n,t,T)[2] if show else 0
        face({'S':'Soovierr','D':'Dad','M':'Grandma','P':'Pip'}[role],fa)
    for k,on in(('27',True),('• X',False)):
        for o in GL[k]:o.scale=(1,)*3 if on else (.0001,)*3
    base_light(n,t,T,c)
    seaZ={'pipboat':-1.05,'momboat':-1.05,'exterior':-1.5,'attic':-3.7,'balcony':-2.3,'stairs':-2.6,'lens':-4.5,'reunion':-2.7,'quay':-2.3,'dawn':-2.7}[g]
    if g in ('pipboat','momboat'):
        boat.location=c+V((0,0,.05+.10*sin(tau*.26*T)));gv(boat,True)
    if g in ('exterior','balcony'):gv(ext,True);gv(doorlanding,n=='08.4')
    if g=='attic':
        gv(att,True);F=c+V((-3.5,-1.1,4.7));flame('fire0',F,.33,.8);light(P1,F+V((0,.4,.3)),330,'ffab5a');light(RIM,c+V((0,-6,7.5)),1250,'75d6ff',c+V((0,0,3)));CMP['amt'].default_value=.20
    if g=='stairs':gv(stairs,True)
    if g=='lens':
        gv(lensroom,True);light(P1,c+V((-1.8,.65,3.75)),65,'ffbb74');light(RIM,c+V((3,-6,7)),1400,'71c8ff',c+V((0,0,3.8)));CMP['amt'].default_value=.26
    if g in ('quay','reunion','dawn'):
        gv(reunion,True);boat.location=c+V((5.8,-6.8,-1.3));gv(boat,True);light(WARM,c+V((-4,5.2,5.7)),840,'ffaf6d',c+V((0,.5,2.8)))
        if g=='dawn':SKY['sky'].default_value=.62;S.view_settings.exposure=.20
    # Full additional actors (no headless merged mesh in foreground). For still-only proof.
    for role,rr,name in (('A',FRIEND_A,'Friend A'),('B',FRIEND_B,'Friend B'),('N',NEIGHBOR,'Neighbor keeper')):
        if role in d['cast']:
            a,p,fa=actor_info(role,n,t,T);place_clone(rr,name,p,f,160,fa,6,4)
    # Directed real hand props and supported stationary props.
    role=d['lead'];rig={'S':SR,'D':DR,'M':MOM,'P':PIP,'N':NEIGHBOR,'A':FRIEND_A,'B':FRIEND_B}.get(role,SR)
    wrist=bone(rig,'L_Wrist',(0,-.1,-.40));rw=bone(rig,'R_Wrist',(0,-.1,-.40));prop=d['prop'];ac=d['action']
    if prop in ('radio','microphone'):
        if prop=='radio':show_prop(mr if role=='M' else radio,wrist,(.05,0,pi))
    if prop=='logbook':
        if g=='attic':show_prop(bookprop,ATT+V((.90,.85,3.17)),(0,0,0))
        else:show_prop(bookprop,wrist.lerp(rw,.5),(math.radians(-10),0,0))
        txtold.hide_render=d['module']>=19;txtnew.hide_render=d['module']<19
    if prop in ('tools','battery','flashlight','key','shard','phao','rope'):
        if prop=='tools':
            pos=prop_point(n,'receiver')+V((.85,.25,-.25)) if g=='balcony' else (ATT+V((.0,.58,2.99)) if g=='attic' else c+V((1.7,.12,.65)))
            show_prop(toolsprop,pos)
        elif prop=='battery':
            if d['focus']=='cart':
                cy=2.85 if n=='13.2' else .55;cz=2.85 if g=='stairs' else .38
                show_prop(cartprop,c+V((0,cy,cz)),(0,0,pi));show_prop(batteryprop,c+V((0,cy,cz+1.15)))
            elif ac=='carry':show_prop(batteryprop,wrist.lerp(rw,.5))
            elif g=='lens':show_prop(batteryprop,c+V((2.72,-.57,.52)))
            else:show_prop(batteryprop,prop_point(n,'battery')+V((-.7,0,.22)))
        elif prop=='flashlight':show_prop(flash,rw,(.0,.0,pi));light(P3,rw+V((0,.15,.2)),65,'ffd191')
        elif prop=='key':show_prop(keyprop,rw,(.05,.1,pi))
        elif prop=='shard':visible(frag,True);frag.location=rw;frag.rotation_euler=(.1,.25,.1)
        elif prop=='phao':show_prop(phao,rw+V((.0,.0,-.44)) if ac=='place' else c+V((0,-4.0,seaZ+.25)))
        elif prop=='rope':
            visible(ROPE_STAIR,True);anchor=c+V((2.08,.8,3.4)) if g=='stairs' else c+V((4.9,-2.5,1.15))
            for i,a in enumerate((rw,rw.lerp(anchor,.35)+V((0,0,-.17)),rw.lerp(anchor,.72)+V((0,0,-.15)),anchor)):spl.points[i].co=(*a,1)
    if n=='08.4':
        for rr in (DR,MOM,NEIGHBOR):
            for ob in rr.children_recursive:ob.hide_render=True
        hold=1-e(t,4.65,6.35);grip_door_contact(f,t,hold,True)
        doorpivot.rotation_euler.z=-1.32*e(t,4.8,6.65)
    if d['focus']=='sign':gv(signprop,True)
    if n in ('13.2','13.3'):
        lenscarry.scale=(1.18,)*3
        show_prop(lenscarry,bone(DR,'L_Wrist',(0,-.06,-.42))+V((-.12,.40,.18)),(.05,0,pi))
    if d['focus']=='cart' and prop!='battery':show_prop(cartprop,c+V((0,.55,.38)),(0,0,pi));show_prop(batteryprop,c+V((0,.55,1.53)))
    # The beacon beam is enabled only after the actual repair, and toy lens volume is physically linked to lamp.
    if d['module']>=16 or n=='15.4':
        if g=='lens':
            power=.25+.95*e(t,.3,1.3) if n=='15.4' else 1.15
            beacon_bsdf.inputs['Emission Color'].default_value=lin('ffd387');beacon_bsdf.inputs['Emission Strength'].default_value=power
            light(P1,LENS+V((0,.45,3.9)),800*power,'ffbd75')
            if n=='15.4' and t>4.6:beam_strength.outputs[0].default_value=.040
            if n=='17.3':
                show_prop(phao,LENS+V((6,-28,seaZ+.5)))
                beam_strength.outputs[0].default_value=.010
                place_beam(LENS+V((0,0,3.82)),LENS+V((6,-28,seaZ+1.3)),.8)
            else:place_beam(LENS+V((0,0,3.82)),LENS+V((0,-160,1.5)),.8)
        elif g in ('quay','reunion','dawn','pipboat','momboat'):
            origin=V((0,12.5,18.2));target=V((0,-58,2.4)) if d['module']>=17 else V((22,-55,2.4));place_beam(origin,target,1.0)
    GLOW.default_value=.30 if d['module']>=17 else .43
    if n=='05.4':
        ext.location=V((0,-15,-3));gv(ext,True)
        def flood_station(X,Y,P,A):
            z=ss(-5,-12,Y)*np.exp(-(X/18)**4);P[...,2]+=6.9*z;A['foam']+=.22*z
        water(SEA,W.sea(c.x,c.y-8,rough=.92,level=seaZ,mod=flood_station))
    else:water(SEA,W.sea(c.x,c.y-8,rough=.65 if d['module']>=18 else 1.0,level=seaZ))
    H=wave_level(T)
    D=[];M=[]
    if H>4.5:
        wa=W.wave(T,c.y-28-H*.34,H,.75,level=seaZ,cx=c.x,half=90);water(WAVE,wa)
        lip=wa[3];lip=lip[abs(lip[:,0]-c.x)<32]
        D.append(sheet(lip,T,14000,1.45,(0,5.3,3.7),(3.3,3.3,3.2),145,(.015,.095)))
        M.append(puffs(lip,T,36,1.9,(0,2.6,.9),2.4,.27,146,jit=1.3))
    cam=np.array(CAM.matrix_world.translation)
    if D:
        z=join(*D);vis=(z[1]>.002)&(np.linalg.norm(z[0]-cam,axis=1)>3.2);fx.points(DROP,z[0][vis],z[1][vis],z[2][vis])
    if M:mist(MIST,*M)
    CMP['glare'].inputs['Strength'].default_value=.38;CMP['lens'].inputs['Dispersion'].default_value=.007;CMP['lens'].inputs['Distortion'].default_value=-.012
def update(f):
    n,_,_=shot(f)
    if n in OLD_NAMES:
        hide_extra();OPENING_UPDATE(f)
    elif n in REPS:
        hide_extra();REP_UPDATE(f);gv(doorlanding,False)
        if n=='08.2' and (f-shot(f)[1])/24>4.3:
            for rr in (DR,MOM,NEIGHBOR):
                for ob in rr.children_recursive:ob.hide_render=True
            grip_door_contact(f,(f-shot(f)[1])/24,e((f-shot(f)[1])/24,4.3,5.7),False)
    else:generic_update(f)
# Hand contact must be part of the *baked* bone animation, including both shutter sides.
# An integer-frame pose edit alone is overwritten when Cycles evaluates fractional subframes.
BAKE_NO_CONTACT=bake
def bake():
    BAKE_NO_CONTACT()
    want=sorted({round(q,2) for f in FR for q in (f-1,f-.49,f,f+.49,f+1)})
    hip=SR.pose.bones['Hips'];corrections=[]
    for q in want:
        n,s0,s1=shot(q);t=(q-s0)/FPS
        if n=='08.2' and t>4.30:hold=e(t,4.3,5.7);ky=False
        elif n=='08.4':hold=1-e(t,4.65,6.35);ky=True
        else:continue
        whole=math.floor(q);S.frame_set(whole,subframe=q-whole);bpy.context.view_layer.update()
        rw=bone(SR,'R_Wrist',(0,-.1,-.40))
        early=(1-e(t,1.40,3.15)) if ky else 0.
        target=EXT+V((1.45+.50*early if ky else 1.40,4.40+1.05*early if ky else 3.97,rw.z))
        dd=V((target.x-rw.x,target.y-rw.y,0))*hold
        pos=hip.location.copy()+hip.bone.matrix_local.to_quaternion().inverted()@(dd/SR.scale[0])
        corrections.append((q,pos,tuple(round(x,3) for x in rw)))
    for q,pos,old in corrections:
        hip.location=pos;hip.keyframe_insert(data_path='location',frame=q,group='Hips')
    from rig import action_curves
    for curve in action_curves(SR):
        if curve.data_path.endswith('Hips"].location'):
            for kp in curve.keyframe_points:kp.interpolation='LINEAR'
    for q,pos,old in corrections:
        whole=math.floor(q);S.frame_set(whole,subframe=q-whole);bpy.context.view_layer.update()
        rw=tuple(round(x,3) for x in bone(SR,'R_Wrist',(0,-.1,-.40)))
        print('BAKE CONTACT',q,'raw',old,'corrected',rw,flush=True)
exec(compile(Path('long_repair_director.py').read_text(),'long_repair_director.py','exec'))
exec(compile(Path('long_repair_director_r3.py').read_text(),'long_repair_director_r3.py','exec'))
# Stills gate ONLY. Every representative is a render of actual full source, and no picture render interval allowed here.
assert SCALE==25 and SPP==8 and len(FR)<=100
assert all(not (687<=f<=720 or 14367<=f<=14400) for f in FR)
assert all(shot(f)[0] in OLD_NAMES or shot(f)[0] in DIRECTION for f in FR)
os.makedirs(OUT,exist_ok=True);setup();S.frame_start=1;S.frame_end=14400;S.render.fps=24
bake();print('FULL 84 SHOT COVERAGE — STILL GATE ONLY',flush=True)
for f in FR:
 path=f'{OUT}/{f:05}.jpg'
 if os.path.exists(path) and os.path.getsize(path)>5000:continue
 z0=time.time();S.frame_set(f);update(f);bpy.context.view_layer.update();z1=time.time()
 S.render.filepath=os.path.abspath(OUT)+f'/_{f:05}.jpg'
 bpy.ops.render.render(write_still=True);os.replace(S.render.filepath,path)
 print('SAVED FULL STILL',f,shot(f)[0],'prep',round(z1-z0,1),'render',round(time.time()-z1,1),flush=True)
