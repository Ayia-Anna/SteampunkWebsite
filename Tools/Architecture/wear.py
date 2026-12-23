from pathlib import Path
from PIL import Image
import numpy as np

root = Path("Arts/Scenes/L_MainRoom")
textures = root / "Textures/Architecture"
field = np.load("../SteampunkArt/SourceArt/Houdini/OakWear.npy")
grain = np.asarray(Image.open(textures/"Wood026Base.png").resize((512,512)).convert("L"),dtype=float)
rgb = np.clip((grain[:,:,None]-168)*.58 + [129,94,62],0,255)
mask = np.clip((.12+.82*field)*255,0,255)
Image.fromarray(np.dstack((rgb,mask)).astype("uint8")).save(textures/"WornOak.png")
# Contact and handling are independent of the tiled varnish break-up.
for name in ("Floor","Beam","Oak","Panel","Ceiling","Walnut","Brass","Copper","Plaster","Iron"):
    mat=root/"Materials/Architecture"/(name+".tres")
    s=mat.read_text()
    if "JoineryMasks.png" in s:continue
    wood=name in ("Floor","Beam","Oak","Panel","Ceiling","Walnut")
    refs='[ext_resource type="Texture2D" path="res://Arts/Scenes/L_MainRoom/Textures/Architecture/JoineryMasks.png" id="patina"]\n'
    settings='shader_parameter/patina_tex = ExtResource("patina")\n'
    if wood:
        if 'WornOak.png' not in s:
            refs+='[ext_resource type="Texture2D" path="res://Arts/Scenes/L_MainRoom/Textures/Architecture/WornOak.png" id="wear"]\n'
        settings+='shader_parameter/detail_main_tex = ExtResource("wear")\nshader_parameter/detail_material_tex = ExtResource("3")\nshader_parameter/detail_normal_intensity = 0.16\nshader_parameter/detail_roughness_intensity = 1.10\n'
    flags='"PATINA_ENABLE": "ON"'
    if wood:flags+=', "DETAIL_ENABLE": "ON", "DETAIL_MASK_TYPE": "VERTEX_A"'
    s=''.join(l for l in s.splitlines(True) if not l.startswith(('shader_feature_values','shader_parameter/detail_')))
    s=s.replace('[resource]',refs+'\n[resource]').replace('shader = ExtResource("1")','shader = ExtResource("1")\nshader_feature_values = {'+flags+'}\n'+settings.rstrip())
    mat.write_bytes(s.encode())
