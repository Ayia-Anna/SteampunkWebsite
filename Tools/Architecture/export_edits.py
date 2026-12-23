"""Export edits to existing AtticJoinery objects, retaining the Godot pivot hierarchy."""
import bpy, gzip, json, math, os
from pathlib import Path
from mathutils import Matrix
def matrix(a):
    return Matrix([a[i:i+3]+[int(i==9)] for i in range(0,12,3)]).transposed()
root=Path(bpy.data.filepath).parent
forms=json.loads(gzip.decompress((root/'AtticForms.json.gz').read_bytes()))
sources={p:tr for p,_,_,_,_,tr in forms}
axis=Matrix.Rotation(-math.pi/2,4,'X')
deps=bpy.context.evaluated_depsgraph_get()
out=[]
for obj in bpy.context.scene.objects:
    if 'path' not in obj or obj.hide_render:continue
    path=obj['path']
    identity=[1,0,0,0,1,0,0,0,1,0,0,0]
    local,world=sources.get(path,(identity,identity))
    if '/Leaf_' in path:
        world=world.copy()
        world[11]-=.035
    to_local=matrix(world).inverted()@axis@obj.matrix_world
    src=obj.evaluated_get(deps)
    mesh=src.to_mesh()
    uv=mesh.uv_layers.active.data
    mesh.calc_loop_triangles()
    normals=to_local.to_3x3().inverted().transposed()
    data=[]
    for tri in mesh.loop_triangles:
        for k in reversed(tri.loops):
            v=to_local@mesh.vertices[mesh.loops[k].vertex_index].co
            data.extend(round(q,7) for q in (*v,*uv[k].uv,*(normals@mesh.corner_normals[k].vector).normalized()))
    out.append([path,obj.active_material.name,data,local])
    src.to_mesh_clear()
assert out
(Path(os.environ['TEMP'])/'joinery.json').write_text(json.dumps(out,separators=(',',':')))
print('Exported',len(out))
