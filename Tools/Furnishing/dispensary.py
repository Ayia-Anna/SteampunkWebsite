from pathlib import Path
import re,numpy as np
from PIL import Image
root=Path('Arts/Scenes/L_MainRoom')
folder=root/'Materials/Furnishing'
# Glass and liquid materials are authored in Godot. Keep them intact when baking textures.
r=np.random.default_rng(44)
def field(n):
 return np.asarray(Image.fromarray(r.normal(size=(n,n)).astype('f')).resize((512,512),3))
a=np.dstack([field(9)+field(35)*.6+field(123)*.45,field(18)+field(80)*.6,field(221)+field(512)])
Image.fromarray(np.clip(127+a*48,0,255).astype('uint8')).save(root/'Textures/Furnishing/MossTips.png')
body='''[gd_resource type="ShaderMaterial" format=3]
[ext_resource type="Shader" path="res://Arts/Shaders/Scene/bryophyte.gdshader" id="s"]
[ext_resource type="Texture2D" path="res://Arts/Scenes/L_MainRoom/Textures/Furnishing/MossTips.png" id="f"]
'''
for i in [3,2,1,0]:
 body+='\n'+(f'[sub_resource type="ShaderMaterial" id="m{i}"]' if i else '[resource]')+'\n'
 if i!=3:body+=f'next_pass = SubResource("m{i+1}")\n'
 body+=f'shader = ExtResource("s")\nshader_parameter/shell = {i}.0\nshader_parameter/fibres = ExtResource("f")\n'
(folder/'VelvetMoss.tres').write_text(body)
for name in ['TeaWalnutClean','TeaSapeleClean','HearthWool']:
 s=(folder/(name+'.tres')).read_text()
 s=re.sub(' uid="[^"]+"','',s,count=1) if name=='HearthWool' else s
 if name=='HearthWool':s=s.replace('parameter/color = Color(1, 1, 1, 1)','parameter/color = Color(1.045, 1.061, 1.084, 1)')
 else:s=re.sub('parameter/roughness_intensity = ([0-9.]+)',lambda m:'parameter/roughness_intensity = '+str(round(float(m[1])+.065,3)),s)
 (folder/(name+'Soft.tres')).write_text(s)
from PIL import Image,ImageDraw,ImageFont
sheet=Image.new('RGB',(512,1200),'#c6aa7e')
for i,word in enumerate(['LAVANDULA','MELISSA','ROSA','GENTIANA','MENTHA','SALVIA']):
 im=Image.new('RGB',(512,200),['#cdb78f','#c6ad82','#d3be9b'][i%3])
 d=ImageDraw.Draw(im);ink=['#532718','#2b3528','#492d22'][i%3]
 for k in [16,24]:d.rounded_rectangle((k,k,512-k,200-k),25,outline=ink,width=4 if k==16 else 2)
 for y,s,size in [(52,'BOTANICAL   •   SERIES',19),(100,word,49),(148,'No.   '+str(14+7*i)+'    —    LONDON',20)]:
  d.text((256,y),s,font=ImageFont.truetype('C:/Windows/Fonts/georgiab.ttf',size),anchor='mm',fill=ink)
 for x in [55,457]:d.polygon([(x-10,100),(x,88),(x+10,100),(x,112)],fill=ink)
 sheet.paste(im,(0,i*200))
sheet.save(root/'Textures/Furnishing/Dispensary.png')
(folder/'Dispensary.tres').write_text('''[gd_resource type="StandardMaterial3D" format=3]
[ext_resource type="Texture2D" path="res://Arts/Scenes/L_MainRoom/Textures/Furnishing/Dispensary.png" id="1"]
[resource]
albedo_texture = ExtResource("1")
roughness = 0.86
texture_filter = 5
''')

