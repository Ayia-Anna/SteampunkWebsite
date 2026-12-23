from pathlib import Path
import numpy as np
from PIL import Image
root=Path('Arts/Scenes/L_MainRoom/Textures')
rng=np.random.default_rng(431)
fiber=np.float32(Image.open(root/'Finishes/VellumBase.png').convert('RGB').resize((1024,1024)))
tones=rng.normal(0,12,(1024,1,1))
tones[::4]-=18
tones+=rng.normal(0,6,(128,1,1)).repeat(8,axis=0)
out=root/'Furnishing/DeckleBase.png'
Image.fromarray(np.clip(fiber*.94+tones,0,255).astype('uint8')).save(out)
meta=Path(str(out)+'.import')
if not meta.exists():meta.write_text('[remap]\nimporter="texture"\ntype="CompressedTexture2D"\n[params]\ncompress/mode=2\ncompress/high_quality=true\ncompress/normal_map=2\nmipmaps/generate=true\n')
