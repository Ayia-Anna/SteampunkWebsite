from pathlib import Path
import numpy as np,trimesh as tm,manifold3d as mf,os,struct
tmp=Path(os.environ['TEMP'])
M=mf.Manifold
# Seal to the floor below the deck. Leave the mattress volume free for MD.
base=M.cube((900,300,1900)).translate((-450,0,-950))
objs=[base,M.cube((956,78,1928)).translate((-478,252,-964))]
with open(tmp/'casework.bin','rb') as f:
 while head:=f.read(12):
  i,n,size=struct.unpack('<III',head);mat=f.read(n);b=f.read(size)
  if i!=11 or mat not in (b'Brass',b'Bronze'):continue
  pts=np.frombuffer(b,'f').reshape(-1,8)[:,:3]*1000
  g=tm.Trimesh(pts,np.arange(len(pts)).reshape(-1,3)[:,::-1])
  for a in g.split(only_watertight=False):
   if a.extents[1]<6 or a.extents[2]>1500:continue
   assert a.is_volume
   objs.append(M(mf.Mesh64(np.array(a.vertices,'d').round(3),np.array(a.faces,'uint64'))))
result=M.batch_boolean(objs,mf.OpType.Add).simplify(.045)
print(result.status(),len(result.decompose()),result.bounding_box())
r=result.to_mesh64()
g=tm.Trimesh(r.vert_properties[:,:3],r.tri_verts)
assert g.is_volume and len(g.split())==1
clearance=M.cube((900,190,1900)).translate((-450,330,-950))
assert (result ^ clearance).volume()<1e-6
g.apply_translation([1390,0,300])
out=Path.cwd().parent/'SteampunkArt/SourceArt/Bed_MD_mm_Yup.obj'
g.export(out,include_normals=False)
g=tm.load(out)
print(g.is_volume,g.is_watertight,len(g.split()),len(g.faces),g.bounds)
assert g.is_volume and len(g.split())==1
