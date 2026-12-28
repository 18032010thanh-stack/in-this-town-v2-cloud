"""FFT ocean tiles, breaking-wave and split-sea geometry. Pure numpy, deterministic in time."""
import numpy as np
G=9.81
class Tile:
    def __init__(s,L,N=512,wind=(.35,1),V=13.,seed=1,small=.02,amp=1.):
        s.L=L;s.N=N;r=np.random.default_rng(seed)
        k=np.fft.fftfreq(N,L/N)*2*np.pi;s.kx,s.ky=np.meshgrid(k,k,indexing='ij')
        s.k=np.hypot(s.kx,s.ky);s.k[0,0]=1
        w=np.array(wind,float);w/=np.hypot(*w);l=V*V/G
        c=(s.kx*w[0]+s.ky*w[1])/s.k
        P=np.exp(-1/(s.k*l)**2)/s.k**4*(.25+.75*c*c)*np.exp(-(s.k*small)**2);P[0,0]=0
        s.h0=(r.normal(size=(N,N))+1j*r.normal(size=(N,N)))*np.sqrt(P/2)
        s.om=np.sqrt(G*s.k)
        s.scale=1;s.at(0);s.scale=amp/s.h.std();s.at(0);s.q=np.percentile(s.J,[.6,5,30])
    def at(s,t):
        e=np.exp(1j*s.om*t);H=s.h0*e;H=H+np.conj(np.roll(H[::-1,::-1],1,(0,1)));H*=s.scale
        f=lambda q:np.fft.ifft2(q).real*s.N*s.N
        n=s.scale and 1
        s.h=f(H).astype('f');s.dx=f(1j*s.kx/s.k*H).astype('f');s.dy=f(1j*s.ky/s.k*H).astype('f')
        jx=f(-s.kx**2/s.k*H);jy=f(-s.ky**2/s.k*H);jxy=f(-s.kx*s.ky/s.k*H)
        s.J=((1+jx*1.1)*(1+jy*1.1)-1.2*jxy**2).astype('f')
    def get(s,x,y,*names):
        u=x/s.L*s.N;v=y/s.L*s.N;i=np.floor(u).astype(int);j=np.floor(v).astype(int);a=(u-i).astype('f');b=(v-j).astype('f')
        i0=i%s.N;j0=j%s.N;i1=(i+1)%s.N;j1=(j+1)%s.N
        out=[]
        for n in names:
            A=getattr(s,n);out.append((A[i0,j0]*(1-a)+A[i1,j0]*a)*(1-b)+(A[i0,j1]*(1-a)+A[i1,j1]*a)*b)
        return out
def ss(a,b,x):
    t=np.clip((np.asarray(x,'f')-a)/(b-a),0,1);return t*t*(3-2*t)
def spline(P,u):
    """Catmull-Rom through P at chord-length parameters, u in 0..1."""
    P=np.asarray(P,'f');d=np.r_[0,np.cumsum(np.hypot(*np.diff(P,axis=0).T)**.6)];d/=d[-1]
    m=np.gradient(P,d,axis=0);i=np.clip(np.searchsorted(d,u,'right')-1,0,len(d)-2);h=(d[i+1]-d[i]);q=((u-d[i])/h)[:,None];h=h[:,None]
    return ((2*q**3-3*q*q+1)*P[i]+(q**3-2*q*q+q)*h*m[i]+(3*q*q-2*q**3)*P[i+1]+(q**3-q*q)*h*m[i+1]).astype('f')
def normals(P):
    a=np.gradient(P,axis=0);b=np.gradient(P,axis=1);n=np.cross(a,b);return n/(np.linalg.norm(n,axis=-1,keepdims=True)+1e-9)
def warped(c,span,n,tight):
    """Grid line dense near c, reaching c+-span."""
    q=np.linspace(-1,1,n);return (c+span*np.sinh(q*tight)/np.sinh(tight)).astype('f')

SWELL=Tile(97,V=15,seed=3,amp=.55,small=.12)
CHOP=Tile(23,V=6,seed=8,amp=.085,small=.03,wind=(-.4,1))

def tick(t):SWELL.at(t*1.5);CHOP.at(t*1.35)

def sea(cx,cy,span=150,n=560,level=-1.05,rough=1.,mod=None,tight=4.6):
    X,Y=np.meshgrid(warped(cx,span,n,tight),warped(cy,span,n,tight),indexing='ij')
    h,dx,dy,J=SWELL.get(X,Y,'h','dx','dy','J');h2,dx2,dy2,J2=CHOP.get(X,Y,'h','dx','dy','J')
    fade=np.exp(-(np.hypot(X-cx,Y-cy)/90)**2)
    P=np.stack([X+rough*dx+dx2*fade,Y+rough*dy+dy2*fade,level+rough*h+h2*fade],-1)
    foam=ss(SWELL.q[1],SWELL.q[0],J)*.75+ss(CHOP.q[1],CHOP.q[0],J2)*.4*fade
    thick=np.clip(.35+h*.42*rough,0,1)
    A=dict(foam=foam.astype('f'),thick=thick.astype('f'),streak=np.zeros_like(foam),clear=np.zeros_like(foam))
    fc=np.stack([X,Y,X*0],-1)
    if mod:mod(X,Y,P,A)
    return P,A,fc

WAVE=[(1.9,-.02),(1.3,-.02),(.86,.0),(.56,.07),(.36,.2),(.235,.38),(.18,.57),(.2,.75),(.29,.89),(.42,.965),(.55,.955),(.635,.9),(.67,.845),(.655,.90),(.60,.99),(.47,1.06),(.27,1.09),(.0,1.04),(-.35,.85),(-.8,.5),(-1.4,.18),(-2.2,-.02)]
STEEP=[(1.9,-.02),(1.3,-.02),(.86,.0),(.58,.06),(.41,.17),(.30,.33),(.235,.5),(.195,.66),(.165,.79),(.14,.88),(.115,.94),(.09,.975),(.06,.985),(.05,.99),(.02,1.0),(-.03,1.005),(-.12,.99),(-.26,.93),(-.5,.77),(-.85,.45),(-1.4,.16),(-2.2,-.02)]
def wave(t,y0,H,curl=1.,half=120,n=(520,300),cx=0.,level=-1.2,hold=None,seed=0.):
    """Plunging breaker running along x, face toward +y. y0 is the lip base."""
    u=np.linspace(0,1,n[1])
    # More rows on the face and lip.
    u=np.interp(u,[0,.12,.8,1],[0,.22,.74,1])
    A=spline(WAVE,u);B=spline(STEEP,u)
    x=warped(cx,half,n[0],2.6)
    c=np.clip(curl*(.78+.30*np.sin(x*.061+seed+t*.35)+.16*np.sin(x*.17+1.3-t*.5)),0,1.12)[:,None]
    Hx=(H*(1+.09*np.sin(x*.045+seed+.6)+.055*np.sin(x*.13+t*.6))*(1-.45*ss(.35,1,np.abs(x-cx)/half)))[:,None]
    f=(B[None,:,0]*(1-c)+A[None,:,0]*c)*Hx;z=(B[None,:,1]*(1-c)+A[None,:,1]*c)*Hx
    yy=y0+f+(1.1*np.sin(x*.09+t*.4)+.6*np.sin(x*.23-t*.7))[:,None]
    X=np.repeat(x[:,None],n[1],1)
    P=np.stack([X,yy,level+z],-1).astype('f')
    s=np.cumsum(np.r_[0,np.hypot(np.diff(A[:,0]),np.diff(A[:,1]))])[None,:]*H*np.ones_like(X)
    flow=s-t*H*.16                                    # water is drawn up the face
    N=normals(P);N*=np.sign((N[n[0]//2,int(n[1]*.4),1]))
    a,=SWELL.get(X,flow,'h');b,J=CHOP.get(X*.9,flow*.5,'h','J');rid,=CHOP.get(X*1.7,flow*.12,'h')
    tip=np.exp(-((u-.625)/.05)**2)[None]
    face=(ss(.18,.33,u)*(1-ss(.6,.66,u)))[None];back=ss(.7,.8,u)[None]
    P+=N*((a*.62+b*2.0+rid*3.2*face)*(ss(0,.12,u)*(1-ss(.93,1,u)))[None])[...,None]
    jag,=CHOP.get(X*2.3+7,X*.4+t*2.2,'h')
    P[...,2]+=tip*(jag*5.5-.4);P[...,1]+=tip*jag*5.
    foam=np.clip(tip*1.25+(ss(.44,.60,u)*(1-ss(.62,.7,u)))[None]*.8+ss(.55,.63,u)[None]*(1-ss(.70,.86,u))[None]*.75+ss(.16,.02,u)[None]*.55+ss(CHOP.q[1],CHOP.q[0],J)*.35,0,1.3)
    thick=np.clip(.08+.62*np.exp(-((u-.5)/.13)**2)[None]+.05*a,0,1)*np.ones_like(X)
    if hold:hold(P,foam,thick)
    At=dict(foam=foam.astype('f'),thick=thick.astype('f'),streak=(face*np.ones_like(X)).astype('f'),clear=np.zeros_like(X))
    i=int(np.argmin(abs(u-.625)));lip=P[:,i-1:i+2].reshape(-1,3).copy()
    return P,At,np.stack([X,flow,X*0],-1),lip

OPEN=[(4.9,-5.5),(5.5,-5.1),(6.3,-3.6),(6.9,-1.),(7.15,2.),(7.0,5.),(6.5,7.8),(5.8,9.7),(4.95,10.9),(4.2,11.35),(3.75,11.15),(4.0,11.6),(4.9,12.25),(6.6,12.6),(9.5,11.9),(14,8.6),(21,4),(32,.6),(50,-1),(160,-1.05)]
def channel(t,side,front=None,y1=6.,y0=-230.,n=(620,260),cy=-30.,squeeze=None,wide=1.):
    """Half of the parted sea. front(y)->0..1 opening amount."""
    u=np.interp(np.linspace(0,1,n[1]),[0,.75,1],[0,.72,1])
    O=spline(OPEN,u);d=np.linspace(0,1,n[1])
    C=np.stack([160*np.interp(u,[0,.72,1],[0,.12,1])**1.3,np.full(n[1],-1.05)],-1)
    q=np.linspace(0,1,n[0]);y=np.where(q<.65,y1+(cy-25-y1)*q/.65,(cy-25)+(y0-cy+25)*(np.maximum(0,q-.65)/.35)**1.8).astype('f')
    w=np.ones_like(y) if front is None else front(y)
    w=w[:,None]
    top=(1+.10*np.sin(y*.13+side)+.07*np.sin(y*.31+2*side+t*.7))[:,None]
    x=C[None,:,0]*(1-w)+O[None,:,0]*w*wide;z=C[None,:,1]*(1-w)+np.where(O[None,:,1]>0,O[None,:,1]*top,O[None,:,1])*w
    x=x+w*(.55*np.sin(y*.21+side*2+t*.4)+.3*np.sin(y*.53-t*.8))[:,None]*ss(0,.12,u)[None]
    bulge=4*w*(1-w);z=z+bulge*3.*np.exp(-((u-.3)/.2)**2)[None]
    Y=np.repeat(y[:,None],n[1],1);P=np.stack([side*x,Y,z],-1).astype('f')
    s=np.cumsum(np.r_[0,np.hypot(np.diff(O[:,0]),np.diff(O[:,1]))])[None,:]*np.ones_like(Y)
    flow=s+t*4.6                                      # sheets fall down the wall
    N=normals(P);N*=np.sign(N[n[0]//3,int(n[1]*.3),0])*-side
    a,=SWELL.get(Y+31*side,flow,'h');b,J=CHOP.get(Y,flow*.45,'h','J');rid,=CHOP.get(Y*1.9+5*side,flow*.10,'h')
    face=(ss(.02,.1,u)*(1-ss(.50,.56,u)))[None]*w;out=ss(.6,.72,u)[None]
    P+=N*((a*(.30+.6*out)+b*1.5+rid*1.5*face)*ss(0,.03,u)[None])[...,None]
    tip=np.exp(-((u-.515)/.035)**2)[None]*w
    jag,=CHOP.get(Y*2.1+9*side,Y*.3+t*2.4,'h');P[...,2]+=tip*(jag*4.4);P[...,0]-=side*tip*jag*2.5
    foam=np.clip(tip*1.2+w*ss(.08,.0,u)[None]*.9+(ss(.5,.55,u)*(1-ss(.62,.75,u)))[None]*.65*w+ss(CHOP.q[1],CHOP.q[0],J)*(.35-.25*out)+bulge*.35*(1-out),0,1.3)
    thick=np.clip(.30+.42*np.exp(-((u-.42)/.15)**2)[None]*w+.10*a+.2*(1-w),0,1)
    if squeeze:squeeze(P,foam,side)
    i=int(np.argmin(abs(u-.515)))
    lip=P[:,i-1:i+2].reshape(-1,3).copy();base=P[:,2].copy()
    At=dict(foam=foam.astype('f'),thick=thick.astype('f'),streak=(face*np.ones_like(Y)).astype('f'),clear=np.zeros_like(Y))
    return P,At,np.stack([Y,flow,Y*0],-1),lip,base

def backwall(t,y=-47.,H=17.,half=13.,n=(300,330),clear=None):
    u=np.linspace(0,1,n[1]);prof=[(1.6,-5.6),(.7,-5.),(.1,-3),(-.1,1),(.2,5),(.9,8.5),(1.9,10.6),(2.9,11.3),(3.2,11.0),(2.6,11.9),(1.2,12.5),(-1.5,12.3),(-6,10)]
    O=spline(prof,u);x=np.linspace(-half,half,n[0]).astype('f');X=np.repeat(x[:,None],n[1],1)
    P=np.stack([X,y+O[None,:,0]+(.5*np.sin(x*.5+t*.5))[:,None]+.012*X*X,O[None,:,1]+(.5*np.sin(x*.35+t*.4))[:,None]*ss(.4,.7,u)[None]],-1).astype('f')
    s=np.cumsum(np.r_[0,np.hypot(np.diff(O[:,0]),np.diff(O[:,1]))])[None,:]*np.ones_like(X);flow=s+t*3.8
    N=normals(P);N*=np.sign(N[n[0]//2,n[1]//3,1])
    a,=SWELL.get(X+50,flow,'h');b,J=CHOP.get(X,flow*.45,'h','J');rid,=CHOP.get(X*1.9,flow*.1,'h')
    c=np.zeros_like(X) if clear is None else clear(P)
    P+=N*(a*.3+b*1.5*(1-.6*c)+rid*2.6*(1-.75*c))[...,None]
    tip=np.exp(-((u-.66)/.035)**2)[None];foam=np.clip(tip*1.2+ss(.08,0,u)[None]*.9+ss(CHOP.q[1],CHOP.q[0],J)*.3,0,1.3)*(1-.9*c)
    At=dict(foam=foam.astype('f'),thick=np.clip(.15+.8*np.exp(-((u-.5)/.13)**2)[None]+.1*a,0,1).astype('f'),streak=((1-ss(.6,.66,u))[None]*(1-.8*c)).astype('f'),clear=c.astype('f'))
    return P,At,np.stack([X,flow,X*0],-1),P[:,int(.66*n[1])].copy()
if __name__=='__main__':
    import time
    a=time.time();tick(1.);P,A,_=sea(0,-20);print('sea',P.shape,P[...,2].std(),A['foam'].mean(),time.time()-a)
    a=time.time();P,A,_,lip=wave(1.,-40,34);print('wave',np.isfinite(P).all(),P.min((0,1)),P.max((0,1)),time.time()-a)
    P,A,_,lip,b=channel(1.,1);print('chan',np.isfinite(P).all(),P.min((0,1)),P.max((0,1)))
    P,*_=channel(1.,1,front=lambda y:y*0);assert abs(P[...,2]+1.05).max()<6
    P,*_=backwall(1.);assert np.isfinite(P).all()
