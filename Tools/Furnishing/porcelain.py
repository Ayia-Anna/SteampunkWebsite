"""Run in Python with numpy, scipy, PyMCubes and fast-simplification before interior.py."""
import numpy as np, mcubes, fast_simplification
from scipy.interpolate import PchipInterpolator
from scipy.spatial import cKDTree
from scipy.sparse import csr_matrix
from pathlib import Path

def union(a,b,k):
    return np.minimum(a,b)-np.maximum(k-np.abs(a-b),0)**2/(4*k)

def vessel(pot):
    step=1.05 if pot else .49
    x,y,z=[np.arange(a+.137,b,step,dtype='f') for a,b in ( [(-200,170),(12,213),(-110,110)] if pot else [(-59,91),(8,86),(-59,59)])]
    X,Y,Z=x[:,None],y[None,:],z[None,None,:]
    R=np.hypot(X[:,:,None],Z)
    outer=[(19,62),(24,74),(45,94),(73,103),(92,101),(120,86),(139,74),(156,72),(168,74),(175,78)] if pot else [(12,28),(14,29),(17,26),(20,28),(26,37),(38,45),(51,49.7),(70,51.7),(80,54)]
    inner=[(25,61),(31,74),(49,90),(73,98),(95,95),(117,82),(140,69),(156,67),(168,69),(175,72)] if pot else [(23,17),(26,28),(33,37),(44,44),(56,47),(70,48.6),(80,51)]
    def shape(profile,top):
        h,r=np.array(profile).T
        F=PchipInterpolator(h,r)
        return np.maximum(R-F(np.clip(y,h[0],h[-1])).astype('f')[None,:,None],np.maximum(h[0]-y,y-top)[None,:,None])
    skin=shape(outer,outer[-1][0])
    hollow=shape(inner,250)
    def sweep(pts,rad,extent):
        a,b,c,d=pts
        t=np.linspace(0,1,801)[:,None]
        path=(1-t)**3*a+3*(1-t)**2*t*b+3*t*t*(1-t)*c+t**3*d
        dist,idx=cKDTree(path).query(np.stack(np.broadcast_arrays(X,Y),2))
        m=np.flatnonzero(abs(z)<extent)
        s=np.s_[:,:,m[0]:m[-1]+1]
        return s,np.hypot(dist.astype('f')[:,:,None],Z[s])-rad(idx/800).astype('f')[:,:,None]
    s,handle=sweep(np.array([[69,152],[178,192],[177,54],[96,66]] if pot else [[49,68],[89,80],[86,35],[41,36]]),
        lambda t: (7.4 if pot else 3.05)*(1+.37*(2*t-1)**6+.09*np.sin(2*np.pi*t)),28 if pot else 13)
    skin[s]=union(skin[s],handle,10 if pot else 4.8)
    if pot:
        s,spout=sweep(np.array([[-78,72],[-154,79],[-140,176],[-194,181]]),lambda t:12+21*(1-t)**2+4*t**14,52)
        skin[s]=union(skin[s],spout,12)
        hollow[s]=union(hollow[s],spout+4,7)
        skin=np.maximum(skin,-194-X[:,:,None])
    field=-union(-skin,hollow,1.6 if pot else .85)
    return polygonise(field,x,y,z,step,31000 if pot else 19000)

def polygonise(field,x,y,z,step,target):
    v,f=mcubes.marching_cubes(field,0)
    v=v*step+[x[0],y[0],z[0]]
    def smooth(v,f,n):
        a=f.ravel();b=np.roll(f,1,axis=1).ravel()
        A=csr_matrix((np.ones(len(a)),(a,b)),shape=(len(v),len(v)))
        degree=np.maximum(A.sum(axis=1).A,1)
        for _ in range(n):v+=.46*(A@v/degree-v)
        return v
    v=smooth(v,f,4)
    v,f=fast_simplification.simplify(v,f,target_count=target,agg=5)
    v=smooth(v,f,1)
    q=v[f]
    if np.sum(np.cross(q[:,0],q[:,1])*q[:,2])<0:q=q[:,::-1]
    print(target,len(q),len(v)-len(q)//2)
    return q.reshape(-1,3)*.001
def casting(wheel):
    step=.56 if wheel else .68
    x,y,z=[np.arange(a+.127,b,step,dtype='f') for a,b in ([(-50,50),(-14,14),(-50,50)] if wheel else [(-34,34),(-32,36),(-80,45)])]
    X,Y,Z=x[:,None,None],y[None,:,None],z[None,None,:]
    r=np.hypot(X,Z)
    if wheel:
        field=np.hypot(r-42,Y)-4.8
        boss=np.maximum(r-13.2,np.abs(Y)-9.)
        field=union(field,boss,2.5)
        for a in np.arange(3)*np.pi*2/3:
            u=X*np.cos(a)+Z*np.sin(a)
            v=Z*np.cos(a)-X*np.sin(a)
            arm=np.hypot(np.hypot(Y,v),u-np.clip(u,10,41))-3.4
            field=union(field,arm,4.4)
        field=np.maximum(field,6.9-r)
    else:
        # Saddle cut to the drum, including the off-centre mounting angle.
        d=np.hypot(X,Y)
        saddle=np.hypot(110+X,265+Z)-240.
        field=np.maximum(d-17.,Z-40)
        field=union(field,np.hypot(d,Z)-22.,7)
        field=union(field,np.maximum(r-16.,abs(Y-14)-14),6)
        field=union(field,np.maximum(d-28,saddle-9),4)
        field=np.maximum(field,-saddle)
        field=union(field,np.maximum(d-19,abs(Z-37)-3),1.4)
        field=np.maximum(field,10-d)
    return polygonise(field,x,y,z,step,12500 if wheel else 16000)
np.savez(Path('../SteampunkArt/SourceArt/Furnishing/porcelain.npz'),cup=vessel(False),pot=vessel(True),wheel=casting(True),tap=casting(False))
