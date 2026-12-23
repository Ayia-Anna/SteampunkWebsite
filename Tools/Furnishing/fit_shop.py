"""Blender workshop. Dimensions below are in mm. Faces are fitted separately at export."""
from pathlib import Path
source=Path(__file__).with_name("oak_shop.py").read_text(encoding="utf-8-sig")
exec(source.split("def dado(")[0].replace("Attic - oak and hide","Attic - cabinet interiors and unions"))
beam_frames={}
def board(k,l,r,b,t,z0,z1,axis=None,w=1.25):
    grain=int(np.argmax([r-l,t-b,z1-z0])) if axis is None else axis
    cut(k,[(x*.001,y*.001) for x,y in [(l,b),(r,b),(r,t),(l,t)]],2,z0*.001,z1*.001,w*.001,grain,orig)
def tray(k,l,r,b,t,z0,z1,side=False):
    def blank(a,c,d,e,f,g):
        if side:board(k,f,g,d,e,a,c,w=.84)
        else:board(k,a,c,d,e,f,g,w=.84)
    blank(l,r,b,b+8,z0,z1)
    blank(l,l+11,b+8,t,z0,z1)
    blank(r-11,r,b+8,t,z0,z1)
    blank(l+11,r-11,b+8,t,z0,z0+11)
def cabinet(k,w,b,t,z0,z1,th):
    board(k,-w,w,b,t,z0,z0+14,1)
    for x in [-w,w-th]:board(k,x,x+th,b,t,z0+14,z1,1)
def ridge(k,l,r,b,t,z0,z1):
    board(k,l,r,b,t,z0,z1,0)
orig=(-1.75,0,-.53)
# Continuous veneered top with radiused corners and two eased edges.
edge=[]
for cx,cz,start in [(395.5,919,0),(-395.5,919,90),(-395.5,-919,180),(395.5,-919,270)]:
    for angle in np.linspace(start,start+90,13)*pi/180:
        edge.append(((cx+16*cos(angle))*.001,(cz+16*sin(angle))*.001))
cut("WritingTop",edge,1,.732,.790,.0042,2,orig)
top=jobs[-1][0]
top.modifiers[0].segments=6
for poly in top.data.polygons:poly.use_smooth=True
# Keep subsequent parts on their original grain patches.
for _ in range(8):rng.random()
# Opposed brass elbows and turned grip meet at axial shoulders.
def turn(k,rings):
    pts=[]
    for x,y,z,dx,dz,r in rings:
        pts.append([((x-dz*r*cos(a))*.001,(y+r*sin(a))*.001,(z+dx*r*cos(a))*.001) for a in np.arange(40)*pi/20])
    loft(k,pts,0,2 if 'Wood' in k else 0,orig,True)
for centre in (-73,510):
    for side in (-1,1):
        route=[(x,667.5,centre+side*58,1,0,r) for x,r in [(386,9.8),(387,10.6),(389,10.6),(390,9.8),(391,6),(393,5.5),(394,4.7),(410,4.7)]]
        for angle in np.linspace(0,pi/2,13)[1:]:
            route.append((410+10*sin(angle),667.5,centre+side*(48+10*cos(angle)),cos(angle),-side*sin(angle),4.7))
        route.extend((420,667.5,centre+side*z,0,-side,r) for z,r in [(47,5),(46,7),(45,9),(44,9.5),(41,9.5),(40,9)])
        turn('PullEnds',route)
    profile=[(0,8.1),(18,8.25),(28,8.9),(35,9.65),(38,9.65),(40,9)]
    turn('GripWood',[(420,667.5,centre+z,0,1,r) for z,r in [(-z,r) for z,r in profile[:0:-1]]+profile])
for y in [170,390,610]:
    turn('KnobFoot',[(x,y,-620,1,0,r) for x,r in [(386,10),(387,11),(389,11),(390,9),(392,6),(395,5),(398,6),(400,9),(402,9)]])
    turn('KnobWood',[(x,y,-620,1,0,r) for x,r in [(402,9),(405,11),(408,15),(412,17),(418,18),(424,17),(429,14),(432,10),(433,6)]])
# One-piece turned handle radii are adapted to the clear border on each cabinet.
for k,r in [('IndexButton',1.),('BayButton',.72)]:
    curve=[(0,11),(1,12),(3,12),(4,10),(5,7),(10,6),(14,7),(17,11),(20,15),(24,17),(30,18),(35,17),(39,14),(42,10),(43,6)]
    turn(k,[(0,0,z*r,0,1,r*a) for z,a in curve])
# Pedestal and runners. Lower overhangs allow the drawer sides to clear the uprights.
k="Desk"
board(k,-350,363,15,69,-870,-370,2,2.3)
board(k,-349,-331,69,732,-870,-370,1)
for z in (-870,-388):board(k,-331,363,69,732,z,z+18,1)
for y in (69,283.9,503.9,709):
    board(k,-331,363,y,732 if y==709 else (89.9 if y==69 else y+26),-852,-388,2)
for y in (170,390,610):tray("Pedestal",-834,-406,y-80,y+74,-317,364,True)
for z0,z1 in [(-370,-356),(211,226),(794,801.9)]:
    board(k,-349,354,607,732,z0,z1,0)
for l,r in [(-356,211),(226,794)]:
    board(k,-349,354,607,619.9,l,r,2)
    board(k,-349,354,715,732,l,r,2)
    tray("Pencil",l+9,r-9,620,703,-320,354,True)
# Index cabinet
orig=(1.5,0,1)
cabinet("Index",510,102,794,-199,190,21)
for x in (-164,157):board("Index",x,x+7,102,794,-185,190,1)
for l,r in [(-489,-164),(-157,157),(164,489)]:
    for y in (112.9,279.9,446.9,613.9,776):ridge("Index",l,r,y,y+9,-185,190)
orig=(1.5,.196,1.209)
tray("Specimen",-151,151,-74,61,-376,-19)
orig=(-1.81,0,1.993)
cabinet("Armoire",419,188,1939,-250,210,24)
# A rebated face frame bridges the edge of the door even at oblique angles.
for s in (-1,1):
    profile=[(395,210),(419,210),(419,275),(416,278.5),(387,278.5),
             (387,235),(373,235),(373,223),(395,223)]
    cut("Armoire",[(s*x/1000,z/1000) for x,z in profile],1,.431,1.939,.0009,1,orig)
    board("Armoire",*sorted((391*s,419*s)),188,431,210,278.5,1)

    # Butt hinge leaves are seated on the two faces, barrel projects in front.
    for h in (605.5,1764.5):
        for x0,x1 in [(367,385),(387,405)]:
            board('Straps',*sorted((s*x0,s*x1)),h-40,h+40,278.5,281,1,.48)
        for k in range(3):
            start=h-45+k*30
            profile=[(s*(386+8.7*cos(a))/1000,(289.63+8.7*sin(a))/1000) for a in np.arange(36)*pi/18]
            cut('Straps',profile,1,start/1000,(start+29.7)/1000,.0004,1,orig)
board('Armoire',-14,14,431,1918,219,235,1)
board('Armoire',-391,391,413,429,235,273,0)
board("Armoire",-373,373,1918,1939,210,235,0)
for h in (188,412,1610,1918):ridge("Armoire",-390.95 if h<431 else -395,390.95 if h<431 else 395,h,h+(21.9 if h==188 else 19),-236,210 if h>=1610 else 235)
board("Armoire",-386,386,188,191,235,270,0,.5)
tray("Linen",-386,386,210,390,-224,238)
orig=(0,0,2)
cabinet("Lower",310,70,676,-195,190,24)
for h in (70,354,656):ridge("Lower",-286,286,h,h+20,-181,190)
for s in (-1,1):
    board("Lower",*sorted((s*282,s*310)),70,676,190,211,1)
ridge("Lower",-282,282,70,118,190,211)
ridge("Lower",-282,282,642,676,190,211)
for y0,y1 in [(90,354),(374,656)]:
    board("Lower",-17,17,y0,y1,173,189.8,1)
# Spun bell-and-spigot ribs with true bores; profile in axial, radial coordinates.
def union(k,x,y,z,r,half):
    f=half
    path=[(-f,r),(-f,r+5),(-f+2,r+7),(-f+5,r+7),(-f+7,r+5),
          (-8,r+5),(-6,r+10),(-4,r+11),(-1,r+11),(0,r+9),(1,r+11),
          (4,r+11),(6,r+10),(8,r+5),(f-7,r+5),(f-5,r+7),(f-2,r+7),(f,r+5),(f,r)]
    rings=[[(.001*(x+b*cos(a)),.001*(y+b*sin(a)),.001*(z+c)) for c,b in path] for a in np.arange(64)*pi/32]
    bm=bmesh.new()
    rows=[[bm.verts.new((x,-z,y)) for x,y,z in row] for row in rings]
    for i,row in enumerate(rows):
        for j in range(len(row)):
            bm.faces.new([rows[i-1][j-1],rows[i-1][j],row[j],row[j-1]]).smooth=True
    bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
    if bm.calc_volume(signed=True)<0:bmesh.ops.reverse_faces(bm,faces=list(bm.faces))
    for e in bm.edges:e.smooth=e.calc_face_angle()<.56
    me=bpy.data.meshes.new(k);bm.to_mesh(me);bm.free()
    ob=bpy.data.objects.new(k,me);rs.collection.objects.link(ob)
    ob.location=(0,0,orig[1])
    jobs.append((ob,k,2,[rng.random(),rng.random()]))
for side,num in [(-1,113),(1,114)]:
    orig=(0,.1,0)
    x=side*2030
    r=38 if side<0 else 40
    for z in [-1510,-585,1390,2870]:
        k='Bracket'+str(num)
        union(k,x,2380,z,r,26)
        board('WallPlate',*sorted((side*2150,side*2142)),2270,2415,z-29,z+29,1,2)
        # Curved cast gusset under each clamp, below the ceiling plate.
        for h in (2282,2403):
            cut(k,[(.001*(h+6*cos(a)),.001*(z+6*sin(a))) for a in np.arange(6)*pi/3],0,*sorted((side*2.142,side*2.137)),.00065,0,orig)
        arc=[(2142,2289),(2142,2389),(2030+r+11,2389),(2030+r+11,2371)]
        for u in np.linspace(.12,1,12):
            arc.append((2030+r+11+(2142-2030-r-21)*sin(u*pi/2),2289+82*cos(u*pi/2)))
        cut('WallPlate',[(side*a*.001,b*.001) for a,b in arc],2,(z-4)*.001,(z+4)*.001,.001,1,orig)
    orig=(0,0,0)
    for z in (-970,905,2675):union('Main'+str(99 if side>0 else 100),side*205,3596,z,59,33)
# The drawer fronts sit inside a face frame, with 2 mm running clearance.
orig=(-1.75,0,-.53)
for zz in [-870,-393]:
    board('Desk',363,386,69,732,zz,zz+23,1,1.55)
for lo,hi in [(60,73),(267,293),(487,513),(707,732)]:
    board('Desk',363,386,lo,hi,-847,-393,2,1.4)
# Central pair: front lipping returns to the pencil tray dividers.
for lo,hi in [(-370,-358),(212,225),(795,801.9)]:
    board('Desk',354,385,607,732,lo,hi,1,1.)
for lo,hi in [(-358,212),(225,795)]:
    board('Desk',354,385,720,732,lo,hi,2,1.)
    board('Desk',354,385,607,615,lo,hi,2,1.)
# Open the four edge strips around the top. Underside reuses the field.
layout="""
            if key=='WritingTop':
                for face in mesh.polygons:
                    for k in face.loop_indices:
                        x,y,z=pts[mesh.loops[k].vertex_index]
                        d=np.array([x,z])-np.clip([x,z],[-.3955,-.919],[.3955,.919])
                        if face.normal.z>-.99999:
                            d*=max(.790-y,0)/max(np.linalg.norm(d),1e-9)
                        else:d*=0
                        uv.data[k].uv=(.5+(x+d[0])/1.024,.5+(z+d[1])/2.048)
"""
source=source.replace('            data=out.setdefault',layout+'            data=out.setdefault')
exec(("def export():"+source.split("def export():")[1]).replace("AgedOak","FittedStock"))
