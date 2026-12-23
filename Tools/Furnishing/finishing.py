"""Bake editable finish layers over packed source maps. No reference imagery is sampled."""
from pathlib import Path
import re
import numpy as np
from PIL import Image,ImageDraw
root=Path('Arts/Scenes/L_MainRoom')
source=Path('../SteampunkArt/SourceArt/Furnishing')
dest=root/'Textures/Finishes'
dest.mkdir(exist_ok=True)
def save(key,arr):
    path=dest/(key+'.png')
    Image.fromarray(np.clip(arr,0,255).astype('uint8')).save(path,compress_level=2)
    meta=path.with_suffix('.png.import')
    if not meta.exists():
        meta.write_text('[remap]\nimporter="texture"\ntype="CompressedTexture2D"\n[params]\ncompress/mode=2\ncompress/high_quality=true\ncompress/normal_map=2\nmipmaps/generate=true\nprocess/fix_alpha_border=false\n')
def noise(w,h):
    # Pad periodically before cubic interpolation.
    x=rng.standard_normal((h,w),dtype='f')
    return np.asarray(Image.fromarray(np.pad(x,2,mode='wrap')).resize((n,n),Image.Resampling.BICUBIC,box=(2,2,w+2,h+2)))
def clamp(v):return np.clip(v,0,1)
def read(key,suffix):
    filename=key+suffix+'.png'
    p=next((root/'Textures'/d/filename for d in ('Architecture','Furnishing') if (root/'Textures'/d/filename).exists()),source/filename)
    with Image.open(p) as im:
        # Alpha is metalness. RGBA resizing would zero the normal and roughness on dielectrics.
        def resize(channel):
            return np.asarray(channel.resize((n,n),Image.Resampling.LANCZOS),dtype='f')
        if suffix=='Base':return resize(im.convert('L'))
        return np.stack([resize(channel) for channel in im.split()],-1)
def marks(number,length):
    im=Image.new('L',(n,n))
    pen=ImageDraw.Draw(im)
    for j in range(number):
        x,y=rng.integers(n,size=2)
        l=rng.integers(5,length)
        a=rng.normal(.0,.38) if j%4 else rng.uniform(0,np.pi)
        dx,dy=l*np.sin(a),l*np.cos(a)
        weight=int(rng.integers(64,235))
        for u in [x,x-n if x>n/2 else x+n]:
            for v in [y,y-n if y>n/2 else y+n]:
                pen.line((u,v,u+dx,v+dy),weight,width=1)
    return np.asarray(im,dtype='f')/255
def bake(name,key,second,kind,*,damage=None,output=None):
    global n,rng
    rng=np.random.default_rng(123+sum(map(ord,name)))
    n=2048 if kind in ('floor','plaster','beam','varnish','trim') else 1024
    c=read(key,'Base')
    data=read(key,'Surface')
    x,y,r,m=np.moveaxis(data,-1,0)
    # De-correlate secondary scans from the main grain. Preserve grain direction.
    b=np.roll(read(second,'Base'),(n//5,n//3),(0,1))
    broad=noise(7,6);patch=noise(31,29);fine=noise(427,399)
    breaks=clamp(.32+.21*broad+.14*patch+.06*fine)
    shape=0
    warm=0
    if kind in ('floor','beam','trim','varnish'):
        if damage is None:damage=.2 if kind=='floor' else 1.
        timber=kind=='beam'
        finish=kind=='varnish'
        fibers=noise(490,16)
        pores=clamp((159-b)/32+.16*noise(810,81))*(.56+.44*breaks)
        rubbed=clamp(.44+.23*noise(13,5)+.11*patch)
        checks=clamp((noise(680,5)-1.55)*1.2)*clamp(.32+.51*noise(39,11))
        scratches=marks(800 if timber else 2550,155 if timber else 74)*clamp(.4+.4*fine)*damage
        c=168+(c-168)*(.96 if timber else 1.14)+(b-168)*(.12+.44*breaks)+4*patch+4*fibers
        c+=scratches*27-checks*(55 if timber else 19)-pores*12
        warm=patch*1.7+breaks*3+(4 if finish else 0)
        shape=2*fibers-11*pores-(30 if timber else 10)*checks-12*scratches
        r[:]=r*.84+(.16*r.mean())+12*patch+14*pores+41*scratches+14*checks
        r+=9 if timber else -(22 if finish else 16 if kind=='floor' else 10)*rubbed
        # Bare wood islands follow split fibres. Fractured varnish has a dark
        # lip and a matt centre; hand burnishing has the opposite response.
        load={'beam':.86,'floor':1.,'trim':.94,'varnish':.92}[kind]*damage
        splinters=noise(570,43)
        flake=noise(110,61)+.46*noise(210,163)+.41*splinters+.27*fine
        clusters=clamp(.68*patch+.42*broad+.22)
        exposed=clamp((flake-1.26)*1.8)*clusters*load
        lip=clamp((flake-1.03)*3)*clusters*load-exposed
        torn=clamp((splinters-1.42)*1.6)*clamp(noise(107,23)-.37)*load
        # A dragged object leaves a broken track with compressed fibres on one side.
        track=marks(360 if not timber else 155,168)
        stroke=np.maximum(track,.65*np.roll(track,1,1))*clamp(.75*patch+.44+.23*fine)*load
        burr=np.roll(stroke,2,1)
        polish=clamp(noise(12,6)*.48+.34)*clamp(.3+rubbed)
        c+=exposed*71-lip*28-torn*62+stroke*75-burr*35+polish*9
        warm+=exposed*9+stroke*6
        shape-=exposed*28+torn*43+stroke*26-burr*10
        r[:]+=exposed*58+torn*42+stroke*46-polish*46
        r[:]=np.clip(r,77 if finish else 88,225)
        if kind=='floor':
            r[:]=r.mean()+9+.35*(r-r.mean())
            # Reduce transverse slope of narrow longitudinal fibres only.
            x[:]=127.5+.72*(x-127.5)
            shape-=.56*fibers
    if kind=='plaster':
        # Separate dry lime colour from burnished passes of the steel float.
        # Periodic, feathered short arcs with a broken leading edge.
        passes=np.zeros_like(c)
        for _ in range(75):
            length=rng.integers(95,343)
            width=rng.integers(26,105)
            theta=rng.uniform(-1.35,1.35)
            u,v=np.mgrid[-length:length,-length:length].astype('f')
            a=(u*np.sin(theta)+v*np.cos(theta))/length
            h=(u*np.cos(theta)-v*np.sin(theta))/width+rng.uniform(-.9,.9)*a*a
            idx=np.ix_((np.arange(-length,length)+rng.integers(n))%n,(np.arange(-length,length)+rng.integers(n))%n)
            mask=clamp((1-a*a)*2)*clamp((1-h)*.7)*clamp((h+1+.08*fine[idx])*6)
            passes[idx]=np.maximum(passes[idx],mask*rng.uniform(.3,1))
        # Isolate pigment flecks from the scan's baked broad illumination.
        # Work in float and wrap the border to keep the filter periodic.
        def flecks(field):
            im=Image.fromarray(np.pad(field,48,mode='wrap'))
            low=im.resize((134,134),Image.Resampling.BILINEAR).resize(im.size,Image.Resampling.BICUBIC)
            return field-np.asarray(low)[48:-48,48:-48]
        # Keep the sand in the tile. Suppress long scan cracks in all channels
        # using local contrast, filling those areas with displaced grain.
        def sand(field):
            detail=flecks(field)
            energy=Image.fromarray(abs(detail)).resize((240,240),Image.Resampling.BILINEAR)
            e=np.asarray(energy.resize((n,n),Image.Resampling.BILINEAR))
            scale=max(float(np.median(e)),.35)
            weight=clamp((e/scale-1.38)*1.55)
            bounded=np.clip(detail,-3*scale,3*scale)
            return bounded*(1-weight)+np.roll(bounded,(481,157),(0,1))*weight
        mineral=.44*sand(c)+.24*sand(b)
        pores=clamp((-mineral-2.3)/4)*clamp(.62+fine*.32)
        c=168+mineral+.38*passes-4*pores
        c+=168-c.mean()
        shape=2*passes-10*pores+.65*fine
        r[:]=205+.43*sand(r)-9*passes+8*pores
        x[:]=127.5+sand(x)*.69
        y[:]=127.5+sand(y)*.69
    if kind in ('copper','brass','iron'):
        polish=noise(380,12)
        tarnish=clamp(.16+.21*patch+.12*broad+.07*fine+(168-b)/130)
        scuff=marks(1000,42)*(.26+.68*breaks)
        c+=3*polish+2*broad-32*tarnish+14*scuff
        r[:]=r*.76+r.mean()*.24+35*tarnish+7*polish+32*scuff-8
        shape=1.4*polish-6*scuff-3*tarnish+1.2*fine
        m[:]=m*(1-.18*tarnish**2)
        warm=-6*tarnish
    if kind=='hide':
        # Dyed calfskin with a finer second grain and a waxed, rubbed crown.
        other=read(second,'Surface')
        grain=np.tile(other[::2,::2],(2,2,1))
        fold=clamp((166-b)/18)
        wax=clamp(.57+.022*(c-168)-.53*fold+.14*patch)
        cracks=marks(640,26)*clamp(.3+.4*patch)
        c=172+.87*(c-168)+2.1*broad+2.5*patch-11*fold+25*cracks
        x+=.44*(grain[:,:,0]-127.5)
        y+=.44*(grain[:,:,1]-127.5)
        shape=-7*fold-5*cracks+.8*fine
        r[:]=np.clip(128+.77*(r-151)+22*fold-28*wax+30*cracks,72,192)
        warm=2*wax
    if kind=='paper':
        pulp=noise(240,770)
        c=.7*c+.3*b+2*pulp+2*patch
        warm=breaks*5
        shape=2*pulp+2*fine
        r[:]=r*.78+r.mean()*.22+3*pulp
    # Differentiate the added height in tangent space (OpenGL +Y).
    x+=(np.roll(shape,1,1)-np.roll(shape,-1,1))*.93
    y+=(np.roll(shape,-1,0)-np.roll(shape,1,0))*.93
    k=np.maximum(1,np.hypot(x-127.5,y-127.5)/125)
    x[:]=127.5+(x-127.5)/k
    y[:]=127.5+(y-127.5)/k
    assert r.std()>2 and abs(x.mean()-127.5)<20 and abs(y.mean()-127.5)<20,name
    save((output or name)+'Base',np.stack([c+warm,c,c-warm],2))
    save((output or name)+'Surface',data)
    print(name,round(float(c.mean()),1),np.percentile(r,[5,50,95]),flush=True)
sets=[
 ('Wax','Wood006','Wood018','floor','A:Floor'),
 ('Sawn','Wood026','Wood012','beam','A:Beam A:Ceiling F:Oak'),
 ('Joinery','Wood009','Wood039','trim','A:Oak A:Panel A:Walnut'),
 ('Shellac','Wood039','Wood009','varnish','F:Walnut F:Sapele'),
 ('Lime','Limewash','PaintedPlaster017','plaster','A:Plaster'),
 ('Brass','Metal007','Metal008','brass','A:Brass F:Brass F:Bronze'),
 ('Copper','Metal035','Metal043A','copper','A:Copper F:Copper F:BoilerShell'),
 ('Wrought','Metal009','Metal008','iron','A:Iron F:Iron F:Black'),
 ('Hide','Leather006','Leather014','hide','F:Leather F:Cordovan F:Indigo'),
 ('Vellum','Paper001','Paper003','paper','F:Paper F:Umber')]
def bind():
    for name,key,second,kind,targets in sets:
        for tag in targets.split():
            path=root/'Materials'/('Architecture' if tag[0]=='A' else 'Furnishing')/(tag[2:]+'.tres')
            s=path.read_text()
            for ident,suffix in [('2','Base'),('3','Surface')]:
                s,num=re.subn(r'path="res://[^"]+\.png" id="'+ident+'"',f'path="res://{dest.as_posix()}/{name}{suffix}.png" id="{ident}"',s)
                assert num==1,(path,suffix)
            path.write_bytes(s.encode())
def room_wood():
    for name,amount in [('Casework',.4),('Dado',.6)]:
        bake(*sets[2][:4],damage=amount,output=name)

if __name__=='__main__':
    for spec in sets:bake(*spec[:4])
    room_wood()
    bind()

