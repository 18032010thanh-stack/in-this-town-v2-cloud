import json
import math

PROBLEM_SHOTS = {15, 16, 17, 23}


def add(a,b):
    return tuple(x+y for x,y in zip(a,b))


def minus(a,b):
    return tuple(x-y for x,y in zip(a,b))


def scale(a,k):
    return tuple(x*k for x in a)


def dot(a,b):
    return sum(x*y for x,y in zip(a,b))


def norm(a):
    return math.sqrt(dot(a,a))


def unit(a):
    return scale(a,1/max(.00001,norm(a)))


def cross(a,b):
    return (a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0])


def camera(eye,focus):
    back=unit(minus(eye,focus))
    right=unit(cross((0,1,0),back))
    up=cross(back,right)
    return [*eye, *[r for axis in zip(right,up,back) for r in axis]]


def blends(a,b,s):
    return add(scale(a,1-s),scale(b,s))


def extents(arena):
    boxes=[]
    for i, (info, state) in enumerate(arena,1):
        if state[0]>.85 or not any(x>.6 for x in state[4:7]):
            continue
        dims=tuple(x*.5 for x in state[4:7])
        rotation=state[10:19]
        axes=tuple(tuple(rotation[j+i] for j in (0,3,6)) for i in range(3))
        boxes.append((i,state[7:10],dims,axes))
    return boxes


def obstruction(eye,target,boxes):
    vector=minus(target,eye)
    lower=min(.16,.4/max(.1,norm(vector)))
    hidden=set()
    for i,center,dims,axes in boxes:
        given=minus(eye,center)
        radius=norm(dims)+.25
        if any(abs(x)>abs(v)+radius for x,v in zip(given,vector)):
            continue
        a,b=lower,.96
        for axis,half in zip(axes,dims):
            start=dot(given,axis)
            travel=dot(vector,axis)
            if abs(travel)<.0001:
                if abs(start)>half:
                    a,b=1,0
                    break
            else:
                u,v=(x/travel for x in (-half-start,half-start))
                a,b=max(a,min(u,v)),min(b,max(u,v))
                if a>b:
                    break
        if a<b:
            hidden.add(i)
    return hidden


def apply(root):
    mark=root/".staging-adjusted"
    if mark.is_file():
        return
    sets=json.loads((root/"sets.json").read_text(encoding="utf-8"))
    boxes=extents(sets["arena"])
    for n in {1,*PROBLEM_SHOTS}:
        file=root/f"shot-{n:02}.json"
        data=json.loads(file.read_text(encoding="utf-8"))
        specs=data["defs"]
        states={}
        for k,frame in enumerate(data["frames"]):
            if n==1:
                frame[2]=[change for change in frame[2]
                          if change[1] or not specs[change[0]-1][9]
                          or specs[change[0]-1][9]=="co_hanh"]
                continue
            for i,state in frame[2]:
                if state:
                    states[i]=state
                else:
                    states.pop(i,None)
            xyz=lambda name,role="": next((s[7:10] for i,s in states.items()
                                    if specs[i-1][0]==name and (not role or specs[i-1][9]==role)),None)
            giant=max((s for i,s in states.items() if specs[i-1][2]=="Slate"),default=None,
                      key=lambda s:s[4]*s[5]*s[6])
            boss=add(giant[7:10],(0,-1.6,0)) if giant else None
            jax,lily,gate,core=xyz("Torso","minh"),xyz("Torso","linh"),xyz("Cổng về"),xyz("Lõi đỏ")
            eye=frame[0][:3]
            time=k/24
            focus=None
            if boss and n==15 and time>=1.40:
                focus=blends(boss,core,.22) if core else boss
                back=unit(minus(eye,focus))
                distance=max(24,norm(minus(eye,focus)))
                eye=add(focus,scale(back,distance))
                frame[0]=camera(eye,focus)
                frame[1]=58
            if boss and jax and n==16 and time>=3.43:
                focus=blends(jax,boss,.56)
                back=unit(minus(eye,focus))
                eye=add(focus,scale(back,max(24,norm(minus(eye,focus)))))
                frame[0]=camera(eye,focus)
                frame[1]=62
            if n==17:
                target=blends(jax,boss,.57) if jax and boss else boss or jax
                focus=(gate or target) if time>=1.90 else target
                if focus:
                    frame[0]=camera(eye,focus)
            if n==23:
                focus=blends(lily,core,.48) if lily and core else lily or boss
                if focus:
                    old=list(frame[0])
                    frame[0]=camera(eye,focus)
                    forward=tuple(-old[i] for i in (5,8,11))
                    if dot(forward,unit(minus(focus,eye)))<.78:
                        frame[0]=old
            targets=[p for p in (focus, gate if n in (16,17) else None,
                                  lily if n==23 else None,core if n in (15,23) else None) if p]
            if targets:
                cut=set(frame[3])
                for target in targets:
                    cut.update(obstruction(eye,target,boxes))
                frame[3]=sorted(cut)
        file.write_text(json.dumps(data,ensure_ascii=False,separators=(",",":")),encoding="utf-8")
    mark.touch()
