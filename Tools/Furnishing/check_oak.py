"""Check installed workshop geometry, material addressing and joint clearances."""
import json,os
from pathlib import Path
from collections import Counter
import numpy as np
tmp=Path(os.environ['TEMP'])
root=Path('../SteampunkArt/SourceArt/Blender')
aged=json.loads((root/'AgedOak.json').read_text())
room=json.loads((tmp/'sopjoinery.json').read_text())
seen=Counter()
world={}
for path,material,stream,tr,*extra in room:
    name=path.split('/')[-1]
    if name not in aged:continue
    seen[name]+=1
    a=np.reshape(stream,(-1,8))
    assert np.isfinite(a).all() and len(a)*8==len(aged[name]),name
    world[name]=a[:,:3]@np.reshape(tr[:9],(3,3))+tr[9:]
    uv=a[:,3:5].astype('f').reshape(-1,3,2)
    x,y=(uv[:,1]-uv[:,0]).T
    u,v=(uv[:,2]-uv[:,0]).T
    assert (x*v-y*u!=0).all(),name
for suffix,side,brace in [('',1,'ArchBrace'),('2',-1,'ArchBrace5')]:
    post=world['TrussPost'+suffix]
    shoulder=post[post[:,1]>2.05,0]
    assert abs(max(shoulder*side)-min(world[brace][:,0]*side))<.0001
    gap=world['WallPlate'+suffix][:,1].min()-post[:,1].max()
    assert 0<=gap<.0001,gap
for name,points in world.items():
    if name.startswith('Rafter'):
        gap=abs(points[:,0]).min()-.09
        assert 0<gap<.0001,(name,gap)
with (tmp/'sopinterior.bin').open('rb') as f:
    for path,_,_,items in json.loads((tmp/'sopmanifest.json').read_text())[1]:
        for mat,count in items:
            key={('WhiteBox/Entry/TravelCase','Leather'):'Hide',('WhiteBox/Props/LeftWall/Shelves','Walnut'):'Shelf'}.get((path,mat))
            if key is None:
                f.seek(count*56,1)
                continue
            a=np.fromfile(f,'<f4',count*14).reshape(-1,14)
            assert len(a)*8==len(aged[key]) and np.isfinite(a).all()
            assert a[:,9:11].min()>0 and a[:,9:11].max()<1
            seen[key]+=1
expected=Counter(aged.keys())
expected['Intrados']=2
assert seen==expected,seen-expected or expected-seen
print(len(seen),'workshop groups, arch seats, wall plates, ridge cuts, UV and contact atlas OK')
