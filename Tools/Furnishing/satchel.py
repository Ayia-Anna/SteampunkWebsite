"""A cut-leather satchel. Pattern coordinates are millimetres, Y up, +Z front."""
import bpy,bmesh,math,struct
from math import sin,cos,pi,sqrt,exp
from mathutils import Vector as V
from mathutils.bvhtree import BVHTree
from pathlib import Path
out=Path(__file__).resolve().parents[3]/'SteampunkArt/SourceArt/Blender'
import numpy as np
high=globals().get("high",True)
tag='High' if high else 'Low'
sc=bpy.data.scenes.new('Satchel '+tag)
atlas={'Three pleat gusset':(12,12,268,1000),'Rolled flap':(304,12,708,610),'Moulded slip pocket':(304,646,708,366)}
grid={}
def mapped(name,u,v):
 x,y,w,h=atlas[name]
 return ((x+w*u)/1024,(y+h*v)/1024)
bpy.context.window.scene=sc
parts=[]
colors={'TravelHide':(.20,.069,.037),'SaddleHide':(.134,.037,.019),'Brass':(.65,.36,.10),'WaxedFlax':(.51,.29,.125),'Iron':(.018,.009,.005)}
mats={}
for k,c in colors.items():
 m=bpy.data.materials.new('Saddlery '+k);m.diffuse_color=(*c,1);m.metallic=.85 if k=='Brass' else 0;m.roughness=.42;mats[k]=m
hide='TravelHide';dark='SaddleHide';gold='Brass'
def obj(name,v,f,uv,mat,t=0):
 v=[fit(p) for p in v] if name!='Waxed linen' else v
 me=bpy.data.meshes.new(name)
 me.from_pydata([(x*.001,-z*.001,y*.001) for x,y,z in v],[],f);me.update()
 u=me.uv_layers.new()
 for l in me.loops:u.data[l.index].uv=uv[l.vertex_index]
 ob=bpy.data.objects.new(name,me);sc.collection.objects.link(ob);me.materials.append(mats[mat])
 parts.append((ob,mat))
 for p in me.polygons:p.use_smooth=True
 if t:
  s=ob.modifiers.new('Leather thickness','SOLIDIFY');s.thickness=.001*t;s.offset=0;s.use_even_offset=False
  b=ob.modifiers.new('Burnished edge','BEVEL');b.width=(.00026 if name=='Padded grip' else .00039)*t;b.segments=3 if high else 1;b.limit_method='ANGLE';b.angle_limit=.86
 return ob
def panel(name,fn,n,m,mat=hide,t=4):
 if name in atlas:
  n,m=({'Three pleat gusset':(78,295),'Rolled flap':(152,180),'Moulded slip pocket':(124,96)} if high else {'Three pleat gusset':(36,83),'Rolled flap':(22,40),'Moulded slip pocket':(21,16)})[name]
 elif not high and name not in ('Pocket boxing','Saddle lug','Shoulder sling'):
  n,m=max(2,n*2//3),max(2,m*2//3)
 v=[];f=[];uv=[]
 for j in range(m+1):
  for i in range(n+1):
   p=V(fn(i/n,j/m));k=len(v);v.append(p)
   uv.append(((uv[k-1][0]+(p-v[k-1]).length/400) if i else 0,(uv[k-n-1][1]+(p-v[k-n-1]).length/400) if j else 0))
   if i and j:f.append((k-n-2,k-n-1,k,k-1))
 if name in atlas:
  uv=[mapped(name,i/n,j/m) for j in range(m+1) for i in range(n+1)]
  grid[name]=(m,n)
 return obj(name,v,f,uv,mat,t)
def sweep(name,path,r,mat=gold,N=10,axis=None,closed=False,ell=1):
 if not high:N=max(5,N//2)
 v=[];f=[];uv=[];p=list(map(V,path));a=V(axis or (0,0,1));d=0
 for i,q in enumerate(p):
  w=(p[(i+1)%len(p) if closed else min(i+1,len(p)-1)]-p[i-1 if closed else max(i-1,0)]).normalized()
  if abs(w.dot(a))>.999:a=w.orthogonal()
  b=w.cross(a).normalized();a=b.cross(w).normalized()
  if i:d+=(q-p[i-1]).length
  for j in range(N):
   h=j*2*pi/N;k=len(v);v.append(q+r*(cos(h)*a*ell+sin(h)*b));uv.append((d/300,j*r*.021))
   if i or closed:
    l=i*N+(j+1)%N;f.append(((k-N)%(N*len(p)),(l-N)%(N*len(p)),l,k))
 if not closed:f.extend([tuple(reversed(range(N))),tuple(range(len(v)-N,len(v)))])
 obj(name,v,f,uv,mat)
thread=[]
def stitch(path,target=None):
 if target is None:target=parts[-1][0]
 p=list(map(V,path));d=0;at=0
 for a,b in zip(p,p[1:]):
  l=(b-a).length
  if l<.0001:continue
  while at<d+l:
   u=(b-a)/l;start=a+u*(at-d);thread.append((start,start+u*3.05,target));at+=4.25
  d+=l
def ring(name,c,a,b,r=2):
 sweep(name,[V(c)+V(a)*cos(i*pi/20)+V(b)*sin(i*pi/20) for i in range(40)],r,closed=True)
def stud(c,r=5,axis=(0,0,1),mat=gold):
 a=V(axis);u=a.orthogonal().normalized();w=a.cross(u)
 v=[];uv=[];f=[]
 for i,(s,h) in enumerate(((.89,-.15),(1,.04),(.96,.26),(.71,.43),(.34,.51))):
  for j in range(20):
   q=j*pi/10;k=len(v);l=i*20+(j+1)%20
   v.append(V(c)+r*(a*h+s*(u*cos(q)+w*sin(q))));uv.append((s*cos(q)*.05,s*sin(q)*.05))
   if i:f.append((k-20,l-20,l,k))
 f.extend([tuple(reversed(range(20))),tuple(range(80,100))]);obj('Dome',v,f,uv,mat)
def seq(n):return [i/n for i in range(n+1)]
# Accordion gusset wraps under the base, closing both side walls in a single cut.
def bump(x,center,width):
 return exp(-((x-center)/width)**2)
# Bellows open around the contents below the fixed shoulder lugs.
def clamp01(a):return min(1,max(a,0))
def ease(t):
 t=clamp01(t)
 return t*t*(3-2*t)
def fit(p):
 x,y,z=p
 # Taper is applied to the assembled cut patterns, before thickness.
 f=1.172-.386*ease((y-8)/282)
 f+=.062*bump(y,51,54)
 z=z*f+4*ease(y/260)
 return V((x,y-11*ease((y-261)/86),z))
def bellows(u,v):
 a=v*888
 if a<271:x,y,nx,ny=-155,299-a,1,0
 elif a<315:
  q=(a-271)*pi/88;x,y,nx,ny=-127-28*cos(q),28-28*sin(q),cos(q),sin(q)
 elif a<573:x,y,nx,ny=-127+(a-315)*254/258,0,0,1
 elif a<617:
  q=(a-573)*pi/88;x,y,nx,ny=127+28*sin(q),28-28*cos(q),-sin(q),cos(q)
 else:x,y,nx,ny=155,28+a-617,-1,0
 j=min(2,int(u*3));t=3*u-j
 # Biased channels. The two interior spines spread apart under the load.
 low=1-ease((y-35)/145)
 seams=(-68,-24-4*low+2*bump(y,139,50),20-1.8*low,68)
 z=seams[j]+t*(seams[j+1]-seams[j])
 z+=sin(pi*u)*(3.8*bump(y,67,59)-2.2*bump(y,228,63))
 h=1 if x>0 else -1
 # The bottom changes from a valley in the side wall to a tucked V.
 s=sin(pi*t)
 skew=(t-.5)*(14,-8,22)[j]*h
 fold=(1-sqrt((2*t-1)**2+.018))/(1-sqrt(.018))
 fold=max(0,fold)**(2.35,2.7,2.15)[j]
 z+=s*(-4,2,5)[j]*bump(y,0,45)
 transition=ease((y-4)/(47,60,53)[j])
 side=s**(1.84+1.7*low)
 depth=(14,17,16)[j]+(3,1,5)[j]*low
 foot=(15,10,17)[j]+h*(1,-1,0)[j]
 d=2.65+side*depth*transition+fold*foot*(1-transition)
 d+=side*(2.3*bump(y,270,49)*sin(pi*u)-3.4*bump(y,96+skew,50))
 d-=s*s*(4.8,5.6,4.1)[j]*bump(y,(34,47,39)[j]+skew,15)
 z+=s*(2,-2,3)[j]*bump(y,39+skew,28)
 if high:
  d+=s*s*(1.35*bump(y,50+skew,9)-1.05*bump(y,24-skew,8))
 return x+nx*d,y+ny*d-22*bump(y,299,38)*bump(u,0,.24)-4*bump(u,.76,.12)*bump(y,299,18),z
panel('Three pleat gusset',bellows,30,76,dark,1.8)
for u in [0,1/3,2/3,1]:
 sweep('Gusset welt',[bellows(u,v) for v in seq(90)],2.1,dark,6)
# Rounded patterns. A single inset path follows the four corners without crossing.
def outline(w,lo,hi,r,d):
 for x,y,start in [(w-r,hi-r,0),(-w+r,hi-r,1),(-w+r,lo+r,2),(w-r,lo+r,3)]:
  for i in seq(10):
   a=(start+i)*pi/2
   yield x+(r-d)*cos(a),y+(r-d)*sin(a)
def round_corner(x,y,w,r):
 # Map both axes of the corner patch, avoiding collapsed quads on either rim.
 a=max(0,(abs(x)-w+r)/r);b=max(0,(r-y)/r)
 return x-math.copysign(r*a*(1-sqrt(1-b*b*.5)),x),y+r*b*(1-sqrt(1-a*a*.5))
def facegrid(w,lo,hi,r,u,v):
 x,y=round_corner(w*(2*u-1),min(v,1-v)*(hi-lo),w,r)
 return x,lo+y if v<.5 else hi-y
def facing(z,hi):
 def cut(u,v):
  x,y=facegrid(158,0,hi,25,u,v)
  return x,y,z+(3 if z>0 else -1)*sin(pi*u)*sin(pi*v)
 panel('Back lining' if z<0 else 'Front lining',cut,36,8,dark,5)
 pts=[(x,y,z+math.copysign(2.8,z)) for x,y in outline(158,0,hi,25,6)]
 stitch(pts+[pts[0]])
facing(-69.7,261)
facing(70,300)
def pocket(x,y):
 # Fullness between the welt and buckle. Leave the centre under tension.
 d=min(134-abs(x),y-18,233-y)
 roll=1-exp(-max(0,d)/10)
 depth=5.2-2.15*bump(x,-5,33)
 depth+=3.9*bump(x,-91,41)*bump(y,55+.08*x,29)
 depth+=3.3*bump(x,94,49)*bump(y,58,42)
 depth-=2.8*bump(x,113,19)*bump(y,80-.16*(x-100),17)
 depth+=1.6*bump(x,-56,48)*bump(y,115,40)
 depth-=1.7*bump(x,-112,18)*bump(y,78+.23*(x+117),13)
 if high:
  depth-=.68*bump(x,117,11)*bump(y,73-.36*(x-116),5)
  depth+=.48*bump(x,-108,15)*bump(y,60+.16*(x+106),8)
 return 81.5+roll*depth
def pocket_cut(u,v):
 x,y=facegrid(134,18,233,25,u,v)
 return x,y,pocket(x,y)
slip=panel('Moulded slip pocket',pocket_cut,56,35,hide,4.6)
# Close the lower corners with one continuous boxing strip.
path=list(outline(134,18,233,25,2))[11:]
path=[(-132,222)]+path[10:]+[(132,222)]
panel('Pocket boxing',lambda u,v:(*path[round((len(path)-1)*u)],72+9.5*v),len(path)-1,2,dark,3)
pts=list(outline(134,18,233,25,6))
seam=[]
for (x,y),(xx,yy) in zip(pts,pts[1:]+pts[:1]):
 for t in seq(max(1,int(math.hypot(xx-x,yy-y)/3)))[:-1]:
  a=x+t*(xx-x);b=y+t*(yy-y)
  seam.append((a,b,pocket(a,b)+2.35))
stitch(seam+[seam[0]],slip)
# Develop the turn in arc length. Each column stays distinct at the hem,
# and a short flat lap seats against the back before the crown starts.
def fall(x,y):
 t=max(0,(260-y)/117)
 # The buckle pulls down the centre; the shoulders roll over the contents.
 relief=3.15*bump(x,-76,51)*bump(y,252+.15*x,53)
 relief+=2.75*bump(x,86,58)*bump(y,271-.31*x,39)
 relief-=2.25*bump(x,123,34)*bump(y,228+.03*x,36)
 relief-=1.95*bump(x,-132,28)*bump(y,207-.09*x,29)
 relief+=3.1*bump(x,-33,37)*bump(y,300,23)
 if high:
  relief+=1.1*bump(x,131,17)*bump(y,261-.28*(x-131),13)
  relief-=.84*bump(x,-112,30)*bump(y,287+.24*(x+112),10)
 return 96+1.32*relief+2.25*(t*t*(3-2*t))-(1.9*(x/161)**2+1.6*bump(x,-93,39))*t*t
def flap(u,v):
 x=161*(2*u-1)
 if v<=.1:return V((x,235+v*250,-78))
 if v<=.65:
  a=pi*(v-.1)/.55
  y=260+88*sin(a)
  f=ease((a-1.72)/1.23)
  # Broad pressure under the carry tabs, tapering into the front roll.
  shoulder=sin(a)**2*ease((a-1.53)/.6)
  dent=shoulder*(2.8*bump(x,-83,25)+2.1*bump(x,93,31)-1.7*bump(x,16,49))
  return V((x,y-.68*dent,9-87*cos(a)+f*(fall(x,y)-96)-dent))
 x,h=round_corner(x,117*(1-v)/.35,161,66)
 y=143+h+17*(x/161)**2*(1-h/117)
 return V((x,y,fall(x,y)))
panel('Rolled flap',flap,48,40,hide,6)
def lip(x,h):
 y=143+h+17*(x/161)**2*(1-h/117)
 return V((x,y,fall(x,y)+3.13))
for s in (-1,1):
 seam=[]
 for v in seq(70):
  v=.65*v
  a=pi*max(0,v-.1)/.55
  seam.append(flap(.5+s*155/322,v)+V((0,3.12*sin(a),-3.12*cos(a))))
 seam+=[lip(155*s,117-51*t) for t in seq(15)]
 seam+=[lip(s*(95+60*cos(t*pi/2)),66-60*sin(t*pi/2)) for t in seq(28)]
 stitch(seam)
stitch([lip(190*t-95,6) for t in seq(64)])
stitch([(x,242,-81.12) for x in (-155,155)])
# Billet, cast buckle with a roller, keeper and tongue.
def billet(u,v):
 w=14+9*exp(-((v-.83)*10)**2)-10*v**36-12*(1-v)**34
 return (2*u-1)*w,29+180*v,103.4-8.5/(1+exp(34*(v-.38)))+3*exp(-((v-.51)*15)**2)
panel('Shield end billet',billet,5,44,dark,4)
for u in (.105,.895):stitch([V(billet(u,v))+V((0,0,2.03)) for v in seq(80)])
stud((0,194,105.4),5.6)
for y in (67,96,116,154):
 stud((0,y,billet(.5,(y-29)/180)[2]+1.97),1.98,mat='Iron')
def rect(w,h,r):
 return [(sx*(w-r)+r*cos(a),sy*(h-r)+r*sin(a)) for i,(sx,sy) in enumerate(((1,1),(-1,1),(-1,-1),(1,-1))) for a in [(i+t)*pi/2 for t in seq(6)]]
sweep('Buckle',[(x,124+y,107+y*.19) for x,y in rect(21,16,6)],2.55,closed=True)
sweep('Roller',[(-14,140,110),(14,140,110)],3.6,N=20)
sweep('Pin',[(0,141,111),(0,137,115),(0,120,111),(0,116,108)],2)
panel('Billet anchor',lambda u,v:((2*u-1)*18,65+74*v,91.2+10*v),6,8,dark,3)
sweep('Keeper',[(x,83,98+z) for x,z in rect(20,6,4)],1.7,hide,10,(0,1,0),True,4)
# Rolled handle with stitched edges and brass swivels.
def handle(u,v):
 return 108*u-54,378+10*sin(pi*u),10+13*(2*v-1)
panel('Padded grip',handle,28,6,hide,12)
for v in (.16,.84):stitch([V(handle(u,v))+V((0,6.05,0)) for u in seq(52)])
for s in (-1,1):
 ring('Grip link',(s*60,367,10),(s*5,-10,0),(0,0,12),2.5)
 panel('Grip foot',lambda u,v:(s*(62+46*u),353.24+6*exp(-((u-.08)*9)**2)-1.25*(2*v-1)**2,10+(2*v-1)*(15-6*u**10)),20,10,dark,5)
 stud((s*91,356,10),5,(0,1,0))
 panel('Grip fold',lambda u,v:(s*(49+11*u),377-3*u,10+17*(v-.5)),5,5,dark,5)
 # The lug sits down inside the central valley and wraps the straight D bar.
 def lug(u,v):
  k=round(v*36)
  if k<=16:
   t=k/16
   z=(2*u-1)*(11-6*(1-t)**12-3*t**5)
   return s*(138+8*(z/12)**2*(1-t**4)+15.9*t**4*(5-4*t)),194+64*t,z
  if k<=30:
   a=(k-16)*pi/14
   return s*(158.63-4.73*cos(a)),258+4.73*sin(a),(2*u-1)*8
  t=(k-30)/6
  return s*(163.36-11*t*t),258-21*t,(2*u-1)*8
 panel('Saddle lug',lug,6,36,dark,3.8)
 for k in (3,10):
  x,y,z=lug(.5,k/36)
  stud((x+s*1.9,y,z),4.5,(s,0,0))
 sweep('D bar',[(s*(165-y*.49),245+y,z) for z,y in rect(15,13,10)],2.35,closed=True)
 # Lobster snap in a plane perpendicular to the D. Spindle and collars
 # share the downward tilted axis from the jaw to the lower loop.
 def axis(t,offset=0):return V((s*(172+.315*t+offset),231-t,0))
 ring('Swivel jaw',axis(5),(s*3.95,-12.5,0),(s*9,2.84,0),2.25)
 sweep('Gate',[axis(t,6.9) for t in (2,13)],1.85)
 stud(axis(12,7)+V((0,0,2)),2.5)
 sweep('Shank',[axis(17),axis(29)],3.75,N=14)
 for h in (21,26):sweep('Swivel collar',[axis(h-1),axis(h+1)],4.9,N=16)
 sweep('Strap loop',[(s*(184-y*.27),194+y,z) for z,y in rect(18.7,9,5)],2.25,closed=True)
def bez(a,b,c,d,n):
 return [V(a)*(1-t)**3+V(b)*(3*t*(1-t)**2)+V(c)*(3*t*t*(1-t))+V(d)*t**3 for t in seq(n)[:-1]]
p=[]
for s in (-1,1):
 line=bez((s*181.35,183.65,0),(s*198.5,119,0),(s*217,94,87),(s*217,33,87),32)
 line+=[V((s*(187+30*cos(a)),33-30*sin(a),87)) for a in [t*pi/2 for t in seq(15)]]
 if s<0:p=line[:-1]+bez(line[-1],(-139,3,87),(-113,3,143),(-20,3,143),36)+bez((-20,3,143),(102,3,143),(139,3,87),(187,3,87),40)
 else:p+=line[::-1]
def strap(u,v):
 i=round(u*(len(p)-1));a=p[min(len(p)-1,i+1)]-p[max(i-1,0)]
 a.normalize()
 w=(V((0,0,1))-a*a.z).normalized()
 return p[i]+(v-.5)*27*w

def sling_seam(v):
 stitch([strap(u,v)+2.19*(strap(u,1)-strap(u,0)).cross(p[min(len(p)-1,i+1)]-p[max(0,i-1)]).normalized() for i,u in enumerate(seq(len(p)-1))])
ends=[]
for s in (-1,1):
 # Wrap the same strap back over the bar. Sample the moving strap frame
 # for both the return and the rivet; neither is fixed to world vertical.
 def pick(i,v):return strap(i/(len(p)-1) if s<0 else 1-i/(len(p)-1),v)
 def frame(i):
  w=(pick(i,1)-pick(i,0)).normalized()
  t=(pick(i+1,.5)-pick(max(0,i-1),.5)).normalized()
  return (w.cross(t)*s).normalized()
 def folded(u,v):
  i=round(17*u)
  if i<=10:
   a=pi*i/10
   return pick(0,v)+frame(0)*5.3*(1-cos(a))+(pick(0,.5)-pick(1,.5)).normalized()*5.3*sin(a)
  k=i-10
  return pick(k,v)+frame(k)*(4.6+6.0*exp(-k*k/3.5))
 ends.append([(folded(i/17,0),folded(i/17,1)) for i in range(1,18)])
 stud(folded(15/17,.5)+frame(5)*2,4.7,frame(5))
belt=ends[0][::-1]+[(strap(u,0),strap(u,1)) for u in seq(len(p)-1)]+ends[1]
def strip(u,v):
 a,b=belt[round(u*(len(belt)-1))]
 return a.lerp(b,v)
panel('Shoulder sling',strip,len(belt)-1,2,hide,4.4)
for v in (.1,.9):sling_seam(v)
# Project the stitches to the thickened panel, including local pressure folds.
bpy.context.view_layer.update()
dg=bpy.context.evaluated_depsgraph_get()
trees={}
from mathutils.geometry import barycentric_transform
sewn=[]
charts={}
def sew_uv(target,pos):
 mesh=target.data
 if target not in charts:
  charts[target]=BVHTree.FromPolygons([v.co for v in mesh.vertices],[t.vertices for t in mesh.loop_triangles],all_triangles=True)
 hit,_,i,_=charts[target].find_nearest(V((pos.x,-pos.z,pos.y))*.001)
 tri=mesh.loop_triangles[i]
 return tuple(barycentric_transform(hit,*[mesh.vertices[j].co for j in tri.vertices],*[mesh.uv_layers.active.data[j].uv.to_3d() for j in tri.loops]))[:2]
def seat(target,p):
 p=fit(p)
 if target not in trees:trees[target]=BVHTree.FromObject(target,dg)
 hit,normal,_,dist=trees[target].find_nearest(V((p.x,-p.z,p.y))*.001)
 hit=V((hit.x,hit.z,-hit.y));normal=V((normal.x,normal.z,-normal.y))
 assert dist<.005,(target.name,dist)
 return hit*1000+normal*.17,normal
v=[];uv=[];f=[]
for a,b,target in thread:
 if not high and target.name.split(".")[0] in atlas:continue
 a,n=seat(target,a);b,m=seat(target,b)
 if high and target.name.split('.')[0] in atlas:sewn.append((sew_uv(target,a),sew_uv(target,b)))
 w=(b-a).normalized();u=(n+m).normalized();q=w.cross(u).normalized();k=len(v)
 for h in (a,b):
  for j in range(3):
   v.append(h+.51*(u*cos(j*2*pi/3)+q*sin(j*2*pi/3)));uv.append((j*.002,.01 if h==a else 0))
 for j in range(3):f.append((k+j,k+(j+1)%3,k+3+(j+1)%3,k+3+j))
 f.extend([(k+2,k+1,k),(k+3,k+4,k+5)])
obj('Waxed linen',v,f,uv,'WaxedFlax')
bpy.context.view_layer.update()
dg=bpy.context.evaluated_depsgraph_get()
checks={}
records={'thread':np.array(sewn),'charts':np.array(list(atlas.values())),'panels':np.array(list(atlas))}
triangles=0
import io
with (io.BytesIO() if high else (out/'Satchel.tmp').open('wb')) as file:
 for ob,mat in parts:
  ev=ob.evaluated_get(dg);me=ev.to_mesh()
  bm=bmesh.new();bm.from_mesh(me)
  assert all(e.is_manifold for e in bm.edges),ob.name
  bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
  bm.to_mesh(me);bm.free();me.update();me.calc_loop_triangles()
  assert all(max(map(abs,v.co))<.41 and v.co.z>-.001 for v in me.vertices),ob.name
  name=ob.name.split('.')[0]
  if name!='Waxed linen':
   faces=[tuple(t.vertices) for t in me.loop_triangles]
   tree=BVHTree.FromPolygons([v.co*1000 for v in me.vertices],faces,all_triangles=True)
   assert not any(i<j and set(faces[i]).isdisjoint(faces[j]) for i,j in tree.overlap(tree)),name
   checks.setdefault(name,[]).append(tree)
  triangles+=len(me.loop_triangles)
  if name in grid:
   m,n=grid[name]
   mesh=ob.data;mesh.update()
   records[name]=np.array([(*vert.co,*vert.normal) for vert in mesh.vertices],dtype=np.float32).reshape(m+1,n+1,6)
  if high:
   ev.to_mesh_clear()
   continue
  data=me.uv_layers.active.data
  file.write(struct.pack('<II',(5 if name in atlas else list(colors).index(mat)),len(me.loop_triangles)))
  for tri in me.loop_triangles:
   for k in reversed(tri.loops):
    x,y,z=me.vertices[me.loops[k].vertex_index].co
    a,b,c=me.corner_normals[k].vector
    edge=1-abs(me.polygons[tri.polygon_index].normal.dot(me.corner_normals[k].vector))
    file.write(struct.pack('<9f',x,z,-y,a,c,-b,*data[k].uv,edge))
  ev.to_mesh_clear()
for a,b in [('Rolled flap','Back lining'),('Rolled flap','Front lining'),('Rolled flap','Three pleat gusset'),
            ('Rolled flap','Moulded slip pocket'),('Shoulder sling','Strap loop'),('Swivel jaw','D bar')]:
 assert not any(x.overlap(y) for x in checks[a] for y in checks[b]),(a,b)
if not high:(out/'Satchel.tmp').replace(out/'Satchel.bin')
np.savez(out/('Pattern'+tag+'.npz'),**records)
bpy.data.libraries.write(str(out/('Satchel'+tag+'.blend')),{sc},compress=True)
print(triangles,len(parts),len(thread),sc.name)
