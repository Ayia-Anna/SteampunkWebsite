"""Run with Blender in background on the generated Interior.blend."""
import bpy
from mathutils.bvhtree import BVHTree
from collections import defaultdict
import numpy as np
groups=defaultdict(list)
heights={}
solids=[]
for ob in bpy.context.scene.objects:
    if 'part' not in ob:continue
    name=ob.name.split('.')[0]
    k=ob['part']
    if not any(s in k for s in ['/TeaService/Tea','/ObservatoryClock/','/Boiler/Tap']):continue
    vs=[ob.matrix_world@v.co for v in ob.data.vertices]
    faces=[tuple(f.vertices) for f in ob.data.polygons]
    tree=BVHTree.FromPolygons(vs,faces,all_triangles=True)
    if name in ('Porcelain','Bib','Handwheel','Crystal'):
        overlap=[(i,j) for i,j in tree.overlap(tree) if i<j and not set(faces[i]).intersection(faces[j])]
        conn=defaultdict(set)
        for e in ob.data.edges:
            a,b=e.vertices
            conn[a].add(b);conn[b].add(a)
        count=0
        while conn:
            count+=1
            queue={next(iter(conn))}
            while queue:queue.update(conn.pop(queue.pop(),set()))
        assert count==1 and not overlap,(ob.name,count,overlap[:3])
        solids.append(name)
        print('Solid',ob.name,count,'islands',len(overlap),'self overlaps')
    if name in ('Cover','Finial','Spindle','Boss','Handwheel','Locknut','Packing','Bonnet','Bib'):
        heights[name]=[min(v.z for v in vs)*1000,max(v.z for v in vs)*1000]
    if name in ('Spade','Sweep','Crystal','Arbor','Roman','Vellum'):groups[name].append(tree)
for key in ('Spade','Sweep','Arbor','Roman','Vellum'):
    assert groups[key] and not any(t.overlap(groups['Crystal'][0]) for t in groups[key]),key
assert sorted(solids)==sorted(['Bib','Crystal','Handwheel']+['Porcelain']*3)
for chain in [('Cover','Finial'),('Bib','Bonnet','Packing','Spindle','Locknut'),('Boss','Handwheel','Locknut')]:
    for lower,upper in zip(chain,chain[1:]):
        gap=heights[upper][0]-heights[lower][1]
        print('Vertical gap (mm)',lower,upper,round(gap,4))
        assert abs(gap)<.1
print('Solid QA passed')
