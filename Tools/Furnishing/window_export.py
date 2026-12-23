"""Re-export edited WindowShop.blend from Blender. Does not change the scene or generate meshes."""
import bpy,json,math
from pathlib import Path
from math import pi
sc=bpy.context.scene
root=Path(bpy.data.filepath).parent
assert sc.name.startswith("Attic - Window Joinery") and Path(bpy.data.filepath).name=="WindowShop.blend"
objs=sc.objects
stiles={ob.name.replace(" ","/",1):ob for ob in sc.objects if ob.name.startswith(('Leaf_L ','Leaf_R '))}
jambs=dict(Jamb_L=objs['Rebated jamb 0'],Jamb_R=objs['Rebated jamb 1'])
doorparts=dict(Door=objs['Door slab'],RaisedPanel=objs['Field 1'],RaisedPanel2=objs['Field 2'],RaisedPanel3=objs['Field 3'])
fan,rail,pan,base,cap,sky,lining,top,band,apron=[objs[k] for k in ('Fanlight | pierced oak','Spring rail','Thirteen fields','Skirting','Hand rail','Sheathing','Lining','Walnut top with rebate','Brass string','Turned apron')]
assert len(stiles)==12
insets={k:objs[k] for k in ('Index drawer','Desk pull','Desk bank','Linen front','Cabinet door','Wardrobe door','Wardrobe end')}
def export_joinery():
 import numpy as np
 from mathutils.bvhtree import BVHTree
 out={}
 trim={}
 bpy.context.view_layer.update()
 dg=bpy.context.evaluated_depsgraph_get()
 # Spring rail bears on the jambs. Per-object BVH checks miss overlap between parts.
 def z_range(ob):
  ev=ob.evaluated_get(dg)
  z=[(ev.matrix_world@v.co).z for v in ev.data.vertices]
  return min(z),max(z)
 bottom,top_z=z_range(rail)
 for jamb in jambs.values():
  assert abs(z_range(jamb)[1]-bottom)<1e-6, (jamb.name,'header seat')
 assert abs(z_range(fan)[0]-top_z)<1e-6, 'fanlight seat'
 for name,ob in {'TableTop':top,'TableBand':band,'TableApron':apron,**insets,**stiles,**jambs,**doorparts,'Pan':pan,'Skirt':base,'Cap':cap,'Sky':sky,'Lining':lining,'Fanlight/Boss':fan,'Fanlight/CrossRail':rail}.items():
  # The door is a single manifold union. Its editable operands must never draw twice.
  if name in doorparts and name!='Door':continue
  master=objs['UV | '+ob.name]
  src=ob.evaluated_get(dg)
  mesh=src.data
  mesh.calc_loop_triangles()
  master_mesh=master.data
  assert [tuple(t.vertices) for t in mesh.loop_triangles]==[tuple(p.vertices) for p in master_mesh.polygons],(name,'rebuild UV master')
  assert all((a.co-b.co).length<1e-6 for a,b in zip(mesh.vertices,master_mesh.vertices)),(name,'stale UV master')
  if name=='Index drawer':
   master=objs['UV | Index.low']
   mesh=master_mesh=master.data
  if name in insets and not name.startswith('Wardrobe'):
   # A straight run must carry the same highlight across its length.
   for face in mesh.polygons:
    if face.center.y>=-1e-6:continue
    for i,j in zip(face.loop_indices, list(face.loop_indices)[1:]+[face.loop_start]):
     delta=mesh.vertices[mesh.loops[i].vertex_index].co-mesh.vertices[mesh.loops[j].vertex_index].co
     if delta.length>.02 and abs(delta.y)<1e-6:
      assert mesh.corner_normals[i].vector.dot(mesh.corner_normals[j].vector)>.99999,(name,face.index,'highlight drift')
  mesh.calc_loop_triangles()
  vs=[ob.matrix_world@v.co for v in mesh.vertices]
  fs=[tuple(f.vertices) for f in mesh.loop_triangles]
  tree=BVHTree.FromPolygons(vs,fs,all_triangles=True)
  hits=[(i,j) for i,j in tree.overlap(tree) if i<j and not set(fs[i]).intersection(fs[j])]
  assert not hits,(name,len(hits))
  tri=np.array([[vs[i] for i in f] for f in fs])[:,:,[0,2,1]]*[1,1,-1]
  if name in insets:tri-=np.array(ob.location)[[0,2,1]]*[1,1,-1]
  if name.startswith("Table"):tri[:,:,0]-=3.1
  if name in doorparts:tri[:,:,0]-=1.5
  if name in ('Pan','Skirt','Cap'):
   tri[:,:,1]+=1.22
   tri[:,:,2]+=.025
  if name in ('Sky','Lining'):tri[:,:,1]-=3.6
  ns=np.array([[ob.matrix_world.to_3x3()@mesh.corner_normals[l].vector for l in f.loops] for f in mesh.loop_triangles])[:,:,[0,2,1]]*[1,1,-1]
  a,b,c=tri.transpose(1,0,2)
  area=np.cross(b-a,c-a)
  print(name,len(tri),np.linalg.norm(area,axis=1).min())
  def read_uv(layer):
   return np.array([d.uv[:] for d in master_mesh.uv_layers[layer].data]).reshape(-1,3,2)
  uv=read_uv('Grain')
  data=np.concatenate((tri,uv,ns),axis=2)[:,::-1]
  if master_mesh.uv_layers.get('Trim'):
   strip=read_uv('Trim')[:,::-1].reshape(-1,2)
   active=strip[:,1]>0
   # Negative Z reserves the trim range in CUSTOM0 without touching lightmap UV2.
   strip[active,0]=-8.-strip[active,0]
   strip[active,1]=1-strip[active,1]
   strip[~active]=0
   trim[name]=strip.tolist()
  if name=='Door':
   import bmesh
   bm=bmesh.new()
   bm.from_mesh(mesh)
   assert all(e.is_contiguous for e in bm.edges) and bm.calc_volume(signed=True)>0
   bm.free()
   attr=mesh.attributes['joinery_part'].data
   ids=np.array([attr[t.polygon_index].value for t in mesh.loop_triangles])
   assert set(ids)==set(range(len(doorparts)))
   for i,key in enumerate(doorparts):
    out[key]=data[ids==i].reshape(-1,8).tolist()
  else:
   out[name]=data.reshape(-1,8).tolist()
 (root/'WindowShop.json').write_text(json.dumps(out,separators=(',',':')))
 (root/'MillworkUV.json').write_text(json.dumps(trim,separators=(',',':')))

export_joinery()
