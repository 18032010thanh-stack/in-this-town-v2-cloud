import sys;sys.argv=['x','--','zz','10','1','list',','.join(map(str,range(1,687,4)))]
exec(open('film.py',encoding='utf8').read().split("if __name__=='__main__':")[0])
bake();cache={}
for f in FR:
    n=shot(f)[0]
    S.frame_set(f);update(f);bpy.context.view_layer.update();m=CAM.matrix_world;c=np.array(m);inv=np.linalg.inv(c)
    for o in S.objects:
        if o.type not in('MESH','CURVE') or o.hide_render or o.name.startswith(('Mist','Smoke','Wave','Sea','Core','Ring','Droplets','Sparks','Cold sparks','Flame')) or o in(SEA,WAVE,CL,CR,BW,MIST,SMOKE,CORE,EYE,BED):continue
        if o not in cache:
            try:me=o.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh()
            except Exception:continue
            a=np.empty(len(me.vertices)*3);me.vertices.foreach_get('co',a);cache[o]=np.c_[a.reshape(-1,3),np.ones(len(me.vertices))]
        q=(cache[o]@(inv@np.array(o.matrix_world)).T)[:,:3];z=-q[:,2];ok=(z>.8)&(z<3.)&(abs(q[:,0])<z*.6)&(abs(q[:,1])<z*1.0)
        if ok.any():print('NEAR',f,n,o.name,round(z[ok].min(),2),ok.sum())
