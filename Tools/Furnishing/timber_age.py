"""Pack a unique lengthwise wear strip for each timber in the joinery export."""
import os,json
import numpy as np
from pathlib import Path
from PIL import Image,ImageDraw
tmp=Path(os.environ['TEMP'])
dst=Path('Arts/Scenes/L_MainRoom/Textures/Architecture')
rng=np.random.default_rng(451)
items=[]
panels={}
for p,m,v,tr,*_ in json.loads((tmp/'sopjoinery.json').read_text()):
    if not p.startswith(('WhiteBox/Architecture/Timber/','WhiteBox/Architecture/Wainscot/','WhiteBox/Architecture/Joinery/')) or m not in ('Walnut','Beam','Panel'):continue
    q=np.reshape(v,(-1,8))[:,:3]
    L,W,D=np.argsort(np.ptp(q,0))[::-1]
    pan=m=='Panel'
    if pan:
        L=1;W=2 if 'Side' in p else 0;D=3-L-W
    if 'ArchBrace' in p:L,W,D=1,0,2
    # Slight obliqueness keeps shallow returns off a single texel row.
    u=np.eye(3)[L];t=np.eye(3)[W]+np.eye(3)[D]*.61
    a=q@u;b=q@t
    if pan:
        # Locate real board parting lines using their separate UV seeds.
        s=np.reshape(v,(-1,8))[:,4]-q[:,1]/1.24
        boards=[]
        for key in np.unique(s.round(5)):
            part=q[(s.round(5)==key)&(q[:,1]>0)&(q[:,1]<.347)&(np.abs(q[:,D])>.022),W]
            if len(part)>20:boards.append((part.min(),part.max()))
        panels[p]=sorted(set(boards))
        t=np.eye(3)[W]
        b=q@t
    length=np.ptp(a);width=np.ptp(b)
    rate=.76*min(675,3950/max(length,width),420 if pan or width>1 else 675)
    items.append((p,m,u,t,a.min(),b.min(),length,width,int(length*rate)+1,int(width*rate)+1))
S=4096
sheet=Image.new('RGBA',(S,S),(0,0,0,128))
info={}
x0=y0=8;line=0
for p,m,u,t,a,b,L,W,w,h in sorted(items,key=lambda item:-item[-1]):
    if x0+w+8>S:x0=8;y0+=line+16;line=0
    assert y0+h+8<S,(y0,h)
    info[p]=[(u*w/(L*S)).tolist(),(t*h/(W*S)).tolist(),(x0-a*w/L)/S,(y0-b*h/W)/S]
    yy,xx=np.indices((h,w),dtype='f')
    x=xx*L/w;y=yy*W/h
    def field(dx,dy):
        grid=rng.normal(size=(max(2,int(W/dy)),max(2,int(L/dx)))).astype('f')
        return np.asarray(Image.fromarray(grid).resize((w,h),Image.Resampling.BICUBIC))
    broad=field(.32,.047)
    cut=field(.043,.008)
    tooth=field(.012,.0025)
    streak=field(.23,.003)
    edge=np.exp(-np.minimum(x,L-x)/.045)
    raw=np.clip(.22+.32*cut+.26*broad+.18*tooth,0,1)
    pit=np.zeros_like(x)
    burn=np.zeros_like(x)
    split=Image.new('L',(w,h));pen=ImageDraw.Draw(split)
    for _ in range(2+int(W*8)):
        start=rng.choice([0,w-1])
        amp=rng.uniform(.025,.29)*w/L
        base=rng.uniform(0,h)
        phase=rng.uniform(0,6)
        for k in range(1,int(amp)):
            y1=base+1.3*np.sin(k*.085+phase)+k*.027
            pen.ellipse((start+k*(1 if start==0 else -1),y1,start+k*(1 if start==0 else -1)+1,y1+1),int((1-k/amp)**.52*210))
    for _ in range(int(L*W*3+rng.random())+(1 if 'TrussPost' in p else 0)):
        dx=(x-rng.uniform(.05,.95)*L)/rng.uniform(.012,.042)
        dy=(y-rng.uniform(.14,.86)*W)/rng.uniform(.006,.017)
        radius=np.hypot(dx,dy+.21*np.sin(2*dx))+.058*tooth
        pit+=np.exp(-radius**2*2.7)*.94+np.exp(-((radius-1)*9)**2)*.48
        burn+=np.exp(-((radius-1.36)*3)**2)*.45
    pit+=np.asarray(split)/255.
    if p in panels and panels[p]:
        # Individual rubbed stile ridges, uneven vertical board colour at the dado.
        boards=panels[p]
        lines=np.array([left for left,right in boards]+[boards[-1][1]])
        ix=np.clip(np.searchsorted(lines,y+b)-1,0,len(boards)-1)
        seam=np.minimum(abs(y+b-lines[ix]),abs(lines[ix+1]-y-b))
        face=(x+a>-.36)&(x+a<.348)
        edge+=face*.55*np.exp(-seam/.006)
        pigment=np.where(face,rng.uniform(.015,.31,len(boards))[ix],.14)
        pit*=.45
    else:pigment=rng.uniform(.01,.22)
    rub=raw*(.7*edge+.17*np.maximum(streak,0))
    dirt=pigment+.18*edge+.053*broad+.042*streak+.86*pit
    polish=np.clip(.18+.14*broad+.08*cut,0,1)
    if p in panels and panels[p]:
        polish+=face*rng.uniform(-.09,.33,len(boards))[ix]
    if '/Cap' in p or '/Rail' in p:polish+=.26+.15*streak
    height=.53-.38*pit-.14*rub+.027*streak
    pixel=np.stack((dirt,polish,burn+rub,height),2)
    sheet.paste(Image.fromarray(np.uint8(np.clip(pixel,0,1)*255)),(x0,y0))
    x0+=w+16;line=max(line,h)
print(len(info),y0+line)
sheet.save(dst/'TimberAge.png')
(dst/'TimberAge.png.import').write_text('[remap]\nimporter="texture"\ntype="CompressedTexture2D"\n[params]\ncompress/mode=2\ncompress/high_quality=true\ncompress/normal_map=2\nmipmaps/generate=true\nprocess/fix_alpha_border=false\n') if not (dst/'TimberAge.png.import').exists() else None
Path('Tools/Architecture/strips.json').write_text(json.dumps(info))
