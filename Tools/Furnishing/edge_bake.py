"""Pose-local vertex bake. Positive curvature polish, concavity and short-range occlusion."""
from mathutils.bvhtree import BVHTree
from collections import defaultdict
eligible={'Brass','Bronze','Copper','Iron','Walnut','Sapele','Oak','Ivory','Leather','Cordovan','Indigo'}
def bake_group(ob):
    path=ob['part']
    # Do not project one moving part onto another or a cup onto its table.
    return path.rsplit('/',1)[0]
def build_occluders():
    clusters=defaultdict(list)
    for ob in bpy.context.scene.objects:
        if 'part' in ob and ob['finish'] in eligible:
            clusters[bake_group(ob)].append(ob)
    trees={}
    for key,objects in clusters.items():
        vertices=[];faces=[]
        for ob in objects:
            pos=len(vertices)
            mesh=ob.data
            vertices.extend(ob.matrix_world@v.co for v in mesh.vertices)
            faces.extend(tuple(i+pos for i in f.vertices) for f in mesh.polygons)
        trees[key]=BVHTree.FromPolygons(vertices,faces,all_triangles=True)
    return trees

def edge_data(ob):
    mesh=ob.data
    data=np.zeros((len(mesh.vertices),2),'f')
    if ob['finish'] not in eligible:return data
    tree=trees[bake_group(ob)]
    bm=bmesh.new();bm.from_mesh(mesh)
    bm.transform(ob.matrix_world);bm.normal_update();bm.verts.index_update()
    bends=np.zeros((len(mesh.vertices),2),'f')
    for e in bm.edges:
        if not e.is_manifold:continue
        angle=e.calc_face_angle_signed(0.)
        if abs(angle)<.04:continue
        for v in e.verts:
            c=int(angle<0)
            bends[v.index,c]=max(bends[v.index,c],min(1.,(abs(angle)-.04)*1.43))
    # Cosine distributed hemisphere rays. The short radius is in real metres.
    samples=[(cos(i*2.4)*math.sqrt(t),sin(i*2.4)*math.sqrt(t),math.sqrt(1-t)) for i,t in enumerate(np.linspace(.05,.96,10))]
    hand=ob.name.split('.')[0] in ('Bail','Grip','Handwheel','Spoke','Latch','Knob','LowerKnob','Packing','Locknut','Finial','Pull')
    for v in bm.verts:
        normal=v.normal
        if normal.length_squared<.5:continue
        u=normal.orthogonal().normalized();w=normal.cross(u)
        origin=v.co+normal*.00022
        cavity=0
        for x,y,z in samples:
            dist=tree.ray_cast(origin,u*x+w*y+normal*z,.018)[3]
            if dist is not None:cavity+=max(0,1-dist/.018)
        convex,concave=bends[v.index]
        sediment=min(1.,.78*concave+.135*cavity)
        wear=min(1.,convex*(.53+.21*max(0,normal.z))+(.46 if hand else 0))*(1-sediment)
        data[v.index]=(1+wear,sediment)
    bm.free()
    return data
trees=build_occluders()

def restrict_to_features(q,weights):
    # A vertex incident on a bevel also belongs to the entire planar face.
    # Split its loop weights at the edge of narrow strips to prevent broad gradients.
    if not np.any(weights[:,0]):return weights
    tri=q.reshape(-1,3,3)
    sides=np.roll(tri,-1,axis=1)-tri
    length=np.linalg.norm(sides,axis=2).max(axis=1)
    width=np.linalg.norm(np.cross(sides[:,0],sides[:,1]),axis=1)/np.maximum(length,1e-8)
    strip=np.clip((.008-width)/.005,0,1)
    small=np.clip((.028-length)/.018,0,1)
    weight=np.maximum(strip,small).repeat(3)
    weights[:,0]=1+(weights[:,0]-1)*weight
    # Only broad AO already baked into dedicated maps should span large faces.
    weights[:,1]*=weight*np.clip((.10-length.repeat(3))/.062,.14,1.)
    return weights
