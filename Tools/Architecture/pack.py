"""Run from project root. Source maps are CC0, https://ambientcg.com/a/<asset>."""
from pathlib import Path
from PIL import Image, ImageOps
import numpy as np
root=Path("Arts/Scenes/L_MainRoom")
lib=Path("../SteampunkArt/PBR_Textures")
for asset,contrast,rough,variants in [
 ("Wood006",1.22,125,{"Floor":"60443a"}),
 ("Wood026",1.35,155,{"Beam":"403127","Ceiling":"594537"}),
 ("Wood009",1.55,135,{"Walnut":"56372b","Panel":"482c20","Oak":"958969"}),
 ("PaintedPlaster011",.48,202,{"Plaster":"56706e"}),
 ("Metal007",.65,86,{"Brass":"d5b174","Copper":"a16856","Iron":"544b43","China":"ebdfc5"})]:
    folder=next(lib.glob("*/ambientCG_"+asset))
    def read(channel):
        im=Image.open(next(folder.glob("*_"+channel+".jpg"))).convert("RGB")
        if asset=="Wood026": im=im.transpose(Image.Transpose.ROTATE_90)
        return im
    def centered(im,mean,gain):
        a=np.asarray(im,dtype=np.float32)
        return Image.fromarray(np.clip((a-a.mean())*gain+mean,0,255).astype('uint8'))
    base=centered(ImageOps.grayscale(read("Color")),168,contrast)
    normal=read("NormalGL")
    if asset=="Wood026":
        # Rotate the tangent vector together with the image (OpenGL +Y).
        x,y,z=normal.split()
        normal=Image.merge("RGB",(ImageOps.invert(y),x,z))
    r=centered(ImageOps.grayscale(read("Roughness")),rough,1.24 if asset!="Metal007" else 1.05)
    metal=read("Metalness").getchannel(0) if asset=="Metal007" else Image.new("L",r.size)
    packed=Image.merge("RGBA",(*normal.split()[:2],r,metal))
    for name,img in [("Base",base.convert("RGB")),("Surface",packed)]:
        img.save(root/"Textures/Architecture"/(asset+name+".png"),compress_level=2)
    for name,col in variants.items():
        tint=", ".join(str(round(int(col[i:i+2],16)/168,5)) for i in (0,2,4))
        strength={"PaintedPlaster011":.17,"Wood009":.27,"Wood006":.39}.get(asset,.48)
        if name=="China": continue  # Solid glazed porcelain uses no metal texture.
        (root/"Materials/Architecture"/(name+".tres")).write_text(f'''[gd_resource type="ShaderMaterial" format=3]

[ext_resource type="Shader" path="res://Arts/Shaders/Scene/scene.gdshader" id="1"]
[ext_resource type="Texture2D" path="res://{root.as_posix()}/Textures/Architecture/{asset}Base.png" id="2"]
[ext_resource type="Texture2D" path="res://{root.as_posix()}/Textures/Architecture/{asset}Surface.png" id="3"]

[resource]
shader = ExtResource("1")
shader_parameter/main_tex = ExtResource("2")
shader_parameter/material_tex = ExtResource("3")
shader_parameter/color = Color({tint}, 1)
shader_parameter/vertex_tint = {1.0 if name in ("Floor","Ceiling") else 0.0}
shader_parameter/normal_intensity = {strength}
shader_parameter/roughness_intensity = {dict(Iron=1.65,Brass=.87,Beam=1.06,Ceiling=1.06,Floor=1.07,Panel=1.07,Walnut=1.07,Oak=1.07,Plaster=1.045).get(name,1.0)}
shader_parameter/metallic_intensity = {1.0 if name in ("Brass","Copper","Iron") else 0.0}
''')

import runpy
for script in ("patina.py","wear.py"):
    runpy.run_path(str(Path(__file__).with_name(script)))
