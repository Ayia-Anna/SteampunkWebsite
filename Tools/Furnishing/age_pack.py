"""Build the oriented plaster atlas and the floor finish over the Houdini bake."""
from pathlib import Path
from runpy import run_path
root=Path('Arts/Scenes/L_MainRoom/Textures/Architecture')
# The old SOP wall atlas baked window dirt onto the door gable. Rebuild from
# the four oriented fields; leave the source hip available for earlier scenes.
for key,script in [('Calcimine','lime_fields.py'),('Walk','walk_age.py')]:
    run_path(str(Path(__file__).with_name(script)))
    target=root/(key+'.png')
    meta=target.with_suffix('.png.import')
    if not meta.exists():
        meta.write_text('[remap]\nimporter="texture"\ntype="CompressedTexture2D"\n[params]\ncompress/mode=2\ncompress/high_quality=true\ncompress/normal_map=2\nmipmaps/generate=true\nprocess/fix_alpha_border=false\n')

