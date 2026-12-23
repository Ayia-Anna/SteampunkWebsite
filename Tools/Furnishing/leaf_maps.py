from pathlib import Path
from PIL import Image
import numpy as np
root=Path('Arts/Scenes/L_MainRoom')
D=root/'Textures/Furnishing'
lib=Path('../SteampunkArt/PBR_Textures')
src=lib/'megascans/plants/fern_we2fbabp2'
base=Image.new('RGBA',(1536,2048))
thickness=Image.new("RGB",base.size)
packed=Image.new('RGBA',base.size)
for i,(folder,rect) in enumerate([(src,(141,11,197,163)),(lib/'14_plants_atlas/ambientCG_LeafSet017',(8,1,93,78)),(lib/'14_plants_atlas/ambientCG_LeafSet003',(91,276,209,524)),(src,(196,40,253,242))]):
    def read(channel):
        im=Image.open(next(folder.glob('*_'+channel+'.jpg')))
        n=[270,232,540,270][i]
        return im.crop(tuple(round(x*im.width/n) for x in rect)).resize((768,1024),Image.Resampling.LANCZOS)
    fern=folder==src
    leaf=read('BaseColor' if fern else 'Color').convert('RGB')
    rgb=np.float32(leaf)
    mask=read('Opacity').convert('L')
    green=rgb[:,:,1][np.array(mask)>150].mean()
    rgb*=[147,106,112,147][i]/green
    rgb=.84*rgb+.16*rgb.mean(axis=2,keepdims=True)
    if i==1:rgb*=np.array([.925,1,1.12])
    if i==2:rgb*=np.array([.92,1,.85])
    albedo=Image.fromarray(np.uint8(np.clip(rgb,0,255)))
    albedo.putalpha(mask)
    xy=read('Normal' if fern else 'NormalGL').split()
    rough=np.float32(read('Roughness').convert('L'))
    rough=np.clip(rough-rough.mean()+[167,182,167,167][i],125,222)
    surface=Image.merge('RGBA',(xy[0],xy[1].point(lambda y:255-y) if fern else xy[1],Image.fromarray(rough.astype('uint8')),Image.new('L',leaf.size)))
    lum=np.float32(read('Translucency' if fern else 'Color').convert('L'))
    y,x=np.indices(lum.shape)
    optical=[.56,.34,.91,.57][i]*(.67+.35*(1-y/1024))*(1-.39*np.exp(-abs(x-384)/10))
    trans=np.clip(optical*(lum/np.maximum(lum[np.array(mask)>150].mean(),1))**.58,0,1)
    aux=Image.merge('RGB',(Image.new('L',leaf.size,128),Image.new('L',leaf.size,255),Image.fromarray(np.uint8(255*(1-trans)))))
    pt=(768*(i%2),1024*(i//2))
    thickness.paste(aux,pt)
    base.paste(albedo,pt);packed.paste(surface,pt)
src=lib/'megascans/plants/soil_and_fern_olsgf0'
def dirt(key):
    return Image.open(next(src.glob('*_'+key+'.jpg'))).resize((1024,1024),Image.Resampling.LANCZOS)
soil=dirt('BaseColor').convert('RGB')
normal=dirt('Normal').split()
loam=Image.merge('RGBA',(normal[0],normal[1].point(lambda v:255-v),dirt('Roughness').convert('L').point(lambda v:max(212,v)),Image.new('L',soil.size)))
for im,key in [(soil,'LoamBase'),(loam,'LoamSurface'),(thickness,'HerbThickness'),(base,'HerbBase'),(packed,'HerbSurface')]:
    f=D/(key+'.png')
    im.save(f)
    meta=Path(str(f)+'.import')
    if not meta.exists():meta.write_text('[remap]\nimporter="texture"\ntype="CompressedTexture2D"\n[params]\ncompress/mode=2\ncompress/high_quality=true\ncompress/normal_map=2\nmipmaps/generate=true\nprocess/fix_alpha_border=false\n')

