"""Bench-made additions in metres, with offsets from the actual pivot lines."""
from math import pi, sin, cos, atan2
from mathutils import Vector, Matrix
from profiles import revolve, spindle, screw, arch, knuckle

def beam(box,a,b,width,depth,r=.003):
    d=Vector(b)-Vector(a)
    rot=Matrix.Rotation(atan2(d.y,d.x),3,'Z')
    return [rot@v+(Vector(a)+Vector(b))/2 for v in map(Vector,box((0,0,0),(d.length,width,depth),r))]

def bolt(x,y,z,side,r=.012):
    # Recessed washer, then hex-headed coach bolt.
    out=[]
    for n,profile in [(28,[(0,0),(1.45,0),(1.45,.21),(1.35,.29),(0,.29)]),
                      (6,[(0,.2),(.98,.2),(.98,.75),(.77,.91),(0,.91)])]:
        pts=revolve([(a*r,b*r*side) for a,b in profile],'Z',n,offset=(x,y,z))
        if side>0:pts.reverse()
        out+=pts
    return out

def roof(box):
    wood,iron=[],[]
    for s in (-1,1):
        # Intermediate longitudinal purlins seated between the rafters.
        for a,b in zip([-2.07,-1.35,-.45,.48,1.48,2.45],[-1.35,-.45,.48,1.48,2.45,3.06]):
            rotation=Matrix.Rotation(-s*.59335,3,'Z')
            origin=Vector((s*.705,3.494,(a+b)/2))
            wood+=[rotation@Vector(v)+origin for v in box((0,0,0),(.094,.116,b-a-.124),.006)]
        # Stub braces at the outer ends of the tie; leave the pipe chase clear.
        wood+=beam(box,(s*.55,3.325,.48),(s*1.079,3.215,.48),.083,.104)
        for face in (-1,1):
            z=.48+face*.074
            iron+=box((s*.838,3.39,z),(.312,.075,.011),.002)
            for x in [.729,.847,.948]:
                iron+=bolt(s*x,3.39,z+face*.005,face)
            if s<0:continue
            iron+=box((0,3.465,z),(.079,.263,.012),.003)
            for y in (3.377,3.48,3.555):
                iron+=bolt(0,y,z+face*.005,face,.010)
        # Oak post neck and a forged iron strap under the curved knee.
        x=s*2.05
        iron+=box((x,1.952,.48),(.212,.053,.213),.003)
        for face in (-1,1):
            iron+=bolt(x,1.952,.48+face*.106,face,.009)
        # Hangers around the copper pipes at two intermediate frames.
        for z in [-.45,1.48]:
            x=s*.205
            profile=[(.060,-.017),(.060,.017),(.065,.017),(.068,.014),(.068,-.014),(.065,-.017),(.060,-.017)]
            iron+=revolve(profile,'Z',48,offset=(x,3.55,z))
            iron+=box((x,3.66,z),(.021,.098,.025),.002)
            iron+=box((x,3.702,z),(.084,.016,.047),.003)
    return wood,iron

def weatherstrip(box,side,h):
    pts=[]
    for k in (-1,1):
        pts+=box((side*.015,0,k*.0225),(.012,h,.007),.002)
        pts+=box((side*.021,0,k*.015),(.008,h,.016),.002)
    return pts

def trim(name,path,pts,box,tr):
    side=1 if 'Leaf_L' in path else -1
    if name=='Boss':
        # Only the crown rises above the cross rail. No disc below the spring line.
        cap=arch([(.0001,-.017),(.0001,.021),(.043,.021),(.048,.019),
                  (.052,.014),(.058,.014),(.062,.019),(.067,.019),(.074,.014),(.074,-.017)])
        return [Vector((v.x,v.z,-v.y-.003)) for v in cap]
    if name=='Ray':
        # Ovolo glazing beads either side of a rectangular glazing bar.
        u=tr.to_3x3().inverted()@Vector((0,0,1))
        across=Vector((0,1,0)).cross(u)
        rot=Matrix([across,Vector((0,1,0)),u]).transposed()
        a=box((0,0,0),(.023,.574,.026),.003)
        for s in [-1,1]:
            a+=box((0,0,.015*s),(.013,.567,.008),.003)
        return [rot@Vector(v) for v in a]
    if name=='CrossRail':
        for s in (-1,1):
            pts+=box((0,.009,s*.045),(1.248,.013,.012),.003)
            pts+=box((0,-.007,s*.044),(1.248,.006,.006),.0016)
    if name in ('Jamb_L','Jamb_R'):
        sign=1 if name=='Jamb_L' else -1
        pts=box((0,0,.050),(.07,1.60,.060),.002)
        pts+=box((-sign*.019,0,-.039),(.032,1.6,.094),.003)
        pts+=box((sign*.037,0,.074),(.018,1.585,.014),.002)
    if name=='Stile_Hinge' or name=='Stile_Free':
        sign=side if name=='Stile_Hinge' else -side
        pts=box((sign*.001,.0188,0),(.038,1.48,.0445),.0025)
        pts+=[Vector(v)+Vector((0,.019,0)) for v in weatherstrip(box,sign,1.458)]
    if name in ('Rail_Bottom','Rail_Top'):
        top=name=='Rail_Top'
        pts=box((0,0 if top else .004,0),(.566,.04 if top else .057,.045),.0025)
        for s in (-1,1):
            pts+=box((0,-.019 if top else .032,s*.018),(.49,.011,.014),.002)
        if not top:
            pts+=box((0,-.009,-.028),(.556,.021,.018),.003)
    if name=='GlazingBar':
        for s in (-1,1):
            pts+=box((0,0,.019*s),(.487,.014,.009),.003)
    if name=='Hinge' and '/Windows/' in path:
        # Exterior barrel on the real pivot. Reflect the cranked moving leaf.
        pts=knuckle(False,box,side)
        return [Vector((v[0],v[1],-.063-v[2])) for v in reversed(pts)]
    if name=='Escutcheon':
        pts=box((0,0,0),(.027,.136,.007),.003)
        for s in (-1,1):pts+=screw(0,s*.055,.0034,.6*s,box)
    if name=='Grip':
        return [Vector((v[0],v[1],v[2]+.016)) for v in pts]
    if name=='Catch':
        pts=spindle([(0,-.019),(.012,-.019),(.012,-.012),(.008,-.009),
                     (.008,.002),(.011,.004),(.011,.009),(0,.009)])
    if name=='Cap_Side':
        from profiles import stock
        pts=stock([(-54,24),(-53,28),(-51,30),(-48,31),(-44,31),(-42,30),(-41,28),(-38,28),(-32,29),(-26,32),(-22,35),(-17,36),(-14,36),(-12,35),(-11,32),(-8,32),(-7,36),(-5,39),(-2,40),(14,40),(18,39),(21,36),(22,32)],2,2550)
    if name=='Saddle':
        for z in (-.081,-.067,.067,.081):
            pts+=box((0,.011,z),(.916,.003,.005),.001)
    if name=='Door':
        # A profiled frame and a raised mid rail around the three panel fields.
        for y in [-.846,.938]:
            pts+=box((0,y,.035),(.706,.02,.009),.003)
        pts+=box((0,-.178,.037),(.706,.117,.012),.004)
        for y in (-.231,-.125):
            pts+=box((0,y,.044),(.704,.013,.009),.003)
    return pts

