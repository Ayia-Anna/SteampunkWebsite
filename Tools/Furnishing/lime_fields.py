"""Paint four unique wall fields in vertex.gdshaderinc order: -X,+X,-Z,+Z."""
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw
root=Path('Arts/Scenes/L_MainRoom/Textures')
N=1024
atlas=Image.new('RGBA',(2*N,2*N))
def saturate(a): return np.clip(a,0,1)
def res(a,w,h):
    return np.asarray(Image.fromarray(a).resize((w,h),Image.Resampling.BICUBIC))
def scan(path):
    return np.asarray(Image.open(path).convert('L').resize((2048,2048)),dtype='f')
lime=scan(root/'Architecture/PaintedPlaster011Base.png')
dry=scan(root/'Furnishing/LimewashBase.png')
# Keep the original seamless sand. Expose warmer aggregate in the dry lime.
base=scan(root/'Finishes/LimeBase.png')
fleck=np.clip(base-167.5,-10,10)
chalk_base=163+1.86*fleck
colour=Image.new('RGB',atlas.size)
# Hairlines in metres. Start at structural stress points and thin the tips.
paths=[
    [[(-1.55,2.55),(-1.48,2.33),(-1.53,2.20),(-1.45,1.99)],[(.46,1.49),(.13,1.52),(-.12,1.47),(-.34,1.48)]],
    [[(.45,2.33),(.93,2.27),(1.14,2.28),(1.45,2.24)],[(.47,1.18),(.77,1.23),(1.04,1.18),(1.29,1.21),(1.61,1.19)],[(2.14,2.56),(2.08,2.29),(2.14,2.12),(2.11,2.03)]],
    [[(-1.41,2.49),(-1.57,2.61),(-1.78,2.64)],[(1.41,1.85),(1.64,1.79),(1.72,1.69)]],
    [[(.56,2.25),(.64,2.56),(.60,2.81),(.68,3.03),(.64,3.24)],[(-.55,2.19),(-.65,2.4),(-.83,2.51),(-1.08,2.56)],[(-1.77,.94),(-1.71,1.10),(-1.76,1.34)]]
]
def hairlines(face,rng):
    canvas=Image.new('L',(N*3,N*3))
    pen=ImageDraw.Draw(canvas)
    def split(p,q):
        d=np.linalg.norm(p-q)
        if d<.009:return [p]
        mid=(p+q)/2+rng.normal(0,.043*d,2)
        return split(p,mid)+split(mid,q)
    for path in paths[face]:
        points=[]
        for p,q in zip(path,path[1:]):points+=split(np.array(p),np.array(q))
        xy=(np.array(points)+[2.4 if face<2 else 2.5,.3])*3*N/([5.8,3.3] if face<2 else [5,4.6])
        for k,(p,q) in enumerate(zip(xy,xy[1:])):
            t=k/len(xy)
            pen.line([tuple(p),tuple(q)],int(rng.uniform(185,255)*(1-t**3)),width=5 if t<.48 else 3)
    return np.asarray(canvas.resize((N,N),Image.Resampling.LANCZOS),dtype='f')/255
for face in range(4):
    rng=np.random.default_rng(8425+face)
    j,i=divmod(face,2)
    def crop(a):return a[j*N:j*N+N,i*N:i*N+N]
    def band(a,w):
        detail=a-res(res(a,w,w),N,N)
        return np.clip(detail/max(.5,detail.std()),-3,3)
    pigment=band(crop(lime),12)
    grit=band(crop(dry),103)
    v,u=np.indices((N,N),dtype='f')+.5
    side=face<2
    x=u/N*(5.8 if side else 5)-(2.4 if side else 2.5)
    y=v/N*(3.3 if side else 4.6)-.3
    # Thin, overlapping lime washes. A float leaves one feathered and one broken edge.
    passes=np.zeros_like(x)
    for _ in range(205):
        cx,cy=rng.uniform(0,N,2)
        radius=rng.uniform(32,168)
        box=np.s_[max(0,int(cy-radius)):int(cy+radius),max(0,int(cx-radius)):int(cx+radius)]
        angle=rng.normal(.1,.67)
        dx,dy=u[box]-cx,v[box]-cy
        t=(dx*np.cos(angle)+dy*np.sin(angle))/radius
        w=(dy*np.cos(angle)-dx*np.sin(angle))/rng.uniform(11,47)
        w+=rng.uniform(-.82,.82)*t*t+.047*pigment[box]+.022*grit[box]
        passes[box]+=rng.uniform(-1,1)*saturate(1-t*t)**2*saturate((w+1)*4)*saturate(.76-w*.8)
    edge=np.minimum(abs(y-.95),np.minimum(abs(x-3.05),abs(x+2.05)) if side else abs(abs(x)-2.12))
    roof=abs(y-2.56) if side else abs(y-3.95+.62*abs(x))
    margin=np.exp(-edge/.13)+np.exp(-roof/.18)
    if face==3: # Door only. No projected window outline on the opposite gable.
        margin+=np.exp(-np.hypot(np.maximum(abs(x)-.55,0),np.maximum(y-2.21,0))/.093)
    if face==2:
        margin+=np.exp(-abs(np.hypot(abs(x)-.72,np.maximum(0,y-2.386))-.7)/.092)
    drift=res(rng.standard_normal((6,117),dtype='f'),N,N)
    tooth=.65*grit+.35*pigment
    chalk=saturate(.096-.048*pigment+.036*grit-.137*passes)+saturate(tooth-1.18)*(.09+.14*margin)
    burnish=.12+.12*passes+.036*drift
    relief=.5+.055*passes+.026*tooth-.26*chalk
    cracks=hairlines(face,rng)
    # Broken skim edges and grain show through in small patches, chiefly near wood.
    rake=band(crop(lime),51)
    worn=saturate(.9*abs(passes)+.53*margin+.37*pigment-.21)
    skim=saturate((rake+.26*grit-.48)*1.9)*worn
    grain=saturate(-tooth-1.12)
    # A broken, pale brush lap along the drying edge of a wash.
    lap=saturate(1-abs(passes+.33+.037*grit)*9)*saturate(.46+.32*rake)
    relief+=.045*rake-.45*cracks-.16*skim-.14*grain
    burnish+=.14*passes-.1*skim
    # Broken edges of an older lime coat, localised by float strokes.
    # Independent of the hairline seed and of the repeating fine sand.
    grit2=band(np.rot90(crop(dry),1),31)
    field=.62*passes+.32*grit2+.16*rake+.09*grit
    exposed=saturate((field+.28*margin-.46)*4.6)
    veil=saturate((-field-.38)*3.7)
    # A few thin, sharply broken islands within the broad feathered washes.
    scuff=saturate((.68*passes+.34*pigment+.24*grit2+.08*grit+.18*margin-.64)*9)
    dirt=.082+.038*rake+.09*passes+.15*margin+.21*exposed+.81*cracks+.08*grain+.32*scuff
    chalk=.071-.031*rake+.16*veil+.1*lap+.11*skim-.32*cracks+.17*scuff
    relief+=.052*veil-.099*exposed-.14*scuff
    burnish+=.1*veil-.12*exposed
    # Ochre showing through verdigris, cold blue wash and pale mineral bloom.
    # Influence follows the same broken plaster edges as the relief.
    broad=res(res(crop(dry),8,7),N,N)
    broad=(broad-broad.mean())/max(.25,broad.std())
    wash=np.tanh(.52*broad+.64*passes+.17*grit2)
    ochre=saturate(.78*scuff+.23*exposed+.12*margin+.13*grain)
    mineral=saturate(.65*veil+.24*lap+.2*skim)
    tone=crop(chalk_base)+3*passes+4*mineral
    rgb=np.stack([tone+8*wash+17*ochre+6*mineral,
                  tone-2*wash-6*ochre,
                  tone-10*wash-19*ochre+10*mineral],-1)
    colour.paste(Image.fromarray(rgb.clip(0,255).round().astype('uint8')),(i*N,j*N))
    a=np.stack([dirt,burnish,chalk,relief],-1)
    atlas.paste(Image.fromarray((255*saturate(a)).astype('uint8')),(i*N,j*N))
atlas.save(root/'Architecture/FloatCoat.png',compress_level=2)
colour.save(root/'Finishes/Distemper.png',compress_level=2)
