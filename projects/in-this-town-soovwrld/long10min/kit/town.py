"""IN THIS TOWN — The tide knows. Original scene direction atop SoovWrld kit (MIT / CC BY 4.0)."""
import math, json
from pathlib import Path
from mathutils import Matrix
CUT=[('hook',1),('lie',99),('flood',190),('radio',270),('confess',350),('recede',430),('mom',510),('twist',610),('end',687)]
def smooth(a,b,t):return e(t,a,b)
MOM=bpy.data.objects['Grandma_Rig']
MOM.location=(0,0,0)
MOM.scale=(.95,)*3
for o in MOM.children:o.hide_render=False
# Imported M atlas has only three cells. Use the kit's full Toony face atlas for the mother role,
# and remove opaque gold spectacles from the rigged head so the emotion remains legible.
mh=bpy.data.objects['Grandma • Head'];mbm=bmesh.new();mbm.from_mesh(mh.data)
bmesh.ops.delete(mbm,geom=[f for f in mbm.faces if f.material_index==1],context='FACES')
mbm.to_mesh(mh.data);mbm.free();mh.data.update()
for node in bpy.data.materials['Painted expressions Grandma'].node_tree.nodes:
    if node.type=='TEX_IMAGE':node.image=bpy.data.images['S.png']

# Transform only the imported Grandma character's role/costume; keep licensed painted expressions.
# Build a larger and readable rescue boat, a broken emergency lighthouse lens and radio using original geometry.
def material(name,h,rough=.55,metal=0.,em=0):
    m,n=fx.mat(name);b=n('ShaderNodeBsdfPrincipled',{'Base Color':lin(h),'Roughness':rough,'Metallic':metal,'Emission Color':lin(h),'Emission Strength':em})
    n('ShaderNodeOutputMaterial',{'Surface':b.outputs[0]});return m
navy=material('Town nautical navy','122a40',.36); deck=material('Town oiled cedar','895239'); copper=material('Town brass','ba884a',.3,.55); cream=material('Town ivory','d3ba8d'); dark=material('Town charcoal','182329'); red=material('Town safety red','b53824'); cyan=material('Town fractured blue glass','85d9df',.16,.18); lit=material('Town radio display','ffc278',.34,0,3); black=material('Town broken beacon','14242c',.26); orange=material('Town lantern glass','ffb052',.27,0,4)
def cube(name,loc,dim,mat,bevel=.06,parent=None):
    bpy.ops.mesh.primitive_cube_add(size=1,location=loc);o=bpy.context.object;o.name=name;o.dimensions=dim;bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
    if bevel:
        mod=o.modifiers.new('Round toy edge','BEVEL');mod.width=bevel;mod.segments=2
        mod=o.modifiers.new('Weighted normals','WEIGHTED_NORMAL')
    o.data.materials.append(mat)
    if parent:o.parent=parent
    return o
def mesh(name,verts,faces,mat,parent=None):
    me=bpy.data.meshes.new(name);me.from_pydata(verts,[],faces);me.update();ob=fx.obj(name,me,mat)
    if parent:ob.parent=parent
    return ob
def group(name):
    o=bpy.data.objects.new(name,None);S.collection.objects.link(o);return o
boat=group('Town rescue boat')
# Bow at -Y, wide unobscured stern deck. Deck floor world Z = boat Z + 1.30.
outline=[(-2.8,4.7),(-3.25,2.8),(-3.2,-2.6),(-2.,-5.2),(0,-6.8),(2.,-5.2),(3.2,-2.6),(3.25,2.8),(2.8,4.7)]
vs=[(x*sc,y*sc,z) for z,sc in [(-1.4,.72),(-.5,.94),(1.3,1.)] for x,y in outline];N=len(outline)
fs=[tuple(range(N-1,-1,-1))]+[(j*N+i,j*N+(i+1)%N,(j+1)*N+(i+1)%N,(j+1)*N+i) for j in range(2) for i in range(N)]+[tuple(range(2*N,3*N))]
hull=mesh('Rescue boat — sculpted hull',vs,fs,navy,boat)
for o in (hull,):
    m=o.modifiers.new('Hull edge soften','BEVEL');m.width=.06;m.segments=3
# deck as real geometry, no hovering, planks and interrupted rails.
for i in range(12):
    y=-3+i*.62;wid=5.9 if y>-2.6 else 5.3
    cube('Cedar deck plank', (0,y,1.38),(wid,.59,.16),deck,.035,boat)
for x in (-3.17,3.17):
    cube('Ivory gunwale',(x,.4,1.55),(.25,7.9,.26),cream,.05,boat)
    for y in (-2.8,-.8,1.2,3.5):cube('Brass rail stanchion',(x,y,2.0),(.13,.13,1.2),copper,.025,boat)
    cube('Rail top',(x,.35,2.57),(.18,7.7,.18),copper,.045,boat)
cube('Aft rail',(0,4.1,2.57),(6.0,.18,.18),copper,.045,boat)
cube('Low front console',(0,-3.75,2.25),(2.9,1.55,1.7),navy,.16,boat)
cube('Console pane',(0,-4.35,3.18),(2.4,.22,1.35),cyan,.08,boat)
for x in (-1.1,1.1):
    cube('Bow marker',(x,-4.75,2.2),(.30,.30,.30),orange,.05,boat)
# original shoreline house / orange lit dormer roof beside boat.
house=group('Weather station house')
house.location=(-1.7,-13,-.3)
cube('Weather station walls',(0,0,2.1),(7.3,7.5,4.2),cream,.13,house)
verts=[(-4.2,-4.3,4.1),(4.2,-4.3,4.1),(4.2,4.3,4.1),(-4.2,4.3,4.1),(0,-4.3,6.2),(0,4.3,6.2)]
mesh('Gabled roof',verts,[(0,4,5,3),(4,1,2,5),(0,1,4),(3,5,2),(0,3,2,1)],red,house)
for x in (-2.2,2.2):
    cube('Warm station window',(x,3.78,2.5),(1.35,.08,1.5),orange,.05,house)
# Broken lamp housing, recognizable split socket and shattered triangular lens.
HERO=V((-1.,-1.4,0)); base=HERO+V((3.0,.8,0))
ped=group('Broken emergency beacon');ped.location=base
cube('Beacon pedestal',(0,0,1.35),(1.05,1.05,2.7),navy,.09,ped)
cube('Brass collar',(0,0,2.8),(1.5,1.5,.3),copper,.06,ped)
cube('Dark broken socket',(0,0,3.1),(1.2,1.2,.48),black,.1,ped)
# Three unequal shards attached to rim with a visibly missing half; none is emissive.
for j,(a,b,c) in enumerate([((-.64,-.58,3.25),(-.19,-.58,3.25),(-.57,-.58,4.28)),((.21,-.58,3.25),(.64,-.58,3.25),(.58,-.58,3.99)),((-.65,.57,3.25),(.15,.57,3.25),(-.53,.57,4.15))]):
    ob=mesh('Jagged beacon glass %d'%j,[a,b,c],[(0,1,2)],cyan,ped);mod=ob.modifiers.new('Glass thickness','SOLIDIFY');mod.thickness=.035
frag=mesh('Shard in child hand',[(-.35,0,-.40),(.33,0,-.28),(.17,.1,.52),(-.18,.07,.36)],[(0,1,2,3)],cyan);mod=frag.modifiers.new('Shard solid','SOLIDIFY');mod.thickness=.055
def make_radio(name):
    g=group(name)
    cube(name+' body',(0,0,0),(.60,.30,.85),dark,.08,g)
    cube(name+' display',(0,-.161,.20),(.37,.032,.22),lit,.035,g)
    cube(name+' orange call button',(0,-.175,-.09),(.19,.045,.18),red,.03,g)
    for x in (-.15,0,.15):cube(name+' grille',(x,-.168,-.26),(.055,.025,.16),cream,.01,g)
    cube(name+' antenna',(.19,0,.66),(.072,.072,.79),dark,.03,g)
    return g
radio=make_radio('Child harbor radio');mr=make_radio('Mother boat radio')
# Reach contact measured at F277, not decoupled interpolation. Radio rests on a real dock relay stand
# before the hand touches it, then becomes a wrist-driven prop for entire lift.
RADIO_ANCHOR=V((-2.640,-.342,1.857))
radio_stand=group('Dock radio relay stand')
radio_stand.location=V((RADIO_ANCHOR.x,RADIO_ANCHOR.y,0))
cube('Radio stand base',(0,0,.10),(.68,.65,.20),navy,.06,radio_stand)
cube('Radio stand post',(0,0,.74),(.33,.34,1.15),navy,.05,radio_stand)
cube('Radio stand brass tray',(0,0,1.36),(.88,.77,.14),copper,.06,radio_stand)
def visible(o,on):o.hide_render=not on
def gv(g,on):
    visible(g,on)
    for child in g.children_recursive:visible(child,on)
# Character blocking. Use body pose driver and spring overshoot, head follow and cape wave from kit.
def boat_pose(T):
    # consistent boat center across cuts; water retreats, lowering boat off roof.
    relief=e(T,16.5,19.8);lift=e(T,4.1,10.4)
    return V((6.4-4.6*relief,-12.9-13.5*relief,0.1+5.6*lift*(1-relief)+.16*sin(tau*.24*T)))
def child_pose(n,t,T):
    br=1.3*sin(tau*.42*T);fl=hit(t,.42,.76,1.55);s=spring(max(0,t-.22),1.8,4.8)
    # child faces positive Y away from wave, which remains behind in all reaction shots.
    if n=='hook':
        A=biped(yaw=165,lean=3+br+8*fl,pitch=9-19*e(t,.85,2.3),turn=-10+12*e(t,1.1,2.),l=(-24,20,0),le=-22,r=(-36,8,-4),re=-65-10*fl,lk=9,rk=12,spread=7)
        return cape(A,T,1.4),HERO+V((0,0,-.05)),14,0
    if n=='lie':
        gaze=e(t,.6,1.0);a=e(t,.12,.48)-e(t,2.3,3.3)
        A=biped(yaw=158,lean=br-7*a,twist=-5*a,pitch=9-21*gaze,turn=-10+24*gaze,l=(-18,15,0),le=-33,r=(-34+12*gaze,8,0),re=-62+6*gaze,lk=8,rk=8,spread=6)
        return cape(A,T,1.2),HERO,10 if t<.65 else 18 if t<1.0 else 14,0
    if n=='radio':
        a=e(t,7/24,.95)+.14*hit(t,.86,1.05,1.45)
        A=biped(yaw=160,lean=br+17*hit(t,0,.45,.9),twist=12*(1-min(1,a)),pitch=11-13*a,turn=12-15*a,l=(-15-44*a,15+3*a,0),le=-15-75*a,r=(-28,16,0),re=-48,lk=15+12*(1-min(1,a)),rk=16,spread=8)
        return cape(A,T,1.45,.5*hit(t,.2,.5,.9)),HERO+V((0,.05,-.10)),14 if t<.8 else 22,0
    if n=='confess':
        a=e(t,0,1.15);settle=spring(t-.4,1.2,4.5);settle=0 if t<.4 else settle
        A=biped(yaw=160,lean=br+9*(1-a)-4*a,pitch=15-24*a,turn=-9+8*a,l=(-60,14,0),le=-87,r=(-30-24*settle,16,0),re=-48-15*settle,wl=0,wr=-13,lk=10,rk=12,spread=7)
        return cape(A,T,1.2*(1-.45*a)),HERO+V((0,0,-.06)),17 if t<.55 else 8 if t<2.15 else 12,0
    return biped(),V((0,60,0)),0,0
act_s=child_pose
def dad_pose(n,t,T):
    if n not in ('flood','recede','mom','twist'):return biped(),V((0,64,0)),0
    p=boat_pose(T);a=0.5+.4*wob(T,8,1.2) if n=='flood' else .45*(1-e(t,.2,1.4)) if n=='recede' else .15
    # Dad crouches and reaches the right gunwale, feet on deck.
    A=biped(yaw=70 if n in ('flood','recede') else 160,lean=8+14*a,twist=5*wob(T,3,.8),pitch=-7+10*a,turn=-8,l=(-37-28*a,19,-6),r=(-42-22*a,22,0),le=-30-20*a,re=-30-20*a,lk=10+15*a,rk=14+16*a,spread=9)
    return A,p+V((-1.65,1.85,1.48-.16*a)),17 if n=='flood' else 12
act_d=dad_pose
def mom_pose(n,t,T):
    if n not in ('flood','recede','mom','twist'):return biped(),V((0,66,0)),0
    p=boat_pose(T);isclose=n in ('mom','twist');fear=(e(t,.25,.8) if n=='twist' else .36)
    A=biped(yaw=165,lean=1+2*sin(tau*.42*T)-12*fear,pitch=4-12*fear,turn=-8+24*fear,l=(-48,12,0),le=-65,r=(-12-30*fear,17+14*fear,0),re=-19-36*fear,lk=14,rk=10,spread=8)
    return A,p+V((1.25,-.8,1.43)),14 if isclose else 0
def cam_at(n,t,T,d):
    k=e(t,0,d);p=boat_pose(T);h=HERO
    if n=='hook':
        return h+L3((-4.3,7.8,1.6),(-3.9,7.1,2.55),k),h+L3((.9,0,3.5),(.6,-.35,3.7),k),lerp(23,26,k),-4+2*k,1.5,h+V((0,0,3.6)),.07,.015
    if n=='lie':
        return h+L3((2.7,7.7,3.1),(2.0,6.1,3.6),k),h+V((-.15,.0,3.85)),lerp(43,50,k),2.2,1.0,h+V((1.2*(1-k),.1,3.8+(.5*k))),.06,.0
    if n=='flood':
        return p+L3((-14,17,4.0),(-11,17,13),k),p+L3((-2,-4,6),(-2,-10,8),k),22+4*k,-6+3*k,3.2,p+V((0,0,3.1)),.08,.06
    if n=='radio':
        return h+L3((3.7,7.8,2.0),(.7,7.0,3.6),k),h+V((-.8,.25,3.25+.55*k)),31+7*k,3*(1-k),1.05,h+V((-.8,.1,3.4)),.065,.02
    if n=='confess':
        return h+L3((-1.6,7.7,3.9),(-.9,6.1,3.8),k),h+V((0,.05,3.95)),43+8*k,1.8*(1-k),.95,h+V((0,.05,4.10)),.05,0
    if n=='recede':
        return p+L3((-13,14,9),(-15,21,12),k),p+V((0,0,2.9)),25-3*k,2*(1-k),3.5,p+V((0,0,2.8)),.065,.035
    if n=='mom':
        return p+L3((4.2,8.4,4.8),(3.3,7.3,5.0),k),p+V((1.25,-.8,4.85)),35+6*k,-3*(1-k),1.35,p+V((1.25,-.55,5.0)),.055,.0
    return p+L3((3.1,8.2,4.7),(5.8,9.7,6.9),k),p+L3((.2,-1.3,4.9),(.3,-9.8,11.5),k),34-12*k,-3-4*k,1.8+1.6*k,p+L3((1,-.7,5.0),(0,-12,11),k),.085,.16*hit(t,.65,.85,3.25)
# Set faces with the same atlas switching operation; test the exact cell in stills.
def base_light(n,t,T,p):
    SKY['moon'].inputs[0].default_value,SKY['moon'].inputs[1].default_value,SKY['moon'].inputs[2].default_value=V((.30,-1,.62)).normalized()
    SKY['sky'].default_value=.48;SKY['flash'].default_value=0.
    S.view_settings.exposure=.25;CMP['fog'].default_value=(.025,.045,.085,1);CMP['amt'].default_value=.36
    ms=S.world.mist_settings;ms.start=15;ms.depth=115;ms.falloff='LINEAR'
    GLOW.default_value=.43;KEY.data.color=(.55,.75,1.);fx.aim(KEY,(20,-60,45),(0,0,0));KEY.data.energy=1.25
    light(BEACON,(0,12.5,17.8),10)
    light(RIM,p+V((-3,-5,8)),1200,'8adfff',p+V((0,0,3.8)))
    light(FILL,p+V((5,7,5)),340,'8ba9ff',p+V((0,0,3.3)))
    light(WARM,p+V((-4,4,5.5)),650,'ffab63',p+V((0,0,2.8)))
def update(f):
    n,s0,s1=shot(f);t=(f-s0)/FPS;T=(f-1)/FPS;d=(s1-s0)/FPS
    W.tick(T)
    for v,k in fx.CLOCK:v.default_value=T*k
    for o in (SEA,WAVE,CL,CR,BW,DROP,SPARK,COLD,MIST,SMOKE,CORE,EYE,*RING,*[v[0] for v in FL.values()]):o.hide_render=True
    for l in (RIM,FILL,WARM,P1,P2,P3,BEACON,KEY):l.data.energy=0
    for o in CROWD:o.hide_render=True
    for o in TOWN:o.hide_render=False
    BED.hide_render=True;FARP.hide_render=False
    for o in FERRY:
        o.hide_render=True
        for c in o.children:c.hide_render=True
    harbor=n in ('hook','lie','radio','confess');p=boat_pose(T)
    boat.location=p;boat.rotation_euler=(0,0,0) # consistent deck contact, pose-body rocking supplies reaction
    gv(boat,not harbor);gv(house,True);gv(ped,harbor)
    for r,on in ((SR,harbor),(DR,not harbor),(MOM,not harbor)):
        for ob in r.children_recursive:ob.hide_render=not on
    face('Soovierr',act_s(n,t,T)[2]);face('Dad',act_d(n,t,T)[2]);face('Grandma',mom_pose(n,t,T)[2])
    for k,on in (('27',True),('• X',False)):
        for o in GL[k]:o.scale=(1,)*3 if on else (.0001,)*3
    base_light(n,t,T,HERO if harbor else p)
    a=hit(t,.2,.6,.9) if n=='lie' else 0.0
    # Real volumetric, very small orange flame from a single practical lantern; no magic from hands.
    if harbor:
        flame('fire0',HERO+V((-3.1,-.5,2.7)),.29,.9);light(P3,HERO+V((-3.0,-.35,3.1)),130*(1+.2*wob(T,3,3)),(1,.47,.16))
        visible(frag,n in ('hook','lie','confess'));frag.location=bone(SR,'R_Wrist',(0,-.20,-.60));frag.rotation_euler=(.1,.25,.1)
        gv(radio,n in ('radio','confess'))
        if n=='radio' and f<=277:
            radio.location=RADIO_ANCHOR
        else:radio.location=bone(SR,'L_Wrist',(0,-.1,-.43))
        radio.rotation_euler=(0.15,0,pi)
    else:visible(frag,False);gv(radio,False)
    gv(radio_stand,n=='radio')
    gv(mr,n in ('mom','twist'));mr.location=bone(MOM,'L_Wrist',(0,-.1,-.43));mr.rotation_euler=(.05,0,pi)
    # Water is an actual FFT swell plus changing, curling mesh, with coherent height and origin across cuts.
    rise=e(T,2.0,10.6);relief=e(T,16.3,19.8);again=e(T,25.5,28.3)
    H=(22+22*rise)*(1-relief)+4*relief+37*again
    y0=-36-9*rise+13*again
    if n in ('flood','recede','mom','twist'):y0=p.y-24-H*.35
    # Raised flood across shoreline but not through deck boards.
    sea_level=-1.05+5.6*e(T,4.1,10.4)*(1-e(T,16.5,19.8))
    if harbor:sea_level=-1.05+.4*rise*(1-relief)
    def mod(X,Y,P,A):
        k=ss(y0+H*1.35,y0+H*.55,Y);P[...,2]-=k*1.8;A['foam']+=.38*np.exp(-((Y-(y0+H*.86))/(H*.16))**2)
    water(SEA,W.sea(0,-12 if harbor else p.y,rough=1.1,level=sea_level,mod=mod))
    D=[];M=[]
    if H>10.6:
        wa=W.wave(T,y0,H,.65+.28*rise,level=sea_level);water(WAVE,wa);lp=wa[3];lp=lp[abs(lp[:,0])<37]
        D.append(sheet(lp,T,14000,1.45,(0,6,3.8),(3.8,3.2,3.2),101,(.015,.10)))
        M.append(puffs(lp,T,38,1.9,(0,3,1.),2.7,.31,102,jit=1.3))
    if n in ('flood','recede','twist'):
        ringp=np.array([[p.x+sg*2.7,p.y+v,sea_level+.5] for v in np.linspace(-5,5,48) for sg in (-1,1)])
        D.append(sheet(ringp,T,5000,1.0,(0,1.4,4.0),(1.4,2.4,1.2),103,(.01,.055)))
        M.append(puffs(ringp,T,15,1.3,(0,.6,.6),.5,.18,104,jit=.4))
    if n=='radio':light(P1,radio.location+V((0,.35,.25)),24,'ffce83')
    if n=='confess':
        S.view_settings.exposure=.25+.03*e(t,.8,2.1);GLOW.default_value=.55-.15*e(t,1.1,2.4)
    if n=='twist':
        q=hit(t,.8,1.0,1.4);SKY['flash'].default_value=1.35*q;light(WARM,p+V((-4,4,5)),650+300*q,'ffab63',p+V((0,0,3)))
    cam=np.array(CAM.matrix_world.translation)
    if D:
        q=join(*D);vis=(q[1]>.002)&(np.linalg.norm(q[0]-cam,axis=1)>3.2);fx.points(DROP,q[0][vis],q[1][vis],q[2][vis])
    if M:mist(MIST,*M)
    CMP['glare'].inputs['Strength'].default_value=.42 if n in ('flood','twist') else .32
    imp=cam_at(n,t,T,d)[7];CMP['lens'].inputs['Dispersion'].default_value=.006+.05*min(.6,imp);CMP['lens'].inputs['Distortion'].default_value=-.012-.05*min(.5,imp)
