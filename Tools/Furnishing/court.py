"""Cross strap court shoes. Millimetres on the last, metres at export."""
import bpy,bmesh,struct
from pathlib import Path
from math import pi,sin,cos,exp,sqrt
from mathutils import Vector as V
from mathutils.bvhtree import BVHTree
out=Path(__file__).resolve().parents[3]/'SteampunkArt/SourceArt/Blender'
sc=bpy.data.scenes.new('Cross strap pair')
bpy.context.window.scene=sc
mats=[]
for label,col in [('Patent',(.093,.034,.024)),('Kidskin',(.61,.36,.24)),('Outsole',(.023,.018,.019)),('Buckle',(.67,.384,.122)),('Binding',(.046,.019,.014))]:
 m=bpy.data.materials.new('Court '+label)
 m.diffuse_color=(*col,1)
 m.roughness=.22 if label=='Patent' else .47
 m.metallic=float(label=='Buckle')
 mats.append(m)
def smooth(t):
 t=min(1,max(0,t));return t*t*(3-2*t)
def bell(t):return exp(-t*t)
def pts(n):return [2*pi*i/n for i in range(n)]
def loft(label,rows,ids,closed=False):
 n=len(rows[0]);h=len(rows);faces=[];slots=[];uv=[]
 for j in range(h if closed else h-1):
  for i in range(n):
   q=(i+1)%n;k=(j+1)%h
   faces.append((j*n+i,j*n+q,k*n+q,k*n+i))
   slots.append(ids if isinstance(ids,int) else ids[j])
   uv.append([(i/n,j/h),((i+1)/n,j/h),((i+1)/n,(j+1)/h),(i/n,(j+1)/h)])
 if not closed:
  for j in (0,h-1):
   faces.append(tuple(range(j*n,(j+1)*n)))
   slots.append(ids if isinstance(ids,int) else ids[0 if not j else -1])
   uv.append([(.5+.48*cos(a),.5+.48*sin(a)) for a in pts(n)])
 me=bpy.data.meshes.new(label)
 def place(p):
  x,y,z=p
  return ((hand*x+cx)*.001,-(y+21)*.001,z*.001)
 me.from_pydata([place(p) for row in rows for p in row],[],faces)
 for m in mats:me.materials.append(m)
 layer=me.uv_layers.new()
 for f,mat,coords in zip(me.polygons,slots,uv):
  f.material_index=mat;f.use_smooth=len(f.vertices)==4
  for k,t in zip(f.loop_indices,coords):
   x,y,z=me.vertices[me.loops[k].vertex_index].co
   if mat==1:t=((x-cx*.001)*4+.5,.5+y*3)
   if label in ['Under','Over']:t=(t[0]*.14,t[1]*.64)
   layer.data[k].uv=t
 bm=bmesh.new();bm.from_mesh(me);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
 assert all(e.is_manifold for e in bm.edges)
 bm.to_mesh(me);bm.free();me.update()
 ob=bpy.data.objects.new(label,me);sc.collection.objects.link(ob)
 return ob
def base(y):return 17+41*smooth((22-y)/74)+5*smooth((y-85)/41)
def last(a):
 c=cos(a);s=sin(a)
 return V((s*(41+15*c*c+12*bell((c-.52)/.47)+24*bell((c+.89)/.38))-3*bell((c-.61)/.43),124*c,0))
def rim(a):
 c=cos(a);s=sin(a)
 return V((s*(32+12*c*c+6*bell((c+.8)/.4)),77*c-30-6*smooth(c),50+66*smooth((.57-c)/1.43)+5*bell((c-1)/.24)))
def shoe():
 A=pts(96)
 def foot(a,scale,off):
  x,y,_=last(a)*scale
  return V((x,y,base(y)+off))
 # Continuous arch, turned outsole edge and fine welt.
 rows=[]
 for scale,d in [*[(i/20,-17) for i in range(1,20)],(.97,-17),(.992,-16.5),(1,-15),(1,-5),(.99,-4),(.992,-3),(1.012,-2.4),(1.014,-1),(1.006,-.25),(.98,0),(.932,0),*[(i/20,0) for i in range(18,0,-1)]]:
  rows.append([foot(a,scale,d) for a in A])
 # Moulded tread relief, interrupted at the waist.
 edge=next(i for i,row in enumerate(rows) if abs(row[0].y-124)<.01)
 def scallop(i):
  return (.016 if i%3==1 and cos(A[i])>.02 else 0.)
 for k in range(edge-1,edge+1):
  for i,p in enumerate(rows[k]):
   p.x*=1-scallop(i);p.y*=1-scallop(i)*.46
 rows.insert(edge+1,[foot(a,1,-11) for a in A])
 rows.insert(edge+1,[foot(a,1-scallop(i),-12) for i,a in enumerate(A)])
 loft('Welt and sole',rows,2)
 def heel(a,s,z):
  def power(v):return (1 if v>=0 else -1)*abs(v)**.67
  # A nearly vertical heel breast and a rounded counter following the last.
  u=sin(a)
  y=-85+(31*power(cos(a)) if cos(a)>0 else 36*cos(a))
  x=(31.5*power(u) if cos(a)>0 else 33*u)
  return V((s*x,-85+(y+85)*s,z))
 loft('Stacked heel',[[heel(a,s,z) for a in pts(56)] for s,z in [(.91,0),(.935,.85),(.935,4.2),(.927,4.7),(.94,5.1),(.95,25),(.983,38),(.999,40),(1,40.918)]],2)
 def section(a):
  p=foot(a,.932,.35);r=rim(a)
  vec=V((sin(a),cos(a),0));up=V((0,0,1))
  toe=smooth((cos(a)-.25)/.68)
  def roll(k,z,b):
   t=p.lerp(r,k)+vec*(b+2.4*smooth(-cos(a))*sin(pi*z))
   t.z=base(t.y)+.35+(r.z-base(r.y)-.16)*z
   return t
  return [p,roll(.005,.065,1),roll(.012,.25,1.9),roll(.035,.47,1.9),roll(.12,.72,1.2),roll(.27,.885,.5),roll(.51,.984,.4),roll(.78,.96+.06*toe,0),r+vec*.8-up*1.2,r+vec*.65,r-vec*.55+up*.72,r-vec*2+up*.52,r-vec*2.65-up*.6,r-vec*2.9-up*3,roll(.73,.77,-3)-up*toe*2,roll(.12,.24,-4),foot(a,.80,5),foot(a,.7,4.1),foot(a,.5,4.25),foot(a,.25,4.3),foot(a,.01,4.3)]
 grid=list(zip(*[section(a) for a in A]))
 # Close base below the insole with the same rocker.
 rows=[[foot(a,s,.35) for a in A] for s in [j/20 for j in range(1,19)]]+grid
 upper=loft('Vamp and quarters',rows,[0]*26+[4]*3+[1]*(len(rows)-30))
 skin=BVHTree.FromPolygons([v.co for v in upper.data.vertices],[p.vertices[:] for p in upper.data.polygons])
 for top in [0,1]:
  # Cubic arcs share the tangent across the instep. The tip turns down
  # before the buckle, with the free end continuing along the quarter.
  def curve(a,b,c,d,u):
   v=1-u
   return V(a)*v**3+V(b)*(3*v*v*u)+V(c)*(3*u*u*v)+V(d)*u**3
  def center(t):
   if top:
    if t<0:return curve((-39,51,50.5),(-39,43,74),(-22,26,82),(0,14,84.7),1+t)
    return curve((0,14,84.7),(25.96,-.16,87.886),(44.25,-16,85),(43.78,-39,64.5),t/1.18)
   if t<0:return curve((-42.98,-25,65.4),(-36,-9,81),(-22,2,81.7),(0,14,79),1+t)
   return curve((0,14,79),(27.94,29.24,75.57),(53,44,64),(46.52,61,24.15),t/1.27)
  def strap(t,w,h):
   tangent=(center(t+.001)-center(t-.001)).normalized()
   outward=V((sin(1.42*t),0,cos(1.42*t)))
   side=tangent.cross(outward).normalized()
   return center(t)+side*w+side.cross(tangent)*(h-1.25)
  cross=[(-5.2,0),(5.2,0),(5.9,.38),(6,1.6),(5.6,2.24),(4.6,2.45),(0,2.6),(-4.6,2.45),(-5.6,2.24),(-6,1.6),(-5.9,.38)]
  band=loft('Over' if top else 'Under',[[strap(-1+i*(2.18 if top else 2.27)/56,w,h) for w,h in cross] for i in range(57)],0)
  # Set the underside of both inner tabs against the upper, easing out toward the arch.
  for j in range(5 if top else 0):
   row=band.data.vertices[j*11:(j+1)*11]
   offsets=[]
   for v in row[:2]:
    hit,normal,_,dist=skin.find_nearest(v.co)
    offsets.append(hit+(v.co-hit).normalized()*.00035-v.co)
   for v,(w,h) in zip(row,cross):
    v.co+=offsets[0].lerp(offsets[1],min(1,max(0,.5+w/10.4)))*(1-smooth(j/4))
  band.data.update()
  # Circular brass bezel and rivet on the outboard end.
  t=.996 if top else .94
  p=strap(t,0,1.25)
  e=(strap(t,1,1.25)-p).normalized()
  v=(strap(t-.002,0,1.25)-p).normalized()
  n=e.cross(v).normalized()
  if n.x<0:n=-n
  v=n.cross(e)
  def radial(a):return e*cos(a)+v*sin(a)
  ring=loft('Round buckle',[[p+n*(3.3+1.3*sin(b))+radial(a)*(8.7+1.3*cos(b)) for b in pts(10)] for a in pts(32)],3,True)
  pin=loft('Crosspin',[[p+n*(3.28+sin(a)*.84)+e*d+v*cos(a)*.84 for a in pts(10)] for d in (-8.35,8.35)],3)
  stud=loft('Buckle stud',[[p+n*d+radial(a)*r for a in pts(20)] for d,r in [(1.36,2),(2.1,2),(2.3,3.6),(3,3.6),(4,2.7),(4.4,1.1)]],3)
  bpy.context.view_layer.objects.active=ring
  for tool in [pin,stud]:
   mod=ring.modifiers.new('Cast joint','BOOLEAN')
   mod.operation='UNION';mod.solver='EXACT';mod.object=tool
   bpy.ops.object.modifier_apply(modifier=mod.name)
   bpy.data.objects.remove(tool,do_unlink=True)
for hand,cx in [(-1,-240),(1,-97)]:shoe()
bpy.context.view_layer.update()
trees={}
chunks=[bytearray() for m in mats]
for ob in sc.objects:
 me=ob.data;me.calc_loop_triangles()
 tris=[tuple(t.vertices) for t in me.loop_triangles]
 tree=BVHTree.FromPolygons([v.co*1000 for v in me.vertices],tris,all_triangles=True)
 bad=[(i,j) for i,j in tree.overlap(tree) if i<j and set(tris[i]).isdisjoint(tris[j])]
 if bad:raise ValueError(ob.name,'self',len(bad),[(i,j,tuple(round(x*1000,2) for x in me.vertices[tris[i][0]].co)) for i,j in bad[::max(1,len(bad)//4)]])
 for name,other in trees.items():
  hits=tree.overlap(other)
  if hits:raise ValueError(name,ob.name,len(hits),tuple(round(x*1000,2) for x in me.vertices[tris[hits[0][0]][0]].co))
 trees[ob.name]=tree
 for t in me.loop_triangles:
  for k in reversed(t.loops):
   x,y,z=me.vertices[me.loops[k].vertex_index].co
   a,b,c=me.corner_normals[k].vector
   chunks[t.material_index].extend(struct.pack('<8f',x,z,-y,a,c,-b,*me.uv_layers.active.data[k].uv))
with open(out/'Court.bin','wb') as f:
 for chunk in chunks:f.write(struct.pack('<I',len(chunk)//32)+chunk)
bpy.data.libraries.write(str(out/'Court.blend'),{sc},compress=True)
print(sc.name,sum(map(len,chunks))//96)
