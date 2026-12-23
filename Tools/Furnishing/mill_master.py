"""Blender MCP or background entry point, after mill_trim.py --stock."""
import bpy
from pathlib import Path
root=Path(__file__).resolve().parents[3]/'SteampunkArt/SourceArt/Blender'
sc=bpy.context.scene
import numpy as np
def shopstrip():
 stock=np.load(root/'MilledStock.npy')
 scene=bpy.data.scenes.new('Attic - Millwork Trim')
 scene.world=sc.world
 grid=np.arange(48*1025).reshape(48,1025)[:-1,:-1].reshape(-1)
 faces=np.column_stack([grid,grid+1,grid+1026,grid+1025])
 res=np.empty_like(stock)
 for i,width in enumerate([.015,.015,.024,.042]):
  x,y=np.meshgrid(np.linspace(0,.512,1025),np.linspace(0,width,48))
  m=bpy.data.meshes.new('Milled '+str(i))
  m.from_pydata(np.column_stack([x.ravel(),y.ravel(),stock[i,1].ravel()]).tolist(),[],faces.tolist())
  m.update();m.shade_smooth()
  ob=bpy.data.objects.new(['Quirk bead','Raised quirk','Reeded edge','Sash fillet'][i],m)
  scene.collection.objects.link(ob);ob.location.y=i*.057
  a=m.attributes.new('stock_z','FLOAT','POINT');a.data.foreach_set('value',stock[i,0].ravel())
  co=np.zeros(len(m.vertices)*3,'f');m.vertices.foreach_get('co',co)
  res[i,1]=co.reshape(48,1025,3)[:,:,2]
  a.data.foreach_get('value',res[i,0].ravel())
  print(ob.name,len(m.polygons),np.ptp(res[i,1]-res[i,0]))
 np.save(root/'MilledReadback.npy',res)
 bpy.data.libraries.write(str(root/'MillworkTrim.blend'),{scene},fake_user=True,compress=True)
shopstrip()
