"""Ceramic, regulator and draw-off valve assemblies. Input dimensions in mm."""
ceramics=np.load(D/'porcelain.npz')
def dial_turn(profile,finish,name):
    objmesh(turn(profile,144)[:,[0,2,1]]*[.001,-.001,.001],finish,name)

def silhouette(points,z,depth):
    bm=bmesh.new()
    a,b=[[bm.verts.new((x*.001,y*.001,d*.001)) for x,y in points] for d in (z,z+depth)]
    bm.faces.new(a);bm.faces.new(b[::-1])
    for i in range(len(a)):
        bm.faces.new([a[i-1],a[i],b[i],b[i-1]])
    bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
    bmesh.ops.triangulate(bm,faces=list(bm.faces))
    out=np.array([tuple(v.co) for f in bm.faces for v in f.verts])
    bm.free()
    return out

def regulator():
    global world
    world=world@xf(tr).inverted()
    if p.endswith('/Case'):
        dial_turn([(0,0),(216,0),(221,2),(226,7),(228,12),(228,17),(225,21),(220,23),(217,25),(216,29),(217,34),(222,40),(223,47),(222,53),(218,61),(212,67),(206,70),(199,71),(194,70),(192,68),(192,55),(0,55)],'Walnut','Regulator')
        dial_turn([(193,54),(201,68),(201,72),(199,76),(195,79),(191,79),(189,77),(189,73),(185,72),(181,67),(181,57),(183,54),(193,54)],'Bronze','Rebate')
        dial_turn([(187,72),(191,72),(192,74),(191,76),(188,76),(186,74),(187,72)],'Brass','Retainer')
        dial_turn([(0,54),(182,54),(182,57),(0,57)],'Paper','Vellum')
        # A continuous shallow convex crystal with 2.1 mm section and a seated rim.
        arc=[(r,74+9*(1-(r/188)**2)) for r in np.linspace(0,188,38)]
        dial_turn(arc+[(r,t+2.1) for r,t in reversed(arc)],'Glass','Crystal')
        for r in [116,119,165,174]:
            dial_turn([(r,57),(r+1.07,57),(r+1.07,57.27),(r,57.27),(r,57)],'Black' if r>150 else 'Bronze','Track')
        for j in range(60):
            a=pi*j/30
            R=np.array([[cos(a),-sin(a),0],[sin(a),cos(a),0],[0,0,1]])
            tick=silhouette([(-2.9,174),(0,165),(2.9,174)] if j%5==0 else [(-.58,174),(-.58,165),( .58,165),( .58,174)],57,.29)
            objmesh(tick@R,'Black','Minute')
            if j%15==0:
                objmesh(sphere(.0022,.0022,.0017,(0,.195,.079),16)@R,'Brass','BezelPin')
        dial_turn([(0,57),(6,57),(6,69),(11,69),(11,72),(9,74),(0,74)],'Black','Arbor')
        dial_turn([(0,74),(5,74),(5,75),(4,76),(0,76)],'Brass','Nut')
        spear=[(-1,119),(-2,0),(-1.5,-31),(-4,-36),(-3,-41),(0,-45),(3,-41),(4,-36),(1.5,-31),(2,0),(1,119)]
        a=1.74
        objmesh(silhouette(spear,67.5,1.5)@np.array([[cos(a),-sin(a),0],[sin(a),cos(a),0],[0,0,1]]),'Black','Sweep')
    elif n=='Ink' and p.endswith('/Ink'):
        hour=p.split('/')[-2]
        code=['XII','I','II','III','IV','V','VI','VII','VIII','IX','X','XI'][int(hour[4:] or 1)-1]
        widths={'I':10,'V':19,'X':19}
        x=-sum(widths[ch]+2 for ch in code)*.5
        for ch in code:
            half=widths[ch]*.5
            outlines={'I':[(-5,-18),(5,-18),(5,-17),(2.2,-16),(2.2,16),(5,17),(5,18),(-5,18),(-5,17),(-2.2,16),(-2.2,-16),(-5,-17)],
            'V':[(-10,18),(-1,18),(-1,17),(-4,16),(1,-9),(7,16),(4,17),(4,18),(10,18),(10,17),(8.6,16),(.4,-18),(-1,-18),(-8.6,16),(-10,17)],
            'X':[(-10,-18),(-4,-18),(-4,-17),(-7,-16),(-.6,-2),(6,-16),(3,-17),(3,-18),(11,-18),(11,-17),(10,-16),(2,1),(9,16),(10,17),(10,18),(4,18),(4,17),(7,16),(1,3),(-5,16),(-2,17),(-2,18),(-11,18),(-11,17),(-10,16),(-2,0),(-9,-16),(-10,-17)]}
            objmesh(silhouette(outlines[ch],-35,.38)+[(x+half+1)*.001,.01,0],'Black','Roman')
            x+=2*half+2
    elif n=='Pointer':
        long='/Hand2/' in p
        L=122 if long else 96
        half=[(0,L),(5,L-19),(7,L-26),(6,L-31),(3,L-36),(2.4,L-41),(4,0),(3,-10),(0,-13)]
        objmesh(silhouette(half+[(-x,y) for x,y in half[-2:0:-1]],-36,2.5),'Bronze','Spade')
    return True

def atelier():
    global world
    if '/ObservatoryClock/' in p:return regulator()
    if '/TeaService/' in p:
        if n in ('Spout','Loop','Handle'):return True
        if n in ('Pear','Bowl'):
            world=world@xf(tr).inverted()
            cup=n=='Bowl'
            v=ceramics['cup' if cup else 'pot']
            if cup and '/Teacup/' in p:v=v[::-1]*[-1,1,1]
            objmesh(v,'Ivory','Porcelain')
            if cup:objmesh(tor(.0509,.0005,(0,.06,0),96),'Brass','Hairline')
            return True
        if n=='Lid':
            world=world@xf(tr).inverted()@Matrix.Translation((0,.175,0))
            objmesh(turn([(0,0),(76,0),(77,2),(75,5),(68,11),(55,16),(40,20),(22,22),(0,22)],96)*.001,'Ivory','Cover')
            return True
    if '/Boiler/' not in p:return False
    if p.endswith(('/Stem4','/Spoke7','/Spoke8','/Spoke9','/Handwheel3')):return True
    if n!='Tap':return False
    world=world@xf(tr).inverted()@Matrix.Translation((.11,.405,.265))
    def hub(profile,finish,name,segments=48):objmesh(turn(profile,segments)*.001,finish,name)
    # Stopcock body, horizontal threaded inlet and projecting outlet with an open bore.
    objmesh(ceramics['tap'],'Copper','Bib')
    hub([(0,28),(16,28),(18,30),(18,33),(14,36),(14,43),(0,43)],'Bronze','Bonnet')
    hub([(0,43),(16,43),(16,55),(0,55)],'Brass','Packing',6)
    hub([(0,55),(10,55),(10,60),(7,63),(7,135),(0,135)],'Brass','Spindle')
    hub([(7,113),(10,113),(12,115),(12,117),(7,117),(7,113)],'Bronze','Boss')
    hub([(0,135),(9,135),(9,140),(0,140)],'Brass','Locknut',6)
    objmesh(ceramics['wheel']+[0,.126,0],'Brass','Handwheel')
    return True
