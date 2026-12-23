"""Run collision.gd, then Blender background from project root. Keep rest FBX coordinates."""
from pathlib import Path
import bpy,json,numpy as np
from collections import defaultdict
dest=Path('../SteampunkArt/SourceArt/Curtains').resolve()
bpy.ops.wm.read_factory_settings(use_empty=True)
parts=defaultdict(list)
with open(dest/'shell.bin','rb') as f:
    for path,n in json.loads((dest/'shell.json').read_text()).items():
        v=np.fromfile(f,'<f4',n*3).reshape(-1,3)
        a,b,*rest=path.split('/')
        if b=='Curtains':continue
        if a=='Architecture':name={'PlasterFinish':'Walls','FloorPlanks':'Floor','Timber':'Rafters','Roof':'Roof'}.get(b,'Panelling')
        elif a=='Entry':name='Door'
        elif a=='Furniture':name='WindowCabinet' if 'Archives' not in path else 'CabinetTop'
        elif b=='FanlightDrive':name='WindowDrive'
        elif b=='WindowSeat':name='Sill'
        else:name=b+('_'+rest[0] if rest[0].startswith('Leaf') else '_Frame')
        parts[name].append(v[:,[0,2,1]]*[1,-1,1])
expected={}
for name,vs in parts.items():
    v=np.vstack(vs)
    verts,i=np.unique(v.round(6),axis=0,return_inverse=True)
    faces=i.reshape(-1,3)[:,::-1]
    faces=faces[(np.diff(np.sort(faces),axis=1)>0).all(1)]
    mesh=bpy.data.meshes.new(name)
    mesh.from_pydata(verts.tolist(),[],faces.tolist())
    mesh.validate()
    mesh.update()
    o=bpy.data.objects.new(name,mesh)
    bpy.context.collection.objects.link(o)
    expected[name]=verts
    print(name,verts.min(0),verts.max(0))
fbx=str(dest/'Attic_Collision.fbx')
bpy.ops.export_scene.fbx(filepath=fbx,axis_forward='-Z',axis_up='Y',apply_unit_scale=True,apply_scale_options='FBX_SCALE_UNITS',object_types={'MESH'},use_mesh_modifiers=False,bake_anim=False,add_leaf_bones=False)
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.fbx(filepath=fbx)
assert set(expected)==set(bpy.context.scene.objects.keys())
for ob in bpy.context.scene.objects:
    v=np.array([tuple(ob.matrix_world@p.co) for p in ob.data.vertices])
    assert np.max(abs(v-expected[ob.name]))<.00001,ob.name
print('Roundtrip OK',len(expected))
