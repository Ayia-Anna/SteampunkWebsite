"""Background Blender. Work in metre-scale Godot local space then rotate the whole assembly for Blender."""
import bpy,bmesh,json,math,re,random,os,sys
import numpy as np
from pathlib import Path
from mathutils import Matrix,Vector
from math import pi,sin,cos
D=Path('../SteampunkArt/SourceArt/Furnishing')
survey=json.loads((D/'survey.json').read_text())
orig=np.fromfile(D/'original.bin',dtype='<f4')
rng=random.Random(631)
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.context.preferences.filepaths.save_version=0
def xf(a):
    return Matrix([a[i:i+3]+[int(i==9)] for i in range(0,12,3)]).transposed()
def keep(p,n,m):
    if '/Outside/' in p or '/Rugs/' in p or m in ['Steam','Curtain','Fabric']:return True
    if '/Curtains/' in p and n in ['Braid','Cord','Hem','Selvedge','Tassel']:return True
    if '/CoatHooks/' in p and m in ('Coat','Leather'):return True
    if '/Satchel/' in p and m=='Leather' or '/HatShelf/' in p and n in ('Felt','Band'):return True
    return n in ('Cushion','Pad','WoolThrow','Filling','Pillow','Duvet','Mattress','BoundEdge','Piping','Feather')
def material(p,n,m):
    if n in ('Soil','Earth','Compost'):return 'Soil'
    if '/TeaService/' in p and m=='Paper' or n in ('Enamel','Dial'):return 'Ivory'
    if n=='Tea':return 'Tea'
    if n in ('Jar','Bottle','Vial') and m not in ('Iron','Glass'):return 'Amber'
    if n=='Foliage' or n=='Leaflet':return 'Leaf'
    if '/Volume' in p and n in ('Cover','Spine','Binding'):return ['Cordovan','Leather','Indigo'][sum(map(ord,p.rsplit('/',1)[0]))%3]
    return dict(WoodDark='Walnut',Wainscot='Sapele',Book='Cordovan',Felt='Indigo',Coat='Umber',WindowFrame='Oak',Wall='Indigo',Plant='Stem',Terracotta='Clay').get(m,m)
def box(dim,center=(0,0,0),radius=.004):
    bm=bmesh.new()
    bmesh.ops.create_cube(bm,size=1)
    for v in bm.verts:v.co=Vector([center[k]+dim[k]*v.co[k] for k in range(3)])
    bmesh.ops.bevel(bm,geom=list(bm.edges),offset=min(radius,min(dim)*.115,.0032),segments=5 if max(dim)>.09 else 3,affect='EDGES')
    bmesh.ops.triangulate(bm,faces=list(bm.faces))
    v=[tuple(a.co) for f in bm.faces for a in f.verts]
    bm.free()
    return np.array(v)
def turn(profile,N=32,c=(0,0,0)):
    a=np.arange(N)*2*pi/N
    row=np.array([np.stack((r*np.cos(a),a*0+y,r*np.sin(a)),1) for r,y in profile])
    u=row[:-1]; v=row[1:]; b=np.roll(u,-1,1); d=np.roll(v,-1,1)
    return np.stack((u,v,b,b,v,d),2).reshape(-1,3)+c
def sphere(rx,ry,rz,c=(0,0,0),N=20):
    return turn([(rx*cos(a),ry*sin(a)) for a in np.linspace(-pi/2,pi/2,N//2+1)],N)*[1,1,rz/rx]+c
def cyl(r,h,c=(0,0,0),N=32,top=None):
    t=r if top is None else top
    e=min(r*.12,t*.12,h*.16,.0028)
    H=h/2
    return turn([(0,-H),(r-e,-H),(r-e*.25,-H+.28*e),(r,-H+e),(t,H-e),(t-e*.25,H-e*.28),(t-e,H),(0,H)],N,c)
def tor(R,r,c=(0,0,0),N=40):
    return turn([(R+r*cos(t),r*sin(t)) for t in np.linspace(0,2*pi,10)],N,c)
# Closed section swept along the mitre bisectors of a CCW polygon.
# Each corner has one shared ring, with no end caps inside the join.
def mould(path,z,profile):
    xy=np.asarray(path,float)
    edges=np.roll(xy,-1,0)-xy
    edges/=np.linalg.norm(edges,axis=1)[:,None]
    inward=edges[:,::-1]*[-1,1]
    bis=inward+np.roll(inward,1,0)
    bis/=np.sum(bis*inward,axis=1)[:,None]
    rows=np.array([np.column_stack((xy+off*bis,np.full(len(xy),z+rise))) for off,rise in profile])
    assert np.all(((np.roll(rows[:,:,:2],-1,1)-rows[:,:,:2])*edges).sum(2)>0)
    a=rows;b=np.roll(a,-1,1);c=np.roll(a,-1,0);d=np.roll(c,-1,1)
    return np.stack((a,b,c,c,b,d),2).reshape(-1,3)
def trim(x,y,z,w,h,f=.009):
    path=[(x-w/2,y-h/2),(x+w/2,y-h/2),(x+w/2,y+h/2),(x-w/2,y+h/2)]
    return mould(path,z,f*np.array([(-.5,-.33),(-.5,.09),(-.44,.21),(-.29,.25),(-.23,.39),(-.12,.48),(0,.51),(.14,.48),(.24,.39),(.3,.22),(.49,.15),(.5,-.33)]))
def lancet():
    path=[(-.131,-.679),(.131,-.679),(.131,.595),(0,.682),(-.131,.595)]
    # Shoulder, bead, cove and inner fillet, in millimetres.
    profile=[(-13,-2),(-13,4),(-12,6),(-11,6.5),(-9,6.5),(-8,8),(-7,11),(-5,13),(-3,14),(0,14),(2,13),(4,11),(5,8),(6,6),(8,4.8),(11,4.2),(13,4.4),(14,6),(15,8),(17,9),(19,9),(21,8),(22,6),(22,-2)]
    return mould(path,.021,np.array(profile)*.001)
def stile(r,h):
    return turn([(a*r,(b-.5)*h) for a,b in [(0,0),(.72,0),(.79,.01),(.79,.042),(.71,.052),(.61,.065),(.68,.075),(.7,.085),(.58,.102),(.48,.19),(.64,.58),(.76,.68),(.78,.7),(.77,.714),(.67,.722),(.66,.735),(.9,.752),(1,.785),(.94,.815),(.72,.837),(.73,.85),(.98,.86),(.98,.877),(.8,.89),(.8,1),(0,1)]],28)
def arr():
    i,l=extra
    return orig[i//4:i//4+3*l].reshape(-1,3,3)[:,::-1].reshape(-1,3).copy()
def sprig():
    # Fluted fan-shaped pinnules, folded along the midrib.
    out=[]
    for s in [-1,1]:
        for j in range(6):
            for k in [0,1,2,2,1,3]:
                t=(j+k%2)/6
                u=int(k>=2)
                out.append([s*u*w*.5*(.23+.77*sin(t*2.47)),h*(.12*sin(t*pi)-u*.12+.12*t*t),s*d*.05*u+d*(t-.5)])
            if s<0:out[-6:]=reversed(out[-6:])
    return np.array(out)
def spin(data):
    return data[:,[0,2,1]]*[1,-1,1]
# Parallel transport along a single centreline. Store arc length and azimuth for UVs.
sweep_uv={}
def pipe(points,r,steps=32):
    pts=np.array(points,float)
    dist=np.linalg.norm(np.diff(pts,axis=0),axis=1)
    assert np.min(dist)>1e-6
    arc=np.r_[0,np.cumsum(dist)]
    t=np.gradient(pts,arc,axis=0)
    t/=np.linalg.norm(t,axis=1)[:,None]
    b=np.eye(3)[np.argmin(abs(t[0]))]
    rows=[]
    for o,d,l in zip(pts,t,arc):
        b=b-d*np.dot(b,d)
        b/=np.linalg.norm(b)
        row=[]
        for i in range(steps):
            f=i/steps
            v=o+r*(b*cos(2*pi*f)+np.cross(d,b)*sin(2*pi*f))
            row.append(v)
            sweep_uv[tuple(np.float32(v))]=(f,l,r)
        rows.append(row)
    rows=np.array(rows)
    a=rows[:-1];c=rows[1:];b=np.roll(a,-1,1);d=np.roll(c,-1,1)
    side=np.stack((a,b,c,b,d,c),2).reshape(-1,3)
    caps=[]
    for k,s in [(0,1),(-1,-1)]:
        caps.append(np.stack((np.tile(pts[k],(steps,1)),rows[k],np.roll(rows[k],s,0)),1).reshape(-1,3))
    return np.vstack([side]+caps)
def rounded_path(prefix,r):
    controls=[]
    for key in sorted((q for q in survey if q.startswith(prefix)),key=len):
        spec=survey[key]
        t=spec[4];o=np.array(t[9:]);delta=np.array(t[3:6])*spec[3][1]*.5
        if not controls:controls.append(o-delta)
        assert np.linalg.norm(o-delta-controls[-1])<.00002,key
        controls.append(o+delta)
    if '/BoilerRiser/' in prefix:
        a,b,c=controls[0],controls[-2],controls[-1]
        return pipe([a]+line_arc(a,b,c,.109)+[c+[.064,0,0]],r,48)
    pts=[controls[0]]
    for a,b,c in zip(controls,controls[1:],controls[2:]):
        da=a-b;dc=c-b
        la=np.linalg.norm(da);lc=np.linalg.norm(dc)
        da/=la;dc/=lc
        if da@dc<-.9999:continue
        f=min(.44*la,.44*lc,2.4*r)
        pts.extend(b+f*(da*(1-u)**2+dc*u*u) for u in np.linspace(0,1,25))
    pts.append(controls[-1])
    return pipe(pts,r,32)
def line_arc(start,corner,end,r):
    o=np.array(corner,float)
    a=np.array(start)-o;b=np.array(end)-o
    a/=np.linalg.norm(a);b/=np.linalg.norm(b)
    return [o+r*(a+b-b*cos(t)-a*sin(t)) for t in np.linspace(0,pi/2,25)]
def bow(top,z):
    a=(-.48,0,z);b=(-.48,top,z);c=(.48,top,z);d=(.48,0,z)
    return pipe([a]+line_arc(a,b,c,.082)+line_arc(b,c,d,.082)+[d],.024,40)
def closed_bottle(r,h):
    # Rolled mouth, rounded shoulder and recessed bottom. Inner surface returns to the heel.
    shoulder=h-.061
    profile=[(0,.004),(.031,.004),(.038,.001),(.042,.001),(.045,.003),(r,.007),(r,shoulder)]
    for t in np.linspace(0,1,20)[1:]:
        profile.append((r+(.021-r)*t*t*(3-2*t),shoulder+.031*t))
    profile.extend([(.021,h-.011),(.022,h-.009),(.024,h-.008),(.024,h-.003),(.023,h-.001),(.021,h),(.019,h),(.018,h-.002),(.018,h-.03)])
    for t in np.linspace(1,0,20)[1:]:
        profile.append((r-.003+(.021-r)*t*t*(3-2*t),shoulder+.031*t))
    profile.extend([(.043,.011),(.041,.008),(.034,.007),(0,.007)])
    return turn(profile,64)
def objmesh(v,mat,tag,atlas=None):
    if len(v)<3:return
    if '/Bed/' in p:
        # Shorten only the straight uprights. Preserve elbows, sockets and the foot rail.
        xyz=v@np.array(world)[:3,:3].T+np.array(world)[:3,3]
        drop=.05*((xyz[:,2]<-.5)&(xyz[:,1]>.68))
        v=v-drop[:,None]*np.linalg.inv(np.array(world)[:3,:3])[:,1]
    mesh=bpy.data.meshes.new(tag)
    mesh.from_pydata(v.tolist(),[],np.arange(len(v)).reshape(-1,3).tolist())
    bm=bmesh.new();bm.from_mesh(mesh)
    bmesh.ops.remove_doubles(bm,verts=list(bm.verts),dist=.000002)
    bm.normal_update()
    if (tag=='Sweep' and '/PedestalTable/' in p) or tag in ('CombCrest','BackTurn','TurnedLeg','SaddleSeat') or tag in ('Porcelain','Bib','Handwheel') and ('/TeaService/' in p or p.endswith('/Tap')):
        assert all(e.is_manifold and e.is_contiguous for e in bm.edges),p
        assert bm.calc_volume(signed=True)>0,p
    for f in bm.faces:f.smooth=True
    for e in bm.edges:e.smooth=e.is_manifold and e.calc_face_angle()<.82
    bm.to_mesh(mesh);bm.free()
    if not mesh.polygons:return
    if mat in ('Walnut','Sapele','Oak'):
        mesh.update()
        # Preserve flat stock faces. Rolled lips and turned profiles keep smooth normals.
        custom=[(0.,0.,0.)]*len(mesh.loops)
        for face in mesh.polygons:
            if max(map(abs,face.normal))>.999999 and face.area>1e-5:
                for k in face.loop_indices:custom[k]=tuple(face.normal)
        mesh.normals_split_custom_set(custom)
    uv=mesh.uv_layers.new()
    L=len(mesh.loops)
    idx=np.empty(L,'i');mesh.loops.foreach_get('vertex_index',idx)
    pos=np.empty(len(mesh.vertices)*3,'f');mesh.vertices.foreach_get('co',pos)
    q=pos.reshape(-1,3)[idx]
    norm=np.empty(len(mesh.polygons)*3,'f');mesh.polygons.foreach_get('normal',norm)
    ax=np.abs(norm.reshape(-1,3)).argmax(1).repeat(3)
    grain=np.ptp(q,axis=0).argmax()
    coord=np.zeros((L,2),'f')
    for f in range(3):
        axes=sorted([i for i in range(3) if i!=f],key=lambda i:i==grain)
        coord[ax==f]=q[ax==f][:,axes]
    if tag in ('BackTurn','TurnedLeg','SocketFoot','SaddleSeat') or tag==n and n!="Moulding" and (kind in ['CylinderMesh','TorusMesh'] or n in ['Bottle','Flask_A','CopperDrum','WalnutBase','Vessel','Flue','Leg','Spindle','Reflector']):
        radial=q[:,[0,2]].copy()
        if tag in ('BackTurn','TurnedLeg','SocketFoot'):
            for level in np.unique(q[:,1]):
                ring=q[:,1]==level
                radial[ring]-=.5*(radial[ring].min(0)+radial[ring].max(0))
        rad=np.linalg.norm(radial,axis=1)
        u=np.arctan2(radial[:,1],radial[:,0]).reshape(-1,3)
        u[(np.ptp(u,axis=1)>pi)[:,None] & (u<0)]+=2*pi
        idx=abs(norm.reshape(-1,3)[:,1]).repeat(3)<.94
        coord[idx,0]=u.ravel()[idx]*max(.002,np.median(rad))
        coord[idx,1]=q[idx,1]
    if tag in ('Moulding','Beading','Bolection','DoorLip'):
        # Follow each rail's tangent. Keep a crisp change of grain at the mitre.
        tri=q.reshape(-1,3,3)
        e=np.roll(tri,-1,1)-tri
        along=e[np.arange(len(e)),np.linalg.norm(e,axis=2).argmax(1)]
        along/=np.maximum(np.linalg.norm(along,axis=1,keepdims=True),1e-8)
        along*=np.where(along[np.arange(len(e)),abs(along).argmax(1)]<0,-1,1)[:,None]
        across=np.cross(norm.reshape(-1,3),along)
        coord=np.stack(((q*across.repeat(3,0)).sum(1),(q*along.repeat(3,0)).sum(1)),1)
    if sweep_uv:
        # End caps retain planar UVs. Unwrap each side triangle across the angular seam.
        tube=np.array([sweep_uv.get(tuple(point),(-1,0,0)) for point in q])
        take=(tube[:,0].reshape(-1,3)>=0).all(1)
        f=tube[:,0].reshape(-1,3)
        f[(np.ptp(f,axis=1)>.5)[:,None] & (f<.5)]+=1
        sel=take.repeat(3)
        coord[sel,0]=f.ravel()[sel]*tube[sel,2]*2*pi
        coord[sel,1]=tube[sel,1]
        sweep_uv.clear()
    scale={'Walnut':1.14,'Sapele':1.18,'Copper':.53,'Paper':.36,'Leaf':.11,'Soil':.19,'Leather':.44}.get(mat,.33)
    if tag=='Gatherings':
        mat='Deckle'
        height=np.ptp(q,axis=0).argmin()
        u,v=[k for k in range(3) if k!=height]
        # Continuous edge coordinates, independent of the bevel normal.
        coord[:,0]=q[:,u]+q[:,v]
        coord[:,1]=q[:,height]+.004*(q[:,u]-q[:,v])
        top=np.abs(norm.reshape(-1,3)[:,height]).repeat(3)>.99999
        coord[top]=q[top][:,[u,v]]
        scale=.131
    coord/=scale
    coord+=np.array([rng.random(),rng.random()])
    if atlas is not None:
        assert len(atlas)==L
        coord=np.array(atlas[:,:2],dtype='f')
    uv.data.foreach_set('uv',coord.ravel())
    ob=bpy.data.objects.new(tag,mesh)
    if atlas is not None and mat=='Leaf':
        per_vertex=np.ones(len(mesh.vertices),'f')
        per_vertex[idx]=atlas[:,2]
        mesh.attributes.new('vigour','FLOAT','POINT').data.foreach_set('value',per_vertex)
    ob['part']=p
    ob['finish']=mat
    ob['noise']=rng.uniform(.83,1.)
    # Blender object transforms cannot retain shear from rotated non-uniform parents.
    loc,rot,stretch=(axis@world).decompose()
    frame=Matrix.LocRotScale(loc,rot,stretch)
    ob.matrix_world=frame
    mesh.transform(frame.inverted()@axis@world)
    mesh.update()
    group=p.split('/')[2]
    col=bpy.data.collections.get(group)
    if col is None:
        col=bpy.data.collections.new(group);bpy.context.scene.collection.children.link(col)
    col.objects.link(ob)
    m=bpy.data.materials.get(mat) or bpy.data.materials.new(mat)
    mesh.materials.append(m)
def bezier(a,b,c,d):
    t=np.linspace(0,1,29)[:,None]
    return (1-t)**3*np.array(a)+3*t*(1-t)**2*np.array(b)+3*t*t*(1-t)*np.array(c)+t**3*np.array(d)

def aligned(mesh,direction,origin):
    return mesh@np.array(Vector((0,1,0)).rotation_difference(Vector(direction).normalized()).to_matrix()).T+origin

def profile_mm(rows,N=64):
    return turn(np.array(rows)*.001,N)

def add_lamp():
    # Head and body share the survey pivot, not the individual blockout axes.
    if '/Head/' in p:
        if n=='Bulb':
            objmesh(profile_mm([(0,-217),(9,-216),(17,-213),(24,-207),(29,-199),(31,-188),(30,-180),(27,-172),(20,-164),(15,-155),(14,-144),(0,-144)]),'Bulb','Opal')
        if n=='Socket':
            objmesh(profile_mm([(0,-151),(15,-151),(16,-147),(16,-128),(19,-124),(20,-118),(20,-95),(0,-95)]),'Ivory','Ceramic')
            for y in [-.146,-.141,-.136,-.131]:objmesh(tor(.016,.0015,(0,y,0)),'Bronze','Thread')
            objmesh(profile_mm([(0,-103),(28,-103),(30,-99),(30,-90),(27,-86),(26,-53),(28,-50),(28,-45),(20,-40),(17,-36),(14,-22),(12,-14),(0,-14)]),'Bronze','Burner')
            for y,r in [(-.052,.026),(-.087,.027),(-.039,.019)]:objmesh(tor(r,.002,(0,y,0),64),'Brass','Collar')
            for j in range(18):
                a=j*pi/9
                objmesh(sphere(.003,.008,.0009,N=16)@np.array(Matrix.Rotation(a,3,'Y')).T+[.026*sin(a),-.068,.026*cos(a)],'Black','Vent')
        if n=='Reflector':
            shell=[(117,-195),(115,-188),(111,-178),(105,-167),(97,-156),(87,-145),(75,-135),(63,-127),(49,-120),(35,-115),(32,-111),(32,-103),(35,-101),(35,-97),(28,-97)]
            objmesh(profile_mm(shell,96),'Brass','Bell')
            objmesh(profile_mm([(28,-97),(28,-112),(31,-117)]+[(r-3,y-1) for r,y in shell[9::-1]]+[(117,-195)],96),'Bronze','SpunLining')
            objmesh(tor(.1155,.0032,(0,-.195,0),96),'Bronze','Hem')
            objmesh(tor(.112,.0011,(0,-.181,0),96),'Brass','Chase')
        return
    if n!='Base':return
    objmesh(profile_mm([(0,0),(101,0),(105,2),(107,5),(107,12),(104,16),(96,19),(95,24),(92,28),(87,30),(0,30)],96),'Walnut','Plinth')
    objmesh(profile_mm([(0,29),(89,29),(90,31),(87,34),(62,36),(53,38),(43,42),(36,47),(30,54),(26,63),(23,75),(23,80),(18,84),(0,84)]),'Brass','Foot')
    for y,r in [(.009,.107),(.024,.095),(.037,.058),(.075,.023),(.087,.017),(.29,.015),(.352,.012)]:
        objmesh(tor(r,.0018,(0,y,0),64),'Brass','Bead')
    objmesh(profile_mm([(0,80),(18,80),(18,92),(15,96),(13,104),(13,276),(16,279),(16,293),(14,296),(11,299),(11,365),(0,365)]),'Bronze','Telescope')
    objmesh(cyl(.009,.009,(.066,.04,.018)),'Bronze','SwitchBase')
    objmesh(cyl(.004,.017,(.066,.05,.018)),'Brass','Switch')
    objmesh(sphere(.006,.007,.006,(.066,.06,.018)),'Black','Knob')
    start=np.array([0,.383,0]);end=np.array([.193,.495,.038])
    d=end-start
    axis_arm=np.cross(d,[-.407,.874,-.267]);axis_arm/=np.linalg.norm(axis_arm)
    for pt in [start,end]:
        for radius,length,offset,finish in [(.024,.036,0,'Bronze'),(.021,.005,.019,'Brass'),(.021,.005,-.019,'Brass'),(.013,.009,.025,'Bronze'),(.013,.009,-.025,'Bronze'),(.007,.012,.033,'Brass'),(.007,.012,-.033,'Brass')]:
            objmesh(aligned(cyl(radius,length,N=40),axis_arm,pt+offset*axis_arm),finish,'Knuckle')
    L=np.linalg.norm(d)
    objmesh(aligned(cyl(.0105,L-.038,N=40),d,(start+end)/2),'Brass','Arm')
    for t in [.13,.87]:objmesh(aligned(cyl(.014,.013),d,start+d*t),'Bronze','Stop')

def add_instrument():
    if n!='Instrument_Core':return
    objmesh(profile_mm([(0,-230),(64,-230),(68,-227),(68,-222),(64,-219),(58,-218),(57,-214),(54,-211),(43,-207),(40,-204),(0,-204)]),'Walnut','Socle')
    objmesh(tor(.064,.0018,(0,-.219,0),64),'Brass','Inlay')
    objmesh(profile_mm([(0,-205),(41,-205),(41,-201),(34,-199),(25,-196),(18,-190),(12,-181),(9,-163),(9,-149),(13,-145),(13,-141),(9,-139),(9,-128),(15,-125),(15,-118),(11,-114),(0,-114)]),'Bronze','Pedestal')
    for y,r in [(-.182,.012),(-.143,.013),(-.123,.015)]:objmesh(tor(r,.0016,(0,y,0)),'Brass','Bead')
    # Fixed graduated meridian, rotating cage, and an independent equatorial band.
    front=np.array([.93,0,.368]);front/=np.linalg.norm(front)
    polar=np.array([-.368*.4,np.sqrt(.84),.93*.4]);polar/=np.linalg.norm(polar)
    cross=np.cross(front,polar)
    def hoop(radius,w,h,normal,metal):
        R=radius
        band=profile_mm([(R-w,-h),(R+w-1,-h),(R+w,-h+1),(R+w,h-1),(R+w-1,h),(R-w,h),(R-w,-h)],112)
        objmesh(aligned(band,normal,[0,0,0]),metal,'Armilla')
    hoop(112,5,3,front,'Bronze')
    hoop(96,3,2.3,cross,'Brass')
    hoop(83,2,6,polar,'Brass')
    for j in range(72):
        a=j*pi/36
        radial=polar*cos(a)+cross*sin(a)
        length=.007 if j%6==0 else .004 if j%3==0 else .002
        frame=np.stack([np.cross(radial,front),radial,front])
        objmesh(box((.0013,length,.00055),radius=.00012)@frame+radial*(.108+length*.5)+front*.003,'Brass','Division')
    for sign in [-1,1]:
        objmesh(aligned(cyl(.006,.015),polar,sign*polar*.105),'Brass','Bearing')
        objmesh(aligned(cyl(.005,.009),polar,sign*polar*.119),'Bronze','Cap')
        objmesh(aligned(cyl(.002,.014),front,sign*front*.089),'Bronze','Trunnion')
    objmesh(aligned(cyl(.0025,.198),polar,[0,0,0]),'Brass','Spindle')
    objmesh(sphere(.029,.029,.029,N=48),'Copper','Sun')
    objmesh(aligned(tor(.029,.0012),polar,[0,0,0]),'Brass','Equator')
    for sign in [-1,1]:objmesh(aligned(cyl(.006,.007),polar,sign*polar*.031),'Bronze','Pole')

for source in ['bindery.py','glasshouse.py','cabinet.py','atelier.py','windsor.py','hangers.py','workshop.py','pipekit.py','casework.py']:
    exec(Path(__file__).with_name(source).read_text())
included=set()
axis=Matrix.Rotation(pi/2,4,'X')
for p,(kind,info,c,size,tr,wt,extra,gi,cast) in survey.items():
    n=p.split('/')[-1].rstrip('0123456789')
    m=info[0].replace('M_WB_','').split(' ')[0]
    if keep(p,n,m):continue
    included.add(p)
    world=xf(wt)
    if '/TravelCase/' in p and (n in ('Rest','Sphere') or '/Volume' in p):
        world=Matrix.Translation((0,-.085,0))@world
    if '/ArticulatedLamp/' in p:
        world=world@xf(tr).inverted()
        add_lamp()
        continue
    if n.startswith('Instrument_'):
        add_instrument()
        continue
    if '/TeaService/' in p and n=='Tea':continue
    mat=material(p,n,m)
    w,h,d=size
    if casework() or fitting() or pipekit() or windsor() or atelier() or cabinet() or botanical() or sconce() or library():continue
    r=w/2
    pieces=[]
    def add(v,finish,tag):pieces.append((v,finish,tag))
    if kind=='BoxMesh':
        v=box(size,c,.009 if n in ('Back','Top','Seat','Body','Foot','Cap') else .004)
    if kind=='ArrayMesh':v=arr()
    if kind=='CylinderMesh':
        a,b=extra
        v=cyl(a,h,N=10 if r<.004 else 18 if r<.022 else 36 if r<.09 else 72,top=b)
    if kind=='SphereMesh':
        v=sphere(r,h/2,d/2,N=10 if r<.009 else 20 if r<.045 else 40)
    if kind=='TorusMesh':
        a,b=extra
        v=tor((a+b)/2,(b-a)/2,N=24 if r<.024 else 48 if r<.1 else 80)
    if '/PedestalTable/' in p and n=='Column':
        # Six flats below the turned stem, alternating faces receive the three feet.
        v=cyl(.066,.102,(0,.127-.375,0),6)
        theta=pi/6
        v=v@np.array([[cos(theta),0,sin(theta)],[0,1,0],[-sin(theta),0,cos(theta)]])
        add(turn([(r,y-.375) for r,y in [(0,.178),(.053,.178),(.056,.181),(.056,.187),(.054,.190),(.049,.193),(.048,.201),(.050,.206),(.048,.212),(.044,.22),(.039,.252),(.036,.34),(.034,.534),(.036,.58),(.04,.60),(.048,.61),(.05,.615),(.05,.622),(.047,.625),(.048,.63),(.067,.64),(.068,.6465),(0,.6465)]],64),mat,'Baluster')
    if '/PedestalTable/' in p and n=='Sweep':
        # Arc between a vertical shoulder and a horizontal pad. End sections
        # fit entirely inside their seats, with no overlap between neighbours.
        P=np.array([[.066*cos(pi/6),.128,0],[.153,.128,0],[.265,.119,0],[.265,.0355,0]])
        A=np.arange(32)*2*pi/32
        rings=[]
        for t in np.linspace(0,1,33):
            s=1-t
            mid=np.array([s**3,3*s*s*t,3*s*t*t,t**3])@P
            tangent=np.array([s*s,2*s*t,t*t])@np.diff(P,axis=0)
            normal=np.cross([0,0,1],tangent);normal/=np.linalg.norm(normal)
            u=(.030-.014*sin(pi*t)-.003*t)*np.cos(A)
            z=(.024-.006*sin(pi*t))*np.sin(A)
            rings.append(mid+np.outer(u,normal)+np.outer(z,[0,0,1]))
        a=np.array(rings[:-1]);b=np.array(rings[1:])
        e=np.roll(a,-1,1);f=np.roll(b,-1,1)
        shell=np.stack([a,e,b,b,e,f],2).reshape(-1,3)
        caps=[np.stack([np.tile(P[j],(32,1)),rings[j],np.roll(rings[j],1 if j==0 else -1,0)],1).reshape(-1,3) for j in [0,-1]]
        v=(np.vstack([shell,*caps])-tr[9:])@np.array(tr[:9]).reshape(3,3)
    if n in ('Spindle','Post','Leg','Instrument_Stem','Ankle') and h>3*w and kind!='ArrayMesh':
        if '/Bed/' in p:
            v=cyl(r,h,N=28)
            for s in [-1,1]:
                add(turn([(r*f,s*(h/2-t)) for f,t in [(1,.028),(1.26,.028),(1.33,.031),(1.33,.035),(1.16,.038),(1.16,.045),(1.26,.048),(1,.053)]][::s],32),'Brass','Neck')
        else:
            v=stile(r,h)
            add(cyl(.806*r,.022*h,(0,-.47*h,0),24),'Brass','Shoe')
    if n in ('Grip','Pull','LowerKnob','Peg','Lug','Mount','Finial_L','Finial_R') and kind=='CylinderMesh' and h>.021:
        v=turn([(a*r,(b-.5)*h) for a,b in [(0,0),(.95,0),(1,.08),(.98,.17),(.72,.22),(.77,.68),(1,.76),(1,.9),(.9,.96),(.5,1),(0,1)]])
    if n in ('Worktop','Drawer','LinenDrawer','Front') and max(size)>.23:
        x,y,z=c
        if n=='Drawer' and '/Desk/Joinery/' in p:
            v[:,1]=.617+(v[:,1]-.617)*(.101/.108)
            y,h=.6675,.101
        if n=='Worktop':
            for a in [-1,1]:
                add(box((.009,.014,d-.03),(x+a*(w/2-.002),y-.012,z),.003),'Sapele','Bullnose')
            add(box((.656,.018,d-.24),(-.02,y-.0415,0)),'Walnut','Subrail')
        elif w<d and w<.055:
            add(trim(0,y,x+w/2+.001,d-.034,h-.027,.008)[:,[2,1,0]][::-1]+[0,0,z],'Walnut','Bolection')
        elif d<.09:
            add(trim(x,y,z+d/2+.001,w-.035,h-.036,.01),'Walnut','Bolection')
    if n=='Moulding' and '/Lancet/' in p:
        if not p.endswith('/Moulding'):continue
        world=xf(wt)@xf(tr).inverted()
        v=lancet()
    if n=='Beading' and '/Cabinet/Bay/' in p:
        if not p.endswith(('/Beading','/Beading5')):continue
        world=xf(wt)@xf(tr).inverted()
        v=trim(np.sign(tr[9])*.145,.38,.210,.218,.45,.014)
    if n in ('Crown','Cornice','Plinth') and w>.44 and h<.13:
        add(box((w+.007,.014,d+.006),np.array(c)+[0,h*.19,0],.004),'Walnut','Cyma')
    if n=='Spine' and kind=='ArrayMesh' and w>.13:
        for i in [-.39,-.33,.33,.39]:
            add(box((.002,h*.81,.002),(c[0]+i*w,c[1],c[2]+d/2)),'Brass','GiltRule')
    if n in ('Bottle','Jar','Vial','Beaker_A','TestTube','Condenser_Tall','Flask_A_Neck','SightGlass') and kind=='CylinderMesh':
        k=.49 if n in ('Bottle','Jar','Vial') else 1.
        v=turn([(u*r,(t-.5)*h) for u,t in [(0,0),(.85,0),(.98,.018),(1,.04),(1,.72),(.98,.78),(k,.87),(k,.949),(k*1.105,.956),(k*1.105,.99),(k,1),(k*.85,1),(k*.85,.94)]],36)
        if n=='Condenser_Tall':
            # A single jacketed condenser. Both leads turn into the centre of the end caps.
            v=turn([(.030,-.15),(.032,-.15),(.032,.15),(.030,.15),(.030,-.15)],64)
            t=np.linspace(0,1,481)
            radius=.021*np.sin(.5*pi*np.minimum(1,np.minimum(t,1-t)*9))**2
            phase=2*pi*10*t
            pts=np.column_stack((radius*np.cos(phase),.287*(t-.5),radius*np.sin(phase)))
            # Generate UVs on the helical surface after the jacket is emitted.
            pending_coil=pts
    if p.endswith('/Distribution/Flange3'):world.translation.y-=.083
    if n=='Tee' and p.endswith('/Distribution/Tee'):
        # The branch socket is fish-mouthed to the run. Fit it before placing the elbow.
        collar=turn([(.0535,0),(.064,0),(.064,.077),(.065,.080),(.065,.084),(.062,.089),(.0535,.089),(.0535,0)],72)
        inner=collar[:,1]==0
        collar[inner,1]=np.sqrt(.074**2-collar[inner,0]**2)-.00015
        add(collar[:,[1,0,2]][::-1],'Bronze','BranchSeat')
    if n=='Flange' and r>.05:
        for t in np.arange(8)*pi/4:add(cyl(.006,.009,(.875*r*cos(t),h/2+.002,.875*r*sin(t)),6),'Iron','Bolt')
    if '/HallBench/' in p and n=='Leg':
        v[:,1]*=.415/.430
    if '/HallBench/' in p and n=='Apron':
        v[:,0]*=.814/.89
    if n=='Hatch':
        add(trim(0,.174,.285,.214,.117,.014),'Iron','DoorLip')
        for j in range(5):add(box((.014,.045,.005),((j-2)*.027,.176,.285)),'Black','FireVent')
    if n=='Firebox':
        for y in [-.104,.103]:add(tor(.263,.007,(0,y,0),72),'Iron','FireBand')
    if n=='CopperDrum':
        for y in [.356,.957]:add(tor(.24,.004,(0,y,0),84),'Bronze','Joint')
    if n in ('Compost','Soil'):
        granules=[]
        soil_rng=random.Random(p)
        # A low irregular mound below the collar with loose crumbs near the stems.
        def level(R,a):
            return h*.47+(.009+.0028*cos(7*a+R*95)+.002*sin(a*5-R*132))*(1-(R/r)**2)
        rings=[]
        for R in np.linspace(.001,r*.995,21):
            rings.append([[R*cos(a),level(R,a)+soil_rng.uniform(-.0013,.0013),R*sin(a)] for a in np.arange(72)*pi/36])
        top=np.array(rings)
        A=top[:-1];B=top[1:];C=np.roll(A,-1,1);E=np.roll(B,-1,1)
        granules.append(np.stack((A,C,B,C,E,B),2).reshape(-1,3))
        for i in range(340):
            a=soil_rng.random()*pi*2;R=r*.93*soil_rng.random()**.5
            f=soil_rng.uniform(.0018,.0057)
            granules.append(sphere(f,.69*f,f*.85,(cos(a)*R,level(R,a)+f*.09,sin(a)*R),8))
        add(np.vstack(granules),'Soil','PottingMix')
    if p.rsplit('/',1)[0].endswith('/LeftWall/Shelves'):
        if n in ('Bullnose','Backplate','Socket'):continue
        if n=='Stay':
            world=xf(wt)@xf(tr).inverted()
            top=1.401 if tr[10]<1.5 else 1.817
            z=tr[11]
            # Concave cut bracket with eased edges and two pegged mounting points.
            outline=[(0,0),(0,-.185),(.033,-.185)]
            outline.extend((.235-.202*cos(t),-.185+.161*sin(t)) for t in np.linspace(.02,pi/2,33))
            outline.append((.235,0))
            bm=bmesh.new()
            rings=[[bm.verts.new((x,top+y,z+side*.021)) for x,y in outline] for side in [-1,1]]
            bm.faces.new(rings[0][::-1]);bm.faces.new(rings[1])
            for i in range(len(outline)):
                bm.faces.new([rings[0][i-1],rings[0][i],rings[1][i],rings[1][i-1]])
            bm.normal_update()
            bmesh.ops.bevel(bm,geom=[e for e in bm.edges if e.calc_face_angle()>.15],offset=.0024,segments=4,affect='EDGES')
            bmesh.ops.triangulate(bm,faces=list(bm.faces))
            v=np.array([tuple(u.co) for f in bm.faces for u in f.verts])
            bm.free()
            objmesh(v,'Walnut','CutCorbel')
            for x,y in [(.017,-.159),(.197,-.012)]:
                objmesh(aligned(cyl(.004,.0426,N=24),[0,0,1],[x,top+y,z]),'Sapele','Peg')
            continue
        if n=='Shelf':
            v=box(size,c,.006)
            mat='Walnut'

    if p.endswith('/Shelves/Shelf2'):
        # Small herbarium registers standing beside the pot on the upper shelf.
        for i,(H,Z) in enumerate([(.167,.318),(.197,.277),(.185,.234),(.155,.195)]):
            leather=['Leather','Indigo','Cordovan','Leather'][i]
            X=.107+.009*sin(i*5)
            Y=1.851+H*.5
            add(signatures((.139,H-.007,.031),2,(X,Y,Z)),'Paper','Gatherings')
            for sign in [-1,1]:
                add(box((.15,H,.003),(X,Y,Z+.017*sign),.001),leather,'Board')
            add(box((.014,H,.037),(X+.075,Y,Z),.005),leather,'Spine')
            for mark in [-.39,.21,.4]:
                add(box((.002,.0018,.026),(X+.082,Y+mark*H,Z),.0005),'Bronze','Tooling')
    if n=='Earth':
        # Continuous humus mound. Moss follows moist pockets rather than rows of pebbles.
        local=random.Random(123)
        def terrain(x,z):
            t=max(0,1-(x*x+z*z)/.147**2)
            wet=sin(53*x+17*z)+.77*cos(64*z-38*x)+.38*cos(125*x)*sin(103*z)
            return .026+t*(.035+.006*wet+.002*sin(380*x)*cos(310*z)),wet
        rings=[]
        for R in np.linspace(.0005,.146,52):
            row=[]
            for a in np.arange(108)*pi/54:
                x,z=R*cos(a),R*sin(a)
                y,wet=terrain(x,z)
                row.append([x,y+local.uniform(-.0015,.0015),z])
            rings.append(row)
        top=np.array(rings)
        A=top[:-1];B=top[1:];C=np.roll(A,-1,1);E=np.roll(B,-1,1)
        surface=np.stack((A,C,B,C,E,B),2).reshape(-1,6,3)
        damp=np.array([terrain(x,z)[1]>-.1 for x,y,z in surface.mean(1)])
        add(surface[~damp].reshape(-1,3),'Soil','Humus')
        add(surface[damp].reshape(-1,3),'Moss','MossBed')
        turf=[]
        for j in range(2900):
            a=local.random()*2*pi
            R=.14*local.random()**.5
            x,z=R*cos(a),R*sin(a)
            y,wet=terrain(x,z)
            if wet<-.22:continue
            length=local.uniform(.0025,.006)+wet*.0017
            for phi in [a,a+1.56]:
                tx,tz=.0012*cos(phi),.0012*sin(phi)
                turf.extend([[x-tx,y-.002,z-tz],[x+tx,y-.002,z+tz],[x+tz,y+length,z-tx]])
        add(np.array(turf),'Moss','CushionMoss')
        add(turn([(.155,-.031),(.163,-.03),(.164,-.026),(.164,.02),(.163,.024),(.156,.023)],80),'Copper','Bed')
        add(tor(.163,.002,(0,.021,0),80),'Brass','Rim')
        for i in range(133):
            a=rng.random()*2*pi; b=.15*rng.random()**.5
            f=rng.uniform(.0025,.009);moss=b<.125 and i%3
            add(sphere(f,f*rng.uniform(.55,1),f*.8,(b*cos(a),.026+.008*(1-b/.15),b*sin(a)),10),'Moss' if moss else ('Stone' if i%4 else 'Soil'),'Gravel')
    if n=='Leaflet':v=sprig()
    if n in ('Foliage','Leaflet'):mat='Leaf'
    if n=='Vessel':
        add(tor(r*.987,min(.004,r*.042),(c[0],c[1]+h*.39,c[2]),56),mat,'RolledRim')
    if n=='Pear':
        for j in [-.052,.052]:
            ring=v[np.abs(v[:,1]-c[1]-j)<.007]
            if len(ring):
                y=ring[0,1];R=np.hypot(ring[0,0],ring[0,2])
                add(tor(R,.001,(0,y,0),64),'Brass','Gilt')
    if n=='SightGlass':
        for j in range(11):
            add(box((.017 if j%5==0 else .009,.0015,.001),(-.004,(j-5)*.018,.0178)),'Bronze','Graduation')
        for s in [-1,1]:
            add(cyl(.021,.011,(0,s*.115,0)),'Brass','Socket')
    if n=='Firebox':
        for j in range(15):
            a=(j-7)*.124
            add(sphere(.004,.004,.004,(.263*sin(a),-.085,.263*cos(a)),10),'Bronze','Rivet')
    if n=='LinenDrawer':
        add(box((.026,.036,.006),(c[0],c[1],c[2]+d/2+.003)),'Bronze','Escutcheon')
        add(box((.004,.013,.002),(c[0],c[1]-.003,c[2]+d/2+.006)),'Black','Slot')
    if n=='Rod':
        for j in [-1,1]:
            for k in [.475,.491]:add(cyl(.018,.011,(0,j*h*k,0)),'Bronze','Collar')
    if '/TeaService/' in p:
        if n=='Saucer':
            v=turn([(0,-.006),(.044,-.006),(.045,-.005),(.045,-.003),(.064,-.002),(.079,.002),(.087,.006),(.087,.008),(.084,.008),(.072,.005),(.047,.002),(.041,.003),(.04,.006),(0,.006)],64)
        if n=='Finial':
            world.translation.y+=.00195
            v=turn([(0,-.016),(.017,-.016),(.017,-.013),(.01,-.01),(.008,-.004),(.009,0),(.015,.005),(.016,.01),(.013,.015),(.008,.017),(0,.018)],36)
    if n=='Blueprint_Right':
        # Herbarium plate on the narrow wall. Ink ribbons sit on the inward face.
        def ink(a,b,width=.001):
            x=np.array(a);y=np.array(b)
            off=np.array([x[1]-y[1],y[0]-x[0]])
            off*=width/max(np.linalg.norm(off),.0001)
            pts=np.array([x-off,x+off,y-off,y-off,x+off,y+off])
            return np.column_stack((np.full(6,-.0026),pts))
        strokes=[]
        def stalk(t):return [.145*t,.028*sin(t*2)]
        for j in range(28):strokes.append(ink(stalk(j/14-1),stalk((j+1)/14-1)))
        for i in range(15):
            t=i/10-.63
            for side in [-1,1]:
                start=np.array(stalk(t))
                tip=start+np.array([.032,side*(.078-.069*t*t)])
                for sign in [-1,1]:
                    def curve(u):return start*(1-u)+tip*u+np.array([sign*.007*sin(pi*u),0])
                    for j in range(6):strokes.append(ink(curve(j/6),curve((j+1)/6),.00065))
        add(np.vstack(strokes),'Iron','FernStudy')
        for z in [-.12,.12]:add(sphere(.005,.005,.005,(-.003,.19,z),12),'Bronze','Tack')
    if n=='WheelSpoke':
        v=cyl(.005,.058,(0,.004,0),20)
        if p.endswith('/WheelSpoke'):
            add(cyl(.016,.023,N=36)[:,[1,2,0]]+[0,-.033,0],mat,'WheelHub')
            add(cyl(.009,.006,N=6)[:,[1,2,0]]+[.013,-.033,0],'Bronze','Nut')
    if n=='Slat' and '/HallBench/' in p:
        v[:,0]*=.810/.914
    if n=='Slat' and p.endswith('/Slat'):
        for sign in [-1,1]:
            add(box((.034,.036,.342),(sign*.390,-.0305,.131)),mat,'Bearer')
            for offset in [-.154,.154]:
                add(aligned(cyl(.007,.026,N=24),[1,0,0],[sign*.418,-.0305,.131+offset]),mat,'BearerPin')
    if '/Ephemera/' in p and n in ('Line','Orbit','Chord'):
        # Project ink to the sheet, with a small visible relief.
        axis_x=np.array(wt[:9]).reshape(3,3)[:,0]
        v+=np.outer(-2.145-wt[9]-.66*(v@axis_x),axis_x)
    if '/Ink/' in p and n=='Bottle':
        add(cyl(.015,.003,(0,.026,0),32),'Black','InkSurface')
    if '/Tieback/' in p and n=='Hook':
        add(cyl(.025,.018,(0,-.079,0)),'Bronze','WallMount')
        add(sphere(.014,.014,.014,(0,.083,0)),'Brass','Stop')
    if n=='Runner':
        v[:,0]+=.035
    if n=='Inlay' and '/WardianCase/' in p:v[:,1]+=.02
    if n=='Stopper' and '/Tincture' in p:add(cyl(.023,.007,(0,.001,0),36),'Bronze','BottleCollar')
    if n=='Quill':v[:,1]=v[:,1]*1.13-.014

    if n=='Stud' and ('/Satchel/' in p or '/WorkApron/' in p):
        add(spin(cyl(.0025,.019,(0,-.009,0),12)),mat,'StudPin')
    if n=='LeafPin':
        add(spin(cyl(.002,.066,(0,-.032,0),12)),mat,'Clasp')
    if n=='Pencil':
        v[:,1]-=.014
        v[:,0]+=.006
    if n=='Buckle' and '/Satchel/' in p:
        add(cyl(.0025,.052,N=14)[:,[1,2,0]]+[0,-.001,0],mat,'BuckleBar')
    if '/Bed/' in p and n in ('Post','Joint','Crown','Bend'):
        if n!='Crown':continue
        world=xf(wt)@xf(tr).inverted()
        v=bow(tr[10],tr[11])
    if n in ('Seg','Elbow') and (any(k in p for k in ('/Heating/','/BoilerRiser/','/WardianCase/Bleed/'))):
        if not p.endswith('/Seg'):continue
        world=xf(wt)@xf(tr).inverted()
        v=rounded_path(p,extra[0])
    if n=='Flex' and '/MagnetoPhone/' in p:
        if not p.endswith('/Flex'):continue
        world=xf(wt)@xf(tr).inverted()
        path=[]
        for j in range(1,57):
            piece=survey[p+(str(j) if j>1 else '')]
            local=piece[4]
            o=np.array(local[9:]);delta=np.array(local[3:6])*piece[3][1]/2
            if j==1:path.append(o-delta)
            path.append(o+delta)
        # Corner cutting keeps the cord tangent through the bottom of the loop.
        pts=np.array(path)
        for _ in range(2):
            pts=np.vstack([pts[0],np.stack((.75*pts[:-1]+.25*pts[1:],.25*pts[:-1]+.75*pts[1:]),1).reshape(-1,3),pts[-1]])
        v=pipe(pts,.0038,12)
    if '/SpecimenStation/' in p:
        if n=='Winding':continue
        if '/Tube/' in p:
            if not p.endswith('/Seg'):continue
            world=xf(wt)@xf(tr).inverted()
            A=(0,.34,0);B=(0,.388,0);C=(.17,.388,.08);D0=(.17,.23,.08)
            v=pipe([A]+line_arc(A,B,C,.022)+line_arc(B,C,D0,.022)+[D0],.006,24)
    if n=='Bottle' and '/Tincture' in p:
        v=closed_bottle(.046,h)
    if n=='Label' and kind=='CylinderMesh':
        # A thin wrapped band. No disc across the bottle interior.
        r=.04655 if '/Tincture' in p else .0416
        v=turn([(r-.00045,-h/2),(r,-h/2),(r,h/2),(r-.00045,h/2),(r-.00045,-h/2)],64)
    if n=='Flask_A_Neck':continue
    if n=='Flask_A':
        profile=[(0,-.066),(.024,-.066),(.027,-.064)]
        profile+=[(.066*cos(t),.066*sin(t)) for t in np.linspace(-1.12,1.29,32)]
        profile+=[(.015,.069),(.015,.16),(.018,.163),(.018,.167),(.016,.169),(.013,.169),(.012,.167),(.012,.069)]
        profile+=[(.063*cos(t),.063*sin(t)) for t in np.linspace(1.32,-1.12,32)]
        v=turn(profile+[(.023,-.062),(0,-.062)],56)
    if n=='Beaker_A' or n=='TestTube':
        H=h/2
        base=[(0,-H),(.91*r,-H),(r,-H+.004)] if n=='Beaker_A' else [(r*cos(t),-H+r+r*sin(t)) for t in np.linspace(-pi/2,0,13)]
        profile=base+[(r,H-.004),(r+.0014,H-.003),(r+.0014,H-.001),(r,H),(r-.0015,H),(r-.0015,-H+r)]
        if n=='TestTube':profile+=[((r-.0015)*cos(t),-H+r+(r-.0015)*sin(t)) for t in np.linspace(0,-pi/2,13)[1:]]
        else:profile+=[(r-.0015,-H+.004),(.92*r,-H+.002),(0,-H+.002)]
        v=turn(profile,48)
    if mat=='Glass' and n in ('Bottle','Condenser_Tall','Flask_A','Beaker_A','TestTube','Jar'):
        mat='LabGlass'
    objmesh(v,mat,n)
    if n=='Condenser_Tall':
        objmesh(pipe(pending_coil,.003,16),'Copper','Coil')

    for a,b,t in pieces:objmesh(a,b,t)
print('finishes',list(bpy.data.materials.keys()),flush=True)
# Preview the same base grain and finish in Blender. Godot owns the packed PBR response.
for m in bpy.data.materials:
    file=Path('Arts/Scenes/L_MainRoom/Materials/Furnishing')/(m.name+'.tres')
    if not file.exists():continue
    text=file.read_text()
    tint=re.search(r'color = Color\(([^)]+)',text)
    rgba=[float(x)**2.2 for x in tint[1].split(',')] if tint else [.83,.94,.98,1]
    m.diffuse_color=rgba
    m.use_nodes=True
    tree=m.node_tree
    bs=tree.nodes.get('Principled BSDF')
    bs.inputs['Base Color'].default_value=rgba
    if m.name=='Glass':
        bs.inputs['Transmission Weight'].default_value=1
        bs.inputs['Roughness'].default_value=.06
    grain=re.search(r'res://([^"]+Base.png)',text)
    if grain:
        tx=tree.nodes.new('ShaderNodeTexImage')
        tx.location=(-840,260)
        tx.image=bpy.data.images.load(str(Path(grain[1]).absolute()),check_existing=True)
        mix=tree.nodes.new('ShaderNodeMixRGB')
        mix.location=(-490,260)
        mix.blend_type='MULTIPLY'
        mix.inputs[0].default_value=1
        mix.inputs[2].default_value=rgba
        tree.links.new(tx.outputs[0],mix.inputs[1])
        tree.links.new(mix.outputs[0],bs.inputs['Base Color'])
        if 'metallic_intensity = 1.0' in text:
            bs.inputs['Metallic'].default_value=1
            bs.inputs['Roughness'].default_value=.34
# Screen every exported component for disconnected neighbours and topology defects.
from mathutils.bvhtree import BVHTree
def audit():
    parts=[]
    findings=[]
    for ob in bpy.context.scene.objects:
        if 'part' not in ob:continue
        mesh=ob.data
        vs=[ob.matrix_world@v.co for v in mesh.vertices]
        faces=[tuple(f.vertices) for f in mesh.polygons]
        p=ob['part']+' '+ob.name
        if ob.name.split('.')[0] in ('Moulding','Bolection','DoorLip','Beading'):
            bm=bmesh.new();bm.from_mesh(mesh)
            assert all(e.is_manifold and e.is_contiguous for e in bm.edges),p
            assert bm.calc_volume(signed=True)>0,p
            bm.free()
        v=np.array(vs)
        parts.append((p,v.min(0),v.max(0),BVHTree.FromPolygons(vs,faces,all_triangles=True),vs))
    # Include retained garment and bag surfaces as contact targets only.
    rigid_count=len(parts)
    # Measure inside faces using the built meshes, including both chamfered returns.
    panes=[part for part in parts if part[0].split()[-1].split('.')[0] in ('SideLite','DoorLite')]
    assert len(panes)==4
    for name,a,b,tree,vs in panes:
        normal=np.linalg.eigh(np.cov(np.array(vs).T))[1][:,0]
        if normal[0]>0:normal=-normal
        plane=np.min(np.array(vs)@normal)
        gaps={}
        for key,m,M,other,points in parts:
            if '/Cabinet/' not in key or '/Archives/' in key:continue
            tag=key.split()[-1].split('.')[0]
            if tag in ('SplayedShelf','ShelfLip','ShelfRest','Canister','CanisterLabel','Lid','FootRing','Seam','VialGlass','Stopper','Seal','Board','Spine','Gatherings','Title','Rule'):
                gaps[key]=plane-np.max(np.array(points)@normal)
            if name!=key and np.all(M>=a) and np.all(m<=b) and tree.overlap(other):
                if tag not in ('LockStile','Stile','Rail','GlazingRail','Bead'):
                    raise AssertionError(('Check glass joint',name,key))
        closest=min(gaps,key=gaps.get)
        print('Pane clearance mm',name,round(gaps[closest]*1000,2),closest)
        assert gaps[closest]>.003,closest
    for key,(typ,info,center,sz,local,global_xf,data,_,__) in survey.items():
        if not any(f in key for f in ('/Satchel/','/HoodedCape/','/WorkApron/')):continue
        if typ=='ArrayMesh':
            off,num=data
            pts=orig[off//4:off//4+3*num].reshape(-1,3)
        elif key.endswith('/Tongue'):pts=box(sz)
        else:continue
        M=axis@xf(global_xf)
        vs=[M@Vector(x) for x in pts]
        faces=np.arange(len(vs)).reshape(-1,3).tolist()
        v=np.array(vs)
        parts.append((key,v.min(0),v.max(0),BVHTree.FromPolygons(vs,faces,all_triangles=True),vs))
    mins=np.array([a[1] for a in parts]);maxs=np.array([a[2] for a in parts])
    for i,(p,a,b,tree,vs) in enumerate(parts[:rigid_count]):
        mask=np.all((maxs>=a-.002)&(mins<=b+.002),axis=1)
        mask[i]=False
        for j in np.flatnonzero(mask):
            other=parts[j][3]
            if tree.overlap(other) or any(other.find_nearest(v,.002)[0] is not None for v in vs):break
        else:findings.append(p)
    (D/'isolation.txt').write_text('\n'.join(findings))
    print('Checked',rigid_count,'isolated candidates',len(findings))
    assert not findings, findings[:8]
bpy.context.view_layer.update()
audit()
bpy.ops.wm.save_as_mainfile(filepath=str((D/'Interior.blend').absolute()),compress=True)
# Export per parent in the parent coordinate system. Never combine across hinges.
exec((Path(__file__).parent/'edge_bake.py').read_text())
groups={}
paths={k for k in survey if '/Lancet/Moulding' in k or '/Cabinet/Bay/Beading' in k}
for ob in bpy.context.scene.objects:
    if 'part' not in ob or ob.hide_render:continue
    p=ob['part']; kind,info,c,size,tr,wt,extra,gi,cast=survey[p]
    paths.add(p)
    mat=ob['finish']
    if mat in ('Glass','LabGlass','Amber','Bulb'):cast=gi=0
    key=(p.rsplit('/',1)[0],gi,cast)
    mesh=ob.data
    mesh.calc_loop_triangles()
    count=len(mesh.loop_triangles)
    ids=np.empty(count*3,'i');mesh.loop_triangles.foreach_get('loops',ids)
    loops=np.empty(len(mesh.loops),'i');mesh.loops.foreach_get('vertex_index',loops)
    xyz=np.empty(len(mesh.vertices)*3,'f');mesh.vertices.foreach_get('co',xyz)
    normals=np.empty(len(loops)*3,'f');mesh.corner_normals.foreach_get('vector',normals)
    uv=np.empty(len(loops)*2,'f');mesh.uv_layers.active.data.foreach_get('uv',uv)
    t=np.array(xf(tr)@xf(wt).inverted()@axis.inverted()@ob.matrix_world)
    R=t[:3,:3]
    if np.linalg.det(R)>0:ids=ids.reshape(-1,3)[:,::-1].ravel()
    q=xyz.reshape(-1,3)[loops[ids]]@R.T+t[:3,3]
    normal=normals.reshape(-1,3)[ids]@np.linalg.inv(R)
    normal/=np.maximum(np.linalg.norm(normal,axis=1,keepdims=True),1e-8)
    # UV3 is reserved for object-specific contact/finish masks. UV2 remains free.
    paint=np.full((len(q),2),-.5,'f')
    alpha=np.zeros(len(q),'f')
    tag=ob.name.split('.')[0]
    if mat in ('Leaf','Stem'):
        # Common world-space falloff for petioles and leaves, including downward growth.
        origins={'CoffeeTree':(-.968,.702,-1.662,.49),'EnglishIvy':(-2.024,2.053,-1.526,.74),
                 'WindowA':(-.677,.784,-2.014,.20),'WindowB':(-.458,.759,-2.029,.17),'Herbarium':(1.542,1.004,2.747,.32)}
        paint[:]=0
        for species,origin in origins.items():
            if tag.startswith(species):
                rest=xyz.reshape(-1,3)[loops[ids]]
                distance=np.linalg.norm(rest-origin[:3],axis=1)
                paint[:,0]=np.clip((distance-.04)/origin[3],0,1)**1.43*min(1,origin[3]*2)
                if mat=='Leaf':paint[:,1]=np.clip((.986-np.mod(uv.reshape(-1,2)[ids,1]*2,1))/.97,0,1)**2
    elif tag=='CopperDrum':
        mat='BoilerShell'
        u=(.5+np.arctan2(q[:,0],q[:,2])/(2*pi)).reshape(-1,3)
        u[(np.ptp(u,axis=1)>.5)[:,None] & (u<.5)]+=1
        paint[:,0]=u.ravel()
        paint[:,1]=np.clip((q[:,1]-.27)/.86,.003,.997)
        alpha[:]=1
    elif mat in ('Walnut','Sapele','Oak','Leather','Cordovan','Indigo'):
        local=xyz.reshape(-1,3)[loops[ids]]
        span=np.ptp(local,axis=0)
        normpos=(local-local.min(0))/np.maximum(span,.00001)
        X,Y,Z=normpos.T
        dims=np.argsort(span)
        x,y=normpos[:,dims[1]],normpos[:,dims[2]]
        tile=0
        if tag=='Worktop':
            tile=1;x,y=X,Z
        elif tag in ('Drawer','LinenDrawer','Front','LowerDoor'):
            tile=2;x,y=(Z if size[0]<size[2] else X),Y
        elif tag=='Frame' and '/Wardrobe/' in p:
            tile=3;x,y=(1-X if '/Door2/' in p else X),Y
        if tile or (span[dims[1]]>.07 and tag not in ('Moulding','Beading','Bolection','DoorLip')):
            paint[:,0]=(tile%2+.035+.93*x)*.5
            paint[:,1]=(tile//2+.035+.93*y)*.5
        if mat in ('Walnut','Sapele','Oak') and tag not in ('Moulding','Beading','Bolection','DoorLip'):
            # Weight the exposed bevels, never the whole face of a box.
            normal_local=normals.reshape(-1,3)[ids]
            alpha=np.clip((1-abs(normal_local).max(1))*1.22,0,.23)
    tint=np.full(len(ids),ob['noise'])
    if 'vigour' in mesh.attributes:
        vigour=np.empty(len(mesh.vertices),'f')
        mesh.attributes['vigour'].data.foreach_get('value',vigour)
        tint=vigour[loops[ids]]
    buf=np.column_stack((q,normal,uv.reshape(-1,2)[ids],tint,paint,alpha,restrict_to_features(q,edge_data(ob)[loops[ids]]))).astype('<f4')
    groups.setdefault(key,{}).setdefault(mat,[]).append(buf)
paths.update(included)
manifest=[]
with (D/'interior.bin').open('wb') as f:
    for (parent,gi,cast),g in sorted(groups.items()):
        parts=[]
        for name,b in sorted(g.items()):
            a=np.vstack(b)
            xyz=np.ascontiguousarray(a[:,:3]).reshape(-1,3,3)
            assert np.isfinite(a).all(),(parent,name)
            area=np.linalg.norm(np.cross(xyz[:,1]-xyz[:,0],xyz[:,2]-xyz[:,0]),axis=1)
            assert area.min()>1e-12,(parent,name,'degenerate')
            faces=np.sort(xyz.view('V12').reshape(-1,3),axis=1).view('V36')
            assert len(faces)==len(np.unique(faces)),(parent,name,'duplicate')
            parts.append([name,len(a)])
            f.write(a.tobytes())
        manifest.append([parent,gi,cast,parts])
(D/'manifest.json').write_text(json.dumps([sorted(paths),manifest]))
print('built',len(paths),len(groups),flush=True)

