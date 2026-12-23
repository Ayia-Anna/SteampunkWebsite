from pathlib import Path
from PIL import Image,ImageOps
import numpy as np
lib=Path('../SteampunkArt/PBR_Textures')
src=Path('../SteampunkArt/SourceArt/Furnishing')
for key in ['Wood012','Wood039','PaintedPlaster003','PaintedPlaster017','Metal035','Metal043A','Metal009','Leather006','Leather014','Paper001','Paper003','Metal008','Wood018','Wood028']:
    root=next(lib.glob('*/ambientCG_'+key))
    def read(n):
        return Image.open(next(root.glob('*_'+n+'.jpg'))).convert('RGB').resize((1024,1024),Image.Resampling.LANCZOS)
    def center(im,mean,dev):
        a=np.asarray(im.convert('L'),'f')
        return Image.fromarray(np.clip(mean+(a-a.mean())*dev/max(3,a.std()),0,255).astype('uint8'))
    try:
        x,y,z=read('NormalGL').split()
        base=read('Color')
        if key.startswith('Wood'):
            a=np.asarray(base.convert('L'),'f')
            if np.diff(a,axis=0).std()>np.diff(a,axis=1).std():
                x,y=ImageOps.invert(y.rotate(90)),x.rotate(90)
                base=base.rotate(90)
                rough=read('Roughness').rotate(90)
            else:rough=read('Roughness')
        else:rough=read('Roughness')
        metal=key.startswith('Metal')
        surface=Image.merge('RGBA',(x,y,center(rough,93 if metal else 205 if 'Plaster' in key else 151,18),Image.new('L',x.size,255 if metal else 0)))
        center(base,168,14 if 'Wood' in key else 10).convert('RGB').save(src/(key+'Base.png'))
        surface.save(src/(key+'Surface.png'))
    except StopIteration: print('Missing map',key)

