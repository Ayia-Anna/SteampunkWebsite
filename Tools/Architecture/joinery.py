"""Blender background process. Input: Godot clockwise triangles, in local metres."""
import bpy,bmesh,json,os,random,math
from pathlib import Path
import gzip,sys
sys.dont_write_bytecode=True
sys.path.insert(0,str(Path(__file__).resolve().parent))
from profiles import shape
from millwork import trim,roof
from mathutils import Vector,Matrix
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.context.preferences.filepaths.save_version=0
asset=Path('../SteampunkArt/SourceArt/Blender')
def matrix(a):
    return Matrix([a[i:i+3]+[int(i==9)] for i in range(0,12,3)]).transposed()
axis=Matrix.Rotation(math.pi/2,4,'X')
def material(name):
    if name in bpy.data.materials:return bpy.data.materials[name]
    m=bpy.data.materials.new(name)
    if not m.use_nodes:m.use_nodes=True
    text=Path('Arts/Scenes/L_MainRoom/Materials/Architecture/'+name+'.tres').read_text()
    col=[float(s) for s in text.split('Color(')[1].split(')')[0].split(',')]
    m.diffuse_color=[(q*.66)**2.2 for q in col[:3]]+[1]
    nodes=m.node_tree.nodes
    bs=nodes.get('Principled BSDF')
    bs.inputs['Metallic'].default_value=float(text.split('metallic_intensity = ')[1].splitlines()[0])
    if name=='China':
        bs.inputs['Base Color'].default_value=[q**2.2 for q in col[:3]]+[1]
        bs.inputs['Roughness'].default_value=.19
        return m
    tex=nodes.new('ShaderNodeTexImage')
    tex.location=(-660,300)
    tex.image=bpy.data.images.load(str(Path(text.split('res://')[2].split('"')[0]).absolute()),check_existing=True)
    mult=nodes.new('ShaderNodeMixRGB')
    mult.location=(-340,300)
    mult.blend_type='MULTIPLY'
    mult.inputs[0].default_value=1
    mult.inputs[2].default_value=[q**2.2 for q in col[:3]]+[1]
    m.node_tree.links.new(tex.outputs[0],mult.inputs[1])
    m.node_tree.links.new(mult.outputs[0],bs.inputs[0])
    return m
tmp=Path(os.environ['TEMP'])
random.seed(540)
out=[]
cut=random.Random(352)
bounds=[0]+[cut.uniform(-.005,.005) for _ in range(29)]+[0]
colors=dict(d5b174="Brass",a16856="Copper",ebdfc5="China")
colors.update({"1c1c1f":"Iron","948a70":"Oak","412417":"Panel","56706e":"Plaster"})
def box(center,dim,width,sections=1):
    bm=bmesh.new()
    bmesh.ops.create_cube(bm,size=1)
    for v in bm.verts:
        v.co=Vector(tuple(center[i]+dim[i]*v.co[i] for i in range(3)))
    bmesh.ops.bevel(bm,geom=list(bm.edges),offset=min(width,min(dim)*.14),segments=5,affect='EDGES')
    for i in range(1,sections):
        bmesh.ops.bisect_plane(bm,geom=list(bm.verts)+list(bm.edges)+list(bm.faces),
            plane_co=(0,dim[1]*(i/sections-.5),0),plane_no=(0,1,0),dist=1e-6)
    bmesh.ops.triangulate(bm,faces=list(bm.faces))
    points=[tuple(v.co) for f in bm.faces for v in reversed(f.verts)]
    bm.free()
    return points

def sweep(rings):
    pts=[]
    for a,b in zip(rings,rings[1:]):
        for j in range(len(a)-1):
            pts.extend([a[j],b[j+1],b[j],a[j],a[j+1],b[j+1]])
    return pts

forms=json.loads(gzip.decompress((asset/'AtticForms.json.gz').read_bytes()))
identity=[1,0,0,0,1,0,0,0,1,0,0,0]
for finish,points in zip(('Beam','Iron'),roof(box)):
    forms.append(['WhiteBox/Architecture/Timber/Truss'+finish,'Custom',finish,points,[1]*3,[identity,identity]])
for path,typ,col,pts,scale,transforms in forms:
    name=path.split('/')[-1].rstrip('0123456789')
    if name=='RoofSeam':continue
    mat=colors.get(col,'Walnut')
    if name in ('Intrados','Block'):mat='Walnut'
    if name=='Plank':mat='Floor'
    if name.startswith('Roof_'):mat='Ceiling'
    if col in ('3c3125','3c2f25'):mat='Beam'
    if typ=='Custom':mat=col
    coords=list(zip(*pts))
    center=[(max(a)+min(a))/2 for a in coords]
    size=[max(a)-min(a) for a in coords]
    x,y,z=center
    w,h,d=size
    if typ=='BoxMesh' or name=='Plank':
        width={'Beam':.0036,'Plaster':.001,'Ceiling':.0014}.get(mat,.00165)
        if name=='Plank':
            pitch=4.3/30
            row=round((transforms[0][9]+2.15)/pitch-.5)
            a,b=bounds[row:row+2]
            center[0]+=(a+b)/2
            size[0]=pitch+b-a-cut.uniform(.00037,.00128)
            size[2]-=cut.uniform(.00022,.00085)
            width=cut.uniform(.00042,.00093)
        pts=box(center,size,width)
    if name.startswith('Roof_'):
        # Backing sheathing with separate dressed boards on the room side.
        for j in range(12):
            pts+=box((-w/2+(j+.5)*w/12,-h/2-.006,0),(w/12-.001,.014,d),.0028)
    if name=='RaisedPanel' or (name=='Panel' and 'WindowSeat' in path):
        # Stepped mitred bolection surrounding the panel field.
        rings=[]
        for inset,lift in [(.008,-.006),(.008,.001),(.012,.005),(.017,.006),(.021,.004),(.024,0),(.029,-.001)]:
            if h>.9:
                r=w/2-inset
                sy=y+h/2-w/2
                arc=[(x+r*math.cos(k*math.pi/32),sy+r*math.sin(k*math.pi/32),z+d/2+lift) for k in range(32,-1,-1)]
                rings.append(arc+[(x+r,y-h/2+inset,z+d/2+lift),(x-r,y-h/2+inset,z+d/2+lift),arc[0]])
                continue
            rings.append([(x+i*(w/2-inset),y+j*(h/2-inset),z+d/2+lift) for i,j in [(1,1),(1,-1),(-1,-1),(-1,1),(1,1)]])
        pts+=sweep(rings)
    grain=max(range(3),key=lambda i:size[i]*abs(scale[i]))
    if name.startswith('Panel') or name in ('Dado','RaisedPanel'):grain=1
    u,v=random.random(),random.random()
    repeat={'Plaster':2.25,'Floor':1.95,'Beam':1.85,'Ceiling':2.4,'Brass':.43}.get(mat,1.42)
    curved=name=='ArchBrace'
    if curved:
        # Bend one dressed blank per side. Keep UVs in straight stock coordinates.
        if path.split('/')[-1] not in ('ArchBrace','ArchBrace5'):continue
        side=1 if path.endswith('5') else -1
        inv=matrix(transforms[0]).inverted()
        pts=box((0,0,0),(.142,1.62,.122),.009,72)
        scale=(1,1,1)
        grain=1
        A,B,C,D=[Vector((side*x,y,0)) for x,y in
                 [(2.027,2.06),(1.92,2.65),(1.55,2.968),(.974,3.284)]]
    if (name=='Arc' and not path.endswith('/Arc')) or (name in ('End','Tip') and '/DoorHinge/' in path):
        continue
    tr=matrix(transforms[0])
    pts=shape(path,name,pts,tr,box)
    blank_count=len(pts)
    pts=trim(name,path,pts,box,tr)
    buf=[]
    for i in range(0,len(pts),3):
        tri=[Vector(p) for p in pts[i:i+3]]
        normal=(tri[2]-tri[0]).cross(tri[1]-tri[0])
        if normal.length_squared<1e-20:continue
        face=max(range(3),key=lambda k:abs(normal[k]))
        axes=[k for k in range(3) if k!=face]
        fiber=grain
        if name=='TrussBeam':fiber=2 if abs(tri[0].z-.48)>.055 else 0
        if name=='Door' and i>=blank_count and abs(tri[0].x)<.376: fiber=0
        if fiber in axes and mat!='Plaster':axes.sort(key=lambda k:k==fiber)
        for p in tri:
            a,b=[p[k]*scale[k] for k in axes]
            if name in ('Casing','Lip','ArchFrame','Intrados','Arc') and not (name=='Lip' and p.z<-.1):
                q=tr@p if name=='Arc' else p.copy()
                if name in ('Arc','Intrados'):q.y-=2.34
                a=math.hypot(q.x,q.y) if face==2 else q.z
                b=math.atan2(max(0,q.y),q.x)*(.293 if name=='Arc' else .645)
            if curved:
                t=p.y/1.62+.5
                q=1-t
                tangent=((B-A)*q*q+2*q*t*(C-B)+(D-C)*t*t).normalized()
                cross=Vector((tangent.y,-tangent.x,0))
                origin=A*q**3+B*3*t*q*q+C*3*q*t*t+D*t**3
                p=inv@(origin+cross*p.x+Vector((0,0,.48+p.z)))
            buf.extend(round(q,7) for q in (*p,a/repeat+u,b/repeat+v))
    mesh=bpy.data.meshes.new(name)
    verts=[buf[i:i+3] for i in range(0,len(buf),5)]
    mesh.from_pydata(verts,[],[(i+2,i+1,i) for i in range(0,len(verts),3)])
    uv=mesh.uv_layers.new()
    for loop in mesh.loops:
        k=loop.vertex_index*5
        uv.data[loop.index].uv=buf[k+3:k+5]
    bm=bmesh.new()
    bm.from_mesh(mesh)
    bmesh.ops.remove_doubles(bm,verts=list(bm.verts),dist=.000001)
    if name in ('Panel_Side','TrussPost','Cap_Side'):
        bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
    bm.normal_update()
    for f in bm.faces:f.smooth=True
    for edge in bm.edges:
        edge.smooth=edge.is_manifold and edge.calc_face_angle()<math.radians(42)
    bm.to_mesh(mesh)
    bm.free()
    obj=bpy.data.objects.new(path.split('/')[-1],mesh)
    obj['path']=path
    world=matrix(transforms[1])
    if '/Leaf_' in path:
        frame=world@tr.inverted()
        world.translation+=frame.to_3x3()@Vector((0,0,.035))-Vector((0,0,.035))
    # Blender object channels cannot store shear. Preserve the residual in
    # mesh space so the inverse conversion retains the exact rafter seats.
    target=axis@world
    basis=Matrix.LocRotScale(*target.decompose())
    mesh.transform(basis.inverted()@target)
    mesh.update()
    if mat in ('Floor','Beam','Walnut','Panel','Oak','Ceiling'):
        custom=[(0.,0.,0.)]*len(mesh.loops)
        for f in mesh.polygons:
            if max(map(abs,f.normal))>.999999 and f.area>1e-5:
                for k in f.loop_indices:custom[k]=tuple(f.normal)
        mesh.normals_split_custom_set(custom)
    obj.matrix_world=basis
    obj.data.materials.append(material(mat))
    group=path.split('/')[2]
    if group not in bpy.data.collections:
        bpy.context.scene.collection.children.link(bpy.data.collections.new(group))
    bpy.data.collections[group].objects.link(obj)
    out.append(path)
bpy.ops.wm.save_as_mainfile(filepath=str((asset/'AtticJoinery.blend').absolute()),compress=True,relative_remap=True)

print('Parts',len(out))
