import bpy,bmesh,os,json,struct,random,sys
from math import *
from pathlib import Path
from mathutils import Vector
tmp=Path(os.environ['TEMP'])
root=Path(__file__).resolve().parents[2]
art=root.parent/'SteampunkArt/SourceArt/Blender'

sc=bpy.data.scenes.new('Wardian Study')
bpy.context.window.scene=sc
mats={}
groups={}
# Ring at which the outward face turns into the inner wall, and radial resolution.
optical_profiles={}
shoulder_params=None
desk_fluids={'RetortAmber','DistilledAzure','TubeRuby','TubeJade','TubeViolet','BeakerWater'}
liquids={'Wine','Viridian','Honey','InkBlue'} | desk_fluids
def part(name,mat,v,f,r=0,uv=None):
 m=bpy.data.meshes.new(name)
 m.from_pydata([(x/1000,-z/1000,y/1000) for x,y,z in v],[],f)
 bm=bmesh.new();bm.from_mesh(m)
 bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
 if r:
  bmesh.ops.bevel(bm,geom=list(bm.edges)+list(bm.verts),offset=r/1000,segments=3,profile=.5,affect='EDGES',clamp_overlap=True)
 if bm.calc_volume(signed=True)<0:bmesh.ops.reverse_faces(bm,faces=list(bm.faces))
 if mat!='RavenVane':
  assert all(e.is_manifold for e in bm.edges),name
 else:
  assert all(e.is_manifold or e.is_boundary for e in bm.edges),name
 # Rolled glass is one smooth shell. Split the draw passes only after normal generation.
 for e in bm.edges:e.smooth=mat in ('Optical','BottleGreen','RavenVane') or e.calc_face_angle()<.67
 for face in bm.faces:face.smooth=True
 bm.to_mesh(m);bm.free();m.update()
 o=bpy.data.objects.new(name,m);sc.collection.objects.link(o)
 o.location=preview.get(idx,(0,0,0))
 if mat not in mats:
  a=bpy.data.materials.new('Workshop '+mat);mats[mat]=a
  a.diffuse_color=(*dict(Brass=(.61,.34,.11),Bronze=(.24,.11,.04),Iron=(.066,.053,.042),Deckle=(.68,.48,.27)).get(mat,(.16,.25,.24)),1)
 m.materials.append(mats[mat])
 layer=m.uv_layers.new()
 for face in m.polygons:
  n=face.normal;axis=max(range(3),key=lambda k:abs(n[k]))
  for k in face.loop_indices:
   p=m.vertices[m.loops[k].vertex_index].co
   layer.data[k].uv=uv[m.loops[k].vertex_index] if isinstance(uv,list) else uv(p,n) if uv else (p[1 if axis==0 else 0]*2,p[1 if axis==2 else 2]*2)
 m.calc_loop_triangles()
 buf=groups.setdefault(idx,{}).setdefault(mat,bytearray())
 # Split the turned profile at the rolled lip so the inner wall draws first.
 last={'Culture tube':8,'Inkwell':10,'Swan neck':len(path) if name=='Swan neck' else 0}.get(name)
 if name in optical_profiles:
  last,segments=optical_profiles[name]
 elif last:
  segments={'Inkwell':16,'Swan neck':44}.get(name,56)
 # Optical UVs are millimetres from the foot and rolled lip, per vessel.
 # Interpolate distances, not opacity, across long straight flask walls.
 if last or mat in liquids:
  bottom=min(v.co.z for v in m.vertices)
  top=max(v.co.z for v in m.vertices)
 for t in m.loop_triangles:
  target=buf
  if last and max(t.vertices)>=(last+1)*segments:
   target=groups[idx].setdefault("LabInner",bytearray())
  for k in reversed(t.loops):
   x,y,z=m.vertices[m.loops[k].vertex_index].co
   a,b,c=m.corner_normals[k].vector
   texcoord=layer.data[k].uv
   if last or mat in liquids:
    texcoord=((z-bottom)*1000,(top-z)*1000 if name!='Swan neck' else 100)
   elif mat=='Optical':
    texcoord=(100,100) # flat gauge crystal
   target.extend(struct.pack('<8f',x,z,-y,a,c,-b,*texcoord))
   if target is buf and mat in ('Optical','BottleGreen'):
    # Only the outer bottle wall has a parametric shoulder.
    uv2=(0,0)
    if name=='Reagent flask':
     begin,span,slope=shoulder_params
     uv2=(((z-bottom)*1000-begin)/span,slope)
    target.extend(struct.pack('<2f',*uv2))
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

preview={116:(1.92,-.26,-.79),44:(.7,0,-1.43),127:(0,-.405,0),130:(0,-.598,.127),128:(0,-.405,0)}
for i in range(6):preview[25+i]=(.32+.14*(i//2),-.33,0)
def lat(name,mat,x,y,z,pr,N=56,axis='Y',cut=None):
 # profile in radius,height; cap centre with a flat disc
 a0,span=cut or (0,2*pi)
 def pt(r,h,t):
  u=r*sin(t);v=r*cos(t)
  if axis=='Z':return x+u,y+v,z+h
  return x+u,y+h,z+v
 rows=[ [pt(r,h,a0+span*k/N) for k in range(N+(1 if cut else 0))] for r,h in pr]
 if cut:
  return sweep(name,mat,[list(q) for q in zip(*rows)])
 return sweep(name,mat,rows)
def hollow(name,mat,x,y,z,pr,N=56):
 rings=[[(x+r*sin(t),y+h,z+r*cos(t)) for t in [2*pi*j/N for j in range(N)]] for r,h in pr]
 f=[]
 for i in range(len(pr)):
  for j in range(N):
   a=i*N;b=((i+1)%len(pr))*N;k=(j+1)%N
   f.append([a+j,a+k,b+k,b+j])
 part(name,mat,sum(rings,[]),f)
def contact(x,y,z,radius):
 # Static shelf contact, kept separate from the transparent vessel surfaces.
 buf=groups.setdefault(idx,{}).setdefault('LabContact',bytearray())
 corners=[(-1,-1),(1,-1),(1,1),(-1,1)]
 for i in (0,1,2,0,2,3):
  u,v=corners[i]
  buf.extend(struct.pack('<8f',(x+u*radius*1.65)/1000,(y+.55)/1000,(z+v*radius*1.65)/1000,
                         0,1,0,u*1.65,v*1.65))
def dew(x,y,z,wall,level,ceiling,seed,scale=1.):
 # Inner profile is (radius, height) in mm, ascending from the liquid.
 # Each tangent patch is a tiny analytic lens. Keep it clear of corks and liquid.
 rand=random.Random(817*idx+seed)
 buf=groups[idx].setdefault('InnerDew',bytearray())
 placed=[]
 for (r0,h0),(r1,h1) in zip(wall,wall[1:]):
  lo=max(level+1.6,h0);hi=min(ceiling,h1)
  if hi<=lo:continue
  slope=(r1-r0)/(h1-h0)
  area=pi*(r0+r1)*(hi-lo)*hypot(1,slope)
  for _ in range(int(area*.024/scale**2+rand.random())):
   h=rand.uniform(lo,hi)
   a=rand.random()*2*pi
   # Patchy condensation, concentrated above the meniscus.
   density=(.32+.48*exp(-(h-level)/19))*(.76+.28*sin(5*a+seed)+.2*sin(11*a-h*.19))
   if rand.random()>density:continue
   w=scale*(.34+1.30*rand.random()**2.1)
   height=w*(1+rand.random()*.5)
   radial=Vector((sin(a),0,cos(a)))
   n=(radial-Vector((0,slope,0))).normalized()
   tangent=Vector((cos(a),0,-sin(a)))
   up=n.cross(tangent)
   center=Vector((x,y+h,z))+radial*(r0+slope*(h-h0))-n*(.09+w*w/r0)
   if any((center-pos).length_squared<(height+size)**2 for pos,size in placed):continue
   placed.append((center,height))
   for u,v in [(-1,-1),(-1,1),(1,1),(-1,-1),(1,1),(1,-1)]:
    point=(center+tangent*w*u+up*height*v)*.001
    buf.extend(struct.pack('<8f',*point,*n,u,v))
 if not buf:del groups[idx]['InnerDew']

def bottle(key,x,y,z,R,H,fill,liquid,variant,front=0):
 global idx,shoulder_params
 idx=key
 contact(x,y,z,R)
 n=R*(.43 if variant%2 else .55);h=H-R*.99
 start=max(h*.78,fill+2.3)
 end=H-11.5
 assert 8<start<end
 # A shallow kick-up underneath, then the contact ring and rounded heel.
 p=[(R*.24,2.4),(R*.56,1.9),(R-10,.7),(R-7,.08),(R-5,0),
    (R-3.4,.28),(R-2,.98),(R-.9,2.1),(R-.25,3.55),(R,5.4),
    (R,8),(R,start-2),(R,start)]
 # Integrated slope profile, paired with the analytic normal in lab_vessel.
 # Blend two smooth falloffs to avoid the old constant-slope conical band.
 shoulder_params=(start,end-start,(R-n)/(end-start))
 shoulder=[]
 for j in range(1,41):
  t=j/40
  q=2*t-1
  a=1.875*(q-2*q**3/3+q**5/5)
  b=1.40625*(q-2*q**5/5+q**9/9)
  u=.5+.5*(.24*a+.76*b)
  shoulder.append((R+(n-R)*u,start+(end-start)*t))
 p+=shoulder+[(n,H-9),(n,H-8.3),(n+.1,H-7.9),(n+.4,H-7.55),(n+1.5,H-7.15),
              (n+1.85,H-6.85),(n+2,H-6.45),(n+2,H-1.8),(n+1.75,H-.8),
              (n+1.4,H-.4),(n+1,H-.18),(n,H),(n-1.25,H-.08)]
 optical_profiles['Reagent flask']=(len(p)-1,96)
 p+=[(n-1.75,H-.29),(n-2,H-.8),(n-2,H-10),(n-2.4,end)]
 p+=[(r-2.4,z) for r,z in shoulder[-2::-1]]
 p+=[(R-2.4,start),(R-2.4,8),(R-2.75,6.3),(R-3.75,5.1),(R-5.2,4.65),(R-8,4.6),(R*.45,5.2),(R*.2,5.5)]
 lat('Reagent flask','BottleGreen' if variant==2 else 'Optical',x,y,z,p,96)
 if fill:
  r=R-2.65
  lat('Meniscus',liquid,x,y,z,[(R*.22,5.8),(R*.46,5.5),(R-8,4.95),(R-5.4,5),
    (R-4,5.5),(r-.45,6.5),(r,8.2),(r,fill-2),(r,fill+1.35),
    (r-.16,fill+1.24),(r-.45,fill+.64),(r-1,fill+.24),(r-2.2,fill+.04),(r-4,fill)],96)
 if fill:dew(x,y,z,list(reversed(p[optical_profiles['Reagent flask'][0]+1:])),fill,H-15,variant+int(x),.91)
 if key not in (44,51):idx+=1
 a=n-2.2
 lat('Ground stopper','Frost' if variant%2 else 'Walnut',x,y+H,z,[(a-1,-12),(a,-3),(a,0),(a+3,0),(a+4,1.5),(a+4,4),(a+2,5),(a*.66,7),(a*.66,10),(a+.4,12),(a+1,16),(a,18),(a-3,19)])
 hollow('Neck ring','Brass',x,y+H,z,[(n,-11),(n+1,-11),(n+1,-8),(n,-8)])
 r=R+.24;mid=h*.55;lh=min(16,h*.215)
 def labeluv(p,n):
  t=atan2(p.x*1000-x,-p.y*1000-z)-front
  return (.5+t/1.73,((variant+(key if key in (44,51) else 0))%6+.5-(p.z*1000-y-mid)/(lh*2.1))/6)
 sweep('Gummed label','Dispensary', [[(x+a*sin(t),y+h,z+a*cos(t)) for a,h in [(r-.18,mid-lh),(r,mid-lh),(r,mid+lh),(r-.18,mid+lh)]] for t in [front-.85+j*1.7/36 for j in range(37)]],uv=labeluv)
for j in range(3):
 bottle(25+2*j,0,0,0,[43,36,45][j],[142,175,120][j],[67,101,42][j],['Honey','Viridian','Wine'][j],j+1)
for j in range(5):
 bottle(44,106*(j-2),1430,[-65,-74,-53,-71,-68][j],31,[108,134,110,128,107][j],[39,65,0,74,46][j],['Viridian','Honey','Wine','Wine','Honey'][j],j)
# Cabinet glass and tinctures
for j in range(3):
 bottle(51,[-156,-41,109][j],1429,[95,115,91][j],[39,36,41][j],[145,106,172][j],[76,43,103][j],['Honey','Wine','Viridian'][j],j+2)
idx=122
sys.path.insert(0,str(Path(__file__).resolve().parent))
from raven_quill import build_quill
build_quill(sc,part,sweep,hollow,contact,optical_profiles,art,'--quill-only' in sys.argv)
idx=130
def face(name,mat,pr):lat(name,mat,0,0,0,pr,80,'Z')
face('Gauge body','Bronze',[(8,-12),(27,-12),(31,-11),(34,-8),(35,-5),(35,5),(34,7),(31,8)])
face('Dial enamel','Ivory',[(30,8),(30,9)])
def bezel():
 r=[(30,7.8),(35,6),(36,7),(36,11),(35,13),(33,14),(31,14),(30,13)]
 hollow('Raised bezel','Brass',0,0,0,r)
# Annular turned lip around the dial
def ringz(name,mat,x,y,z,R,r):
 rows=[]
 for j in range(72):
  t=2*pi*j/72
  rows.append([(x+(R+r*cos(u))*sin(t),y+(R+r*cos(u))*cos(t),z+r*sin(u)) for u in [k*pi/6 for k in range(12)]])
 part(name,mat,sum(rows,[]),[[12*j+k,12*j+(k+1)%12,12*((j+1)%72)+(k+1)%12,12*((j+1)%72)+k] for j in range(72) for k in range(12)])
ringz('Bezel','Brass',0,0,9,32.4,3.3)
ringz('Ink rule','Bronze',0,0,9,19,.24)
for i in range(41):
 a=radians(-125+6.25*i);w=.024 if i%5==0 else .012
 r=20.5 if i%5==0 else 24
 lat('Scale','Iron',0,0,0,[(r,9),(27,9),(27,9.34),(r,9.34)],2,'Z',(a-w,2*w))
sweep('Pointer','Iron',[[(u*.8+v*.6,-u*.6+v*.8,z) for u,v in [(-2,-7),(2,-7),(.4,23),(-.4,23)]] for z in [10,10.65]],.12)
face('Pivot','Brass',[(3,9.1),(3,11),(2.5,12)])
face('Gauge crystal','Optical',[(29.5,12.2),(29.6,13),(26,13.45),(15,14),(6,14.2)])
lat('Gauge stem','Brass',0,-56,0,[(10,0),(11,1),(10,3),(7,4),(5,7),(4,14),(6,17),(6,21)],36)
idx=127
# Footed turned plinth. Keep the existing bell's locating diameter.
lat('Mahogany plinth','Walnut',0,0,0,[(175,17),(200,17),(212,19),(219,23),(221,27),(220,31),(216,34),(208,35),(207,37),(207,39),(203,40),(201,45),(201,51),(203,55),(207,56),(207,58),(211,59),(213,62),(212,65),(210,67),(181,67)],120,axis='Y')
hollow('Locating ring','Brass',0,67,0,[(175.4,0),(205,0),(205,2),(203,4),(179,4),(177,5),(175.4,4)],120)
for j in range(4):
 t=pi*.25+j*pi/2
 lat('Brass bun foot','Bronze',179*sin(t),0,179*cos(t),[(11,0),(16,1),(18,4),(18,6),(16,8),(10,10),(9,14),(12,16),(12,17)],32)
for j in range(10):
 t=.314+j*pi/5
 lat('Flush stud','Bronze',193*sin(t),71,193*cos(t),[(3,0),(3,.4),(2,.95)],16)
# Humus rises around the rhizome, falling away towards the gravel lip
def ground(r,t):
 x,z=r*sin(t),r*cos(t)
 hm=sum(h*exp(-((x-a)**2+(z-b)**2)/s**2) for a,b,h,s in [(-66,46,24,37),(70,33,17,30),(84,-52,18,46),(-67,-67,25,51),(21,99,10,20)])
 return 113+max(0,1-(r/156)**2)**1.6*(54+hm+2.2*sin(x*.12)*cos(z*.095)+1.2*sin(z*.33+x*.17))
rows=[]
for r in range(2,157,2):
 rows.append([(r*sin(t),ground(r,t),r*cos(t)) for t in [j*pi/80 for j in range(160)]])
rows.append([(x,86,z) for x,y,z in rows[-1]])
sweep('Bryophyte mat','VelvetMoss',rows,uv=lambda p,n:(.5+p.x*3,.5-p.y*3))
lat('Substrate','Soil',0,0,0,[(158,68),(159,70),(159,111),(156,113),(156,85),(150,84)])
rng=random.Random(339)
def pebble(x,z,w,h,d,mat):
 y=ground(hypot(x,z),atan2(x,z))
 rings=[]
 for v,q in [(-.66,.55),(-.14,1),(.52,.86),(.85,.47)]:
  row=[]
  for i in range(7):
   t=i*tau/7
   a=q*rng.uniform(.84,1.13)
   row.append((x+w*(cos(t)*a+.15*v),y+h*(v+.09*sin(t)),z+d*a*sin(t)))
  rings.append(row)
 sweep('Charcoal' if mat=='Carbon' else 'Grit',mat,rings)
used=[]
for i in range(420):
 t=rng.random()*tau
 r=rng.uniform(112,153)
 x,z=r*sin(t),r*cos(t)
 w=rng.uniform(1.6,5.5)
 if any((x-u)**2+(z-v)**2<(w+s)**2 for u,v,s in used):continue
 used.append((x,z,w))
 pebble(x,z,w,w*.92,w*.82,rng.choice(['Stone','Soil','BronzeGrit']))
for x,z,w in [(53,79,23),(-51,95,16),(-17,115,12),(95,-27,18),(-101,3,19)]:
 pebble(x,z,w,10,8,'Carbon')
# Fine dark rachises with divided, scalloped maidenhair pinnae.
def shoot(a,b,c,t):return a*(1-t)**2+b*2*t*(1-t)+c*t*t
def cane(pts,r):
 rings=[]
 for i,p in enumerate(pts):
  tangent=(pts[min(len(pts)-1,i+1)]-pts[max(0,i-1)]).normalized()
  u=tangent.cross(Vector((0,0,1))).normalized();v=tangent.cross(u)
  rings.append([p+(u*cos(t)+v*sin(t))*r*(1-.71*i/(len(pts)-1)) for t in [j*pi/3 for j in range(6)]])
 sweep('Rachis','Twig',rings)
def pinna(p,u,v,size,mat):
 rings=[]
 for d,w in [(.02,.05),(.41,.46),(.81,.74),(.99,.71)]:
  row=[]
  for j in range(13):
   a=j/6-1
   s=d*(1-.26*a*a)
   if d>.98:s-=.105*(j%3==0)
   row.append(p+size*(u*s+v*(w*a)+Vector((0,(.13*a*a-.15*d*d)*d,0))))
  rings.append(row+[q-Vector((0,.18,0)) for q in row[::-1]])
 sweep('Pinna',mat,rings)
for j,(dx,dz,h,crest) in enumerate([(-138,42,326,358),(112,54,412,418),(-84,110,247,292),(80,119,232,276),(-120,-57,360,369),(135,-32,288,324),(-35,128,191,261),(6,58,376,395)]):
 A=Vector((dx*.13,138,dz*.13));B=Vector((dx*.21,crest,dz*.32));C=Vector((dx,h,dz))
 pts=[shoot(A,B,C,k/22) for k in range(23)]
 cane(pts,1.15)
 for k in range(10):
  t=.28+.071*k
  side=(-1)**(j+k)
  p=shoot(A,B,C,t)
  u=(shoot(A,B,C,t+.01)-p).normalized()
  lateral=Vector((dz,0,-dx)).normalized()*side
  length=min(64,(1.1-t)*112)
  vec=(u*.35+lateral*.9+Vector((0,.16,0))).normalized()
  q=p+length*vec
  mid=(p+q)*.5+Vector((0,6,0))
  cane([shoot(p,mid,q,k/6) for k in range(7)],.53)
  for i in range(6):
   a=.15+.165*i
   start=shoot(p,mid,q,a)
   off=vec.cross(Vector((0,1,0))).normalized()
   axis=(vec*.55+off*((-1)**i)*.82+Vector((0,rng.uniform(-.28,.37),0))).normalized()
   if i==5:axis=vec
   axis=Vector((axis.x,axis.y-.54*axis.z,axis.z)).normalized()
   broad=axis.cross(Vector((0,1,.68))).normalized()
   size=min(15,length*.28)*(1.1-a*.28)
   if hypot(start.x,start.z)+size<166:pinna(start,axis,broad,size,'PinnaLight' if j in (0,1,4,7) else 'PinnaDark')
# Right hand bleed cock with a continuous return
idx=128
lat('Needle valve','Bronze',194,71,0,[(7,0),(8,2),(6,6),(4,8),(4,30),(7,32),(7,36),(9,38),(9,56),(7,58),(7,61),(4,61),(4,71),(9,72),(10,74),(10,76),(8,77)],32)
tube('Glass gland','Brass',0,[(x,118,pi/2,r) for x,r in [(175,6),(180,6),(181,8),(185,8),(187,5),(203,5),(204,7),(209,7),(211,5)]])
bend=[(211,118,pi/2,3.6)]
for j in range(1,19):
 t=j*pi/36
 bend.append((211+28*sin(t),90+28*cos(t),pi/2+t,3.6))
for j in range(19):
 t=j*pi/36
 bend.append((216+23*cos(t),70-23*sin(t),pi+t,3.6))
bend.append((201,47,pi*1.5,3.6))
tube('Return line','Copper',0,bend,16)
# In station coordinates x points towards sitter, z to left
idx=125
X=-76;Z=80
slab('Cast shoe','Iron',X,6.2,Z,142,12.4,151,5)
slab('Brass fillet','Brass',X,13.2,Z,133,1.6,142,.6)
lat('Spirit lamp','Bronze',X,14,Z,[(28,0),(34,2),(37,8),(38,17),(36,23),(31,27),(14,31),(12,34),(12,39),(10,41)])
lat('Wick','Ivory',X,54,Z,[(5,0),(5,6),(3,7)])
lat('Standard','Brass',X-61,14,Z,[(10,0),(10,5),(8,7),(5,12),(4,17),(4,192),(6,195),(6,199),(4,202)])
hollow('Cradle','Bronze',X,97,Z,[(47,-4),(48,-5),(51,-4),(52,-2),(52,2),(50,4),(47,4)])
slab('Clamp','Brass',X-55,97,Z,20,8,13,1.3)
# test tube rack
x=-71
slab('Rack foot','Walnut',x,7,-304,67,14,198,3)
for z in [-391,-217]:
 lat('Baluster','Brass',x,14,z,[(8,0),(8,4),(5,7),(4,11),(4,75),(6,80),(6,84)])
for u in [-19,19]:slab('Rack stretcher','Walnut',x+u,94,-304,10,12,192,1.5)
for z in [-391,-217]:slab('Rail return','Walnut',x,94,z,28,12,18,1)
for j in range(3):
 z=-361+j*57
 hollow('Tube collar','Brass',x,94,z,[(12.6,-4),(14.2,-4),(14.2,4),(12.6,4)])
 lat('Cork','Walnut',x,166,z,[(9,-9),(10,1),(11,2),(11,11),(10,12)])
idx=126
# roll the retort continuously from its bulb across an elliptical neck
path=[]
for h,r in [(78,22),(79,27),(83,33),(91,41),(101,47),(113,51),(126,52),(139,50),(151,46),(162,39),(174,29),(182,20),(191,15),(204,13),(230,12),(254,12)]:
 path.append((Z,h,0,r))
for j in range(1,33):
 a=radians(127*j/32)
 path.append((Z-51*(1-cos(a)),254+51*sin(a),a,12-3*j/32))
z0,h0,a0,_=path[-1]
for j in range(1,23):
 q=j/22;t=a0+(.5-.5*cos(pi*q))*(pi-a0)
 z0-=sin(t)*6;h0+=cos(t)*6
 path.append((z0,h0,t,9-3*q))
path.append((z0,h0-31,pi,6))
def arc(path,x):
 return [[(x+r*cos(u),h+r*sin(u)*sin(a),z+r*sin(u)*cos(a)) for u in [2*pi*k/44 for k in range(44)]] for z,h,a,r in path]
sweep('Swan neck','Optical',arc(path+[(z,h+(3 if h==78 else 0),a,r-1.8) for z,h,a,r in path[::-1]],X))
dew(X,0,Z,[(r-1.8,h) for _,h,_,r in path[:16]],129,212,37)
lat('Mother liquor','RetortAmber',X,0,Z,[(21,81.4),(26,82),(32,86),(38,91),(44,101),(48,113),(49,125),(48.4,129),(46,127),(40,127)])
H=h0-10
# Integrate a smoothstep slope between the straight cone and vertical neck.
# Tangent support rings isolate the long walls from the rolled rim and foot.
def receiver_wall(radius,base,height,slope):
 center=height+(base-radius)/slope
 wall=[(base,height),(base-2*slope,height+2)]
 for j in range(33):
  t=j/32
  wall.append((radius+40*slope*(.5-t+t**3-.5*t**4),center-20+40*t))
 return wall+[(radius,H-8),(radius,H-6)]
outer=receiver_wall(15,43,10,4/13)
inner=receiver_wall(13,40,9,23/78)
profile=[(36,0),(41,2),(43,6)]+outer+[(15,H-5),(15.3,H-4.5),(16.6,H-4),
 (17,H-3.3),(17,H-1.2),(16.7,H-.5),(16,H),(14,H),(13.35,H-.3)]
optical_profiles['Receiver']=(len(profile)-1,112)
profile+=[(13,H-1),(13,H-4)]+inner[::-1]+[(38,4)]
lat('Receiver','Optical',X,0,z0,profile,112)
dew(X,0,z0,inner+[(13,H)],40,H-4,42,.86)
lat('Distillate','DistilledAzure',X,0,z0,[(36,4.3),(39.5,9),(30,40),(29,38),(26,38)])
# beaker with rolled rim and graduations
idx=116
def glass(name,x,z,p,mat='Optical'):
 lat(name,mat,x-1920,790,z-260,p)
# A drawn pouring lip, tapered into the wall above the last graduation.
def measuring_beaker():
 profile=[(8,1.2),(25,.85),(34,.1),(36,0),(38,.38),(39.6,1.5),(40.6,3),(41,5.5),
          (41,10),(41,83),(41,92),(41,98),(41,102),(41,105),(41.25,107),
          (42,108.4),(43.3,109.1),(43.85,109.8),(44,110.55),(43.75,111.35),
          (43,111.95),(42.1,112),(41.1,111.7)]
 optical_profiles['Beaker']=(len(profile)-1,128)
 profile+=[(40.35,110.9),(39.5,109.25),(39.1,107.6),(39,105),(39,102),(39,98),
           (39,92),(39,83),(39,9),(38.9,7),(38.3,5.5),(37.1,4.55),(35,4.15),(26,4.15),(9,4.55)]
 def point(r,h,t):
  u=max(0,min(1,(h-87)/25))
  pull=exp(-((t-pi+.24)/.29)**2)*u*u
  r+=10*pull
  return (-1864+r*sin(t),790+h+1.75*pull,-411+r*cos(t))
 sweep('Beaker','Optical',[[point(r,h,t*2*pi/128) for t in range(128)] for r,h in profile])
measuring_beaker()
contact(-1864,790,-411,41)
dew(-1864,790,-411,[(39,6),(39,105)],62.55,104,59)
# 61 mm waterline, 0.2 mm clearance and a raised wetting line at the wall.
lat('Water','BeakerWater',-1864,790,-411,[(9,4.85),(26,4.5),(35,4.5),(36.9,4.9),
 (38,5.9),(38.6,7.2),(38.8,9),(38.8,59.4),(38.8,62.55),(38.68,62.5),
 (38.42,61.94),(37.9,61.4),(37,61.09),(35.4,61),(25,61)],128)
for i in range(9):
 h=802+10*i
 lat('Measure','Frost',-1864,h,-411,[(41,0),(41.2,0),(41.2,1),(41,1)],10,cut=(1.24,.51 if i%2==0 else .25))
for j in range(3):
 z=-361+j*57
 glass('Culture tube',x,z,[(3,14),(6,15),(9,18),(11,21),(12,26),(12,162),(13,163),(13,165),(12,166),(10.5,166),(10.5,26),(9,21),(6,18),(3,16)])
 h=[87,123,65][j]
 dew(x-1920,790,z-260,[(10.5,26),(10.5,166)],h+1,155,60+j,.68)
 glass('Elixir',x,z,[(2,17),(5,18),(8,21),(10,26),(10,h+1),(9,h),(7,h-.2)],['TubeRuby','TubeJade','TubeViolet'][j])
optics_only=any(flag in sys.argv for flag in ('--optics-only','--desk-only','--retort-only','--quill-only'))
with open(tmp/('optics.bin' if optics_only else 'botany.bin'),'wb') as f:
 for i,parts in groups.items():
  for mat,buf in parts.items():
   if '--quill-only' in sys.argv and i!=122:continue
   if '--desk-only' in sys.argv and i not in (116,126):continue
   if '--retort-only' in sys.argv and i!=126:continue
   if optics_only and i!=122 and mat not in liquids and mat not in ('Optical','BottleGreen','LabInner','LabContact','InnerDew'):continue
   # Mark optional UV2 records so older temporary exports remain readable.
   record=mat+'+uv2' if mat in ('Optical','BottleGreen') else mat
   f.write(struct.pack('<III',i,len(record),len(buf))+record.encode()+buf)
if not optics_only:bpy.data.libraries.write(str(art/'WardianStudy.blend'),{sc},compress=True)
print(z0,H,len(sc.objects))


