import bpy,bmesh,os,json,struct,random
from math import *
from pathlib import Path
from mathutils import Vector, Matrix
tmp=Path(os.environ['TEMP'])
root=Path(__file__).resolve().parents[2]
art=root.parent/'SteampunkArt/SourceArt/Blender'
data=json.loads((tmp/'folios.json').read_text())
sc=bpy.data.scenes.new('Brass bed & bindings')
bpy.context.window.scene=sc
mats={}
groups={}
def part(name,mat,v,f,r=0,uv=None):
 m=bpy.data.meshes.new(name)
 m.from_pydata([(x/1000,-z/1000,y/1000) for x,y,z in v],[],f)
 bm=bmesh.new();bm.from_mesh(m)
 bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
 if r:
  bmesh.ops.bevel(bm,geom=list(bm.edges)+list(bm.verts),offset=r/1000,segments=3,profile=.5,affect='EDGES',clamp_overlap=True)
 if bm.calc_volume(signed=True)<0:bmesh.ops.reverse_faces(bm,faces=list(bm.faces))
 assert all(e.is_manifold for e in bm.edges),name
 for e in bm.edges:e.smooth=e.calc_face_angle()<.67
 for face in bm.faces:face.smooth=True
 bm.to_mesh(m);bm.free();m.update()
 o=bpy.data.objects.new(name,m);sc.collection.objects.link(o)
 if idx!=11:
  axes=data[list(data)[idx]][2]
  frame=Matrix(axes[:3]).transposed().to_4x4()
  frame.translation=Vector(axes[3])-Vector(data[list(data)[11]][2][3])
  rot=Matrix.Rotation(pi/2,4,'X')
  o.matrix_world=rot@frame@rot.inverted()
 if mat not in mats:
  a=bpy.data.materials.new('Workshop '+mat);mats[mat]=a
  a.diffuse_color=(*dict(Brass=(.61,.34,.11),Bronze=(.24,.11,.04),Iron=(.066,.053,.042),Deckle=(.68,.48,.27)).get(mat,(.16,.25,.24)),1)
 m.materials.append(mats[mat])
 layer=m.uv_layers.new()
 for face in m.polygons:
  n=face.normal;axis=max(range(3),key=lambda k:abs(n[k]))
  for k in face.loop_indices:
   p=m.vertices[m.loops[k].vertex_index].co
   layer.data[k].uv=uv(p,n) if uv else (p[1 if axis==0 else 0]*2,p[1 if axis==2 else 2]*2)
 m.calc_loop_triangles()
 buf=groups.setdefault(idx,{}).setdefault(mat,bytearray())
 for t in m.loop_triangles:
  for k in reversed(t.loops):
   x,y,z=m.vertices[m.loops[k].vertex_index].co
   a,b,c=m.corner_normals[k].vector
   buf.extend(struct.pack('<8f',x,z,-y,a,c,-b,*layer.data[k].uv))
 return o
def sweep(name,mat,rings,r=0,uv=None):
 n=len(rings[0]);end=(len(rings)-1)*n
 f=[list(range(n)),list(range(end,end+n))]
 for j in range(0,end,n):
  for k in range(n):
   a=j+k;b=j+(k+1)%n;f.append([a,b,b+n,a+n])
 return part(name,mat,sum(rings,[]),f,r,uv)
def slab(name,mat,x,y,z,w,h,d,r):
 sweep(name,mat,[[(x+i*w/2,y+j*h/2,z+k*d/2) for i,j in [(-1,-1),(1,-1),(1,1),(-1,1)]] for k in [-1,1]],r)
def tube(name,mat,z,stations,N=24):
 sweep(name,mat,[[(x+cos(a)*r*cos(t),y+sin(a)*r*cos(t),z+r*sin(t)) for t in [2*pi*k/N for k in range(N)]] for x,y,a,r in stations])
def turn(name,mat,x,z,profile):
 tube(name,mat,z,[(x,y,0,r) for y,r in profile])
idx=11
slab('Closed deck','Iron',0,292,0,918,76,1900,4)
for s in [-1,1]:
 slab('Side rail','Bronze',s*469,291,0,20,78,1900,3)
 for h in [263,320]:slab('Rail bead','Brass',s*480,h,0,2,4,1896,.85)
for z,H in [(-980,913),(980,771)]:
 path=[]
 for s in [-1,1]:
  leg=[(480*s,y,0,r) for y,r in [(0,27),(2,29),(8,29),(10,27),(12,24),(30,24),(33,28),(37,28),(40,23),(48,21),(228,21),(238,24),(244,29),(249,29),(251,27),(336,27),(338,29),(343,29),(348,25),(353,22),(H-128,22),(H-123,25),(H-119,27),(H-110,27),(H-107,24),(H-102,22),(H-82,22)]]
  leg.extend([(s*(398+82*cos(t)),H-82+82*sin(t),s*t,22) for t in [j*pi/40 for j in range(1,21)]])
  if s==1:leg=[(x,y,a+pi,r) for x,y,a,r in leg[::-1]]
  path+=leg
 tube('Bent head rail' if z<0 else 'Bent foot rail','Brass',z,path,36)
 tube('Bottom rail','Brass',z,[(x,311,pi/2,r) for x,r in [(-462,20),(-438,20),(-436,22),(-431,22),(-427,17),(427,17),(431,22),(436,22),(438,20),(462,20)]])
 for i in range(6):
  x=(i-2.5)*137
  p=[(0,14),(6,16),(10,16),(12,13),(17,11),(21,11),(23,16),(27,18),(33,19),(39,17),(44,13),(48,10),(50,13),(54,13),(56,10),(66,9)]
  turn('Ball turned spindle','Brass',x,z,[(323+y,r) for y,r in p]+[(H-16-y,r) for y,r in p[::-1]])
  for h,R in [(311,17),(H,22)]:
   tube('Socket','Bronze',z,[(x+dx,h,pi/2,R+dr) for dx,dr in [(-16,-1),(-14,2),(-11,3),(11,3),(14,2),(16,-1)]])
bed=list(sc.objects)
rng=random.Random(710)
count=0
def book(center,w,h,t,A,B,C):
 global count
 count+=1
 design=(rng.randrange(1,6)+count)%6
 if count>1 and design==book.last:design=(design+1)%6
 book.last=design
 a,b,c=map(Vector,(A,B,C));o=Vector(center)
 def point(x,y,z):return o+a*x+b*y+c*z
 # local x from spine towards fore-edge, y up the page, z out through front
 W=w/2;T=t/2;H=h/2;th=min(4,t*.08)
 section=[(W,T),(-W+7,T)]
 for k in range(1,7):
  u=k*pi/12;section.append((-W+7-7*sin(u),T-7+7*cos(u)))
 section+=[(x,-z) for x,z in section[::-1]]
 section.extend([(W,-T+th),(-W+7,-T+th),(-W+7,T-th),(W,T-th)])
 def cover(p,n):
  v=Vector((p.x,p.z,-p.y))*1000-o
  u=v.dot(a)/w+.5;f=.5-v.dot(b)/h;q=.5+v.dot(c)/t
  normal=Vector((n.x,n.z,-n.y))
  if normal.dot(a)<-.62 and u<.039:
   s=.79+.20*(q if a.cross(b).dot(c)>0 else 1-q)
  elif abs(normal.dot(c))>.56 and abs(q-.5)>.47:
   s=.012+.75*u
   if normal.dot(a.cross(b))<0:f=1-f
  else:
   s=.772+.006*u
   f=.5+.48*(q-.5) if abs(normal.dot(b))>.56 else f
  return ((design%3+s)/3,(design//3+.012+.976*f)/2)
 sweep('Single folded case','Editions',[[point(x,y,z) for x,z in section] for y in (-H,H)],.72,cover)
 def pages(p,n):
  v=Vector((p.x,p.z,-p.y))*1000-o
  return ((v.dot(a)+v.dot(b))/270,v.dot(c)/85)
 sweep('Page block','Deckle',[[point(x,y,z) for x,z in [(-W+7,-T+th),(W-4,-T+th),(W-4,T-th),(-W+7,T-th)]] for y in (-H+3.6,H-3.6)],.6,pages)
X=(1,0,0);Y=(0,1,0);Z=(0,0,1);NX=(-1,0,0);NZ=(0,0,-1)
def bounds(i):
 with open(tmp/f'folio{i}.bin','rb') as f:
  pts=[]
  for mat in list(data.values())[i][1]:
   pts+=list(struct.iter_unpack('<3f',f.read(int.from_bytes(f.read(4),'little'))))
   f.seek(int.from_bytes(f.read(4),'little'),1)
  return zip(*[((max(q)+min(q))*500,(max(q)-min(q))*1000) for q in zip(*pts)])
for idx in range(1,len(data)):
 if idx==11:continue
 center,(w,h,d)=bounds(idx)
 if idx==32:
  for j in range(3):book((-40,53+j*58,0),214,280,57,NZ,X,Y)
 elif idx==6:
  for j in range(5):book((-210+j*52,1149,0),140,200,44,NZ,Y,X)
 elif idx==7:
  for j in range(7):book((-182+j*54,828.5+15.5*(j%3),46),161,222+31*(j%3),48,NZ,Y,X)
  for j in range(3):book((74+61*j,1164-12*j,44),134,230-24*j,51,NZ,Y,X)
 elif idx==12:
  for j in range(3):
   t=radians(j*8)
   book((-1563,810+40*j,-1259),200,280,40,(-cos(t),0,sin(t)),(-sin(t),0,-cos(t)),Y)
 elif idx==13:
  for x,y,z,L in [(107,1934.5,318,167),(98.4,1949.5,277,197),(102.1,1943.5,234,185),(112.9,1928.5,195,155)]:book((x+4,y,z),158,L,37,NX,Y,Z)
 elif idx in [8,9,10]:book(center,d,w,h,Z,X,Y)
 elif 14<=idx<=21:book(center,w,h,d,NX,Y,Z)
 elif 22<=idx<=24:book(center,w,d,h,X,NZ,Y)
 else:book(center,d,w,h,NZ,NX,Y)
with open(tmp/'casework.bin','wb') as f:
 for i,parts in groups.items():
  for mat,buf in parts.items():
   f.write(struct.pack('<III',i,len(mat),len(buf))+mat.encode()+buf)
mat=mats['Editions']
mat.use_nodes=True
nodes=mat.node_tree.nodes
tex=nodes.new('ShaderNodeTexImage')
tex.image=bpy.data.images.load(str(root/'Arts/Scenes/L_MainRoom/Textures/Furnishing/Editions.png'))
tex.image.pack()
mat.node_tree.links.new(tex.outputs[0],nodes.get('Principled BSDF').inputs['Base Color'])
bpy.context.view_layer.update()
bpy.data.libraries.write(str(art/'Bed_and_Editions.blend'),{sc},compress=True)
for ob in sc.objects:ob.hide_set(ob not in bed)
print(count,len(bed))

