"""Profiled components in the original joinery's metric coordinate systems."""
from math import cos, sin, pi
from mathutils import Vector, Matrix


def revolve(profile, axis='Y', steps=48, arc=False, offset=(0,0,0)):
    """Clockwise triangles. Profile is ordered from back to front, then outward."""
    rings=[]
    for radius,z in profile:
        row=[]
        for i in range(steps+1):
            t=(pi if arc else 2*pi)*i/steps
            x,y=radius*cos(t),radius*sin(t)
            v=(x,z,y) if axis=='Y' else (x,y,z)
            row.append(Vector(v)+Vector(offset))
        rings.append(row)
    pts=[]
    for a,b in zip(rings,rings[1:]):
        for i in range(steps):
            pts.extend((a[i],a[i+1],b[i+1],a[i],b[i+1],b[i]))
    return pts


def spindle(profile,offset=(0,0,0),steps=40):
    # Outward side normals on a vertical spindle.
    return revolve(profile,steps=steps,offset=offset)


def arch(profile,y=0):
    # A closed section, including the returns at the spring line.
    return revolve(profile+[profile[0]],'Z',160,True,(0,y,0))


def screw(x,y,z,turn,box):
    pts=revolve([(.0039,-.001),(.004,0),(.0036,.00085),(.0029,.0013),(0,.0015)],'Z',24)
    # Reverse axis mapping for a spindle facing the viewer.
    pts.reverse()
    # Two raised shoulders leave a recessed slot between them.
    for side in [-1,1]:
        pts+=box((0,side*.00118,.00153),(.0046,.00162,.0006),.00026)
    rot=Matrix.Rotation(turn,3,'Z')
    return [rot@Vector(p)+Vector((x,y,z)) for p in pts]


def knuckle(door,box,sign):
    # A through pin, five staggered sleeves and turned end caps.
    x,z=(0,0) if door else (-sign*.018,.002)
    pts=spindle([(0,-.048),(.006,-.048),(.006,.048),(0,.048)],(x,0,z))
    for i in range(-2,3):
        r=.0108 if i%2 else .0114
        pts+=spindle([(.0059,-.00845),(r-.001,-.00845),(r,-.0076),
                      (r,.0076),(r-.001,.00845),(.0059,.00845)],(x,i*.0177,z))
    for side in [-1,1]:
        cap=[(.006,.044),(.011,.044),(.012,.045),(.012,.047),
             (.011,.048),(.007,.0485),(.006,.051),(.0078,.053),
             (.0078,.055),(.006,.057),(.003,.058),(0,.0585)]
        if side<0:cap=[(r,-h) for r,h in reversed(cap)]
        pts+=spindle(cap,(x,0,z))
    if door:return pts
    pts+=box((x+sign*.021,0,-.007),(.032,.083,.0076),.0016)
    for k in [-1,0,1]:
        pts+=box((x+sign*.007,k*.0177*2,-.004),(.012,.013,.004),.00075)
        pts+=screw(x+sign*.025,k*.029,-.0033,.47+k*.85,box)
    return pts


def stationary(box,path):
    # The hinge jamb is fixed to the lining, independent of the moving leaf.
    pts=[]
    for side in (-1,1):
        for h in (.915,2.141):
            y=h*1.0280488-.01907317-2.386
            x=side*.57
            z=-.217
            pts+=box((x+side*.023,y,z+.008),(.031,.083,.011),.001)
            pts+=box((x+side*.023,y,z),(.033,.086,.006),.001)
            for k in [-1,1]:
                pts+=box((x+side*.008,y+k*.018,-.225),(.018,.014,.015),.001)
                pts+=[Vector((a,b,z-.003-c)) for a,b,c in reversed(screw(x+side*.024,y+k*.027,0,-.6*k,box))]
    return pts


def lockplate():
    rings=[]
    for r,z in [(.029,-.006),(.029,.003),(.028,.005),(.026,.006),
                (.025,.005),(.024,.005),(.023,.006),(.022,.006)]:
        ring=[]
        for side in (1,-1):
            for i in range(33):
                t=pi*i/32
                ring.append(Vector((side*r*cos(t),side*(.101+r*sin(t)),z)))
        rings.append(ring)
    pts=[]
    for a,b in zip(rings,rings[1:]):
        for k in range(len(a)):
            pts.extend([a[k-1],b[k-1],b[k],a[k-1],b[k],a[k]])
    for ring,front in [(rings[0],False),(rings[-1],True)]:
        for k in range(len(ring)):
            tri=[Vector((0,0,ring[0].z)),ring[k],ring[k-1]]
            pts.extend(tri if front else reversed(tri))
    return pts


def shape(path,name,pts,tr,box):
    if name=='Hinge':
        return knuckle('/DoorHinge/' in path,box,1 if 'Leaf_L' in path else -1)
    if '/DoorHinge/' in path:
        if name=='Plate':return lockplate()
        if name=='Pin':return screw(0,0,-.001,.68 if path.endswith('2') else -.27,box)
        if name=='Rose':
            return spindle([(0,-.012),(.026,-.012),(.026,-.009),(.025,-.007),
                (.022,-.006),(.021,-.004),(.022,-.002),(.022,.001),
                (.020,.003),(.018,.004),(.016,.009),(.014,.01),(0,.01)],steps=64)
        if name=='Leaf':
            for i in [-1,0,1]:pts+=screw(.006,.031*i,.003,.68+i*.92,box)
        if name=='Neck':
            return spindle([(0,-.021),(.018,-.021),(.018,-.017),(.016,-.015),(.012,-.012),
                (.009,-.006),(.009,.002),(.012,.008),(.015,.009),(.015,.013),(.012,.015),(.012,.021),(0,.021)])
        if name=='Porcelain':
            return revolve([(.033*cos(t*pi/40),.026*sin(t*pi/40)) for t in range(20,-21,-1)],'Z',64)
    if name=='Grip':
        return spindle([(0,-.046),(.008,-.046),(.011,-.044),(.011,-.041),(.008,-.039),
            (.007,-.034),(.009,-.017),(.011,.013),(.011,.029),(.009,.036),
            (.012,.038),(.012,.041),(.009,.044),(0,.045)])
    if name=='ArchFrame':
        return arch([(.57,-.08),(.57,.064),(.572,.068),(.58,.073),(.582,.077),
                     (.587,.08),(.64,.08),(.64,-.08)])
    if name=='Casing':
        return arch([(.609,-.021),(.609,.018),(.614,.021),(.64,.021),
            (.645,.024),(.648,.029),(.652,.032),(.656,.032),(.66,.03),(.664,.025),
            (.668,.022),(.681,.022),(.683,.026),(.687,.029),(.691,.029),
            (.695,.027),(.701,.02),(.701,-.021)])
    if name=='Lip':
        return arch([(.607,-.0095),(.607,.005),(.609,.008),(.612,.0095),
            (.616,.0095),(.619,.007),(.621,.004),(.63,.004),(.633,.002),(.633,-.0095)])+stationary(box,path)
    if name=='Intrados':
        return arch([(.614,-.022),(.614,.087),(.618,.092),(.627,.092),(.627,-.022)],2.34)
    if name=='Arc':
        ring=arch([(.283,-.083),(.283,-.06),(.286,-.056),(.3,-.056),(.303,-.06),(.303,-.083)],2.34)
        return [tr.inverted()@v for v in ring]
    if name=='TrussPost':
        # Continuous turned shoulder cut into the post blank.
        pts=stock([(-1300,96),(-1299,99),(-1296,100),(590,100),(594,101),(598,104),(602,106),(606,107),(611,107),(613,106),(615,104),(618,104),(622,105),(629,109),(636,114),(641,116),(646,117),(659,117),(662,116),(665,113),(667,110),(669,110),(671,111),(674,111),(677,109),(680,104),(683,101),(686,100),(1297,100),(1300,97)],4)
        for z in [-.1,.1]:
            for y in [.747,.835]:
                pins=revolve([(.012,-.002),(.012,.002),(.01,.004),(0,.004)],'Z',12)
                if z>0:pins.reverse()
                pts.extend(Vector((v.x,y+v.y,z+(v.z if z>0 else -v.z))) for v in pins)
    if name=='Panel_Side':
        direction=1 if path.endswith('Side') else -1
        for j in range(13):
            z=-2.30+.38*j
            rings=[]
            for inset,lift in [(0,0),(0,4),(.6,5.4),(2,6),(4,6),(6,7),(8,9.2),(10,10),(12,9.6),(14,8),(16,5),(18,4),(20,4),(21,3),(21,0)]:
                rings.append([(direction*(.0125+lift*.001),.012+sy*(.336-inset*.001),z+sz*(.167-inset*.001)) for sy,sz in [(1,1),(1,-1),(-1,-1),(-1,1)]])
            pts+=skin(rings,True)
        pts+=box((direction*.035,-.397,0),(.045,.125,5.1),.003)
        pts+=box((direction*.031,.389,0),(.037,.034,5.1),.002)
    return pts


def skin(rows,closed=False):
    tris=[]
    for a,b in zip(rows,rows[1:]+(rows[:1] if closed else [])):
        for i in range(len(a)):
            tris.extend([a[i-1],b[i-1],a[i],a[i],b[i-1],b[i]])
    if not closed:
        for end in [rows[0],rows[-1]]:
            mid=sum(map(Vector,end),Vector())/len(end)
            for i in range(len(end)):tris.extend([end[i-1],mid,end[i]])
    return tris


def stock(levels,radius,depth=None):
    rows=[]
    for h,w in levels:
        d=w if depth is None else depth
        row=[]
        for j,(sx,sz) in enumerate([(1,1),(-1,1),(-1,-1),(1,-1)]):
            for i in range(7):
                a=(j+i/6)*pi/2
                row.append(((sx*(w-radius)+radius*cos(a))*.001,h*.001,(sz*(d-radius)+radius*sin(a))*.001))
        rows.append(row)
    return skin(rows)
