import math,sys
from PIL import Image
import numpy as np
phi=(1+5**.5)/2
vertices=[]
for a in (-1,1):
 for c in (-phi,phi):
  for p in ((0,a,c),(a,c,0),(c,0,a)):vertices.append(p)
v=np.array(vertices,'d');v/=np.linalg.norm(v,axis=1)[:,None]
from itertools import combinations
f=[]
for i,j,k in combinations(range(12),3):
 if max(np.linalg.norm(v[a]-v[b]) for a,b in ((i,j),(j,k),(i,k)))<1.07:
  c=v[i]+v[j]+v[k];f.append(c/np.linalg.norm(c))
P=np.concatenate((v,np.array(f)));X,Y=np.meshgrid((np.arange(768)+.5)/768*2*math.pi,(np.arange(384)+.5)/384*math.pi)
xyz=np.stack((np.cos(X)*np.sin(Y),np.cos(Y),np.sin(X)*np.sin(Y)),axis=-1);a=xyz@P.T
idx=a.argmax(axis=-1);big=np.sort(a,axis=-1);seam=big[:,:,-1]-big[:,:,-2]
col=np.where((idx<12)[:,:,None],[27.,40.,50.],[242.,234.,209.]);col*=np.minimum(1,.60+seam[:,:,None]*22);Image.fromarray(col.astype('uint8')).save(sys.argv[1])
