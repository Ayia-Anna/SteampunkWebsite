from pathlib import Path
import numpy as np, json
from PIL import Image
D=Path('../SteampunkArt/SourceArt/Furnishing')
a=json.loads((D/'survey.json').read_text())
rng=np.random.default_rng(42)
H,W=768,1536
y,u=np.mgrid[0:H,0:W]
y=.27+.86*y/H
u=u/W
def noise(w,h):
    return np.asarray(Image.fromarray(rng.standard_normal((h,w)).astype('f')).resize((W,H),Image.Resampling.BICUBIC))
def clip(x):return np.clip(x,0,1)
broad=noise(14,9)
mid=noise(86,48)
fine=noise(495,316)
streak=noise(310,8)
gap=np.zeros_like(y)
trails=gap.copy()
for p,v in a.items():
    if '/Boiler/' not in p:continue
    x,h,z=v[4][-3:]
    if '/Seam' in p:
        gap+=np.exp(-abs(y-h)/.014)
    if '/Rivet' in p or '/Stud' in p:
        c=.5+np.arctan2(x,z)/(2*np.pi)
        dx=(u-c+.5)%1-.5
        dx*=1.51
        dy=y-h
        gap+=np.exp(-(dx**2+dy**2)/.00019)
        if rng.random()<.32:
            trails+=np.exp(-abs(dx+.0008*mid)/.005+np.minimum(dy,0)/.056)*(dy<0)
oxide=clip((gap*.97+trails*.69+.05+.026*broad+.028*mid+.018*fine+.018*streak)*(.85+.14*mid+.09*fine))
polish=clip(np.exp(-((y-.78)/.15)**2-((u-.47)/.122)**2)*(.74+.13*noise(8,332)+.08*mid))
def save(name,channels):
    im=np.broadcast_arrays(*channels)
    Image.fromarray(np.uint8(clip(np.stack(im,-1))*255)).save(D/(name+'.png'))
save('Scale',[.285+.024*mid,.197+.014*broad,.139+.018*mid,oxide*.7])
save('Pits',[.5+.038*fine,.5+.04*noise(542,310),.72+.05*mid,.19])
save('Wear',[clip(.43*gap),polish,clip(.32*trails)])

# Per-object finish masks, addressed by CUSTOM0.xy.
H=W=768
atlas=Image.new('RGB',(2*W,2*H))
y,x=(np.indices((H,W),dtype='f')/W-.035)/.93
def band(t,w):return np.exp(-abs(t)/w)
def spot(cx,cy,w,h):return np.exp(-((x-cx)/w)**2-((y-cy)/h)**2)
for i in range(4):
    clouds=noise(12,9)*.14+noise(79,67)*.12+noise(431,512)*.08
    edge=np.minimum.reduce([x,y,1-x,1-y])
    contact=.08+.16*clouds
    wipe=.045+noise(18,96)*.022
    wear=band(edge,.028)*clip(.11+clouds)
    if i==1:
        work=spot(.88,.59,.28,.23)
        wipe+=work*(.64+.075*noise(14,214))
        wear+=band(1-x,.014)*work*clip(.47+clouds)
        for cx,cy,slope in [(.84,.52,.18),(.82,.525,.16),(.76,.69,-.29),(.94,.38,.47)]:
            nick=band(y-cy-slope*(x-cx),.0013)*band(x-cx,.041)
            wear+=nick*clip(.66+clouds)
        wipe+=band(1-x,.036)*clip(.36+clouds)*spot(.98,.52,.14,.42)
        contact+=.32*band(x,.054)+.17*spot(.16,.57,.13,.42)
    if i==2:
        contact+=.38*band(edge-.071,.026)+.21*spot(.5,.5,.09,.17)
        wipe+=.56*spot(.5,.52,.29,.27)
    if i==3:
        # Distance to the actual shoulder and sloping edges of the door.
        dx=abs(x-.5)*.382;dy=(y-.5)*1.507
        dist=np.minimum(np.minimum(.131-dx,dy+.679),(.682-dy-.087/.131*dx)/1.20)
        contact+=.58*band(dist+.014,.005)+.5*band(dist-.023,.006)
        wipe+=.55*spot(.932,.448,.066,.086)
    dirt=clip(contact*(1+clouds)*(1-wipe*.7))
    atlas.paste(Image.fromarray(np.uint8(clip(np.stack((dirt,wipe,wear),-1))*255)),(i%2*W,i//2*H))
atlas.save(D/'JoinFinish.png')
from pathlib import Path
import shutil,re
D=Path('../SteampunkArt/SourceArt/Furnishing')
root=Path('Arts/Scenes/L_MainRoom')
mats=root/'Materials/Furnishing'
for key in ['Scale','Wear','Pits','JoinFinish']:
    tex=root/'Textures/Furnishing'/(key+'.png')
    shutil.copyfile(D/tex.name,tex)
    meta=Path(str(tex)+'.import')
    if not meta.exists():
        meta.write_text('[remap]\nimporter="texture"\ntype="CompressedTexture2D"\n[params]\ncompress/mode=2\ncompress/high_quality=true\ncompress/normal_map=2\nmipmaps/generate=true\nprocess/fix_alpha_border=false\n')
for name in ['Walnut','Sapele','Oak','Leather','Cordovan','Indigo','BoilerShell']:
    drum=name=='BoilerShell'
    wood=name in ['Walnut','Sapele','Oak']
    f=mats/(name+'.tres')
    s=((mats/'Copper.tres') if drum else f).read_text()
    if 'JoinFinish.png' in s:continue
    flags={'PATINA_ENABLE':'ON'}
    if name=='Walnut':flags['CULL_MODE']='ALL'
    maps={'patina_tex':'Furnishing/Wear' if drum else 'Furnishing/JoinFinish'}
    if wood or drum:
        flags.update(DETAIL_ENABLE='ON',DETAIL_MASK_TYPE='VERTEX_A',DETAIL_UV_CHANNEL='UV3' if drum else 'UV1')
        maps['detail_main_tex']='Furnishing/Scale' if drum else 'Architecture/WornOak'
        if drum:s=re.sub(r"geometry_finish = [0-9.]+","geometry_finish = 0.67",s)
        if drum:maps['detail_material_tex']='Furnishing/Pits'
        else:s+='shader_parameter/detail_material_tex = ExtResource("3")\nshader_parameter/detail_roughness_intensity = 1.2\n'
        s+='shader_parameter/detail_normal_intensity = 0.15\n'
    import json
    s=re.sub('shader_feature_values = .*\n','',s)
    s=s.replace('shader = ExtResource("1")','shader = ExtResource("1")\nshader_feature_values = '+json.dumps(flags))
    for key,value in maps.items():
        s=s.replace('[resource]',f'[ext_resource type="Texture2D" path="res://Arts/Scenes/L_MainRoom/Textures/{value}.png" id="{key}"]\n[resource]')
        s+=f'shader_parameter/{key} = ExtResource("{key}")\n'
    f.write_text(s)
