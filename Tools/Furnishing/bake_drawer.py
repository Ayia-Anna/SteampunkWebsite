"""Run in the isolated DrawerPair.blend with Blender background mode."""
import bpy
from pathlib import Path
root=Path(bpy.data.filepath).parent
sc=bpy.context.scene
assert sc.name.startswith('Joinery transfer')
def isolate(src):
    # Duplicate shared vertices at the four actual mitres for projection only.
    m=src.data
    verts,faces,ids=[],[],{}
    for p in m.polygons:
        points=[m.vertices[i].co for i in p.vertices]
        part=0
        if min(v.y for v in points)<-1e-6:
            if max(v.z for v in points)-min(v.z for v in points)>.02:
                part=1 if p.center.x>0 else 2
            else:
                part=3 if p.center.z>0 else 4
        face=[]
        for i in p.vertices:
            if (part,i) not in ids:
                ids[part,i]=len(verts)
                q=m.vertices[i].co.copy()
                q.x+=part*.4
                verts.append(q)
            face.append(ids[part,i])
        faces.append(face)
    dest=bpy.data.meshes.new(src.name+' projection')
    dest.from_pydata(verts,[],faces)
    dest.update()
    dest.shade_smooth()
    dest.normals_split_custom_set([n.vector[:] for n in m.corner_normals])
    if m.uv_layers.get('BakeUV'):
        layer=dest.uv_layers.new(name='BakeUV')
        for a,b in zip(layer.data,m.uv_layers['BakeUV'].data):a.uv=b.uv
    ob=bpy.data.objects.new(dest.name,dest)
    sc.collection.objects.link(ob)
    src.hide_render=True
    src.hide_set(True)
    return ob
low,high=[isolate(sc.objects['Index_'+k]) for k in ('low','high')]
sc.render.engine='CYCLES'
sc.cycles.samples=4
sc.cycles.device='CPU'
bpy.ops.object.select_all(action='DESELECT')
for ob in (high,low):
    ob.hide_set(False)
    ob.select_set(True)
bpy.context.view_layer.objects.active=low
m=low.data
m.uv_layers.active=m.uv_layers['BakeUV']
m.uv_layers.active.active_render=True
img=bpy.data.images.new('Drawer tangent',width=2048,height=2048,alpha=False,float_buffer=True)
img.colorspace_settings.name='Non-Color'
mat=bpy.data.materials.new('Normal target')
mat.use_nodes=True
node=mat.node_tree.nodes.new('ShaderNodeTexImage')
node.image=img
mat.node_tree.nodes.active=node
m.materials.clear()
m.materials.append(mat)
cage=low.copy()
cage.data=low.data.copy()
cage.name='Index_cage'
sc.collection.objects.link(cage)
cage.hide_render=True
cage.select_set(False)
for v in cage.data.vertices:
    # Parallel rays over the raised bead avoid sampling across a mitre.
    if v.co.x>.2 or (v.co.y<.00001 and abs(v.co.x)<.151 and abs(v.co.z)<.072):
        v.co.y-=.00065
    else:
        v.co+=m.vertices[v.index].normal*.00055
cage.data.update()
bpy.context.view_layer.update()
result=bpy.ops.object.bake(type='NORMAL',use_selected_to_active=True,use_clear=True,
    normal_space='TANGENT',use_cage=True,cage_object=cage.name,max_ray_distance=.00125,
    margin=10,margin_type='EXTEND',uv_layer='BakeUV')
assert 'FINISHED' in result
img.filepath_raw=str(root/'DrawerNormal.png')
img.file_format='PNG'
img.save()
bpy.ops.wm.save_as_mainfile(filepath=str(root/'DrawerBake.blend'),compress=True)
print('TRANSFER OK',len(high.data.polygons),len(low.data.polygons))
