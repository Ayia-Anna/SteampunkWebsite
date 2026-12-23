"""Local finish masks for architectural assemblies. R contact, G polish, B exposed grain."""
from pathlib import Path
from PIL import Image, ImageDraw
import numpy as np

root=Path('Arts/Scenes/L_MainRoom')
N=1024
rng=np.random.default_rng(275)
lime=Image.new("RGB",(3*N,3*N))
atlas=Image.new('RGB',(3*N,3*N))
def noise(n):
    a=rng.normal(size=(n,n)).astype('f')
    return np.asarray(Image.fromarray(a).resize((N,N),Image.Resampling.BICUBIC))
def band(d,w=.028):
    return np.exp(-np.abs(d)/w)
def spot(x,y,a,b):
    return np.exp(-((x/a)**2+(y/b)**2))
def line(x,*values):
    return np.minimum.reduce([abs(x-v) for v in values])
def rect(x,y,a,b):
    d,e=abs(x)-a,abs(y)-b
    return np.hypot(np.maximum(d,0),np.maximum(e,0))+np.minimum(np.maximum(d,e),0)

# Matches the metre-space projections in build.gd. Leave a margin for mipmaps.
for tile,(x0,y0,w,h) in enumerate([(-2.4,-2.4,4.8,5.8),(-2.4,-.3,5.8,3.3),
    (-2.75,-2.75,5.5,6.5),(-2.5,-.3,5,4.6),(-2.5,-.3,5,4.6),
    (-.06,-.06,1.02,2.24),(-.04,.60,.65,1.80),(-.8,.55,1.6,2.65),(-1.6,0,3.2,.35)]):
    y,x=(np.indices((N,N),dtype='f')+.5)/N
    x,y=x0+w*x,y0+h*y
    fine=noise(728)
    cloud=noise(25)*.13+noise(116)*.12+fine*.08
    c=p=e=0.
    if tile==0:
        # Perimeter dirt and traffic, never a hard floor decal under furniture.
        c=band(abs(x)-2.073,.05)+band(line(y,-2.005,3.018),.05)
        c+=band(rect(x, y-3.035,.48,.03),.02)
        p=.53*spot(x+.12-.14*np.sin(2*y),y-.78,.50,2.32)+.58*spot(x+.01,y-2.8,.34,.36)
        p+=.54*spot(x+1.04,y+.16,.37,.49)+.35*spot(x-.08,y+1.56,.35,.23)
        # Scattered burnish following the chair legs and foot traffic.
        e=p*np.clip(.33+cloud,0,.8)
        for cx,cy in [(-1.08,-.21),(-.93,.14),(-1.16,.05),(.04,-1.42)]:
            t=x-cx
            track=band(y-cy+.20*t-.5*t*t,.004)*band(t,.083)
            e+=.74*track
            p+=.41*track
    if tile==1:
        c=band(line(y,.12,.88,.945,2.54),.032)+band(line(x,-2.05,.38,.58,3.05),.050)
        u=abs((x+2.30+.19)%.38-.19)
        c+=.66*band(rect(u,y-.46,.152,.355),.012)*(y<.9)
        p=.28*band(y-.94,.024)
    if tile==2:
        c=band(line(y,-2.05,-1.35,-.45,.48,1.48,2.45,3.05)-.065,.041)
        c+=band(line(abs(x),.09,.66,.75,1.99),.035)
    if tile in (3,4):
        c=.85*band(abs(x)-2.09,.05)+band(y-3.89+.58*abs(x),.051)
        if tile==3:
            c+=band(rect(x,y-1.08,.547,1.085),.043)+band(y-.95,.035)*(abs(x)>.54)
        else:
            r=np.hypot(abs(x)-.72,np.maximum(y-2.386,0))
            c+=band(r-.70,.036)*(y>.68)+band(y-.68,.033)*(abs(x)<1.48)
            c+=band(y-.94,.031)*(abs(x)>1.43)
    if tile==5:
        c=band(rect(x-.45,y-1.056,.446,1.03),.016)
        c+=band(rect(x-.45,y-.511,.34,.281),.017)
        for mid in (.27,.63):
            d=np.hypot(x-mid,np.maximum(y-1.813,0))-.158
            c+=band(np.maximum(d,.971-y),.014)
        c+=1.2*band(rect(x-.836,y-.942,.029,.13),.010)
        c+=.7*band(rect(x-.45,y-.12,.363,.058),.009)
        for mid in (.248,1.02,1.88):
            c+=band(rect(x-.029,y-mid,.024,.046),.009)
        p=.88*spot(x-.817,y-.991,.086,.117)+.36*spot(x-.45,y-.128,.25,.062)
        # Worn crescents from keys brushing the edge of the lock plate.
        arc=band(np.hypot(x-.836,y-.902)-.046,.0016)*spot(x-.796,y-.881,.015,.017)
        e=p*.46+.25*band(y-.058,.02)+.8*arc
        c+=.64*band(np.hypot(x-.836,y-.988)-.025,.003)
        c+=.46*band(line(y,.836,.926),.006)*spot(x-.45,y-.88,.32,.22)
    if tile==6:
        c=band(line(y,.742,1.174,1.961,2.276),.009)+band(line(x,.041,.529),.008)
        c+=band(rect(x-.55,y-1.342,.014,.068),.007)
        p=.91*spot(x-.546,y-1.34,.043,.099)
        e=.44*p
    if tile==7:
        r=np.hypot(x,np.maximum(y-2.386,0))
        c=band(line(r,.57,.61,.634,.686),.008)+band(line(y,.68,2.35,2.39),.014)
        c+=band(r-.294,.006)*(y>2.39)
        for mid in (.922,2.182):
            c+=band(rect(abs(x)-.594,y-mid,.018,.044),.007)
    if tile==8:
        c=band(line(y,.068,.236),.013)+band(line(abs(x),.10,1.35),.023)
        p=.83*band(y-.303,.028)*(.85+.15*np.sin(x*10))
        e=p*.27
        for a,r in [(-.94,.057),(-.72,.046)]:
            rim=band(np.hypot(x-a,y-.169)-r,.0025)*np.clip(.44+cloud*2,0,1)
            c+=rim*.67
    # Short broken hairline scratches restricted to rubbed surfaces.
    scratches=Image.new('L',(N,N))
    pen=ImageDraw.Draw(scratches)
    for _ in range(620):
        a,b=rng.integers(N,size=2)
        pen.line((a,b,a+rng.integers(-9,10),b+rng.integers(2,23)),int(rng.integers(65,242)))
    scar=np.asarray(scratches)/255.
    values=[c*(.73+cloud),p*(.89+cloud),e*(.54+cloud)+scar*p]
    atlas.paste(Image.fromarray(np.stack([np.clip(v+0*fine,0,1)*255 for v in values],2).astype('uint8')),((tile%3)*N,(tile//3)*N))
    if tile in (1,3,4):
        # Painted plaster only. Dirt sits on top of the dado and against the beams.
        # Separate from joinery since the same coordinates are shared with wood.
        cutter=np.clip(.53+.9*cloud+.24*fine,0,1)
        arris=np.clip(c,0,1)
        dado=np.exp(-np.maximum(y-.95,0)/.109)
        if tile==1:
            framing=band(line(x,-2.05,.48,3.05),.095)+band(y-2.53,.18)
        else:
            framing=band(abs(x)-2.09,.12)+band(y-3.93+.62*abs(x),.15)
        soil=(.31*arris+.23*framing+.15*dado)*(.42+cutter)
        chalk=np.clip((cutter-.61)*3,0,1)*np.clip(arris+.7*dado+.35*framing,0,1)
        rgb=np.stack((soil,.09*chalk,.19*chalk**2),2)
        lime.paste(Image.fromarray(np.clip(rgb*255,0,255).astype('uint8')),((tile%3)*N,(tile//3)*N))
lime.save(root/'Textures/Architecture/LimeMargins.png',compress_level=2)
atlas.save(root/'Textures/Architecture/JoineryMasks.png',compress_level=2)

