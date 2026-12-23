"""Mill four periodic relief masters in metres. Bake measured profiles from Blender."""
from pathlib import Path
import numpy as np
from PIL import Image
import sys
root=Path('../SteampunkArt/SourceArt/Blender')
dest=Path('Arts/Scenes/L_MainRoom/Textures/Furnishing')
W,N=1024,48
WIDTH=[.015,.015,.024,.042]

def mill(i):
    # One repeat along the run. Both endpoints are identical.
    u,t=np.meshgrid(np.arange(W+1)/W,np.linspace(0,1,N))
    rng=np.random.default_rng(831+i)
    def groove(x,r):return np.exp(-((t-x)/r)**2)
    def window(x,w):
        return np.exp(-(np.sin(np.pi*(u-x))/(np.pi*w))**2)
    if i<2:
        stock=[.0056,.0066][i]*np.sin(t*np.pi)**2
        relief=-.00039*groove(.164,.047)-.00025*groove(.81,.044)
        if i:relief+=.00016*groove(.5,.094)-.00017*groove(.64,.035)
    elif i==2:
        stock=.0017*np.sin(t*np.pi)**2
        relief=-.00034*groove(.21,.031)-.00032*groove(.79,.031)+.00016*groove(.5,.15)
    else:
        stock=0*t
        relief=-.00042*(groove(.106,.021)+groove(.894,.021))
        relief+=.000105*(groove(.152,.021)+groove(.848,.021))
    # Short interrupted scoring and worn fibres, kept away from the two boundaries.
    for _ in range(19):
        at=rng.uniform(.14,.86)
        drift=rng.uniform(-.03,.03)*np.sin(2*np.pi*u+rng.uniform(0,6))
        relief-=rng.uniform(.000028,.000135)*window(rng.random(),rng.uniform(.003,.039))*groove(at+drift,rng.uniform(.017,.06))
    relief*=np.clip(np.minimum(t,1-t)*16,0,1)**2
    return np.array([stock,stock+relief],dtype='f')

def bake(i,pair):
    stock,h=pair[:,:,:-1].astype(float)
    dx=.512/W
    dy=WIDTH[i]/(N-1)
    # Angular change of the profile normal over a physical sampling radius.
    angle=np.arctan(np.gradient(h,dy,axis=0))
    curvature=-np.gradient(angle,dy,axis=0)
    convex=np.clip(curvature*.0018,0,1)
    concave=np.clip(-curvature*.0018,0,1)
    # Local horizon occlusion, relative to the tangent at the sample.
    sx=(np.roll(h,-1,1)-np.roll(h,1,1))/(2*dx)
    sy=np.gradient(h,dy,axis=0)
    occ=0
    for x,y in [(0,1),(0,-1),(1,0),(-1,0),(1,1),(-1,1),(1,-1),(-1,-1)]:
        horizon=0
        for r in (1,2,4,7,12):
            v=np.arange(N)+r*y
            dist=np.hypot(x*dx,y*dy)
            slope=(np.roll(h[v.clip(0,N-1)],-r*x,axis=1)-h)/(r*dist)
            delta=np.arctan(slope)-np.arctan((sx*x*dx+sy*y*dy)/dist)
            horizon=np.maximum(horizon,np.where(((v>=0)&(v<N))[:,None],delta,0))
        occ+=np.sin(np.minimum(horizon,np.pi/2))**2/8
    fade=np.minimum(1,np.minimum(np.arange(N),np.arange(N)[::-1])[:,None]/3)
    # Linear channels: concavity + local occlusion, convexity, fibre loss, residual height.
    packed=np.stack([(concave*.41+occ*1.9)*fade,convex*fade,
        np.clip((stock-h-.000025)/.00011,0,1)*(.04+.5*convex)*fade,
        .5+(h-stock)/.002],axis=-1)
    print(i,'height range mm',((h-stock).min()*1000,(h-stock).max()*1000),'max occlusion',occ.max())
    return np.pad(packed,((8,8),(0,0),(0,0)),mode='edge')

if __name__=='__main__':
    if '--stock' in sys.argv:
        np.save(root/'MilledStock.npy',np.stack([mill(i) for i in range(4)]))
    else:
        meshes=np.load(root/'MilledReadback.npy')
        assert np.allclose(meshes[:,:,:,0],meshes[:,:,:,-1],atol=1e-7)
        sheet=np.vstack([bake(i,p) for i,p in enumerate(meshes)])
        Image.fromarray(np.rint(np.clip(sheet,0,1)*255).astype('uint8')).save(dest/'MillworkTrim.png')
