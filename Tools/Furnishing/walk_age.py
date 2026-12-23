"""Non-repeating floor relief in room coordinates. Channels follow the existing Walk SOP."""
from pathlib import Path
import numpy as np,json,os
from PIL import Image
rng=np.random.default_rng(86741)
path=Path('Arts/Scenes/L_MainRoom/Textures/Architecture/Walk.png')
a=np.load('../SteampunkArt/SourceArt/Houdini/Walk.npy').astype('f')/255
size=np.array(a.shape[1::-1])
density=size/[4.8,5.8]
for p,m,v,t,*rest in json.loads((Path(os.environ['TEMP'])/'sopjoinery.json').read_text()):
    if m!='Floor':continue
    verts=np.reshape(v,(-1,8))[:,[0,2]]+np.array(t)[[9,11]]+2.4
    lo,hi=verts.min(0),verts.max(0)
    x0,y0=np.rint(lo*density).astype(int)
    x1,y1=np.rint(hi*density).astype(int)
    patch=a[y0:y1,x0:x1]
    h,w=patch.shape[:2]
    z,x=np.indices((h,w),dtype='f')
    x=(x+.5)/density[0];z=(z+.5)/density[1]
    width,length=hi-lo
    r,g,b,H=patch.transpose(2,0,1)
    def field(dx,dz):
        grid=rng.normal(size=(max(2,int(length/dz)),max(2,int(width/dx))))
        return np.asarray(Image.fromarray(grid.astype('f')).resize((w,h),Image.Resampling.BICUBIC))
    fibre=field(.0026,.078)
    rubbed=field(.023,.106)
    dry=field(.088,.35)
    cut=np.zeros_like(r)
    rim=np.zeros_like(r)
    for _ in range(rng.poisson(length*1.04)):
        u=x-rng.uniform(.017,width-.017)
        v=z-rng.uniform(0,length)
        rad=rng.uniform(.004,.012)
        d=np.hypot(u+v*.14+.00046*fibre,v*rng.uniform(.32,.78))/rad
        cut+=.91*np.exp(-d*d*2.5)+.53*np.exp(-((d-1)*6)**2)
        rim+=.32*np.exp(-((d-1.44)*4)**2)
        cut+=.52*np.exp(-((u+.07*v+.00075*rubbed)/.0015)**2-abs(v)/.043)
    for _ in range(rng.poisson(length*3.5)):
        u=x-rng.uniform(0,width)
        v=z-rng.uniform(0,length)
        s=rng.uniform(-.5,.5) if rng.random()<.85 else rng.uniform(-3,3)
        cut+=rng.uniform(.26,.72)*np.exp(-((u+s*v+.00046*fibre)/.00142)**2-(v/rng.uniform(.007,.048))**2)
    edge=np.exp(-np.maximum(0,np.minimum.reduce([x,width-x,z,length-z]))/.004)
    chips=edge*np.clip(.46*rubbed+.34*fibre-.24,0,.8)
    polish=np.clip(.27+.18*dry+.17*rubbed+.14*fibre,0,1)
    cut*=.2
    chips*=.2
    rim*=.2
    g[:]=.34+.29*(.65*g+polish*.61+rng.uniform(-.14,.24)-.34)
    r[:]=.2*r+.83*cut+.26*edge+.12*chips+.047*dry+.029*fibre
    b[:]=.56*b+.72*chips+rim+.075*np.maximum(0,rubbed)
    H[:]=.56+.2*(H-.56)-.44*cut-.36*chips-.17*edge+.034*fibre+.036*rubbed
Image.fromarray(np.uint8(np.clip(a,0,1)*255)).save(path)

