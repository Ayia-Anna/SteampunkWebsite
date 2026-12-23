"""Run in Blender. Local part coordinates match the Godot assembly in StockInput."""
import bpy,bmesh,json,gzip,numpy as np
from pathlib import Path
from math import sin,cos,pi,exp
from random import Random
root=Path('E:/Github/GodotProjects/SteampunkArt/SourceArt/Blender')
stock=json.loads(gzip.decompress((root/'StockInput.json.gz').read_bytes()))
rs=bpy.data.scenes.new('Attic - oak and hide')
rng=Random(621)
jobs=[]
def loft(key,rings,radius,grain,origin,smooth=False):
    bm=bmesh.new()
    rows=[[bm.verts.new((x,-z,y)) for x,y,z in row] for row in rings]
    for a,b in zip(rows,rows[1:]):
        for i in range(len(a)):
            bm.faces.new([a[i-1],a[i],b[i],b[i-1]]).smooth=smooth
    for row in (rows[0],rows[-1]):
        if smooth or key.startswith("Plank"):
            center=bm.verts.new(tuple(np.mean([tuple(v.co) for v in row],0)))
            for i in range(len(row)):bm.faces.new((center,row[i-1],row[i]))
        else:bm.faces.new(row)
    bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
    if bm.calc_volume(signed=True)<0:bmesh.ops.reverse_faces(bm,faces=list(bm.faces))
    mesh=bpy.data.meshes.new(key)
    bm.to_mesh(mesh);bm.free()
    ob=bpy.data.objects.new(key,mesh)
    rs.collection.objects.link(ob)
    x,y,z=origin
    ob.location=(x,-z,y)
    if radius:
        mod=ob.modifiers.new('Edge easing','BEVEL')
        mod.width=radius;mod.segments=3;mod.angle_limit=.38;mod.harden_normals=True
        mod=ob.modifiers.new('Face weights','WEIGHTED_NORMAL');mod.keep_sharp=True
    jobs.append((ob,key,grain,[rng.random(),rng.random()]))
def cut(key,path,axis,start,end,r,grain,origin):
    def coord(pt,k):
        a=list(pt);a.insert(axis,k);return a
    loft(key,[[coord(p,k) for p in path] for k in (start,end)],r,grain,origin)
def dado(key,t,length):
    side='Side' in key
    sign=-1 if side and key.endswith('2') else 1
    def clear_post(l,h,margin=.091):
        if not side:return [(l,h)]
        return [(a,b) for a,b in [(l,min(h,-.02-margin)),(max(l,-.02+margin),h)] if b-a>.004]
    def strip(points):
        path=[(sign*x,y) if side else (y,x) for x,y in points]
        for l,h in clear_post(-length,length):
            cut(key,path,2 if side else 0,l,h,.00165,2 if side else 0,t)
    if key.startswith('Cap'):
        # Single cap plank; convex front roundover without a cove.
        strip([(-.025,-.031),(.041,-.031),(.047,-.025),(.047,.015),(.041,.021),(-.025,.021)])
        return
    strip([(-.0125,-.46),(.042,-.46),(.042,-.378),(.038,-.367),(.031,-.36),(-.0125,-.36)])
    # Broad frieze beneath the cap, and a set-back closure behind the boards.
    strip([(-.0125,.348),(.029,.348),(.034,.353),(.034,.425),(.036,.429),(-.0125,.429)])
    strip([(-.0125,-.36),(.009,-.36),(.009,.348),(-.0125,.348)])
    n=round(length*2/.132)
    edges=np.linspace(-length,length,n+1)
    edges[1:-1]+=[rng.uniform(-.013,.013) for _ in range(n-1)]
    for l,h in [pair for a,b in zip(edges,edges[1:]) for pair in clear_post(a,b)]:
        if h-l<.012:continue
        face=rng.uniform(.0265,.0305)
        cup=rng.uniform(-.00046,.0008)
        rake=rng.uniform(-.00087,.00087)
        ease=rng.uniform(.00065,.00165)
        left,right=[rng.triangular(.00016,.0019,.00036) for _ in range(2)]
        rows=[]
        for y in np.linspace(-.36,.348,7):
            q=(y+.36)/.708
            u=l+left*(.72+.6*q)
            v=h-right*(1.27-.54*q)
            def offset(r):
                return face+cup*(1-r*r)+rake*r*(q+.45)+.00039*sin(q*pi)
            shape=[(.009,u),(.009,v),(offset(1)-ease,v)]
            for r in np.linspace(1,-1,9):
                shape.append((offset(r),(u+v)/2+r*((v-u)/2-ease)))
            shape.append((offset(-1)-ease,u))
            rows.append([(sign*x,y,z) if side else (z,y,x) for x,z in shape])
        loft(key,rows,.00031,1,t)

# Neighbouring boards share a cutting line. Each edge retreats independently.
stock_rows={}
for path,mat,buf,xf in stock:
    if mat!='Floor':continue
    xy=np.reshape(buf,(-1,8))[:,[0,2]]+np.array(xf)[[9,11]]
    stock_rows.setdefault(xf[9],[]).append((xy[:,1].min(),xy[:,1].max(),path.split('/')[-1]))
layout={}
plan=Random(178)
bound=np.linspace(-2.15,2.15,len(stock_rows)+1)
bound[1:-1]+=[plan.uniform(-.012,.012) for _ in bound[1:-1]]
for i,x in enumerate(sorted(stock_rows)):
    row=sorted(stock_rows[x])
    cuts=[-2.05]+[np.clip((a[1]+b[0])*.5+plan.uniform(-.29,.29),a[0]+.43,b[1]-.43) for a,b in zip(row,row[1:])]+[3.05]
    for k,(_,_,name) in enumerate(row):
        layout[name]=(bound[i],bound[i+1],cuts[k],cuts[k+1])
feet=np.asarray(json.loads((root/'Footings.json').read_text()))
def board(key,t,a):
    l,r,b,e=layout[key]
    l-=t[0];r-=t[0];b-=t[2];e-=t[2]
    g=Random('sawn-'+key)
    b+=g.uniform(.00018,.00144)
    e-=g.uniform(.00018,.00144)
    assert e-b>.18
    left,right=[.00014+.00198*g.random()**2.4 for i in range(2)]
    roll=g.uniform(-.00067,.00076)
    skew=g.uniform(-.00073,.00073)
    cup=g.uniform(-.00069,.00068)
    crown=g.uniform(-.00048,.00048)
    height=g.uniform(-.00042,.00021)
    lift=g.uniform(.00056,.00139) if g.random()<.32 else 0.
    corner=g.choice([-1,1]);start=g.choice([True,False])
    flaw=g.uniform(.08,.92)
    bite=g.uniform(.0006,.0019) if g.random()<.34 else 0.
    rows=[]
    for z in np.r_[b,np.linspace(b+.00087,e-.00087,max(7,round((e-b)/.070))),e]:
        q=(z-b)/(e-b)
        u=l+left*(.68+.61*q)+.00024*sin(pi*q)
        v=r-right*(1.32-.65*q)
        chip=bite*exp(-((q-flaw)/.069)**2)
        def level(w):
            d=(z-b if start else e-z)
            up=lift*exp(-d/.119)*((1+w*corner)*.5)**3
            xy=np.array([t[0]+u+(v-u)*(.5+.5*w),t[2]+z])
            distance=np.sqrt(np.min(np.sum((feet-xy)**2,axis=1)))
            fade=min(1.,max(0.,(distance-.090)/.137))
            fade=fade*fade*(3.-2.*fade)
            displacement=height+roll*w+skew*(q-.5)*w+cup*(w*w-.38)+crown*sin(pi*q)+up
            return .01+fade*displacement-(.00066 if z==b or z==e else 0)
        edge=.00065+.00037*sin(3*q+left*3700)
        points=[(u,-.01),(v,-.01),(v,level(1)-edge-chip*.64)]
        for w in np.linspace(1,-1,9):
            points.append((u+edge+(1+w)*.5*(v-u-2*edge-chip),level(w)))
        points.append((u,level(-1)-edge))
        rows.append([(x,y,z) for x,y in points])
    loft(key,rows,0,2,t)
    mesh=jobs[-1][0].data
    # Smooth the cupped field only. Split side/end normals at the edge breaks.
    for f in mesh.polygons:
        f.use_smooth=f.normal.z>.92
for p,m,v,t in stock:
    key=p.split('/')[-1]
    a=np.reshape(v,(-1,8))[:,:3]
    if '/Wainscot/' in p:dado(key,t[9:],a[:,2 if 'Side' in key else 0].max())
    if m=='Floor':board(key,t[9:],a)
    if 'TrussPost' in key:
        rings=[]
        for y,r in [(-1.3,.091),(.57,.091),(.58,.095),(.585,.103),(.59,.106),(.638,.106),(.644,.102),(.648,.091),(1.3,.091)]:
            rings.append([(x*r,y,z*r) for x,z in [(-1,-1),(-1,1),(1,1),(1,-1)]])
        loft(key,rings,.0026,1,t[9:])
        jobs[-1][0].scale.z=t[4]
# Scribe the timber cross sections in the installed room, then return to each local axis.
beam_frames={}
slope=.482018709/.829072118
bottom=3.26782274+1.03026867*slope-.08*(.71471733+.5591417*slope)
for p,m,v,t in stock:
    key=p.split('/')[-1]
    basis=np.reshape(t[:9],(3,3))
    if key.startswith(('WallPlate','RidgeBeam','Rafter','KingPost','CollarTie')):
        x,y,z=t[9:]
        thick=.065
        grain=0
        if key.startswith('Rafter'):
            side=np.sign(x)
            line=lambda u:bottom-slope*u
            seat=(bottom-2.70004)/slope
            path=[(side*u,h) for u,h in [(.09004,line(.09004)),(seat,2.70004),(2.102,2.70004),(2.102,line(2.102)+.166),(.09004,line(.09004)+.166)]]
        elif key=='CollarTie':
            a,b=[(bottom-h)/slope-.00005 for h in (3.3207,3.4586)]
            path=[(-a,3.3207),(a,3.3207),(b,3.4586),(-b,3.4586)]
            thick=.07
        elif key=='KingPost':
            path=[(-.065,3.45864),(.065,3.45864),(.065,3.71716),(-.065,3.71716)]
            grain=1
        else:
            w=.09 if key=='RidgeBeam' else .08
            low,high=(3.7172,3.9241) if key=='RidgeBeam' else (2.54,2.70)
            path=[(x-w,low),(x+w,low),(x+w,high),(x-w,high)]
            grain=2;thick=2.55
        cut(key,path,2,z-thick,z+thick,rng.uniform(.0021,.0038),grain,(0,0,0))
        beam_frames[key]=(basis,t[9:])
    if key.startswith('TrussPost'):
        side=np.sign(t[9])
        ob=next(ob for ob,name,*_ in jobs if name==key)
        for vert in ob.data.vertices:
            if vert.co.z>1.28:vert.co.z=(2.53996-t[10])/basis[1,1]

# Trim arch stock at the face of the post. Cap the cut in the same mesh.
for p,m,v,t in stock:
    if '/Timber/ArchBrace' not in p:continue
    key=p.split('/')[-1]
    mat=np.reshape(t[:9],(3,3))
    pts,ix=np.unique(np.reshape(v,(-1,8))[:,:3].round(6),axis=0,return_inverse=True)
    xyz=pts@mat+t[9:]
    sign=1 if t[9]<0 else -1
    # Recover the outer cheek contour only. Discard the old recessed return entirely.
    edges={}
    for f in ix.reshape(-1,3):
        if min(pts[f,2])<.06099:continue
        for i in range(3):
            e=tuple(sorted((f[i-1],f[i])))
            edges[e]=edges.get(e,0)+1
    nbr={}
    for (a,b),count in edges.items():
        if count==1:
            nbr.setdefault(a,[]).append(b);nbr.setdefault(b,[]).append(a)
    seq=[min(nbr)]
    while True:
        nxt=next(k for k in nbr[seq[-1]] if k not in seq[-2:])
        if nxt==seq[0]:break
        seq.append(nxt)
    assert len(seq)==len(nbr)
    path=xyz[seq,:2]
    for axis,limit in [((-sign,0),1.95896),((-sign*slope,1),bottom-.00004),((0,1),3.32066),((sign,0),-1.38),((0,-1),-2.232)]:
        new=[]
        for a,b in zip(np.roll(path,1,axis=0),path):
            u=a@axis-limit;w=b@axis-limit
            if (u<0)!=(w<0):new.append(a+(b-a)*u/(u-w))
            if w<=0:new.append(b)
        path=np.array(new)
    # Remove a short chord next to the saw cut to leave room for the roundover.
    path=np.array([pt for pt in path if not 1.380001<abs(pt[0])<1.391 and not 2.232001<pt[1]<2.244])
    assert np.ptp(path[:,1])>.74 and np.ptp(path[:,0])>.45,key
    cut(key,path,2,t[11]-.061,t[11]+.061,.0024,1,(0,0,0))
    ob=jobs[-1][0]
    for f in ob.data.polygons:f.use_smooth=True
    for e in ob.data.edges:
        i,j=e.vertices
        if abs(ob.data.vertices[i].co.y-ob.data.vertices[j].co.y)<.0001:e.use_edge_sharp=True
    ob.modifiers[0].profile=.5
    ob.modifiers[0].segments=5
    jobs[-1]=(ob,key,1,[.28,.2])
for top in (1.435,1.851):
    base=top-.028
    pos=(-2.15,.048,-1.526)
    cut('Shelf',[(0,base),(.255,base),(.263,base+.005),(.27,base+.014),(.27,top),(0,top)],2,-.41,.41,.0023,2,pos)
    for z in (-.315,.315):
        profile=[(0,base),(.23,base),(.23,base-.014)]
        for u in np.linspace(.04,1,30):
            profile.append((.23-.209*sin(u*pi/2),base-.014-.161*(1-cos(u*pi/2))))
        profile.append((0,base-.175))
        cut('Shelf',profile,2,z-.016,z+.016,.0022,1,pos)
def hide(levels):
    rings=[]
    for h,r in levels:
        row=[]
        for i in range(4):
            for a in np.linspace(i*pi/2,(i+1)*pi/2,17):
                x=325*(1 if i in (0,3) else -1)+(46+r)*cos(a)
                z=177*(1 if i<2 else -1)+(46+r)*sin(a)
                row.append((x*.001,h*.001,z*.001))
            for u in np.linspace(0,1,39)[1:-1]:
                j=1 if i<2 else -1
                x,z=(j*325*(1-2*u),j*(223+r)) if i%2==0 else (-j*(371+r),j*177*(1-2*u))
                if 42<h<167:
                    f=sin(pi*(h-42)/125)**2*sin(pi*u)**2
                    if i%2==0:z+=j*f*(1.8*sin(13*u+ h*.023)-2.6*exp(-((u-.42)*14)**2))
                    else:x-=j*f*(1.6+.7*sin(u*18))
                row.append((x*.001,h*.001,z*.001))
        rings.append(row)
    loft('Hide',rings,0,0,(1.32,0,1.61),True)
hide([(11,-24),(12,-17),(15,-10),(20,-5),(27,-1.6),(36,0),(39,0),(41,-.55),(43,0)]+[(h,0) for h in range(48,167,7)]+[(167,0),(171,-1),(173,-3)])
hide([(187,-1),(190,1),(205,1),(226,1),(231,1),(234,2.6),(239,2.6),(241,1),(249,0),(257,-3),(264,-9),(270,-17),(272,-25)])

# Matched pair of arch liners. Tangent fillets on the two exposed rims.
section=[]
for r,z,start in [(.616,-.020,pi),(.625,-.020,1.5*pi),(.625,.090,0),(.616,.090,.5*pi)]:
    for angle in np.linspace(start,start+.5*pi,5):
        section.append((r+.002*cos(angle),z+.002*sin(angle)))
rings=[[(r*cos(a),2.34+max(.0035,r*sin(a)),z) for r,z in section] for a in np.linspace(0,pi,161)]
loft('Intrados',rings,0,1,(0,0,0),True)

def export():
    out={}
    with bpy.context.temp_override(scene=rs,view_layer=rs.view_layers[0]):
        dg=bpy.context.evaluated_depsgraph_get()
        for ob,key,grain,off in jobs:
            mesh=bpy.data.meshes.new_from_object(ob.evaluated_get(dg))
            ob.modifiers.clear()
            old=ob.data;ob.data=mesh;bpy.data.meshes.remove(old)
            bm=bmesh.new();bm.from_mesh(mesh)
            assert all(e.is_manifold and e.is_contiguous for e in bm.edges) and bm.calc_volume(signed=True)>0,key
            bm.free()
            uv=mesh.uv_layers.new()
            pts=np.array([tuple(v.co) for v in mesh.vertices])[:,[0,2,1]]*[1,1,-1]
            if key in beam_frames:
                matrix,origin=beam_frames[key]
                pts=(pts-origin)@np.linalg.inv(matrix)
            for poly in mesh.polygons:
                skip=np.argmax(np.abs(np.array(poly.normal)[[0,2,1]]))
                axes=sorted([i for i in range(3) if i!=skip],key=lambda j:j==grain)
                scale=.54 if key=='Hide' else (1.91 if key.startswith('Plank') else 1.24)
                for k in poly.loop_indices:uv.data[k].uv=pts[mesh.loops[k].vertex_index,axes]/scale+off
            data=out.setdefault(key,[])
            for tri in mesh.loop_triangles:
                assert tri.area>1e-12,key
                for k in reversed(tri.loops):
                    x,y,z=pts[mesh.loops[k].vertex_index]
                    a,c,b=mesh.corner_normals[k].vector
                    normal=np.array([a,b,-c])
                    if key in beam_frames:
                        normal=normal@matrix.T
                        normal/=np.linalg.norm(normal)
                    data.extend((x,y,z,*uv.data[k].uv,*normal))
    bpy.data.libraries.write(str(root/'AgedOak.blend'),{rs},fake_user=True,compress=True)
    (root/'AgedOak.json').write_text(json.dumps(out,separators=(',',':')))
    print(len(jobs),'closed parts',len(out),'groups',sum(map(len,out.values()))//24,'triangles')
export()

