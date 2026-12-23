from pathlib import Path
import shutil
from PIL import Image
root=Path('Arts/Scenes/L_MainRoom')
src=Path('../SteampunkArt/SourceArt/Furnishing')
dest=root/'Textures/Furnishing'
dest.mkdir(exist_ok=True)
def maps(key):
    pre='Architecture'
    if not (root/'Textures'/pre/(key+'Base.png')).exists():
        pre='Furnishing'
        for suffix in ['Base','Surface']:
            f=key+suffix+'.png'
            shutil.copyfile(src/f,dest/f)
            meta=dest/(f+'.import')
            if not meta.exists():
                meta.write_text('[remap]\nimporter="texture"\ntype="CompressedTexture2D"\n[params]\ncompress/mode=2\ncompress/high_quality=true\ncompress/normal_map=2\nmipmaps/generate=true\nprocess/fix_alpha_border=false\n')
    return f'res://{root.as_posix()}/Textures/{pre}/{key}'
bank={
'Walnut':('Wood039','56372b',1.1),'Sapele':('Wood039','482b20',1.09),'Oak':('Wood026','84654b',.97),
'Brass':('Metal007','d9b274',.93),'Bronze':('Metal007','ab7947',1.15),'Copper':('Metal035','b5765c',1.1),
'Iron':('Metal009','514a45',1.51),'Black':('Metal009','211e1c',1.8),
'Leather':('Leather006','542e21',.97),'Cordovan':('Leather006','733b2d',.91),'Indigo':('Leather006','374b4b',1.13),
'Paper':('Paper001','d3bc95',1.39),'Umber':('Paper001','796953',1.22),'Clay':('PaintedPlaster011','9d5639',.98),
'Stone':('PaintedPlaster011','887867',1.05),
'Stem':('Paper001','456427',1.15),
'Tea':('','613523',.19),'Ivory':('','eee1c6',.22),'Bulb':('','ffe6c0',.22),'Enamel':('Metal009','374e4e',1.15)}
# Leaf, Soil and Deckle are hand-authored materials with separate atlas and thickness inputs.
for name,(key,col,rough) in bank.items():
    if name=="Stem":continue  # shared position field with Leaf.tres
    color=', '.join(str(round(int(col[i:i+2],16)/(168 if key else 255),5)) for i in (0,2,4))
    s='[gd_resource type="ShaderMaterial" format=3]\n\n[ext_resource type="Shader" path="res://Arts/Shaders/Scene/scene.gdshader" id="1"]\n'
    if name=='Bulb':
        s+='\n[sub_resource type="Gradient" id="white"]\ncolors = PackedColorArray(1,1,1,1,1,1,1,1)\n\n[sub_resource type="GradientTexture1D" id="flat"]\ngradient = SubResource("white")\nwidth = 8\n'
    if key:
        path=maps(key)
        s+=f'[ext_resource type="Texture2D" path="{path}Base.png" id="2"]\n[ext_resource type="Texture2D" path="{path}Surface.png" id="3"]\n'
    s+='\n[resource]\nshader = ExtResource("1")\n'
    if name in ('Brass','Iron','Bronze','Enamel','Walnut','Paper'):s+='shader_feature_values = {"CULL_MODE":"ALL","DETAIL_ENABLE":"OFF"}\nshader_parameter/flip_back_normal = true\n'
    if key:s+='shader_parameter/main_tex = ExtResource("2")\nshader_parameter/material_tex = ExtResource("3")\n'
    s+=f'shader_parameter/color = Color({color}, 1)\nshader_parameter/vertex_tint = 1.0\nshader_parameter/normal_intensity = {0.27 if key.startswith("Wood") else .4}\nshader_parameter/roughness_intensity = {rough}\nshader_parameter/metallic_intensity = {1.0 if key.startswith("Metal") and name!="Enamel" else 0.0}\n'
    weights={'Brass': 1.0, 'Bronze': 1.0, 'Copper': 0.91, 'BoilerShell': 0.67, 'Iron': 0.78, 'Walnut': 0.78, 'Sapele': 0.74, 'Oak': 0.72, 'Leather': 0.5, 'Cordovan': 0.5, 'Indigo': 0.49, 'Ivory': 0.18}
    if name in weights:s+=f'shader_parameter/geometry_finish = {weights[name]}\n'
    if name=='Bulb':s+='shader_parameter/emission_tex = SubResource("flat")\nshader_parameter/emission_color = Color(1,0.72,0.35,1)\nshader_parameter/emission_intensity = 6200.0\n'
    (root/'Materials/Furnishing'/(name+'.tres')).write_text(s)
shutil.copyfile(root/'Materials/Architecture/Glazing.tres',root/'Materials/Furnishing/Glass.tres')


# Retain the broad limewash mottling beneath a restrained fine plaster grain.
for suffix,ratio in [('Base',.26),('Surface',.32)]:
    f=suffix+'.png'
    base=Image.open(root/'Textures/Architecture'/('PaintedPlaster011'+f))
    fine=Image.open(src/('PaintedPlaster017'+f)).convert(base.mode)
    fine=Image.merge(base.mode,[c.resize(base.size,Image.Resampling.LANCZOS) for c in fine.split()])
    Image.blend(base,fine,ratio).save(src/('Limewash'+f))
maps('Limewash')
wall=root/'Materials/Architecture/Plaster.tres'
wall.write_text(wall.read_text().replace('Architecture/PaintedPlaster011','Furnishing/Limewash'))

import runpy
runpy.run_path(str(Path(__file__).with_name("layers.py")))
runpy.run_path(str(Path(__file__).with_name("finishing.py")),run_name="__main__")
