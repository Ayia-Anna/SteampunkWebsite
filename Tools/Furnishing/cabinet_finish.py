"""Per-leaf rubbed shellac mask and oxidised pipe alloys."""
import re,numpy as np
from pathlib import Path
from PIL import Image
base=Path('Arts/Scenes/L_MainRoom')
tex=base/'Textures/Furnishing/LancetFinish.png'
mats=base/'Materials/Furnishing'
rng=np.random.default_rng(3258)
h,w=2048,1024
y,x=np.indices((h,w),dtype='f')
x=((x+.5)/w-.25)
sg=np.where(x>.25,-1.,1.).astype('f')
x=(x-(sg<0)*.5)/1.19
y=((y+.5)/h-.5)/.635
def noise(a,b):
    return np.asarray(Image.fromarray(rng.normal(size=(b,a)).astype('f')).resize((w,h),Image.Resampling.BICUBIC))
f=noise(380,27);soft=noise(21,8);tooth=noise(730,590)
edge=np.minimum(.191-abs(x),.7535-abs(y))
line=np.minimum(.144-abs(x),np.minimum(.692+y,(.698-y-.71*abs(x))*.815))
frame=np.exp(-abs(line)/.009)
touch=np.exp(-((x-sg*.164)/.033)**2-((y+.08)/.119)**2)
foot=np.exp(-abs(y+.74)/.064)
pit=np.zeros_like(x)
for i in range(24):
    u=rng.uniform(-.18,.18);v=rng.uniform(-.74,.74)
    pit+=np.exp(-((x-u+.0006*f)/.0009)**2-((y-v)/rng.uniform(.004,.035))**2)*(sg==rng.choice([-1,1]))
bare=np.clip(.48+f*.23+soft*.26+tooth*.115,0,1)
r=.13+.043*soft+.045*f+.27*frame+.22*foot+.48*pit
g=.16+.1*soft+.06*f+.54*touch+.12*frame
b=(np.exp(-abs(edge)/.004)*.67+.36*frame+.33*touch+.11*foot)*bare
height=.5+.021*f-.23*pit-.061*frame-.11*b
Image.fromarray(np.uint8(np.clip(np.stack((r,g,b,height),2),0,1)*255)).save(tex)
imp=Path(str(tex)+'.import')
if not imp.exists():imp.write_text('[remap]\nimporter="texture"\ntype="CompressedTexture2D"\n[params]\ncompress/mode=2\ncompress/high_quality=true\ncompress/normal_map=2\nmipmaps/generate=true\nprocess/fix_alpha_border=false\n')
def read(name):
    return re.sub(' uid="[^"]+"','',(mats/(name+'.tres')).read_text())
def save(name,body,**kwargs):
    for k,v in kwargs.items():
        body=re.sub('shader_parameter/'+k+' = .*','shader_parameter/'+k+' = '+str(v),body)
    (mats/(name+'.tres')).write_text(body.replace('Color(.','Color(0.').replace(',.',',0.'))
body=read('ShelfStock').replace('ContactFinish.png','LancetFinish.png').replace('Shellac','Joinery').replace('ageing_mode = 5','ageing_mode = 4')
save('Armoire',body,roughness_intensity=1.06,normal_intensity=.32,color='Color(.523,.332,.254,1)')
h,w=1024,2048
fog=noise(56,32)
scale=noise(309,140)
scuff=noise(955,690)
spots=np.clip(.48*fog+.36*scale+.19*scuff-.33,0,1)
ox=.13+.08*scale+.09*scuff+.54*spots
buff=.19-.21*fog+.13*scuff
patina=tex.with_name('PipeOxide.png')
Image.fromarray(np.uint8(np.clip(np.stack([ox,buff,.065*spots,np.full_like(ox,.5)],2),0,1)*255)).save(patina)
settings=Path(str(patina)+'.import')
if not settings.exists():settings.write_text('[remap]\nimporter="texture"\ntype="CompressedTexture2D"\n[params]\ncompress/mode=2\ncompress/high_quality=true\ncompress/normal_map=2\nmipmaps/generate=true\n')
save('WardrobeFrame',read('Sapele').replace('Shellac','Joinery'),normal_intensity=.32)
for name,src,col,rough in [('AgedPipe','Copper','.853,.598,.486',1.18),('Gunmetal','Copper','.425,.442,.447',1.24),('Union','Bronze','.74,.534,.338',1.13)]:
    alloy=read(src).replace('[resource]','[ext_resource type="Texture2D" path="res://Arts/Scenes/L_MainRoom/Textures/Furnishing/PipeOxide.png" id="oxide"]\n\n[resource]')
    if 'shader_feature_values' in alloy:
        alloy=alloy.replace('shader_feature_values = {','shader_feature_values = {\n"PATINA_ENABLE": "ON",')
    else:alloy+='\nshader_feature_values = {"PATINA_ENABLE": "ON"}\n'
    alloy+='shader_parameter/patina_tex = ExtResource("oxide")\nshader_parameter/ageing_mode = 6\nshader_parameter/patina_strength = 1.0\n'
    save(name,alloy,geometry_finish=1.18,normal_intensity=.76,roughness_intensity=rough,color='Color('+col+',1)')

