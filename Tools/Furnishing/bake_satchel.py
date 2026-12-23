"""Transfer the three shaped leather panels in pattern space, without cross-layer rays."""
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw

root=Path(__file__).resolve().parents[2]
src=root.parent/'SteampunkArt/SourceArt/Blender'
dest=root/'Arts/Scenes/L_MainRoom/Textures/Finishes'
hi,lo=[np.load(src/('Pattern'+tag+'.npz')) for tag in ('High','Low')]
assert np.array_equal(hi['charts'],lo['charts'])
size=1024
def norm(v):
    return v/np.maximum(np.linalg.norm(v,axis=-1,keepdims=True),1.e-9)
def dot(a,b):
    return (a*b).sum(-1)
def sample(a,w,h):
    y=(np.arange(h)+.5)*(len(a)-1)/h
    x=(np.arange(w)+.5)*(a.shape[1]-1)/w
    i,j=x.astype(int),y.astype(int)
    s=(x-i)[None,:,None]
    t=(y-j)[:,None,None]
    p=a[:,i]*(1-s)+a[:,i+1]*s
    return p[j]*(1-t)+p[j+1]*t
def encode(path,pixels):
    assert np.isfinite(pixels).all()
    Image.fromarray(np.rint(np.clip(pixels,0,255)).astype('uint8')).save(path)
def ink():
    canvas=Image.new('L',(size*4,size*4))
    pen=ImageDraw.Draw(canvas)
    for p,q in hi['thread']*(size*4):
        pen.line([tuple(p),tuple(q)],fill=255,width=7)
    return np.asarray(canvas.resize((size,size),Image.Resampling.LANCZOS))/255.
thread=ink()
base=np.zeros((size,size,3))
surf=np.full_like(base,[128,128,144])
leather=np.asarray(Image.open(dest/'HideBase.png')).astype(float)[:,:,:3]
grain=np.asarray(Image.open(dest/'HideSurface.png')).astype(float)
for name,(x,y,w,h) in zip(hi['panels'],hi['charts']):
    H,L=hi[name],lo[name]
    # The flap and U-shaped gusset have reversed pattern winding.
    sign=1 if name=='Moulded slip pocket' else -1
    a=norm(sample(H[:,:,3:],w,h))*sign
    b=norm(sample(L[:,:,3:],w,h))*sign
    tangent=sample(np.gradient(L[:,:,:3],axis=1),w,h)
    tangent=norm(tangent-dot(tangent,b)[:,:,None]*b)
    bitangent=-sign*np.cross(b,tangent)
    xy=np.stack([dot(a,tangent),dot(a,bitangent)],axis=2)
    yy,xx=np.mgrid[:h,:w]
    edge=np.minimum.reduce([xx,yy,w-1-xx,h-1-yy])
    xy*=np.clip(edge/8,0,1)[:,:,None]
    print(name,'normal correction degrees p95',round(np.percentile(np.degrees(np.arccos(np.clip(dot(a,b),-1,1))),95),2))
    # Reuse scanned grain. Polish follows the raised rolls, crease valleys stay dark.
    pos=sample(H[:,:,:3],w,h)*1000
    X,Z,Y=pos.transpose(2,0,1)
    t=thread[y:y+h,x:x+w]
    i=(xx*3+83)%grain.shape[1];j=(yy*3+73)%grain.shape[0]
    micro=grain[j,i]
    curl=np.exp(-((abs(X)-110)/27)**2-((Y-50)/29)**2)
    polish=.34*np.exp(-edge/9)+.65*curl
    valley=np.zeros_like(t)
    if name=='Three pleat gusset':
        valley=np.clip((150-np.abs(X))/19,0,1)*np.clip(Y/28,0,1)
        polish+=.35*(1-valley)
    if name=='Rolled flap':
        polish+=.32*np.exp(-((Y-282)/35)**2)
    # Stitch relief is taken from the projected high-poly thread centre lines.
    dv,du=np.gradient(t)
    xy+=np.stack([-du,dv],axis=-1)*.44+(micro[:,:,:2]-128)/127*.23
    tint=(1-.31*valley+.25*polish)
    albedo=leather[j,i]*tint[:,:,None]
    albedo+=(np.array([278,258,227])-albedo)*t[:,:,None]
    data=np.dstack([127.5+127.5*xy,134+(micro[:,:,2]-134)*.55-37*polish+22*valley+t*25])
    for out,patch in [(base,albedo),(surf,data)]:
        out[y-10:y+h+10,x-10:x+w+10]=np.pad(patch,((10,10),(10,10),(0,0)),mode='edge')
encode(dest/'SatchelBase.png',base)
encode(dest/'SatchelSurface.png',surf)
for suffix in ('Base','Surface'):
    meta=dest/('Satchel'+suffix+'.png.import')
    if not meta.exists():
        meta.write_text('[remap]\nimporter="texture"\ntype="CompressedTexture2D"\n[params]\n'+(dest/('Hide'+suffix+'.png.import')).read_text().split('[params]')[1])

