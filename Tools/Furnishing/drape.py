"""World-space curtain rest pose for simulation, in metres."""
from pathlib import Path
import bpy, numpy as np, csv
exec(Path(__file__).with_name('hangers.py').read_text())
dest=Path('../SteampunkArt/SourceArt/Curtains').resolve()
dest.mkdir(exist_ok=True,parents=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.context.scene.unit_settings.system='METRIC'
bpy.context.preferences.filepaths.save_version=0
N=16
height=pin_height-.042
ny=264
records=[]
expected={}
for side,name in [(-1,'Drape_L'),(1,'Drape_R')]:
    pins=sorted(runners(side))
    # Equal arc-length samples along each gathered pleat. Undeformed sheet
    # unfolds isometrically onto a rectangle, without pre-stress or wind.
    path=[]
    for i,(a,b) in enumerate(zip(pins,pins[1:])):
        t=np.linspace(0,1,1201)
        amp=.041+.0012*np.sin(2.37*i+side)
        q=np.column_stack((a[0]+t*(b[0]-a[0]),a[2]+amp*np.sin(2*np.pi*t)))
        length=np.r_[0,np.cumsum(np.linalg.norm(np.diff(q,axis=0),axis=1))]
        path.extend(np.stack([np.interp(np.linspace(0,length[-1],N+1)[:-1],length,v) for v in q.T],1))
    path.append([pins[-1][0],pins[-1][2]])
    nx=len(path)
    arclen=np.r_[0,np.cumsum(np.linalg.norm(np.diff(path,axis=0),axis=1))]
    verts=[(x,-z,pin_height-height*j/ny) for j in range(ny+1) for x,z in path]
    quads=[(k,k+nx,k+nx+1,k+1) for j in range(ny) for i in range(nx-1) for k in (j*nx+i,)]
    mesh=bpy.data.meshes.new(name)
    mesh.from_pydata(verts,[],quads)
    assert not mesh.validate()
    mesh.update()
    ob=bpy.data.objects.new(name,mesh)
    bpy.context.scene.collection.objects.link(ob)
    expected[name]=np.array(verts)
    uv=mesh.uv_layers.new(name='RestUV')
    for loop in mesh.loops:
        j,i=divmod(loop.vertex_index,nx)
        uv.data[loop.index].uv=(arclen[i]/arclen[-1],1-j/ny)
    for face in mesh.polygons:face.use_smooth=True
    vg=ob.vertex_groups.new(name='PIN')
    attr=mesh.color_attributes.new(name='PIN',type='FLOAT_COLOR',domain='POINT')
    for i in range(nx*(ny+1)):
        attr.data[i].color=(0.,0.,0.,1.)
    for i,(x,y,z) in enumerate(pins):
        idx=i*N
        assert np.linalg.norm(expected[name][idx]-[x,-z,pin_height])<1e-6
        vg.add([idx],1.0,'REPLACE')
        ob.vertex_groups.new(name='Ring_%02d'%(i+1)).add([idx],1,'REPLACE')
        attr.data[idx].color=(1.,0.,0.,1.)
        records.append([name,i+1,idx,x,pin_height,z])
    print(name,'width/height m',arclen[-1],height,'quads',len(quads))
with (dest/'Pins.csv').open('w',newline='') as f:
    w=csv.writer(f);w.writerow(['object','ring_left_to_right','source_point_0based','X_m','Y_up_m','Z_m']);w.writerows(records)
bpy.ops.wm.save_as_mainfile(filepath=str(dest/'Curtains_Rest.blend'))
fbx=str(dest/'Curtains_Rest.fbx')
bpy.ops.export_scene.fbx(filepath=fbx,axis_forward='-Z',axis_up='Y',apply_unit_scale=True,apply_scale_options='FBX_SCALE_UNITS',object_types={'MESH'},use_mesh_modifiers=False,bake_anim=False,add_leaf_bones=False,use_triangles=False,colors_type='LINEAR')
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.fbx(filepath=fbx,colors_type='LINEAR')
assert len(bpy.context.scene.objects)==2
for ob in bpy.context.scene.objects:
    mesh=ob.data
    assert len(mesh.polygons)==ny*(nx-1) and all(len(f.vertices)==4 for f in mesh.polygons)
    assert mesh.uv_layers.active
    v=np.array([ob.matrix_world@pt.co for pt in mesh.vertices])
    err=np.max(np.abs(v-expected[ob.name]))
    assert err<.00001,err
    col=mesh.color_attributes[0]
    indices=set(j if col.domain=='POINT' else mesh.loops[j].vertex_index for j,c in enumerate(col.data) if c.color[0]>.95)
    assert indices==set(range(0,nx,N)),indices
    print('FBX checked',ob.name,'pins',len(indices),'max metre error',err)

