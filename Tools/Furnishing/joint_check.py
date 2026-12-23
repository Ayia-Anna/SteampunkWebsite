"""Run on Interior.blend after mesh_audit.py. Angled rod ends should not straddle the adjoining skin."""
import bpy,numpy as np,csv,collections
from pathlib import Path
from mathutils.bvhtree import BVHTree
from mathutils import Vector
D=Path('../SteampunkArt/SourceArt/Furnishing/InspectPartsFinal')
links=collections.defaultdict(set)
with (D/'contacts.csv').open() as f:
    for row in csv.DictReader(f):
        a,b=[row[k].split()[-1] for k in ('part_a','part_b')]
        links[a].add(b);links[b].add(a)
objects={o.name:o for o in bpy.context.scene.objects if 'part' in o}
verts={k:np.array([o.matrix_world@v.co for v in o.data.vertices]) for k,o in objects.items()}
trees={}
def tree(k):
    if k not in trees:
        trees[k]=BVHTree.FromPolygons(verts[k].tolist(),[tuple(t.vertices) for t in objects[k].data.polygons],all_triangles=True)
    return trees[k]
def depth(k,pt):
    v=Vector(pt)
    q,n,_,d=tree(k).find_nearest(v)
    return ((q-v).dot(n) if q else 0)*1000
rows=[]
for name,v in verts.items():
    center=v.mean(0)
    axis=np.linalg.eigh(np.cov(v.T))[1][:,-1]
    t=(v-center)@axis
    breadth=np.linalg.norm((v-center)-t[:,None]*axis,axis=1).max()*2
    if np.ptp(t)<max(.032,breadth*2.4):continue
    for sign in [-1,1]:
        end=v[(sign*t).max()-sign*t<min(.002,breadth*.15)]
        for key in links[name]:
            other=verts[key]
            if np.any(end.min(0)>other.max(0)+.002) or np.any(other.min(0)>end.max(0)+.002):continue
            depths=[depth(key,x) for x in end]
            if min(depths)<-1.5 and max(depths)>1.5:
                rows.append([objects[name]['part'],name,key,round(min(depths),2),round(max(depths),2)])
with (D/'ends.csv').open('w',newline='') as f:
    w=csv.writer(f);w.writerow(['source','item','neighbour','min_mm','max_mm']);w.writerows(rows)
print('End candidates',len(rows))
# Explicit contract in Blender Z-up coordinates.
back=[k for k in objects if k.startswith('BackTurn')]
assert len(back)==5
for key in back:
    v=verts[key]
    for h,target in [(.756,'CombCrest'),(.442,'SaddleSeat')]:
        end=v[abs(v[:,2]-h)<.00005]
        assert len(end)>=40,key
        assert max(tree(target).find_nearest(Vector(pt))[3] for pt in end)<.00012,key
print('Five spindles seated on crest and saddle')
feet=[k for k,o in objects.items() if o['part'].endswith('/Sweep') and '/PedestalTable/' in o['part']]
assert len(feet)==3
hub=next(k for k,o in objects.items() if o['part'].endswith('/PedestalTable/Column') and k.startswith('Column'))
for k in feet:
    assert not (links[k] & set(feet)), k
    shoe=next(n for n,o in objects.items() if o['part']==objects[k]['part'][:-5]+'Shoe')
    radial=verts[shoe].mean(0)[:2]-verts[hub].mean(0)[:2]
    radial/=np.linalg.norm(radial)
    v=verts[k]
    x=v[:,:2]@radial
    for end,target in [(v[x<x.min()+.00005],hub),(v[v[:,2]<.03555],shoe)]:
        assert len(end)==33,(k,len(end))
        assert max(tree(target).find_nearest(Vector(pt))[3] for pt in end)<.00012,k
print('Three independent pedestal feet fully seated on six faces')
