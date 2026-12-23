"""Linear material map for the Wardian case. RG tangent normal, B roughness."""
from pathlib import Path
from PIL import Image
import numpy as np

rng=np.random.default_rng(431)
h,w=1024,2048
y,x=np.indices((h,w),dtype='f')
v=y/h
u=x/w
# Localized condensate just above the soil. Use periodic coordinates around the bell.
wet=np.exp(-((v-.117-.014*np.sin(38*np.pi*u))/.088)**2)
wet*=.55+.28*np.sin(12*np.pi*u+8*v)+.16*np.cos(36*np.pi*u-23*v)
z=np.zeros_like(v)
for i in range(13000):
    a=int(rng.integers(0,w))
    b=int(rng.normal(.12*h,.085*h))
    if b<8 or b>h-9 or rng.random()>wet[b,a]:continue
    r=rng.uniform(.55,2.9)
    j,k=np.mgrid[-4:5,-4:5]
    cap=np.maximum(0,1-(k*k+.83*j*j)/(r*r))
    z[b+j,(a+k)%w]+=cap**1.6*r*.44
# Narrow ripples in the drawn sheet, with a clean upper finial.
fade=np.clip((.935-v)*15,0,1)
z+=fade*(.27*np.sin(38*np.pi*u+np.sin(v*15))+.054*np.cos(116*np.pi*u+8*v))
dy,dx=np.gradient(z)
rough=.049+wet*rng.uniform(.0,.15,z.shape)+np.clip(z-.29,0,.5)*.44
rgb=np.stack((.5-dx*.36,.5+dy*.36,rough),axis=2)
Image.fromarray((np.clip(rgb,0,1)*255+.5).astype('uint8')).save(Path('Arts/Scenes/L_MainRoom/Textures/BellSurface.png'))


# Incident light mask in the actual arched window plane, in metres.
y,x=np.indices((850,1024),dtype='f')
x=abs((x+.5)*2.88/1024-1.44)-.72
y=3.055-(y+.5)*2.4/850
r=np.hypot(x,y-2.386)
bars=(abs(x)>.037)&(abs(x)<.527)&(y>.75)&(y<2.32)
for rail in (1.188,1.996):
    bars&=abs(y-rail)>.023
fan=(y>2.39)&(r<.57)&(r>.072)&(abs(r-.293)>.018)
fan&=abs(np.sin(6*np.arctan2(y-2.386,x))*r)>.08
mask=(fan|bars)*np.clip((y-1.13)/.85,.035,1)
Image.fromarray((mask*255).astype('uint8')).save('Arts/Scenes/L_MainRoom/Textures/WindowLight.png')
