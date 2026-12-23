"""Blender final-stack UV preparation. Keep the parametric source and export mesh separate."""
import bpy, math, numpy as np
from mathutils import Vector
from pathlib import Path

def unwrap(o):
    m=o.data
    layer=m.uv_layers.get('BakeUV') or m.uv_layers.new(name='BakeUV')
    m.uv_layers.active=layer
    with bpy.context.temp_override(active_object=o,object=o,selected_objects=[o],selected_editable_objects=[o]):
        bpy.ops.object.mode_set(mode='EDIT')
        try:
            bpy.ops.mesh.select_all(action='SELECT')
            bpy.ops.uv.smart_project(angle_limit=math.radians(59),island_margin=.002,area_weight=.15)
            bpy.ops.uv.select_all(action='SELECT')
            bpy.ops.uv.seams_from_islands(mark_seams=True,mark_sharp=False)
        finally:
            bpy.ops.object.mode_set(mode='OBJECT')
    m.update()

def inspect_uv(ob):
    m=ob.data
    m.calc_loop_triangles()
    tri=np.array([tuple(t.loops) for t in m.loop_triangles])
    a=np.array([tuple(d.uv) for d in m.uv_layers['BakeUV'].data])[tri]
    return a

def snapshot(ob,dg,collection):
    ev=ob.evaluated_get(dg)
    src=ev.data
    src.calc_loop_triangles()
    m=bpy.data.meshes.new(ob.name+' | UV master')
    m.from_pydata([v.co[:] for v in src.vertices],[],[tuple(t.vertices) for t in src.loop_triangles])
    m.update()
    m.shade_smooth()
    m.normals_split_custom_set([src.corner_normals[l].vector[:] for t in src.loop_triangles for l in t.loops])
    obj=bpy.data.objects.new('UV | '+ob.name,m)
    collection.objects.link(obj)
    obj.matrix_world=ob.matrix_world.copy()
    obj['source_object']=ob.name
    m.uv_layers.new(name='Grain')
    return obj

def select_only(ob):
    bpy.ops.object.select_all(action='DESELECT')
    ob.select_set(True)
    bpy.context.view_layer.objects.active=ob

def write_uv(m,name,arr):
    layer=m.uv_layers.get(name) or m.uv_layers.new(name=name)
    coords=np.asarray(arr,dtype='f').reshape(-1,2)
    assert len(coords)==len(m.loops) and np.isfinite(coords).all()
    layer.data.foreach_set('uv',coords.ravel())
    m.update()

def mark_seams(m):
    data=m.uv_layers['BakeUV'].data
    edges={}
    for e in m.edges:e.use_seam=False
    for p in m.polygons:
        for a,b in zip(p.loop_indices,list(p.loop_indices)[1:]+[p.loop_start]):
            edge=m.loops[a].edge_index
            coords=tuple(sorted((tuple(data[a].uv),tuple(data[b].uv))))
            if edges.setdefault(edge,coords)!=coords:m.edges[edge].use_seam=True

def turned(o,src):
    m=o.data
    prof=np.array([v.co[:] for v in src.data.vertices])
    band=src.name=='Brass string'
    if band:prof=np.vstack([prof,prof[0]])
    length=np.r_[0,np.cumsum(np.linalg.norm(np.diff(prof,axis=0),axis=1))]
    raw=[];grain=[]
    for p in m.polygons:
        pos=np.array([m.vertices[i].co[:] for i in p.vertices])
        r=np.linalg.norm(pos[:,:2],axis=1)
        if not band and min(r)<.00001:
            disk=pos[:,:2]/(4.3*prof[1 if p.normal.z<0 else -2,0])
            disk+=np.array([.252 if p.normal.z>0 else .748,.254])
            raw.append(disk)
            grain.append(pos[:,:2][:,::-1]/1.42+.23)
            continue
        idx=np.argmin(((np.c_[r,pos[:,2]][:,None,:]-prof[None,:,[0,2]])**2).sum(axis=2),axis=1)
        if band and idx.max()==len(prof)-2:idx[idx==0]=len(prof)-1
        angle=np.arctan2(pos[:,1],pos[:,0])/(2*math.pi)%1
        if np.ptp(angle)>.5:angle[angle<.5]+=1
        grain.append(np.c_[angle*2*math.pi*.36,length[idx]]/1.42+.23)
        # Break the thin torus into equal runs rather than spending a whole map on one narrow strip.
        rows=12 if band else 6
        row=min(rows-1,int(angle.mean()*rows))
        t=length[idx]/length[-1] if band else (length[idx]-length[1])/(length[-2]-length[1])
        raw.append(np.c_[.012+.976*(angle*rows-row), (0 if band else .51)+(1 if band else .49)*(row+.1+.8*t)/rows])
    write_uv(m,'BakeUV',raw)
    write_uv(m,'Grain',grain)
    mark_seams(m)

def drawer_uv(obj):
    # Keep the four mitred runs in the same tangent directions, separated by gutters.
    m=obj.data
    charts=[];wood=[]
    for p in m.polygons:
        xyz=np.array([m.vertices[i].co[:] for i in p.vertices])
        x,y,z=xyz.T
        nx,ny,nz=p.normal
        center=np.array(p.center)
        if y.min() < -1e-6 or abs(ny)>.65:
            grain=np.c_[x,z]
            if ny>0:
                atlas=np.c_[-x,z]+[0,-.096]
            else:
                shift=[0,.096]
                if y.min() < -1e-6:
                    # The entire bead goes outside its own central panel.
                    if abs(center[0])>.125 and np.ptp(z)>.02:
                        shift=[.035*np.sign(center[0]),.096]
                    else:shift=[0,.096+.035*np.sign(center[2])]
                elif np.max(abs(x))>.14 or np.max(abs(z))>.065:
                    shift=[0,-.285]
                atlas=grain+shift
        elif abs(nx)>abs(nz):
            grain=np.c_[y*np.sign(nx),z]
            atlas=grain+[.18*np.sign(nx),-.096]
        else:
            grain=np.c_[x,y*np.sign(nz)]
            atlas=grain+[0,.30 if nz>0 else .24]
        charts.append(atlas)
        wood.append(grain/1.42+.23)
    a=np.array(charts)
    a=(a-a.min(axis=(0,1)))/np.ptp(a,axis=(0,1))*.975+.0125
    write_uv(m,'BakeUV',a)
    write_uv(m,'Grain',wood)
    mark_seams(m)



def trim_layout(obj, key):
    """U follows a physical run. V traverses a profile with eight bleed pixels either side."""
    m=obj.data
    coords=np.array([v.co[:] for v in m.vertices])
    ids=np.array([tuple(p.vertices) for p in m.polygons])
    xyz=coords[ids]
    u=np.zeros(ids.shape)
    v=np.zeros(ids.shape)
    lo,hi=coords.min(axis=0),coords.max(axis=0)
    if key in ('Index drawer','Desk bank','Desk pull','Linen front','Cabinet door'):
        # Use each rail's width instead of the shortest distance at its mitre.
        lane=int(key in ('Cabinet door','Linen front'))
        use=xyz[:,:,1].min(1)<-1e-6
        vertical=np.ptp(xyz[:,:,2],axis=1)>.02
        x,z=xyz[:,:,0],xyz[:,:,2]
        v=np.where(vertical[:,None],hi[0]-abs(x),hi[2]-abs(z))
        v=(v-.009)/.015
        u=np.where(vertical[:,None],z,x)/.512
    elif key in ('Walnut top with rebate','Turned apron'):
        lane=2
        angle=np.arctan2(xyz[:,:,1],xyz[:,:,0])/(2*np.pi)%1
        angle[(np.ptp(angle,axis=1)>.5)[:,None]&(angle<.5)]+=1
        u=angle*(4 if key=='Walnut top with rebate' else 3)
        a,b=(.715,.7386) if key=='Walnut top with rebate' else (.657,.684)
        v=(xyz[:,:,2]-a)/(b-a)
        use=(v.min(1)>-1e-4)&(v.max(1)<1.0001)&(np.ptp(v,axis=1)>1e-6)
    elif key.startswith(('Leaf_L ','Leaf_R ','Rebated jamb','Spring rail')):
        lane=3
        world=xyz@np.array(obj.matrix_world.to_3x3()).T
        front=world[:,:,1].min()
        use=world[:,:,1].max(axis=1)<front+.00001
        axis=0 if np.ptp(world[:,:,0])>np.ptp(world[:,:,2]) else 2
        u=world[:,:,axis]/.512
        v=world[:,:,2-axis]
        v=(v-v[use].min())/np.ptp(v[use])
    else:
        return False
    assert use.any() and v[use].min()>-.001 and v[use].max()<1.001,key
    uv=np.stack([u,1-(lane*64+8.5+47*v.clip(0,1))/256],axis=2)
    uv[~use]=(0,-1)
    write_uv(m,'Trim',uv)
    print(key,int(use.sum()))
    return True
