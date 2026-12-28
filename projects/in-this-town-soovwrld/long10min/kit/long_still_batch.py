"""Representative 10-minute storyboard STILL-ONLY batch. Actual Blender scene; no video render.
Pin approved SoovWrld scene and corrected radio source. Later full construction will map every planned shot.
"""
from pathlib import Path
SRC=Path('film.py').read_text(encoding='utf8').split("if __name__=='__main__':")[0]
SRC=SRC.replace("for o in(CAM,SR,DR,MOM):o.animation_data_clear()", "for o in(CAM,SR,DR,MOM,PIP):o.animation_data_clear()")
SRC=SRC.replace("for rig,act in((SR,act_s),(DR,act_d),(MOM,mom_pose)):", "for rig,act in((SR,act_s),(DR,act_d),(MOM,mom_pose),(PIP,pip_pose)):")
SRC=SRC.replace("for o in(CAM,CAM.data,SR,DR,MOM):", "for o in(CAM,CAM.data,SR,DR,MOM,PIP):")
exec(compile(SRC,'film.py','exec'))
assert SCALE==25 and SPP==8,'Storyboard still gate only; no motion render'
PLAN=json.loads(Path('long-plan.json').read_text());SHOTLIST=[j for m in PLAN['modules'] for j in m['shots']]
SUPPORTED={'03.2','08.2','09.2','11.4','14.2','15.3','18.4'}
def shot(f):
    f=max(1,min(14366.49,f))
    s=next((s for s in SHOTLIST if s['start']-.5<=f<s['end']+.5),None)
    if s is None:
        s=min(SHOTLIST,key=lambda s:abs(f-s['start']))
    return s['shot'],s['start'],s['end']+1
PIP=O['Pip_Rig'];PIP.location=(0,0,0)
for o in PIP.children_recursive:o.hide_render=True
# Same licensed painted expression sheet as the other actors; Pip keeps his distinct cap/costume/scale.
for node in bpy.data.materials['Painted expressions Pip'].node_tree.nodes:
    if node.type=='TEX_IMAGE':node.image=bpy.data.images['S.png']
NEIGH=next(o for o in CROWD if o.name=='Islander 1')
BUD1=next(o for o in CROWD if o.name=='Islander 2');BUD2=next(o for o in CROWD if o.name=='Islander 3')
# New stage families. All original geometry stays untouched in set.blend.
EXT=V((100,-5,0));ATT=V((150,-3,0));ST=V((200,-3,0));LENS=V((250,0,0))
wood2=material('Weather station stained timber','62402F',.58)
slate2=material('Station naval slate','24384a',.48)
glass2=material('Replacement beacon aqua glass','a2deed',.12,.18)
pale=material('Station cream','c3b295',.51)
signalred=material('Signal cable red','ab3d2d',.42)
friendAmber=material('Friend A jacket amber','c08b38',.52)
friendBerry=material('Friend B jacket berry','803b6e',.52)
neighborNavy=material('Neighbor coat denim','315981',.51)
capBlue=material('Crew dark blue cap','35587c',.46)
capRed=material('Crew coral cap','bd5e35',.48)
def clone_actor(label,scale,coat,cap):
    rr=PIP.copy();rr.data=PIP.data.copy();rr.name=label+'_Rig';S.collection.objects.link(rr);rr.animation_data_clear();rr.location=(0,0,0);rr.scale=(scale,)*3
    for ob in PIP.children: # rigid bone-parent pieces
        no=ob.copy();no.data=ob.data.copy();no.name=label+' · '+ob.name.split('•')[-1].strip();S.collection.objects.link(no)
        no.parent=rr;no.parent_type=ob.parent_type;no.parent_bone=ob.parent_bone;no.matrix_parent_inverse=ob.matrix_parent_inverse.copy();no.matrix_basis=ob.matrix_basis.copy()
        for i,mat0 in enumerate(no.data.materials):
            if mat0.name.startswith('Painted expressions'):
                mat0=mat0.copy();mat0.name='Painted expressions '+label;no.data.materials[i]=mat0
            elif mat0.name=='teal':no.data.materials[i]=coat
            elif mat0.name in ('honey','honeyRib','lemon'):no.data.materials[i]=cap
        no.hide_render=True
    return rr
FRIEND_A=clone_actor('Friend A',.56,friendAmber,capBlue)
FRIEND_B=clone_actor('Friend B',.58,friendBerry,capRed)
NEIGHBOR=clone_actor('Neighbor keeper',.96,neighborNavy,capBlue)
CLONES=[FRIEND_A,FRIEND_B,NEIGHBOR]
def place_clone(rr,role,p,f,yaw,expression,lean=4,pitch=0):
    for ob in rr.children_recursive:ob.hide_render=False
    face(role,expression)
    A=biped(yaw=yaw,lean=lean,pitch=pitch,l=(-16,14,0),r=(-25,13,0),le=-30,re=-35,lk=9,rk=9,spread=7)
    sc=rr.scale[0];b=(V(p)+V((0,0,sc*2.038)))/sc
    for name,ang in A.items():
        if name in rr.pose.bones:insert_bone_keyframe(rr,name,f,ang,b if name=='Hips' else None)

beacon_glow=material('Warm glass edge','d3b98b',.27,0,.08)
def cyl(name,loc,r,depth,mat,parent=None,rot=(0,0,0)):
    bpy.ops.mesh.primitive_cylinder_add(vertices=48,radius=r,depth=depth,location=loc,rotation=rot);ob=bpy.context.object;ob.name=name;ob.data.materials.append(mat)
    m=ob.modifiers.new('Soft toy edge','BEVEL');m.width=.055;m.segments=2
    if parent:ob.parent=parent
    return ob
def torus(name,loc,major,minor,mat,parent=None,rot=(pi/2,0,0)):
    bpy.ops.mesh.primitive_torus_add(major_segments=64,minor_segments=10,location=loc,major_radius=major,minor_radius=minor,rotation=rot);ob=bpy.context.object;ob.name=name;ob.data.materials.append(mat)
    if parent:ob.parent=parent
    return ob
def plank_floor(g,width,depth,z,offset=(0,0)):
    for i in range(int(depth/.72)):
        cube('Floor cedar plank',(offset[0],offset[1]-depth/2+(i+.5)*.72,z),(width,.69,.26),deck,.035,g)
def rail(g,x,y0,y1,z):
    for y in np.linspace(y0,y1,5):
        cube('Rail post',(x,float(y),z+.76),(.19,.19,1.5),copper,.045,g)
    cube('Rail top',(x,(y0+y1)/2,z+1.5),(.24,y1-y0,.21),copper,.04,g)
# Weather station exterior. Foreground dock at waterline, raised front balcony and dark doorway.
ext=group('Weather station exterior V1');ext.location=EXT
plank_floor(ext,12,7,.0,(0,3))
cube('Station left wall',(-3.55,0,3.1),(.42,6.4,6.2),pale,.09,ext)
cube('Station right wall',(3.55,0,3.1),(.42,6.4,6.2),pale,.09,ext)
cube('Station rear wall',(0,-3.1,3.1),(7.3,.48,6.2),pale,.08,ext)
for x in (-2.65,2.65):cube('Station front wall',(x,3.1,3.1),(1.8,.43,6.2),pale,.08,ext)
cube('Front door lintel',(0,3.1,5.8),(3.4,.43,.78),pale,.065,ext)
door=cube('Locked timber door',(0,3.32,2.15),(2.8,.24,4.15),wood2,.10,ext)
for xx in (-1.08,-.36,.36,1.08):cube('Door plank groove',(xx,3.455,2.11),(.045,.035,3.93),dark,.01,ext)
cyl('Door latch',(1.03,3.58,2.1),.14,.20,copper,ext,(pi/2,0,0))
# Wide elevated balcony, real floor for neighbor and Dad on mic.
plank_floor(ext,10.1,3.7,5.55,(0,4.7))
for x in (-4.85,4.85):
    rail(ext,x,3.1,6.25,5.68)
for x in (-4.4,-2.7,-.7,1.3,3.3,4.4):
    cube('Balcony stanchion',(x,6.25,6.40),(.18,.18,1.48),copper,.035,ext)
cube('Balcony brass rail',(0,6.25,7.17),(9.8,.20,.20),copper,.045,ext)
verts=[(-4.25,-3.8,8.8),(4.25,-3.8,8.8),(4.25,3.8,8.8),(-4.25,3.8,8.8),(0,-3.8,11.0),(0,3.8,11.0)]
mesh('Weather station red gabled roof',verts,[(0,4,5,3),(4,1,2,5),(0,1,4),(3,5,2),(0,3,2,1)],red,ext)
for xx in (-2.6,2.6):
    cube('Station window amber',(xx,3.37,4.6),(1.04,.08,1.1),orange,.08,ext)
for xx in (-3.0,3.0):
    cube('Balcony upper shutter',(xx,3.1,7.7),(1.15,.2,1.6),slate2,.08,ext)
# A broadcast podium on the balcony, distinct from the tiny handheld set.
cube('Broadcast station desk',(0,5.55,6.65),(2.7,.62,1.86),navy,.13,ext)
cube('Broadcast brass edge',(0,5.55,7.68),(2.95,.79,.19),copper,.06,ext)
cube('Receiver body',(0,5.56,7.91),(1.4,.50,.34),dark,.07,ext)
cube('Receiver warm indicator',(0,5.84,7.94),(.45,.06,.12),lit,.025,ext)
cyl('Receiver microphone stand',(.7,5.45,8.68),.07,1.55,copper,ext)
cyl('Receiver microphone',(.7,5.46,9.5),.15,.38,dark,ext,(pi/2,0,0))
# Weather station attic: practical warm lamp, cold sea through real uncovered window.
att=group('Weather station attic V1');att.location=ATT
plank_floor(att,14,16,0,(0,3))
cube('Attic side L',(-6.7,3,4.1),(.42,16,8.1),wood2,.06,att)
cube('Attic side R',(6.7,3,4.1),(.42,16,8.1),wood2,.06,att)
cube('Attic window left',(-4.45,-4.7,4.1),(4.6,.42,8.2),wood2,.08,att)
cube('Attic window right',(4.45,-4.7,4.1),(4.6,.42,8.2),wood2,.08,att)
cube('Window sill',(0,-4.7,1.30),(4.7,.62,.34),copper,.06,att)
cube('Attic lower window wall',(0,-4.7,.6),(4.7,.42,1.2),wood2,.08,att)
cube('Attic top window beam',(0,-4.7,7.75),(4.7,.48,1.1),wood2,.08,att)
for x in (-2.15,0,2.15):
    cube('Cold window mullion',(x,-4.58,4.7),(.21,.3,6.4),copper,.055,att)
for y in (-3.8,.5,4.3):cube('Attic timber cross beam',(0,y,7.95),(13.4,.43,.42),wood2,.05,att)
cube('Attic closed timber ceiling',(0,3,8.28),(13.7,16.1,.34),wood2,.04,att)
for z in (1.2,2.5,3.8,5.1):
    cube('Shelf cedar',(-5.45,-2.3,z),(2.1,3,.26),deck,.05,att)
    for i in range(2):cube('Shelf crate',(-5.4,-2.75+i*.84,z+.37),(1.3,.65,.60),slate2 if i else wood2,.06,att)
# workbench with kit-style props, including spare lens and heavy battery.
for x in (-1.65,1.65):
    for y in (-1.05,.70):cube('Workbench leg',(x,y,1.23),(.26,.29,2.42),wood2,.06,att)
cube('Workbench top',(0,-.15,2.5),(4.1,2.6,.30),deck,.10,att)
cube('Spare battery body',(-.92,-.25,3.0),(1.52,1.02,.74),navy,.11,att)
cube('Battery red terminal',(-1.32,-.2,3.49),(.24,.25,.22),signalred,.045,att)
cube('Battery brass terminal',(-.55,-.2,3.49),(.24,.25,.22),copper,.045,att)
torus('Replacement lens outer metal ring',(1.06,-.22,3.48),.81,.12,copper,att)
cyl('Replacement lens aqua',(1.06,-.22,3.48),.72,.18,glass2,att,(pi/2,0,0))
for rad in (.18,.36,.54):torus('Lens concentric glass ridge',(1.06,-.35,3.48),rad,.035,beacon_glow,att)
# Cable reel and logbook.
cyl('Cable reel drum',(-.12,.75,2.84),.3,.72,signalred,att,(0,pi/2,0))
for x in (-.49,.25):cyl('Cable reel flange',(x,.75,2.84),.39,.08,copper,att,(0,pi/2,0))
cube('Station logbook',(.65,.74,2.70),(.87,.65,.12),cream,.045,att)
# Stair landing: believable platform, distinct missing span with temporary plank arrangement.
stairs=group('Broken lighthouse stair V1');stairs.location=ST
for i in range(6):
    z=.45*(i+1);y=5-i*.72;cube('Lower stair step',(0,y,z/2),(4.4,.74,z),deck,.055,stairs)
# two grounded landing supports at equal height, gap between.
cube('Lower landing',(0,.41,2.55),(4.35,1.55,.3),deck,.055,stairs)
cube('Lower landing support',(0,.40,1.19),(3.7,1.20,2.38),navy,.06,stairs)
cube('Upper landing',(0,-3.20,2.55),(4.35,1.75,.3),deck,.055,stairs)
cube('Upper landing support',(0,-3.20,1.19),(3.7,1.35,2.38),navy,.06,stairs)
for x in (-.65,.65):cube('Temporary bridge plank',(x,-1.34,2.76),(.83,3.65,.18),cream,.055,stairs)
for i in range(5):
    z=2.65+.51*(i+1);y=-4.5-i*.7;cube('Upper stair step',(0,y,z/2),(4.4,.75,z),deck,.055,stairs)
for xx in (-2.08,2.08):
    rail(stairs,xx,.2,1.1,2.70)
    rail(stairs,xx,-3.85,-2.45,2.70)
for xx in (-3.1,3.1):cube('Lighthouse rib column',(xx,-4,3.4),(.62,.65,6.8),pale,.1,stairs)
# Lens room: hexagonal platform and brass window cage; actual glass ring with no magical glow in install shot.
lensroom=group('Lighthouse lens chamber V1');lensroom.location=LENS
cyl('Chamber octagon timber floor',(0,0,-.12),7,.26,deck,lensroom)
# Each back-side frame leaves glass-open seascape and deep layered shadows.
for j in range(8):
    ang=tau*j/8;x,y=6.3*cos(ang),6.3*sin(ang)
    if y<3.1:
        cube('Lighthouse frame pier',(x,y,5.05),(.43,.43,10.1),copper,.07,lensroom)
for j in range(8):
    ang=tau*j/8;x,y=6.15*cos(ang),6.15*sin(ang)
    if y<2.0:
        ob=cube('Chamber low stone panel',(x,y,.74),(3.35,.42,1.47),pale,.08,lensroom);ob.rotation_euler.z=ang+pi/2
        ob=cube('Chamber upper lintel',(x,y,7.22),(3.35,.45,.65),wood2,.07,lensroom);ob.rotation_euler.z=ang+pi/2
cyl('Chamber roof',(0,0,10.15),6.95,.34,wood2,lensroom)
for z in (.48,7.6,9.96):
    torus('Chamber perimeter hoop',(0,0,z),6.35,.13,copper,lensroom,(0,0,0))
cyl('Lens pedestal',(0,0,1.23),1.30,2.46,navy,lensroom)
cyl('Lens brass platform',(0,0,2.50),1.68,.22,copper,lensroom)
# vertical main lens centered at h=3.9, face points toward camera/front, stacked optical rings.
torus('Beacon outer frame',(0,0,3.82),1.35,.23,copper,lensroom)
beacon_unlit=material('Unlit beacon sea glass','397584',.29,.08,0)
cyl('Beacon glass disc',(0,.0,3.82),1.22,.38,beacon_unlit,lensroom,(pi/2,0,0))
for rad in (.30,.55,.80,1.05):
    torus('Beacon concentric edge',(0,.24,3.82),rad,.045,beacon_glow,lensroom)
for xx in (-1.43,1.43):cube('Lens side mounting bracket',(xx,0,3.65),(.22,.52,1.72),copper,.065,lensroom)
cube('Lens room battery',(2.70,-.57,0.48),(1.45,.85,.91),navy,.09,lensroom)
cube('Lens room wire case',(2.7,-.57,1.04),(.86,.5,.17),signalred,.05,lensroom)
# Shared groups hidden per shot. Mother and Dad stay the actual approved models.
reunion=group('Dry rescue landing V1');reunion.location=V((0,-2.0,0))
plank_floor(reunion,13.0,7.4,.22)
for x in (-6.0,6.0):
    cube('Landing stanchion',(x,-2.6,.68),(.28,.28,1.20),copper,.055,reunion)
cube('Landing mooring post',(4.9,-2.5,.72),(.45,.48,1.43),wood2,.08,reunion)
STAGES=[ext,att,stairs,lensroom,reunion]
rope_mat=material('Stair safety rope ochre','c59b61',.85)
rc=bpy.data.curves.new('Safety rope geometry','CURVE');rc.dimensions='3D';rc.bevel_depth=.088;rc.bevel_resolution=2
spl=rc.splines.new('POLY');spl.points.add(3)
ROPE_STAIR=bpy.data.objects.new('Mother held rope — contact endpoints',rc);S.collection.objects.link(ROPE_STAIR);ROPE_STAIR.data.materials.append(rope_mat)

STAGE_CONFIG={
'03.2':dict(stage='pipboat',center=V((0,-58,0)),marks={'P':(0,.50,1.52)},faces={'P':14}),
'08.2':dict(stage='exterior',center=EXT,marks={'S':(1.05,4.25,.15),'D':(-2.95,4.75,.15),'M':(3.25,5.30,.15)},faces={'S':14,'D':1,'M':14}),
'09.2':dict(stage='attic',center=ATT,marks={'S':(2.10,-1.65,.13),'D':(-2.15,-1.54,.13),'M':(.25,-3.10,.13)},faces={'S':14,'D':12,'M':0}),
'11.4':dict(stage='balcony',center=EXT+V((0,4.4,5.68)),marks={'D':(0,.0,.03),'S':(-3.2,-.1,.03),'M':(3.12,-.15,.03)},faces={'D':6,'S':14,'M':5}),
'14.2':dict(stage='stairs',center=ST,marks={'S':(1.2,.72,2.70),'D':(-1.15,-3.1,2.70),'M':(-1.55,2.84,1.8)},faces={'S':14,'D':12,'M':0}),
'15.3':dict(stage='lens',center=LENS,marks={'S':(2.55,.48,.04),'D':(-2.65,.32,.04),'M':(3.6,-2.12,.04)},faces={'S':22,'D':12,'M':14}),
'18.4':dict(stage='reunion',center=V((0,-2.0,0)),marks={'S':(-1.25,.5,.38),'D':(-2.75,-1.65,.38),'M':(2.75,-1.65,.38),'P':(1.25,.5,.38)},faces={'S':24,'D':13,'M':24,'P':24}),
}
def actor_pose(role,n,t,T):
    cfg=STAGE_CONFIG.get(n)
    if not cfg or role not in cfg['marks']:return biped(),V((0,66,0)),0
    p=cfg['center']+V(cfg['marks'][role]);br=1.3*sin(tau*.42*T);a=e(t,1.4,3.8);j=.8*wob(T,4,1.0)
    # One main readable action each shot; kit rigid limbs, expressive face, animated breathing/cape.
    A=biped(yaw=160,lean=br,pitch=-3,turn=0,l=(-8,12,0),r=(-8,12,0),le=-20,re=-20,lk=7,rk=7,spread=6)
    if n=='03.2' and role=='P':A=biped(yaw=166,lean=13+br,turn=-11,pitch=-6,l=(-28,13,0),le=-46,r=(-16,23,0),re=-27,lk=14,rk=16,spread=10)
    if n=='08.2':
        A=biped(yaw=20 if role=='S' else 160,lean=3+br,pitch=-18 if role=='S' else -12,turn=-12,l=(-12,14,0),r=(-26,12,0),le=-24,re=-35,lk=9,rk=9,spread=7)
    if n=='09.2':
        yaw=-145 if role=='S' else 140 if role=='D' else 178
        A=biped(yaw=yaw,lean=7+br,pitch=11 if role!='M' else 4,turn=9 if role=='D' else -7,l=(-38,15,0),r=(-28,13,0),le=-55,re=-45,lk=9,rk=8,spread=7)
    if n=='11.4':
        A=biped(yaw=178,lean=4+br,turn=4,pitch=7 if role=='D' else -5,l=(-46,12,0) if role=='D' else (-12,13,0),le=-62 if role=='D' else -25,r=(-16,13,0),re=-26,lk=10,rk=10,spread=8)
    if n=='14.2':
        yaw=4 if role=='S' else 178 if role=='D' else 160
        A=biped(yaw=yaw,lean=15+br,pitch=15,turn=-4,l=(-47,10,0),r=(-47,10,0),le=-40,re=-38,lk=22,rk=22,spread=10)
    if n=='15.3':
        yaw=-72 if role=='S' else 80 if role=='D' else 150
        A=biped(yaw=yaw,lean=6+br,pitch=5,turn=-8,l=(-48,10,0),r=(-50,10,0),le=-45,re=-49,lk=10,rk=11,spread=8)
    if n=='18.4':
        yaw=135 if role=='S' else -138 if role=='P' else 175
        A=biped(yaw=yaw,lean=3+br,pitch=-5,turn=4,l=(-35,14,0),r=(-29,13,0),le=-45,re=-35,lk=8,rk=8,spread=7)
    if role=='S':A=cape(A,T,.75 if n in ('09.2','15.3') else 1.1)
    return A,p,cfg['faces'][role]
def act_s(n,t,T):
    a,p,f=actor_pose('S',n,t,T);return a,p,f,0
def act_d(n,t,T):return actor_pose('D',n,t,T)
def mom_pose(n,t,T):return actor_pose('M',n,t,T)
def pip_pose(n,t,T):return actor_pose('P',n,t,T)
def cam_at(n,t,T,d):
    k=e(t,0,d);c=STAGE_CONFIG[n]['center']
    def C(p0,p1,q0,q1,l0,l1,roll,stop,focus):
        return c+L3(p0,p1,k),c+L3(q0,q1,k),lerp(l0,l1,k),roll,stop,c+V(focus),.06,.03
    if n=='03.2':return C((.5,12.5,3.8),(.3,11.65,3.8),(.0,.0,3.3),(0,.0,3.4),28,30,-3,1.5,(0,.5,3.2))
    if n=='08.2':return C((3.4,17.0,4.9),(2.65,15.75,5.1),(0,3.9,5.85),(0,3.9,6.15),24,26,-3,2.1,(0,4.5,6.15))
    if n=='09.2':return C((.7,9.1,3.8),(.45,8.7,3.95),(0,-.7,3.25),(0,-.9,3.4),22,23,-2,1.9,(0,-.4,3.2))
    if n=='11.4':return C((2.9,10.1,3.7),(1.6,9.0,3.8),(0,0,3.95),(0,.1,4.05),39,43,2,1.25,(0,.05,4.1))
    if n=='14.2':
        if t<4.05:return C((12.6,3.6,7.5),(11.85,2.6,7.3),(.0,-.55,3.8),(0,-.70,3.8),24,26,-3,2.45,(0,-.65,3.7))
        v=e(t,4.05,6.25)
        p=c+L3((12.0,2.72,7.34),(7.7,7.1,6.2),v);q=c+L3((0,-.65,3.8),(-.45,2.20,3.85),v)
        return p,q,lerp(25,34,v),-2,1.75,c+L3((0,-.65,3.7),(-.7,2.8,3.6),v),.06,.01
    if n=='15.3':return C((2.55,12.2,4.1),(1.9,11.5,4.25),(0,-.15,3.6),(.0,.1,3.7),28,29,-2,1.9,(0,.25,3.7))
    return C((1.2,12.5,3.35),(.65,11.8,3.55),(0,-.35,3.15),(0,-.3,3.35),26,28,-2,2.0,(0,.2,3.3))
def update(f):
    n,s0,s1=shot(f);t=(f-s0)/FPS;T=(f-1)/FPS
    cfg=STAGE_CONFIG[n];g=cfg['stage'];c=cfg['center']
    W.tick(T)
    for v,k in fx.CLOCK:v.default_value=T*k
    for o in (SEA,WAVE,CL,CR,BW,DROP,SPARK,COLD,MIST,SMOKE,CORE,EYE,*RING,*[v[0] for v in FL.values()]):o.hide_render=True
    for l in(RIM,FILL,WARM,P1,P2,P3,BEACON,KEY):l.data.energy=0
    for o in CROWD:o.hide_render=True
    for rr in CLONES:
        for ob in rr.children_recursive:ob.hide_render=True
    for o in TOWN:o.hide_render=g=='reunion'
    BED.hide_render=True;FARP.hide_render=g in ('attic','lens','stairs','exterior','balcony','pipboat')
    for o in FERRY:
        o.hide_render=True
        for ch in o.children_recursive:ch.hide_render=True
    for prop in (house,ped,radio_stand,radio,mr,boat,*STAGES):gv(prop,False)
    visible(ROPE_STAIR,False)
    visible(frag,False)
    for r,role in ((SR,'S'),(DR,'D'),(MOM,'M'),(PIP,'P')):
        show=role in cfg['marks']
        for ob in r.children_recursive:ob.hide_render=not show
    for role,matname in (('S','Soovierr'),('D','Dad'),('M','Grandma'),('P','Pip')):face(matname,cfg['faces'].get(role,0))
    for k,on in (('27',True),('• X',False)):
        for o in GL[k]:o.scale=(1,)*3 if on else (.0001,)*3
    base_light(n,t,T,c)
    # Shift only the reusable ocean geometry to the necessary exterior; preserve the dual FFT setup.
    waveH={'pipboat':15,'exterior':28,'attic':21,'balcony':33,'stairs':10,'lens':11,'reunion':0}.get(g,0)
    seaZ={'pipboat':-1.05,'exterior':-1.5,'attic':-3.7,'balcony':-2.3,'stairs':-2.6,'lens':-4.5,'reunion':-2.7}.get(g,-1.05)
    if g=='pipboat':
        boat.location=c+V((0,0,0.05));gv(boat,True)
        place_clone(FRIEND_A,'Friend A',c+V((-2.28,-1.88,1.51)),f,160,14,6,0)
        place_clone(FRIEND_B,'Friend B',c+V((1.88,-1.55,1.51)),f,176,5,8,-5)
        gv(radio,True);radio.location=bone(PIP,'L_Wrist',(0,-.1,-.38));radio.rotation_euler=(.05,0,pi)
        light(P1,c+V((-.6,3.5,2.6)),115,'ffb15d')
        light(FILL,c+V((3,8,4)),420,'91bfff',c+V((0,.5,3.1)))
    elif g in ('exterior','balcony'):
        gv(ext,True)
        if g=='exterior':
            place_clone(NEIGHBOR,'Neighbor keeper',EXT+V((0,5.05,5.69)),f,175,14,5,18)
        else:
            gv(mr,True);mr.location=bone(MOM,'L_Wrist',(0,-.1,-.43));mr.rotation_euler=(0,0,pi)
            light(P1,c+V((-.6,1.5,4.6)),230,'ffd08c',c+V((0,0,2.8)))
        light(WARM,c+V((-3.5,8,5.35)),900,'ffad65',c+V((0,1.0,3.4)))
    elif g=='attic':
        gv(att,True)
        # Warm practical lantern emission volume on a wall bracket; cold sky through the opening.
        F=c+V((-3.5,-1.1,4.7));flame('fire0',F,.33,.80);light(P1,F+V((0,.4,.3)),330,'ffab5a')
        light(WARM,c+V((4.,6.0,6.0)),720,'ffb36d',c+V((0,0,2.7)))
        light(RIM,c+V((0,-6.0,7.5)),1250,'75d6ff',c+V((0,0,3)))
        CMP['amt'].default_value=.20
    elif g=='stairs':
        gv(stairs,True)
        visible(ROPE_STAIR,True)
        hand=bone(MOM,'R_Wrist',(0,-.03,-.38));anchor=c+V((2.08,.80,3.40))
        mid1=hand.lerp(anchor,.35)+V((0,-.12,-.19));mid2=hand.lerp(anchor,.72)+V((0,-.08,-.14))
        for i,q in enumerate((hand,mid1,mid2,anchor)):spl.points[i].co=(*q,1)
        light(WARM,c+V((-3.5,6,6)),850,'ffad62',c+V((0,-1,3.7)))
        light(RIM,c+V((2.0,-6.5,9)),1200,'84c8ff',c+V((0,-1,3.5)))
    elif g=='lens':
        gv(lensroom,True)
        light(P1,c+V((-1.8,.65,3.75)),65,'ffbb74')
        light(WARM,c+V((-5,6,6.5)),850,'ffb367',c+V((0,0,3.0)))
        light(RIM,c+V((3,-6,7)),1400,'71c8ff',c+V((0,0,3.8)))
        CMP['amt'].default_value=.26
    else:
        # Same quay for the emotional rescue. Boat alongside dock, not standing in water.
        gv(reunion,True);boat.location=c+V((5.8,-6.8,-1.55));gv(boat,True)
        light(WARM,c+V((-4,5.2,5.7)),840,'ffaf6d',c+V((0,.5,2.8)))
        light(RIM,c+V((1.5,-7,6.5)),1100,'85d8ff',c+V((0,0,3.0)))
        SKY['sky'].default_value=.51
    water(SEA,W.sea(c.x,c.y-8,rough=.85 if g=='reunion' else 1.0,level=seaZ))
    D=[];M=[]
    if waveH>1:
        wa=W.wave(T,c.y-28-waveH*.34,waveH,.73,level=seaZ,cx=c.x,half=65);water(WAVE,wa)
        lp=wa[3];lp=lp[abs(lp[:,0]-c.x)<26]
        D.append(sheet(lp,T,12000,1.30,(0,5,3.1),(3.3,3.3,2.8),130,(.015,.095)))
        M.append(puffs(lp,T,31,1.8,(0,2.7,.8),2.1,.24,131,jit=1.2))
    cam=np.array(CAM.matrix_world.translation)
    if D:
        q=join(*D);vis=(q[1]>.002)&(np.linalg.norm(q[0]-cam,axis=1)>3.2);fx.points(DROP,q[0][vis],q[1][vis],q[2][vis])
    if M:mist(MIST,*M)
    CMP['glare'].inputs['Strength'].default_value=.36;CMP['lens'].inputs['Dispersion'].default_value=.007
    CMP['lens'].inputs['Distortion'].default_value=-.012
# Still-only execution guard. It is not the complete 84-shot animation implementation.
assert all(shot(f)[0] in SUPPORTED for f in FR),[shot(f)[0] for f in FR]
os.makedirs(OUT,exist_ok=True);setup();S.frame_start=1;S.frame_end=14400;S.render.fps=24
bake();print('BATCH 10MIN: real Blender representative key stills; not video',flush=True)
for f in FR:
    path=f'{OUT}/{f:05}.jpg'
    if os.path.exists(path) and os.path.getsize(path)>5000:continue
    t1=time.time();S.frame_set(f);update(f);bpy.context.view_layer.update();t2=time.time()
    S.render.filepath=os.path.abspath(OUT)+f'/_{f:05}.jpg'
    bpy.ops.render.render(write_still=True);os.replace(S.render.filepath,path)
    print('SAVED LONG STILL',f,shot(f)[0],'prep',round(t2-t1,1),'render',round(time.time()-t2,1),flush=True)
