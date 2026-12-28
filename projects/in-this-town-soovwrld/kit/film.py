"""Ember Tide V2. blender -b set.blend -P film.py -- OUT SCALE SAMPLES START END [STEP]   or   ... -- OUT SCALE SAMPLES list 1,40,80"""
import sys,os,time,math,json
sys.path.insert(0,'.')
import bpy,numpy as np
from math import sin,cos,pi,exp,tau
from mathutils import Vector as V,Euler
import water as W,fx
from fx import lin
from water import ss
from rig import insert_bone_keyframe
S=bpy.context.scene;FPS=24
a=sys.argv[sys.argv.index('--')+1:]
OUT,SCALE,SPP=a[0],int(a[1]),int(a[2])
FR=[int(x) for x in a[4].split(',')] if a[3]=='list' else list(range(int(a[3]),int(a[4])+1,int(a[5]) if len(a)>5 else 1))
def e(x,a=0.,b=1.):
    t=min(1,max(0,(x-a)/(b-a)));return t*t*(3-2*t)
def out(x,a=0.,b=1.,p=3):
    t=min(1,max(0,(x-a)/(b-a)));return 1-(1-t)**p
def inn(x,a=0.,b=1.,p=3):
    t=min(1,max(0,(x-a)/(b-a)));return t**p
def hit(x,a,b,c):return e(x,a,b)-e(x,b,c)
def spring(t,f=2.6,d=5.):return 0. if t<0 else 1-exp(-d*t)*cos(tau*f*t)
def lerp(a,b,t):return a+(b-a)*t
def L3(a,b,t):return V(a).lerp(V(b),t)
def path(pts,t):
    """Catmull-Rom through (time,(x,y,z)) keys."""
    ts=[p[0] for p in pts];i=max(0,min(len(pts)-2,sum(q<=t for q in ts)-1));t0,t1=ts[i],ts[i+1];u=min(1,max(0,(t-t0)/(t1-t0)))
    p=[V(pts[max(0,min(len(pts)-1,i+k))][1]) for k in(-1,0,1,2)]
    return .5*(2*p[1]+(p[2]-p[0])*u+(2*p[0]-5*p[1]+4*p[2]-p[3])*u*u+(-p[0]+3*p[1]-3*p[2]+p[3])*u**3)
def wob(t,seed,f=1.):
    return sin(tau*f*(.71*t+seed*.37))*.5+sin(tau*f*(1.63*t+seed*.81))*.3+sin(tau*f*(3.3*t+seed*1.7))*.2
# ---------- shots -----------------------------------------------------------------------
CUT=[('stand',1),('dad',73),('flame',140),('face',176),('glove',212),('charge',255),('chase',317),('split',358),('dive',422),('hold',480),('strain',542),('eye',590),('end',687)]
def shot(f):
    f=max(1,min(f,686.49))
    i=max(k for k,(n,s) in enumerate(CUT) if s-.5<=f);return CUT[i][0],CUT[i][1],CUT[i+1][1]
DY=-78.                     # where Dad stands on the seabed
SR=bpy.data.objects['Soovierr_Rig'];DR=bpy.data.objects['Dad_Rig']
# ---------- acting ----------------------------------------------------------------------
def biped(yaw=0,lean=0,twist=0,side=0,pitch=0,turn=0,tilt=0,l=(-7,10,0),r=(-7,10,0),le=-9,re=-9,lk=8,rk=8,step=0,spread=5,wl=-7,wr=-7,neck=None):
    A={'Hips':(0,side,yaw),'Chest':(lean,-side*.6,twist),'Neck':(-.32*lean if neck is None else neck,0,-twist*.35),'Head':(pitch,tilt,turn-twist*.5)}
    for lab,d,arm,el,k,w in(('L',1,l,le,lk,wl),('R',-1,r,re,rk,wr)):
        A[lab+'_Shoulder']=(arm[0],-d*arm[1],d*arm[2]);A[lab+'_Elbow']=(el,0,0);A[lab+'_Wrist']=(w,d*5,0)
        A[lab+'_Hip']=(-k*.56+d*step,-d*spread,d*4);A[lab+'_Knee']=(5+k,0,0);A[lab+'_Ankle']=(-k*.46-d*step*.6,0,0)
    return A
def cape(A,t,wind=1.,gust=0.):
    w=wind*(1+.25*wob(t,2,.6))+gust
    for k in range(5):
        ph=tau*(1.35*t-.19*k)
        A[f'Cape{k}']=((11 if k==0 else 5.5)*w+(2.5+2.6*k)*sin(ph)*min(1.4,.5+.6*w),2.2*k*sin(ph*.63+1),(2+1.1*k)*sin(ph*.5+k*.4))
    A['Hair']=(5*w*(.7+.4*sin(tau*2.1*t)),0,3*sin(tau*1.3*t));A['Hood']=(3*sin(tau*1.7*t),0,0)
    return A
QUAY=V((0,-2.35,0))
def act_s(n,t,T):
    """Soovierr. t seconds in shot, T seconds in film. Returns pose, position, face, gloves lit."""
    br=1.3*sin(tau*.42*T)
    if n=='stand':
        flinch=e(t,1.2,1.5)-.35*e(t,1.6,2.3)
        A=biped(lean=5+br-9*flinch,twist=8-7*flinch,pitch=-13-13*e(t,.2,1.8),turn=5*wob(t,1,.4),l=(-15-32*flinch,16+16*flinch,0),r=(-12-46*flinch,15+12*flinch,-12*flinch),le=-22-38*flinch,re=-24-46*flinch,lk=12+16*flinch,rk=14+20*flinch,step=9+5*flinch,spread=9)
        return cape(A,T,1.25,.5*flinch),QUAY+V((0,.35*flinch,-.05-.12*flinch)),14,0
    if n=='flame':return cape(biped(pitch=-20),T),QUAY,14,0
    if n=='face':
        fall=e(t,.45,.95);rise=e(t,1.12,1.42)
        A=biped(lean=3+br+5*fall-4*rise,twist=-6+4*fall,pitch=-16+30*fall-24*rise,turn=-13+17*fall-6*rise,tilt=-4*fall,l=(-10,11,0),r=(-10,11,0),lk=8,rk=8)
        fc=14 if t<.40 else 18 if t<.62 else 10 if t<.8 else 16 if t<1.12 else 7 if t<1.2 else 0
        return cape(A,T,1.1),QUAY,fc,0
    if n=='glove':
        up=spring(t-.05,1.5,4.6);ig=e(t,.55,.68);k=ig*exp(-max(0,t-.62)*5)
        A=biped(lean=7+5*up-9*k,twist=4*wob(t,3,.7),pitch=13-9*ig-7*k,turn=3*wob(t,5,.5),l=(-50*up,10-8*up,-20*up),r=(-54*up,10-8*up,-20*up),le=-9-84*up,re=-9-88*up,wl=-10,wr=-10,lk=15,rk=15,spread=9)
        return cape(A,T,1.1,1.1*k),QUAY,4 if t<.5 else 2 if t<.75 else 0,float(t>.6)
    if n in('charge','chase','split'):
        if n=='charge':w=spring(t-.05,1.1,4.);hold=e(t,.5,2.1);go=out(t,2.38,2.50,2)
        else:w=1;hold=1;go=1
        shake=(hold*(1-go))*1.6*wob(T,4,7.)
        rec=0 if n!='charge' else go*spring(t-2.40,3.,7)
        tw=lerp(-46*w-10*hold,38,go)
        A=biped(lean=lerp(9+13*w+4*hold,24,go)+shake,twist=tw,pitch=lerp(-4,-6,go),turn=lerp(20,-12,go),
            l=(lerp(-82*w,34,go)+shake,lerp(8,16,go),lerp(10,0,go)),le=lerp(-14,-58,go),
            r=(lerp(48*w+8*hold,-94,go),lerp(18,4,go),0),re=lerp(-96*w-8*hold,-3,go),
            lk=lerp(38+12*hold,46,go),rk=lerp(26+14*hold,8,go),step=lerp(-22,-30,go),spread=11,wr=lerp(-8,0,go))
        p=QUAY+V((0,lerp(.45*w+.18*hold,-.55,go),-.34*w-.16*hold+.06*go))
        return cape(A,T,1.2,.5*hold+.9*go),p,2 if hold<.7 else 22 if go<.5 else 8,1.
    if n=='eye':
        q=e(t,1.9,2.2);A=biped(yaw=0,lean=7+br-13*q,pitch=-9-11*e(t,1.4,2.4),turn=4,l=(-18-20*q,17+12*q,0),r=(-20-34*q,17+8*q,0),le=-26-20*q,re=-34-38*q,lk=16+12*q,rk=18+10*q,step=10+8*q,spread=9)
        return cape(A,T,.8,.9*q),V((-1.75,DY+18.5+.5*q,-5.0)),14,1.
    return biped(),V((0,60,0)),0,0.
def act_d(n,t,T):
    if n=='dad':
        p=.55*hit(t,.25,.65,1.25)+.8*hit(t,1.15,1.55,2.2)+.5*hit(t,2.1,2.5,3.1);j=1.1*wob(T,7,6.)*(.4+p)
        A=biped(lean=13+11*p+j,twist=5*wob(t,2,.5),pitch=-7+9*p,turn=0,l=(-88+9*p,9,-6),r=(-88+9*p,9,-6),le=-12-44*p+j,re=-12-42*p-j,wl=-70+20*p,wr=-70+20*p,lk=34+20*p,rk=14+18*p,step=-20-5*p,spread=11,neck=-6)
        return A,V((0,-2.2+.38*p,-.18-.17*p)),17 if p>.35 else 0
    if n in('dive','hold','strain','eye'):
        if n=='dive':p=.45+.2*wob(T,3,1.2);q=0
        elif n=='hold':p=hit(t,.15,.4,.95)+1.15*hit(t,1.15,1.42,2.1)+.4*e(t,2.1,2.5);q=hit(t,.55,.95,1.25)
        elif n=='strain':p=.5+.5*hit(t,.0,.25,.8)+.25*e(t,1.2,1.9);q=e(t,.75,1.05)
        else:p=.55+.45*hit(t,1.9,2.15,3.);q=0
        j=(.6+p)*1.3*wob(T,9,6.5);s=7*wob(T,11,.55)
        pitch=9+14*p-13*q;turn=s*.8
        fc=17 if p>.75 else 0
        if n=='strain':
            pitch=17-20*q;turn=-4+4*q+14*e(t,1.35,1.75);fc=23 if t<.42 else 17 if t<.74 else 12 if t<1.3 else 8
        if n=='eye':turn=170*0+38*e(t,1.6,2.2);fc=8
        b=30*p-3*q
        A=biped(yaw=180,lean=6+13*p-6*q+j*.5,twist=s*.6,side=2.5*wob(T,8,.7),pitch=pitch,turn=turn,l=(-4+j,90-b,-3),r=(-4-j,90-b,-3),lk=24+28*p-6*q,rk=22+30*p-6*q,spread=15,neck=-3)
        for lab,d in(('L',1),('R',-1)):A[lab+'_Elbow']=(-5,-d*(b*1.8+4),0);A[lab+'_Wrist']=(-3,d*(b*.85+4),0)
        return A,V((.12*wob(T,8,.7),DY,-4.98-.16*p+.05*q)),fc
    return biped(),V((0,64,0)),0
def cam_at(n,t,T,d):
    """position, target, lens, roll, f-stop, focus point, handheld, impact shake"""
    s=QUAY
    if n=='stand':
        k=e(t,.0,3.0);p=L3((1.5,5.2,1.0),(2.1,8.7,.8),k);return p,L3((-.3,-14,9.4),(-.2,-14,12.4),k),lerp(18,25,k),lerp(-2,2.5,k),1.6,s+V((0,0,3)),.06,.10*e(t,1.2,1.4)*(1-e(t,1.6,2.8))
    if n=='dad':
        k=e(t,0,d);p=path([(0,(-9.5,2.6,.9)),(1.5,(-8.6,-1.2,1.3)),(2.9,(-6.3,-2.9,2.2))],t);return p,V((.3,lerp(-4.2,-3.0,k),lerp(5.4,4.3,k))),lerp(21,25,k),lerp(-5,3,t/d),1.4,s+V((0,0,3.6)),.09,.09*(hit(t,.25,.6,1.2)+hit(t,1.15,1.5,2.2))
    if n=='flame':
        k=out(t,0,d,2);p=L3((-7.2,-3.6,13.4),(-4.6,-1.2,19.6),k);return p,L3((0,12,17.2),(0,12,20.8),k),lerp(33,38,k),lerp(4,-1,k),1.2,V((0,12,22.6)),.05,.04*e(t,.95,1.0)
    if n=='face':
        k=e(t,0,d);p=L3((2.4,-9.6,3.1),(1.4,-8.0,3.75),k);return p,s+V((-.05,0,4.0)),lerp(47,56,k),lerp(3,0,k),lerp(.8,.6,k),V((0,9.5,14)).lerp(s+V((.1,-.6,4.0)),out(t,.0,.42)),.05,0
    if n=='glove':
        z=out(t,.98,1.2,3);p=L3((-1.6,-10.6,1.9),(-.8,-9.6,3.0),e(t,0,.95)).lerp(V((-.2,-8.0,3.8)),z);return p,(s+V((0,-1.2,2.9))).lerp(s+V((0,-.3,3.9)),z),lerp(34,37,t)+13*z,lerp(-4,2,e(t,0,1))+5*z,.9,s+V((0,lerp(-1.6,-.6,z),3.2)),.05,.16*exp(-max(0,t-.6)*4)*(t>.58)
    if n=='charge':
        k=e(t,0,2.35);th=math.radians(lerp(22,106,k));r=lerp(12.,9.,k);p=s+V((-r*sin(th),-r*cos(th)+.4,lerp(2.6,3.0,k)));wh=inn(t,2.42,2.6,2)
        tg=s+V((0,lerp(0,.1,k),lerp(3.2,2.9,k)));return p+V((0,-1.5*wh,0)),tg+V((0,-9*wh,.2)),lerp(33,38,k)-6*e(t,2.38,2.5),lerp(3,-7,k),1.0,s+V((0,.2,3)),.05+.05*k,.05*e(t,.8,2.2)+.35*(t>2.42)*exp(-max(0,t-2.42)*3)
    if n=='chase':
        y=COMET(t);k=t/d;sw=e(t,.35,1.2);p=V((lerp(-5.6,4.4,sw),y+lerp(4.5,11.,k),lerp(3.6,4.6,sw)));return p,V((0,y-5.,lerp(1.,5.6,inn(t,.6,d,2)))),lerp(23,20,k),lerp(-13,12,sw),1.6,V((0,y,1.2)),.12,.12+.12*k
    if n=='split':
        k=out(t,0,d,2);p=path([(0,(3.5,9,13)),(1.1,(1.6,9.5,25)),(2.67,(0,2,30))],t);return p,path([(0,(0,-24,2)),(1.1,(0,-34,-1)),(2.67,(0,-46,-2))],t),lerp(20,24,k),lerp(-7,2,k),8.,V((0,-30,0)),.08,.75*exp(-t*2.6)+.08*(1-k)
    if n=='dive':
        k=e(t,0,d)*.75+.25*t/d;p=path([(0,(0,-4,21)),(.55,(1.8,-22,6.2)),(1.2,(-1.9,-43,-1.6)),(1.85,(1.3,-60,-2.9)),(2.42,(.0,-67.5,-2.4))],t);q=path([(0,(0,-26,0)),(.55,(-.6,-40,-2)),(1.2,(1.4,-62,-2.2)),(1.85,(0,DY,-1.8)),(2.42,(0,DY,-1.2))],t)
        return p,q,lerp(18,27,e(t,1.2,2.4)),26*sin(tau*.62*(t+.05))*(1-e(t,1.5,2.4)),2.8,V((0,min(p.y-6,-66),-2)),.08,.06
    if n=='hold':
        k=e(t,0,d);p=V((lerp(-3.3,2.6,k),DY+lerp(9.6,8.4,k),lerp(-4.35,-3.6,k)));return p,V((0,DY,lerp(-1.6,-1.3,k))),lerp(25,29,k),lerp(6,-4,k),1.3,V((0,DY+.5,-1.5)),.07,.12*(hit(t,.15,.4,.95)+hit(t,1.15,1.42,2.1))
    if n=='strain':
        k=e(t,0,d);p=V((lerp(1.5,.6,k),DY+lerp(5.2,3.9,k),lerp(-2.0,-1.2,k)));return p,V((0,DY,lerp(-.95,-.82,k))),lerp(40,46,k),lerp(-5,1,k),.55,V((0,DY+.7,-.85)),.05,.05*hit(t,0,.25,.8)
    k=e(t,.15,3.5);p=path([(0,(.7,DY+7.5,-3.3)),(1.5,(1.25,DY+15.5,-3.1)),(2.6,(1.5,DY+28.4,-2.1)),(4.1,(1.35,DY+30.,-1.8))],t)
    return p,L3((0,DY-8,-.2),(-.1,DY-10,3.3),k),lerp(28,30,k)+5*e(t,2.7,4.1),lerp(0,3,k),lerp(2.,3.4,k),V((0,DY,-1.4)).lerp(V((0,DY-16,3)),e(t,1.5,2.1)),.05,.30*(t>1.95)*exp(-max(0,t-1.95)*1.3)+.03
def COMET(t):t=max(0.,t);return -5.-3.*t-21*t**1.75
CAM=S.camera
def bake():
    """Key rigs and lens at every rendered frame plus both sides of each cut, so motion blur never crosses a cut."""
    want=set()
    for f in FR:
        for q in(f-1,f-.49,f,f+.49,f+1):want.add(round(q,2))
    for o in(CAM,SR,DR,MOM):o.animation_data_clear()
    CAM.data.animation_data_clear();CAM.rotation_mode='QUATERNION';prev=None
    for f in sorted(want):
        n,s0,s1=shot(f)
        ok=[k for k in FR if shot(k)[0]==n and abs(k-f)<=.5]
        if not ok and abs(f-round(f))>.01:continue
        if abs(f-round(f))<.01 and round(f) not in FR and not any(shot(k)[0]==n for k in(f-1,f+1) if k in FR):continue
        t=(f-s0)/FPS;T=(f-1)/FPS;d=(s1-s0)/FPS
        p,tg,lens,roll,stop,foc,hh,imp=cam_at(n,t,T,d);p=V(p);tg=V(tg);D=(tg-p).length
        tg=tg+D*V((wob(T,1,.9)*hh+wob(T,21,8)*imp*.5,wob(T,5,.7)*hh*.4,wob(T,2,1.1)*hh+wob(T,22,9)*imp*.5))*.12*1.6
        p=p+V((wob(T,3,.6),wob(T,4,.5),wob(T,6,.8)))*hh+V((wob(T,31,9),0,wob(T,32,10)))*imp*.35
        q=(tg-p).to_track_quat('-Z','Y')@Euler((0,0,math.radians(roll+imp*4*wob(T,33,7)))).to_quaternion()
        if prev and q.dot(prev)<0:q.negate()
        prev=q.copy();CAM.location=p;CAM.rotation_quaternion=q;CAM.data.lens=lens;CAM.data.dof.aperture_fstop=stop;CAM.data.dof.focus_distance=max(.5,(V(foc)-p).dot((tg-p).normalized()))
        for k in('location','rotation_quaternion'):CAM.keyframe_insert(k,frame=f)
        for k in('lens','dof.aperture_fstop','dof.focus_distance'):CAM.data.keyframe_insert(k,frame=f)
        for rig,act in((SR,act_s),(DR,act_d),(MOM,mom_pose)):
            r=act(n,t,T);sc=rig.scale[0];b=(r[1]+V((0,0,sc*2.038)))/sc
            if r[1].y>50 and f!=round(f):continue
            for name,ang in r[0].items():
                if name in rig.pose.bones:insert_bone_keyframe(rig,name,f,ang,b if name=='Hips' else None)
    from rig import action_curves
    for o in(CAM,CAM.data,SR,DR,MOM):
        for c in action_curves(o):
            for k in c.keyframe_points:k.interpolation='LINEAR'
# ---------- stage -----------------------------------------------------------------------
WM,GLOW=fx.water_material()
SEA=fx.grid('Sea V2',WM,(560,560));WAVE=fx.grid('Wave V2',WM,(520,300));CL=fx.grid('Channel L',WM,(620,260));CR=fx.grid('Channel R',WM,(620,260));BW=fx.grid('Far wall',WM,(300,330))
DROP=fx.cloud('Droplets V2',fx.drop_material());SPARK=fx.cloud('Sparks V2',fx.spark_material('Spark',lin('fff0b8'),lin('ff5a0a'),95.));COLD=fx.cloud('Cold sparks',fx.spark_material('Cold spark',lin('e8ffff'),lin('1a8cff'),60.))
MIST=fx.obj('Mist V2',bpy.data.meshes.new('Mist'),fx.mist_material('Spray mist',lin('c7e9ee')));SMOKE=fx.obj('Smoke V2',bpy.data.meshes.new('Smoke'),fx.mist_material('Smoke',lin('5b5566'),.3))
FL={}
for k,kind,pal,lo,hi in(('fire','flame',fx.FIRE,(-.95,-.95,-1),(.95,.95,1.9)),('blue','flame',fx.BLUE,(-.95,-.95,-1),(.95,.95,1.9)),('comet','comet',fx.FIRE,(-1,-5.8,-1),(1,1,1)),('orb','orb',fx.FIRE,(-1.1,)*3,(1.1,)*3)):
    m,g=fx.flame_material('Flame '+k,pal,kind)
    for i in range(2 if k in('fire','blue') else 1):FL[k+str(i)]=(fx.box('Flame '+k+str(i),m,lo,hi),g)
CORE=fx.obj('Core',bpy.data.meshes.new('Core'))
import bmesh
bm=bmesh.new();bmesh.ops.create_icosphere(bm,subdivisions=3,radius=1);bm.to_mesh(CORE.data);bm.free()
cm,cn=fx.mat('Core heat');CORE.data.materials.append(cm);ce=cn('ShaderNodeEmission',{'Color':lin('ffe7a8'),'Strength':16.});cn('ShaderNodeOutputMaterial',{'Surface':ce.outputs[0]})
def ring_mesh(name,col,k):
    m,n=fx.mat(name);co=n('ShaderNodeTexCoord').outputs['Object'];no=n('ShaderNodeTexNoise',{'Vector':co,'Scale':3.5,'Detail':3.}).outputs[0]
    em=n('ShaderNodeEmission',{'Color':col,'Strength':k});o=n('ShaderNodeMixShader',{0:n.sstep(no,.40,.62),1:n('ShaderNodeBsdfTransparent').outputs[0],2:em.outputs[0]});n('ShaderNodeOutputMaterial',{'Surface':o.outputs[0]})
    me=bpy.data.meshes.new(name);v=[];f=[]
    for i in range(96):
        a=tau*i/96;v+=[(cos(a)*r,0,sin(a)*r) for r in(.93,1.)];j=(i+1)%96;f.append((2*i,2*i+1,2*j+1,2*j))
    me.from_pydata(v,[],f);return fx.obj(name,me,m)
RING=[ring_mesh('Shock %d'%i,lin('ffb347'),3.) for i in range(3)]
def eye_mesh():
    m,n=fx.mat('Leviathan eye');co=n('ShaderNodeTexCoord').outputs['Object'];x=n('ShaderNodeSeparateXYZ',{0:co}).outputs
    r=n.math('SQRT',n.math('ADD',n.math('MULTIPLY',x[0],x[0]),n.math('MULTIPLY',x[2],x[2])))
    ang=n.math('ARCTAN2',x[0],x[2]);pv=n('ShaderNodeCombineXYZ',{0:n.math('MULTIPLY',n.math('SINE',ang),2.6),1:n.math('MULTIPLY',n.math('COSINE',ang),2.6),2:n.math('MULTIPLY',r,1.1)}).outputs[0]
    fib=n('ShaderNodeTexNoise',{'Vector':pv,'Scale':4.2,'Detail':5.,'Roughness':.65}).outputs[0]
    pup=n('ShaderNodeValue');op=n('ShaderNodeValue');pup.outputs[0].default_value=.12;op.outputs[0].default_value=1.
    slit=n.math('ADD',n.math('DIVIDE',n.math('ABSOLUTE',x[0]),n.math('MAXIMUM',pup.outputs[0],.01)),n.math('POWER',n.math('DIVIDE',n.math('ABSOLUTE',x[2]),.56),2.))
    inpup=n.sstep(slit,.8,1.12);h=n.math('ADD',n.math('SUBTRACT',1.,n.math('DIVIDE',r,.66)),n.math('MULTIPLY',n.math('SUBTRACT',fib,.5),.95))
    iris=n.ramp(h,[(0.,lin('3a0d00')),(.28,lin('d8430a')),(.6,lin('ffab1f')),(1.,lin('fff0a0'))])
    scl=n.mix(n.sstep(r,.60,.67),iris,lin('0b3a3c'));col=n.mix(inpup,(0,0,0,1),scl)
    lid=n.math('MULTIPLY',op.outputs[0],n.math('MULTIPLY',.74,n.math('SQRT',n.math('MAXIMUM',n.math('SUBTRACT',1.,n.math('POWER',n.math('DIVIDE',n.math('ABSOLUTE',x[0]),.99),1.7)),0.))))
    seen=n.sstep(n.math('SUBTRACT',lid,n.math('ABSOLUTE',x[2])),0.,.035)
    rim=n.math('SUBTRACT',1.,n.sstep(n.math('ABSOLUTE',n.math('SUBTRACT',n.math('ABSOLUTE',x[2]),lid)),.0,.09))
    sc=n('ShaderNodeTexVoronoi',{'Vector':co,'Scale':7.}).outputs[0]
    skin=n('ShaderNodeBsdfPrincipled',{'Base Color':lin('08202a'),'Roughness':.35,'Normal':n('ShaderNodeBump',{'Strength':1.,'Distance':.2,'Height':sc}).outputs[0],'Emission Color':lin('ff7a1a'),'Emission Strength':n.math('MULTIPLY',rim,n.math('MULTIPLY',op.outputs[0],.9))})
    em=n('ShaderNodeEmission',{'Color':col,'Strength':7.})
    n('ShaderNodeOutputMaterial',{'Surface':n('ShaderNodeMixShader',{0:seen,1:skin.outputs[0],2:em.outputs[0]}).outputs[0]})
    me=bpy.data.meshes.new('Eye');bm=bmesh.new();bmesh.ops.create_uvsphere(bm,u_segments=96,v_segments=64,radius=1);bm.to_mesh(me);bm.free();me.polygons.foreach_set('use_smooth',[True]*len(me.polygons))
    return fx.obj('Leviathan',me,m),pup.outputs[0],op.outputs[0]
EYE,PUPIL,OPEN=eye_mesh()
KEY=fx.lamp('Moon key','SUN');KEY.data.angle=.03;RIM=fx.lamp('Rim','AREA',size=5);FILL=fx.lamp('Fill','AREA',size=9);WARM=fx.lamp('Harbor','AREA',size=8)
P1,P2,P3=[fx.lamp('Glow %d'%i,size=.35) for i in range(3)];BEACON=fx.lamp('Beacon V2',size=1.2,col=(1,.66,.3))
SKY=fx.world();CMP=fx.compositor((.02,.05,.09,1))
O=bpy.data.objects
CROWD=[o for o in S.objects if o.name.startswith(('Islander','Lookout','Signal'))];FERRY=[o for o in S.objects if o.name.startswith('Ferry')]
FHOME={o:o.location.copy() for o in FERRY}
TOWN=[O['Port and quays'],O['Lighthouse'],O['Outer timber wharves'],next(o for o in S.objects if o.name.startswith('Quayside'))]
BED=next(o for o in S.objects if o.name.startswith('Silt'));FARP=O['Distant port']
for nm,y in(('Grandma_Rig',70),('Pip_Rig',74)):O[nm].location=(0,y,0)
for o in S.objects:
    if o.parent and o.parent.name in('Grandma_Rig','Pip_Rig'):o.hide_render=True
GL={k:[o for o in S.objects if k in o.name and o.parent==SR] for k in('27','• X')}
def face(role,i):
    nt=bpy.data.materials['Painted expressions '+role].node_tree;next(n for n in nt.nodes if n.type=='VECT_MATH').inputs[1].default_value=(i%8/8,(7-i//8)/8,0)
def bone(rig,b,local):
    b=rig.pose.bones[b];return rig.matrix_world@b.matrix@(b.bone.matrix_local.to_quaternion().inverted()@V(local))
def light(l,p,e_,col=None,to=None):
    if to is not None:fx.aim(l,p,to)
    else:l.location=p
    l.data.energy=e_
    if col:l.data.color=lin(col)[:3] if isinstance(col,str) else col
# ---------- particles -------------------------------------------------------------------
GR=np.array([0,0,-13.])
def emit(t,n,life,seed):
    r=np.random.default_rng(seed);ph=r.random(n);k=np.floor(t/life+ph);age=(t/life+ph-k)*life
    q=np.random.default_rng(seed+5);base=q.random((n,6))
    z=(base+k[:,None]*np.array([.61803,.7549,.5698,.8191,.6711,.5497]))%1      # fresh quasi-random draw each rebirth
    return age,z
def sheet(src,t,n,life,v0,jit,seed,size=(.018,.09),stretch=1.):
    """Droplets torn from a curve of source points."""
    age,z=emit(t,n,life,seed);p0=src[(z[:,0]*len(src)).astype(int)%len(src)]
    v=np.asarray(v0)[None]*(.35+1.0*z[:,1:2])+(z[:,2:5]-.5)*2*np.asarray(jit)
    P=p0+v*age[:,None]+.5*GR*age[:,None]**2;ve=v+GR*age[:,None]
    r=(size[0]+(size[1]-size[0])*z[:,5]**4)*ss(0,.05,age)*(1-ss(.75,1,age/life))
    return P,r*stretch,ve
def join(*L):
    L=[l for l in L if l is not None and len(l[0])];return tuple(np.concatenate([l[i] for l in L]) for i in range(len(L[0]))) if L else (np.zeros((0,3)),np.zeros(0),np.zeros((0,3)))
def burst(o,t,n,v,seed,size=(.02,.12),up=1.,flat=1.,drag=1.2,g=1.):
    if t<=0:return None
    r=np.random.default_rng(seed);d=r.normal(size=(n,3));d/=np.linalg.norm(d,axis=1)[:,None];d[:,2]=abs(d[:,2])*up;d[:,:2]*=flat
    s=v*(.15+.85*r.random(n)**.7)[:,None]*d;k=(1-exp(-drag*t))/drag
    P=np.array(o)+s*k+.5*GR*g*t*t;ve=s*exp(-drag*t)+GR*g*t
    return P,(size[0]+(size[1]-size[0])*r.random(n)**4),ve
def embers(o,t,n,seed,rad=.5,rise=3.,life=1.1,size=.03,wind=(0,2.2,0),pull=0.):
    age,z=emit(t,n,life,seed);a=z[:,0]*tau;u=age/life
    if pull:
        # Sparks spiral into the fist.
        R=pull*(1-u)**1.5*(.4+.9*z[:,1]);th=a+u*5.5;ax=np.stack([np.cos(th)*R,np.sin(th*.8+z[:,2]*6)*R*.8,np.sin(th)*R],-1);P=np.array(o)+ax
        th2=th+.04;R2=pull*np.maximum(0,1-u-.04)**1.5*(.4+.9*z[:,1]);P2=np.array(o)+np.stack([np.cos(a+(u+.04)*5.5)*R2,np.sin((a+(u+.04)*5.5)*.8+z[:,2]*6)*R2*.8,np.sin(a+(u+.04)*5.5)*R2],-1)
        ve=(P2-P)/(.04*life)
    else:
        v=np.stack([np.cos(a)*rad*1.4,np.sin(a)*rad*1.4,rise*(.4+z[:,1])],-1)+np.array(wind)*(.3+z[:,2:3])
        sw=np.stack([np.sin(age*7+z[:,3]*9),np.cos(age*6+z[:,4]*9),0*age],-1)*.22*age[:,None]
        P=np.array(o)+(z[:,3:6]-.5)*rad+v*age[:,None]+sw;ve=v
    return P,size*(.35+z[:,5])*(1-u)**.6,ve,(1-u)**1.2
def sp(o,*L):
    L=[l for l in L if l is not None]
    if not L:o.hide_render=True;return
    P,r,v,h=[np.concatenate([l[i] for l in L]) for i in range(4)];fx.points(o,P,r,v,h)
def hot(b,t,life):return None if b is None else (*b,np.full(len(b[0]),max(0,1-t/life)))
def puffs(src,t,n,life,vel,size,alpha,seed,grow=2.2,jit=1.):
    age,z=emit(t,n,life,seed);u=age/life;p0=src[(z[:,0]*len(src)).astype(int)%len(src)]
    P=p0+np.asarray(vel)*age[:,None]*(.5+z[:,1:2])+(z[:,2:5]-.5)*2*jit*(1+age[:,None])
    return P,size*(1+grow*u)*(.6+.8*z[:,5]),alpha*np.sin(np.pi*np.minimum(1,u*1.0))**1.2,z[:,2]*9+seed,z[:,3]*tau+age*.3
def mist(o,*L):
    L=[l for l in L if l is not None]
    if not L:o.hide_render=True;return
    P,s,al,sd,rt=[np.concatenate([l[i] for l in L]) for i in range(5)]
    q=P-np.array(CAM.matrix_world.translation);near=ss(1.2,5.,np.linalg.norm(q,axis=1))*ss(1.,3.5,-q@np.array(CAM.matrix_world)[:3,2]);fx.cards(o,P,s,al*near,sd,CAM,rt)
def flame(k,p,s,gain=1.,rot=None,sc=None):
    o,g=FL[k];o.hide_render=False;o.location=p;o.scale=sc or (s,)*3;o.rotation_euler=rot or (0,0,0);g.default_value=gain
def water(o,r):
    o.hide_render=False;fx.put(o,r[0],r[1],r[2])
def ring(i,p,r,axis=(0,1,0)):
    o=RING[i];o.hide_render=r<=0
    if r>0:o.location=p;o.scale=(r,)*3;o.rotation_euler=V(axis).to_track_quat('Y','Z').to_euler()
# ---------- per-frame world ---------------------------------------------------------------
def update(f):
    n,s0,s1=shot(f);t=(f-s0)/FPS;T=(f-1)/FPS;d=(s1-s0)/FPS
    WT={'charge':T*.55+4,'split':T*1.25,'eye':T*.8}.get(n,T)
    W.tick(WT)
    for v,k in fx.CLOCK:v.default_value=T*k*1.0
    for o in(SEA,WAVE,CL,CR,BW,DROP,SPARK,COLD,MIST,SMOKE,CORE,EYE,*RING,*[v[0] for v in FL.values()]):o.hide_render=True
    for l in(RIM,FILL,WARM,P1,P2,P3,BEACON,KEY):l.data.energy=0
    chan=n in('split','dive','hold','strain','eye')
    for o in CROWD:o.hide_render=n not in('face','flame','split')or(n!='flame' and False)
    for o in TOWN:o.hide_render=n in('hold','strain','eye')
    BED.hide_render=not chan;FARP.hide_render=n not in('flame','face')
    for o in FERRY:
        h=FHOME[o];o.hide_render=n in('hold','strain','eye','dive','face','split') or (n=='charge' and h.x<0) or (n=='chase' and abs(h.x)<9);o.location=h+V((0,0,.35*wob(WT,h.x,.35)))
        for c in o.children:c.hide_render=o.hide_render
        o.rotation_euler=(math.radians(7*wob(WT,h.y,.3)),math.radians(9*wob(WT,h.x+3,.27)),o.rotation_euler[2])
    sr=act_s(n,t,T);dr=act_d(n,t,T);face('Soovierr',sr[2]);face('Dad',dr[2])
    for k,on in(('27',sr[3]<.5),('• X',sr[3]>=.5)):
        for o in GL[k]:o.scale=(1,)*3 if on else (.0001,)*3
    SKY['moon'].inputs[0].default_value,SKY['moon'].inputs[1].default_value,SKY['moon'].inputs[2].default_value=V((.30,-1,.62)).normalized()
    SKY['sky'].default_value=.55;SKY['flash'].default_value=0
    S.view_settings.exposure=.15;CMP['fog'].default_value=(.030,.050,.085,1);CMP['amt'].default_value=.40
    ms=S.world.mist_settings;ms.start=16;ms.depth=120;ms.falloff='LINEAR'
    GLOW.default_value=.55;KEY.data.color=(.55,.75,1.);fx.aim(KEY,(20,-60,45),(0,0,0));KEY.data.energy=1.1
    eye=np.array(CAM.matrix_world.translation)
    light(BEACON,(0,12.5,15.6),2600);light(WARM,(-7,7,8),900,'ffb070',(0,-2,2))
    if n in('stand','dad','charge','glove','chase'):
        y0,H,c={'stand':(lerp(-50,-39,e(t,0,3)),47,lerp(.6,1.05,e(t,0,3))),'dad':(-15.5+.9*(.55*hit(t,.25,.65,1.25)+.8*hit(t,1.15,1.55,2.2)),21,.95),'charge':(lerp(-40,-33,t/2.6),33,.9),'glove':(-60,30,.9),'chase':(-84,40,1.0)}[n]
        def hold(P,F,K):
            if n!='dad':return
            # Water piles against the quay, and Dad's palms keep a bowl in it.
            lim=-3.9-.10*np.maximum(0,P[...,2]+1);Y=P[...,1];lo=P[...,2]<7;P[...,1]=np.where(lo&(Y>lim),lim+.18*np.tanh((Y-lim)*.3),Y)
            q=np.exp(-(((P[...,0]-0)/3.6)**2+((P[...,2]-3.6)/3.)**2));tgt=-5.55-.25*((P[...,0])**2+(P[...,2]-3.6)**2)**.5*.55
            m=q*(P[...,1]<4)*(P[...,2]<9);P[...,1]=P[...,1]*(1-m)+np.minimum(tgt,P[...,1]+30)*m
            rr=np.hypot(P[...,0],P[...,2]-3.6);F+=.55*np.exp(-((rr-2.4-1.1*((T*1.4)%1))/.35)**2);K+=.55*np.exp(-(rr/2.6)**2)
        w=W.wave(WT,y0,H,c,hold=hold);lip=w[3];water(WAVE,w)
        by=y0+H*.5
        def mod(X,Y,P,A):
            k=ss(y0+H*1.35,y0+H*.55,Y);P[...,2]-=k*3.2;A['foam']+=.75*np.exp(-((Y-(y0+H*.86))/(H*.16))**2)
            if n=='chase':
                yc=COMET(t);beh=ss(yc-1.2,yc+1.5,Y)*np.exp(-np.maximum(0,Y-yc)/34);wd=1.0+.05*np.maximum(0,Y-yc)
                P[...,2]+=-1.15*beh*np.exp(-(X/wd)**2)+.7*beh*np.exp(-((np.abs(X)-wd*1.75)/(.55*wd))**2)*(1+.5*np.sin(Y*2.1+3*X));A['foam']+=beh*.55*np.exp(-((np.abs(X)-wd*1.8)/(.7*wd))**2);A['thick']+=.12*beh*np.exp(-(X/2.4)**2)
        water(SEA,W.sea(0,-12 if n!='chase' else COMET(t)+3,rough=1.25 if n!='dad' else .8,mod=mod))
        near=lip[abs(lip[:,0])<(55 if n!='dad' else 26)]
        D=[sheet(near,WT,26000 if n!='dad' else 7000,1.5,(0,6,4.5),(4,4,4),11,(.02,.15 if n!='dad' else .085)),sheet(near,WT,12000,2.2,(0,9,1),(3,4,3),12,(.015,.09))]
        M=[puffs(near,WT,60,2.2,(0,4,1.4),3.1 if n!='dad' else 1.7,.34,21,jit=2.),puffs(np.stack([np.linspace(-45,45,90),np.full(90,y0+H*.8),np.full(90,.3)],-1),WT,46,3.,(0,2.4,.9),4.2 if n!='dad' else 1.7,.30,22,jit=2.4)]
        fx.aim(KEY,(14,y0-40,40),(0,0,4));GLOW.default_value=.62
    if n=='stand':
        h=bone(SR,'R_Wrist',(0,-.1,-.5));flame('fire0',h+V((0,-.05,.28)),.42,.8);light(P1,h+V((0,-.3,.5)),70*(1+.2*wob(T,5,5)),(1,.42,.12))
        light(RIM,(-5,-8,8),900,'7fd6ff',QUAY+V((0,0,3)));light(FILL,(4,6,5),240,'ffb27a',QUAY+V((0,0,2)))
        sp(SPARK,embers(h,T,70,31,.25,2.4,1.2,.022));SKY['flash'].default_value=1.6*(exp(-max(0,t-1.22)*9)*(t>=1.2)+.6*exp(-max(0,t-1.42)*8)*(t>=1.4))
        near2=np.array([[x,-3.6,-.6] for x in np.linspace(-9,9,60)]);D.append(sheet(near2,T,5000,1.1,(0,3,7),(2,2,2),14,(.01,.045)))
    if n=='dad':
        hs=[bone(DR,k+'_Wrist',(0,-.25,-.35)) for k in 'LR'];pw=.6+.6*(hit(t,.25,.65,1.25)+hit(t,1.15,1.55,2.2))
        for i,h in enumerate(hs):flame('blue%d'%i,h+V((0,.0,.25)),.62,1.05*pw)
        light(P1,hs[0]+V((-.2,-.8,0)),420*pw,(.12,.55,1));light(P2,hs[1]+V((.2,-.8,0)),420*pw,(.12,.55,1))
        light(RIM,(6,-5,9),850,'8fe0ff',QUAY+V((0,0,3)));light(FILL,(-7,1,4),900,'ffb27a',QUAY+V((0,0,3)))
        mid=(hs[0]+hs[1])/2;sp(COLD,embers(mid,T,220,33,1.1,1.6,.9,.024,(0,2.6,0)))
        c=np.array([[1.9*cos(q),-5.4,3.6+1.9*sin(q)] for q in np.linspace(0,tau,60)]);D.append(sheet(c,T,3500,.8,(0,6*pw,1.5),(3,2,3),15,(.012,.06)));M.append(puffs(c,T,16,1.,(0,2.2,.5),.7,.35,23,jit=.5))
        for i in range(2):
            u=(T*1.25+i*.5)%1;ring(i,(0,-5.3,3.6),.6+3.0*u,(0,1,0));RING[i].hide_render=True
        S.view_settings.exposure=.25;CMP['fog'].default_value=(.05,.05,.10,1)
    if n=='flame':
        k=1-e(t,.88,1.02);fl=(1+.18*wob(T,6,4.))*(1-.45*hit(t,.45,.6,.8));F=V((0,12.7,22.2))
        water(SEA,W.sea(0,-20,rough=1.2))
        if k>.02:flame('blue0',F,1,1.25*k*fl,sc=(1.5*(.5+.5*k),1.5*(.5+.5*k),1.9*(.3+.7*k)*fl))
        light(P1,F+V((-.6,-1.6,0)),2600*k*fl,(.12,.5,1));light(RIM,(5,2,24),700,'ff9a60',(0,12.7,18));light(FILL,(-8,-4,20),420,'6d8cff',(0,12.7,18));BEACON.data.energy=1500*(.35+.65*k)
        sp(COLD,embers(F+V((0,0,.3)),T,150,35,1.,3.,1.2,.045,(.6,1.,0)) if t<1.1 else None,hot(burst(F,t-.93,420,8,36,(.015,.05),1.,1.,2.5,.35),t-.93,.8))
        D=[];M=[];sm=np.array([[0,12.7,21.8]]);st=t-.92
        if st>0:
            P_,s_,a_,q_,r_=puffs(sm,st*1.0+.0,16,1.3,(.5,.4,3.1),.55,.75*e(st,0,.12),24,2.6,.25);mist(SMOKE,(P_,s_,a_,q_,r_))
        CMP['amt'].default_value=.35;S.view_settings.exposure=.1-.35*e(t,.9,1.1)
    if n=='face':
        b=1-e(t,.30,.62);water(SEA,W.sea(0,-10,rough=1.));hd=QUAY+V((0,0,4));CMP['amt'].default_value=.3
        light(P1,(-1.8,-5.4,7.2),430*b,(.12,.5,1));light(RIM,(5,2.5,7),950,'ff9d62',hd);light(FILL,(-3.5,-7,4.5),lerp(150,100,1-b),'8fb4ff',hd);light(WARM,(3,-6,2.5),70,'ffb890',hd)
        D=[];M=[];rain=np.array([[x,-4.2,.1] for x in np.linspace(-3,3,30)]);D.append(sheet(rain,T,500,1.4,(0,2.5,6.5),(2,1.2,1.5),16,(.006,.02)));S.view_settings.exposure=.3
    if n in('glove','charge'):
        R_=bone(SR,'R_Wrist',(0,-.05,-.3));L_=bone(SR,'L_Wrist',(0,-.05,-.3));hd=QUAY+V((0,0,3.4))
    if n=='glove':
        ig=e(t,.56,.68);pop=exp(-max(0,t-.60)*6)*(t>.58);fl=1+.14*wob(T,3,5)
        for i,h in enumerate((R_,L_)):
            if ig>0:flame('fire%d'%i,h+V((0,.05,.42)),(.72+.5*pop)*ig,1.1+1.2*pop)
        for l,h in((P1,R_),(P2,L_)):light(l,h+V((0,-.55,.45)),(105*fl+420*pop)*ig,(1,.40,.10))
        light(RIM,(-4.5,1.5,7),900,'7fc4ff',hd);light(FILL,(4,-7,5),lerp(200,70,ig),'8aa4ff',hd)
        g=[]
        for i,h in enumerate((R_,L_)):
            if t<.62:g.append(embers(h,T,110,41+i,.3,1,.45,.02,pull=1.5))
            else:g+=[embers(h,T,110,43+i,.4,3.6,.9,.026),hot(burst(h,t-.60,420,9,45+i,(.008,.03),1.,1.,3.,.5),t-.60,.7)]
        sp(SPARK,*g);S.view_settings.exposure=.2
    if n=='charge':
        hold_=e(t,.4,2.1);go=e(t,2.42,2.5);fl=1+.12*wob(T,3,7);r=(.55+.75*hold_)*fl
        if go<.5:
            o,g=FL['orb0'];flame('orb0',R_,r*1.35,.9+.9*hold_);CORE.hide_render=False;CORE.location=R_;CORE.scale=(r*.26,)*3
        else:
            z=(t-2.42)/.2;flame('comet0',R_+V((0,-1.6-2.5*z,.0)),1,1.6,rot=(0,0,pi),sc=(1.15,1.3,1.15));CORE.hide_render=False;CORE.location=R_+V((0,-1.6-2.5*z,0));CORE.scale=(.5,.9,.5);ring(0,R_+V((0,-.6,0)),.6+7*z)
        light(P1,R_+V((.5,-.4,.4)),(260+1250*hold_+2600*go)*fl,(1,.40,.10));light(P2,L_+V((0,-.3,.3)),90,(1,.42,.12))
        flame('fire1',L_+V((0,0,.3)),.55,.8)
        light(RIM,(-5,1,8),1000,'7fd0ff',hd);light(FILL,(7,-7,4),190,'86a2ff',hd)
        sp(SPARK,embers(R_,T,420,51,.4,1,.6,.026,pull=2.1+1.8*hold_) if go<.5 else None,embers(R_,T,160,52,.6,3.4,1.,.028),hot(burst(R_,t-2.42,900,24,53,(.01,.04),1.,1.,3.,.4),t-2.42,.6))
        planks=np.array([[1.8*cos(q),-2.2+1.8*sin(q),.1] for q in np.linspace(0,tau,40)])
        M.append(puffs(planks,T,14,1.1,(0,.4,.6),.5,.16*hold_,25,jit=.4));S.view_settings.exposure=.2-.35*hold_*(1-go)
    if n=='chase':
        y=COMET(t);C=V((0,y,1.05+.12*sin(T*9)));fl=1+.1*wob(T,3,9);flame('comet0',C,1,.30,rot=(0,0,pi),sc=(1.35,1.75,1.35));CORE.hide_render=False;CORE.location=C+V((0,-.2,0));CORE.scale=(.55,1.15,.55)
        light(P1,C+V((0,-.8,.9)),75*fl,(1,.42,.10));light(P2,C+V((0,4.5,1.0)),0*fl,(1,.36,.08));light(P3,C+V((0,10,1.4)),0*fl,(1,.3,.06))
        vy=-(COMET(t+.01)-COMET(t))/.01
        side=np.array([[sg*(1.5+.05*q),y+q,.2] for q in np.linspace(-.3,16,60) for sg in(-1,1)])
        A_=sheet(side,T,5000,.55,(0,-2,4.),(1,2,1.2),61,(.01,.05));sg=np.sign(A_[0][:,0]);A_[0][:,0]+=sg*1.6*np.random.default_rng(1).random(len(sg));D.append(A_)
        M.append(puffs(side,T,30,.7,(0,1,1.6),.6,.20,26,jit=.4))
        g=embers(C+V((0,1,0)),T,520,62,.9,1.6,.7,.034,(0,5,0));g[0][:,1]+=(g[3]*0+1)*0;sp(SPARK,g)
        S.view_settings.exposure=.15;ms.start=30;CORE.scale=(.34,.8,.34)
    if chan:
        def sq(P,F,sd):
            if n in('split',):return
            for h in[bone(DR,'L_Wrist',(0,-.05,-.55)),bone(DR,'R_Wrist',(0,-.05,-.55))]:
                if h.x*sd<0:continue
                q=np.exp(-(((P[...,1]-h.y)/3.4)**2+((P[...,2]-h.z)/2.9)**2))*(np.abs(P[...,0])<11);rr=np.hypot(P[...,1]-h.y,P[...,2]-h.z)
                P[...,0]+=(h.x+sd*(.10+.055*rr**2)-P[...,0])*q;F+=.7*np.exp(-((rr-.9-1.3*((T*1.7)%1))/.28)**2)*(np.abs(P[...,0])<9)+.5*np.exp(-(rr/.8)**2)*(np.abs(P[...,0])<9)
        fr=None;cy=DY
        if n=='split':
            yf=-6-120*max(0,t-.05)**1.35;fr=lambda y:ss(0,13,y-yf)*ss(-4.6,-21,y);cy=-60;cl=1-e(t,.55,1.5)
        kw=dict(front=fr,cy=cy,y1=6. if n in('split','dive') else DY+34,squeeze=sq)
        if n=='eye':kw.update(wide=1.42)
        if n=='dive':kw.update(front=lambda y:ss(-4.6,-21,y))
        l=W.channel(WT,-1,**kw);r=W.channel(WT,1,**kw);water(CL,l);water(CR,r)
        lips=np.concatenate([l[3],r[3]]);base=np.concatenate([l[4],r[4]])
        cy_=eye[1];sel=lambda q,lo,hi:q[(q[:,1]>cy_-hi)&(q[:,1]<cy_+lo)]
        lp=sel(lips,2,70 if n!='split' else 130);bs=sel(base,2,60 if n!='split' else 130)
        if n=='split':op=fr(lp[:,1]);lp=lp[op>.2];op=fr(bs[:,1]);bs=bs[op>.2]
        D=[];M=[]
        if len(lp):
            D=[sheet(lp,WT,18000,1.7,(0,0,2.),(1.9,1.4,1.4),71,(.018,.10))];M=[puffs(lp,WT,40,1.8,(0,0,.6),1.9,.26,72,jit=1.2)]
        if len(bs):
            D.append(sheet(bs,WT,5000,.7,(0,0,3.6),(1.8,1.2,1.2),73,(.012,.06)));M.append(puffs(bs,WT,54,1.7,(0,0,.9),1.0,.30,74,jit=.6))
        fx.aim(KEY,(3,DY-50,46),(0,DY,0));KEY.data.energy=1.5;GLOW.default_value=.75;CMP['fog'].default_value=(.02,.10,.13,1);ms.start=10;ms.depth=85;CMP['amt'].default_value=.62
    if n=='split':
        F=V((0,yf,.5));c0=V((0,-20,0));fl=exp(-t*3.)
        D+=[burst(c0,t+.03,22000,44,75,(.02*cl,.14*cl+1e-4),1.9,.62,1.3,1.5),burst(c0+V((0,-6,0)),t-.12,8000,30,76,(.02*cl,.13*cl+1e-4),2.,.7,1.2,1.4)]
        front=np.array([[x,yf+4+abs(x)*.5,1.5] for x in np.linspace(-7,7,50)]);D.append(sheet(front,T,7000,.9,(0,-14,13),(7,5,4),77,(.02,.12)));M+=[puffs(front,T,40,1.,(0,-5,6),2.6,.5,78,jit=2.4)]
        if t<1.5:M.append(puffs(np.array([[0,-20,2.]]),t+.001,46,1.6,(0,0,7),4.8,.55*e(t,0,.08),79,jit=8))
        light(P1,(0,-20,4),9000*exp(-t*5),(1,.55,.2));light(P2,F+V((0,3,2)),3000*exp(-t*.9),(1,.45,.12));light(P3,F+V((0,12,-1)),1200*exp(-t*.9),(1,.4,.1))
        flame('comet0',F,1,1.6,rot=(0,0,pi),sc=(2.,2.6,2.));CORE.hide_render=False;CORE.location=F;CORE.scale=(1.,1.6,1.)
        for i in range(3):ring(i,V((0,-20,1.+i*2)),max(0,(t-.06*i))*34*(t<.6),(0,.35,1))
        sp(SPARK,hot(burst(c0,t+.03,2600,38,80,(.03*cl,.10*cl+1e-4),1.5,.8,1.6,.8),t,1.6));S.view_settings.exposure=-.35+1.6*exp(-t*9);SKY['sky'].default_value=.3;light(RIM,(0,-8,14),700,'9fdcff',(0,-30,0));GLOW.default_value=.6
        ms.start=30;ms.depth=170
    if n in('dive','hold','strain','eye'):
        hL=bone(DR,'L_Wrist',(0,-.05,-.5));hR=bone(DR,'R_Wrist',(0,-.05,-.5));p=.6+.5*(hit(t,.15,.4,.95)+hit(t,1.15,1.42,2.1)) if n=='hold' else .7
        hd=V((0,DY,-1.2))
        for i,h in enumerate((hL,hR)):
            sg=1 if h.x>0 else -1;ringp=np.array([[h.x+sg*.05,h.y+.55*cos(q),h.z+.55*sin(q)] for q in np.linspace(0,tau,40)])
            D.append(sheet(ringp,T,5200,.62,(-sg*3.6*p,2.2,1.8),(1.6,3.2*p,3.2*p),81+i,(.007,.042)));M.append(puffs(ringp,T,12,.7,(-sg*1.2,.8,.4),.36,.30,83+i,jit=.25))
        for i,(l_,h) in enumerate(((P1,hL),(P2,hR))):
            flame('blue%d'%i,h+V((-.12 if h.x>0 else .12,.25,.35)),.5,.9*p);light(l_,h+V((-.6 if h.x>0 else .6,.7,.3)),260*p*(1+.15*wob(T,3+i,5)),(.14,.6,1))
        sp(COLD,embers(hL,T,60,85,.4,1.4,.8,.016),embers(hR,T,60,86,.4,1.4,.8,.016))
        light(RIM,(3.2,DY-7,7),1500,'8ff0ff',hd);light(FILL,(-3,DY+9,2.5),330,'ffb98a',hd);S.view_settings.exposure=.25
        oc=np.zeros(3);op=0
        if n=='eye':op=.04*e(t,.9,1.2)+1.02*out(t,1.93,2.2,3)-.93*hit(t,2.72,2.79,2.9)
        def clr(P):return np.exp(-((np.hypot((P[...,0])/1.3,P[...,2]-4.6)/7.2)**4))*(e(t,.2,1.2) if n=='eye' else 0)
        b=W.backwall(WT,DY-16.,clear=clr);water(BW,b);D.append(sheet(b[3],WT,6000,1.6,(0,2.4,1.6),(1.5,1.4,1.2),87,(.016,.08)));M.append(puffs(b[3],WT,14,1.6,(0,1.4,.2),1.6,.22,88,jit=1.))
        if n=='eye':
            EYE.hide_render=False;EYE.scale=(8.6,8.6,8.6);EYE.location=(0,DY-26.4,4.6);gz=e(t,3.0,3.2);EYE.rotation_euler=(math.radians(lerp(2,-9,gz)),0,math.radians(180+lerp(-7,3,gz)));OPEN.default_value=max(0,op)
            PUPIL.default_value=lerp(.34,.085,out(t,2.02,2.4,3))+.012*wob(T,4,3)
            light(P3,(0,DY-15.0,3.2),4200*max(0,op-.05),(1,.5,.12));light(WARM,(0,DY-14.5,5),2600*max(0,op-.05),'ff9a3a',(0,DY+12,-2));RIM.data.energy=1500*(1-.6*min(1,max(0,op)))
            h=bone(SR,'R_Wrist',(0,-.05,-.35));flame('fire0',h+V((0,0,.3)),.55,1.);L2=BEACON;light(L2,h+V((.2,-.4,.5)),130*(1+.15*wob(T,5,5)),(1,.42,.12))
            sp(SPARK,embers(h,T,80,89,.3,2.4,1.1,.02));light(FILL,(3,DY+26,3),420,'8fb6ff',(0,DY+16,-2));S.view_settings.exposure=.2
        else:BEACON.data.energy=0;WARM.data.energy=0
    if D:
        q=join(*D);vis=(q[1]>.002)&(np.linalg.norm(q[0]-eye,axis=1)>3.2);fx.points(DROP,q[0][vis],q[1][vis],q[2][vis])
    if M:mist(MIST,*M)
    # lens
    big=dict(charge=.55,chase=.6,split=.6,glove=.45,eye=.5).get(n,.32);CMP['glare'].inputs['Strength'].default_value=big
    imp=cam_at(n,t,T,d)[7];CMP['lens'].inputs['Dispersion'].default_value=.006+.05*min(.6,imp)+(.02 if n in('chase','dive') else 0);CMP['lens'].inputs['Distortion'].default_value=-.012-.05*min(.5,imp)
def setup():
    r=S.render;r.engine='CYCLES';c=S.cycles;p=bpy.context.preferences.addons['cycles'].preferences;kind='CPU'
    for k in('OPTIX','CUDA','HIP','METAL','ONEAPI'):
        try:p.compute_device_type=k
        except TypeError:continue                              # not offered by this Blender build
        p.refresh_devices()
        if any(q.type==k for q in p.devices):kind=k;break
    for q in p.devices:q.use=q.type==kind
    print('RENDER DEVICE',kind,flush=True);c.device='CPU' if kind=='CPU' else 'GPU';c.samples=SPP;c.use_adaptive_sampling=True;c.adaptive_threshold=.03;c.adaptive_min_samples=min(12,SPP);c.use_denoising=True;c.denoiser='OPTIX' if kind=='OPTIX' else 'OPENIMAGEDENOISE';c.denoising_use_gpu=kind!='CPU';c.denoising_input_passes='RGB_ALBEDO_NORMAL'
    c.max_bounces=6;c.diffuse_bounces=1;c.glossy_bounces=2;c.transmission_bounces=4;c.volume_bounces=0;c.transparent_max_bounces=32;c.sample_clamp_indirect=4;c.sample_clamp_direct=0;c.caustics_reflective=c.caustics_refractive=False
    c.use_light_tree=True;r.use_persistent_data=True;r.use_motion_blur=True;r.motion_blur_shutter=.42;r.motion_blur_position='CENTER'
    r.threads_mode='FIXED';r.threads=int(os.environ.get('BLENDER_THREADS','8'));r.compositor_device='CPU' if kind=='CPU' else 'GPU';r.compositor_denoise_device='CPU' if kind=='CPU' else 'AUTO';r.resolution_x=1080;r.resolution_y=1920;r.resolution_percentage=SCALE;r.image_settings.file_format='JPEG';r.image_settings.quality=97;r.use_compositing=True;r.use_sequencer=False
    S.view_settings.view_transform='AgX';S.view_settings.look='AgX - Medium High Contrast'
    CAM.data.dof.use_dof=True;CAM.data.clip_end=1200;CAM.data.clip_start=.8;CAM.data.dof.aperture_blades=0;CAM.data.dof.aperture_ratio=1.6 if False else 1.
    g=CMP['glare'];g.inputs['Type'].default_value='Bloom';g.inputs['Threshold'].default_value=1.1;g.inputs['Size'].default_value=.62;g.inputs['Quality'].default_value='High';g.inputs['Maximum'].default_value=30
    CMP['lens'].inputs['Fit'].default_value=True
    for o in(SEA,WAVE,CL,CR,BW,MIST,SMOKE):o.cycles.use_motion_blur=False
    for o in(MIST,SMOKE):o.visible_shadow=False
    for o in[v[0] for v in FL.values()]+[CORE]+RING:o.visible_shadow=False
    S.frame_start=1;S.frame_end=686
exec(compile(open('town.py',encoding='utf8').read(),'town.py','exec'))
if __name__=='__main__':
    os.makedirs(OUT,exist_ok=True);setup();t0=time.time();bake();print('BAKED',round(time.time()-t0,1),flush=True)
    for f in FR:
        p=f'{OUT}/{f:04}.jpg'
        if os.path.exists(p) and os.path.getsize(p)>5000:continue
        t1=time.time();S.frame_set(f);update(f);bpy.context.view_layer.update();t2=time.time();S.render.filepath=os.path.abspath(OUT)+f'/_{f:04}.jpg'
        bpy.ops.render.render(write_still=True);os.replace(S.render.filepath,p);print('SAVED',f,shot(f)[0],'prep',round(t2-t1,1),'render',round(time.time()-t2,1),flush=True)
