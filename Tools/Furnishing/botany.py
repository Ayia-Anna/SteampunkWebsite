"""Run with hython from the project root; embeds the procedural source in the HIP."""
import hou
import numpy as np
from pathlib import Path
out=Path('../SteampunkArt/SourceArt/Furnishing').resolve()
obj=hou.node('/obj').createNode('geo','Conservatory')
obj.setDisplayFlag(True)
code=Path('Tools/Furnishing/growth.py').read_text()
cache={}
for i,key in enumerate(['Maidenhair','Understory','EnglishIvy','CoffeeTree','WindowA','WindowB','Herbarium']):
    node=obj.createNode('python',key)
    node.parm('python').set('species='+repr(key)+'\n'+code)
    node.setPosition(hou.Vector2((i*3,0)))
    node.cook(force=True)
    if node.errors():raise ValueError(node.errors())
    geo=node.geometry()
    # Read cooked SOP geometry back, preserving chart seams.
    data=np.hstack([np.array(geo.pointFloatAttribValues(k)).reshape(-1,3) for k in ('P','uv')])
    indices=np.array([[pt.number() for pt in prim.points()] for prim in geo.prims()])
    tri=data[indices]
    for stem in (0,1):
        part=tri[(tri[:,0,5]<0)==bool(stem)].reshape(-1,6)
        cache[key+str(stem)]=part
    print(key,geo.intrinsicValue('primitivecount'),flush=True)
merge=obj.createNode('merge','All_plants')
for n in obj.children():
    if n!=merge:merge.setNextInput(n)
merge.setPosition(hou.Vector2((9,-3)))
merge.setDisplayFlag(True);merge.setRenderFlag(True)
hou.hipFile.save(str(out/'Conservatory.hip'))
np.savez_compressed(out/'plants.npz',**cache)
