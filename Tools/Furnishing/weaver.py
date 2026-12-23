"""Draft the two wool patterns in loom coordinates. One design unit = 1 mm."""
import numpy as np
from PIL import Image,ImageDraw,ImageFilter
from pathlib import Path
from math import sin,cos,pi
root=Path("Arts/Scenes/L_MainRoom/Textures/Wool")
root.mkdir(exist_ok=True)
def weave(name,w,h,small=False):
    rng=np.random.default_rng(184)
    ochre='#bf9964';bone='#dfcaa4';madder='#884e40';blue='#435558';moss='#797d5c';ink='#493b38'
    ground='#344c4b' if small else '#b99f81'
    K=3 if small else 2
    im=Image.new('RGB',(w*K,h*K),ground)
    pen=ImageDraw.Draw(im)
    def path(q,color,b=1,fill=False):
        xy=[(int((w*.5+x)*K),int((h*.5+y)*K)) for x,y in q]
        if fill:pen.polygon(xy,fill=color)
        else:pen.line(xy,fill=color,width=max(1,round(b*K)),joint='curve')
    def arc(x,y,r,t):return x+r*cos(t),y+r*sin(t)
    def disk(x,y,r,c):path([arc(x,y,r,t*pi/20) for t in range(40)],c,fill=True)
    def petal(x,y,t,l,d,c,bend=0):
        q=[]
        for side in [1,-1]:
            for s in np.linspace(0,1,20)[::side]:
                q.append(arc(*arc(x,y,l*s,t),sin(pi*s)**.8*(side*d+bend*s),t+pi/2))
        path(q,c,fill=True)
    def flower(x,y,r,n,c1,c2):
        for i in range(n):
            t=i*2*pi/n
            petal(x,y,t,r,1.6*r/n,c1)
            petal(x,y,t,.77*r,.83*r/n,c2)
        for f,c in [(.32,ink),(.28,ochre),(.19,madder),(.09,bone)]:disk(x,y,r*f,c)
    def frame(inset,b,c):
        X=w/2-inset;Y=h/2-inset
        points=[]
        for i in range(4):
            a=i*pi/2
            points+= [arc(np.sign(cos(a+.5))*(X-14),np.sign(sin(a+.5))*(Y-14),14,t) for t in np.linspace(a,a+pi/2,15)]
        path(points+[points[0]],c,b)
    if small:
        border=38
        for inset,b,c in [(4,8,ink),(10,5,ochre),(16,4,madder),(border,1.16*border,ink),(border,border,blue if not small else madder),(border*.51,4,ochre),(border*1.47,4,ochre),(border*1.65,3,madder if not small else ochre),(border*1.73,2,ink)]:
            frame(inset,b,c)
        for sign in [-1,1]:
            for vert in [True,False]:
                span=(h if vert else w)*.5-border
                u=(w if vert else h)*.5-border
                def at(q,d=0):return (sign*(u+d),q) if vert else (q,sign*(u+d))
                N=round(span*2/border/1.58)
                step=span*2/N
                path([at(q,border*.17*sin((q+span)*pi/step)) for q in np.linspace(-span,span,N*20)],ochre,border*.045)
                for i in range(N):
                    x=-span+i*step
                    angle=pi/2 if vert else 0
                    for s in [-1,1]:
                        petal(*at(x+.5*step),angle+s*.56,.32*step,border*.067,bone if s>0 else moss)
                    flower(*at(x),border*.30,6,bone if i%2 else ochre,ink if small else madder)
        for x,y in [(0,0)]:
            R=132 if small else 190
            for i,c in enumerate([ink,ochre,madder,bone,blue]):
                path([arc(x,y,R*(1-.042*i)*(.87+.1*cos(8*t)+.03*cos(16*t)),t) for t in np.linspace(0,2*pi,241)],c,fill=True)
            flower(x,y,R*.74,8,ochre,madder)
            flower(x,y,R*.51,8,bone,blue)
            for s in [-1,1]:
                L=270 if small else 325
                for j in [-1,1]:
                    q=[(s*(R*.65+L*t),y+j*(.18*R+.58*R*sin(t*pi)-.15*R*t)) for t in np.linspace(0,1,90)]
                    path(q,ochre if small else ink,4)
                    for i in range(9,79,11):
                        t=np.arctan2(q[i+1][1]-q[i][1],q[i+1][0]-q[i][0])
                        petal(*q[i],t+j*s*.84,R*.34,R*.063,ochre if small else moss,10)
                        petal(*q[i],t-j*s*.74,R*.24,R*.05,ochre if small else blue,-8)
                    flower(*q[55],R*.155,6,bone,madder)
                flower(s*(R*.65+L),y,R*.19,6,ochre,madder)
    else:
        # Orthographically project the original pattern, accounting for the
        # non-uniform object scale and the individual rotations of all rays.
        import json
        data=json.loads(Path('../SteampunkArt/SourceArt/Furnishing/survey.json').read_text())
        parts=[(k,v) for k,v in data.items() if '/HearthRug/' in k and 'Fringe' not in k]
        assert len(parts)==68
        for key,v in sorted(parts,key=lambda kv:kv[1][5][10]):
            col='#'+v[1][1][:6]
            if key.endswith('Ground'):
                pen.rectangle((0,0,w*K,h*K),fill=col)
                continue
            M=np.array(v[5]).reshape(4,3)
            quad=np.array([[-1,0,-1],[1,0,-1],[1,0,1],[-1,0,1]])*.5*v[3]
            uv=((quad@M[:3]+M[3])[:,[0,2]]-[.39,.37])/[1.18*.96,1.68*1.05]
            path(uv*[w,h],col,fill=True)
    W,H=(1536,768) if small else (1536,2304)
    arr=np.asarray(im.resize((W,H),Image.Resampling.LANCZOS),dtype=np.float32)
    Y,X=np.mgrid[:H,:W].astype('f')
    def noise(k):
        return np.asarray(Image.fromarray(rng.normal(size=(H//k,W//k)).astype('f')).resize((W,H),Image.Resampling.BICUBIC))
    nap=noise(1); dye=noise(54); twist=np.sin((X+.18*np.sin(Y*1.5))*2.54)*np.cos(Y*1.46)
    wear=np.clip(.54+.24*noise(104)-.92*(X/W-.48)**2-.63*(Y/H-.48)**2,0,1)
    if small:arr+=(np.array([188,161,123])-arr)*(.20*wear[:,:,None])
    arr*=1+(.048*nap+.035*dye+.034*twist+.018*noise(3)+.016*noise(2)[:,0:1])[:,:,None]
    Image.fromarray(arr.clip(0,255).astype('uint8')).save(root/(name+'.png'))
    dy,dx=np.gradient(twist*.48+nap*.33+noise(4)*.25)
    pack=np.stack([127-40*dx,127+40*dy,234-19*wear+7*nap],2)
    Image.fromarray(pack.clip(0,255).astype('uint8')).save(root/(name+'Fiber.png'))
weave('Hearth',1132,1764)
weave('Entry',918,486,True)

