"""Local finish atlas in millimetres; one pixel per 0.5 mm."""
from pathlib import Path
from PIL import Image
import numpy as np,re
folder=Path("Arts/Scenes/L_MainRoom")
path=folder/'Textures/Furnishing/ContactFinish.png'
sheet=np.zeros((2048,2048,4),'f')
sheet[:,:,3]=.5
rng=np.random.default_rng(204)
def patch(left,top,w,h,kind):
    y,x=np.indices((h,w),dtype='f')*.5
    def noise(dx,dy):
        grid=rng.normal(size=(max(2,int(h/dy)),max(2,int(w/dx)))).astype('f')
        return np.asarray(Image.fromarray(grid).resize((w,h),Image.Resampling.BICUBIC))
    fleck=noise(3,3)
    relief=noise(28,19)
    bloom=noise(164,99)
    grain=noise(23,2)
    r,g,b,H=sheet[top:top+h,left:left+w].transpose(2,0,1)
    if kind=='hide':
        x-=380;y-=8
        toe=np.exp(-((y-25)/22)**2)
        corner=np.exp(-((abs(x)-340)/43)**2)
        welt=np.exp(-((y-238)/6)**2)+np.exp(-((y-41)/3)**2)
        buff=np.exp(-((y-117)/34)**2-((abs(x)-101)/48)**2)
        pressure=np.exp(-((y-145)/29)**2-((abs(x)-245)/60)**2)
        rough=np.clip(.43+.38*relief+.24*fleck+.29*bloom,0,1)
        r[:]=.073+.052*bloom+.16*pressure+.21*welt
        g[:]=.15+.37*buff+.12*corner+.08*bloom
        b[:]=(.16*toe+.43*corner+.21*buff+.28*welt+.11)*rough
        H[:]+=.02*relief-.052*welt+.009*fleck
        for i in range(42):
            dx=x-rng.choice([-1,1])*rng.uniform(67,361)
            dy=y-rng.uniform(18,254)
            s=np.exp(-((dy+rng.uniform(-1,1)*dx+.25*relief)/.43)**2-(dx/rng.uniform(1,9))**2)
            b[:]+=.57*s;H[:]-=.13*s
    else:
        if kind=='bracket':
            x-=10;y-=10
            lip=21+209*(1-np.sqrt(np.maximum(0,1-(y/161)**2)))
            edge=np.exp(-abs(x-lip)/3)
            peg=np.hypot(x-10.5,y-15)
            r[:]+=.75*np.exp(-((peg-3.2)/.58)**2)+.33*(peg<3.2)
            H[:]-=.24*np.exp(-((peg-3.2)/.65)**2)
            r[:]+=.23*np.exp(-x/14)
        else:
            x-=420;y=(y-4)*1.10
            edge=np.exp(-abs(y-266)/5)+.53*np.exp(-abs(abs(x)-407)/10)
            r[:]+=.32*np.exp(-y/20)
        b[:]=np.clip(.32+.39*relief+.32*grain+.24*bloom,0,1)*(.07+.76*edge)
        g[:]=.13+.35*edge+.14*bloom
        r[:]+=.06+.085*bloom+.04*grain
        H[:]+=.014*grain-.065*b
    sheet[top:top+h,left:left+w]=np.clip(sheet[top:top+h,left:left+w],0,1)
patch(0,0,1520,592,'hide')
for i in range(2):patch(0,604+524*i,1680,516,'board')
for i in range(4):patch(512*i,1656,500,392,'bracket')
Image.fromarray(np.uint8(sheet*255)).save(path)
imp=Path(str(path)+'.import')
if not imp.exists():imp.write_text('[remap]\nimporter="texture"\ntype="CompressedTexture2D"\n[params]\ncompress/mode=2\ncompress/high_quality=true\ncompress/normal_map=2\nmipmaps/generate=true\nprocess/fix_alpha_border=false\n')
for src,name in [('Leather','TravelHide'),('Walnut','ShelfStock')]:
    mats=folder/'Materials/Furnishing'
    body=(mats/(src+'.tres')).read_text()
    body=re.sub(r' uid="[^"]+"','',body,count=1)
    body=re.sub(r' uid="[^"]+" path="[^"]+/JoinFinish.png"', ' path="res://Arts/Scenes/L_MainRoom/Textures/Furnishing/ContactFinish.png"',body)
    body=body.replace('shader_parameter/ageing_mode = 3','')
    (mats/(name+'.tres')).write_text(body.strip()+'\nshader_parameter/ageing_mode = '+('5' if name=='ShelfStock' else '4')+'\n')

