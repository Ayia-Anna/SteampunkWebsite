"""Cabinet-space millwork. +Z is outwards, Y is height before the cabinet scale."""
def bay_board(y):
    # Each side pane passes through (.252,.136). Leave room for the glazing stops.
    contour=[(-.289,-.174),(.289,-.174),(.289,.049),(.191,.179),(-.191,.179),(-.289,.049)]
    bm=bmesh.new()
    lo,hi=[[bm.verts.new((x,y+delta,z)) for x,z in contour] for delta in (-.009,.009)]
    bm.faces.new(lo);bm.faces.new(hi[::-1])
    for k in range(6):
        j=(k+1)%6
        bm.faces.new([lo[k],hi[k],hi[j],lo[j]])
    bm.normal_update()
    bmesh.ops.bevel(bm,geom=list(bm.edges),offset=.0017,segments=3,affect='EDGES')
    bmesh.ops.triangulate(bm,faces=list(bm.faces))
    assert bm.calc_volume(signed=True)>0
    V=np.array([tuple(u.co) for f in bm.faces for u in f.verts])
    bm.free()
    return V

def cabinet():
    global world
    if '/Cabinet/' not in p:return False
    parent=xf(wt)@xf(tr).inverted()
    sign=1 if tr[9]>0 else -1
    if n in ('Folio','Journal','BookC'):
        # Seat the entire book block on the actual cornice / shelf, without tilted corners.
        level=.7175 if n=='Folio' else 1.049
        world=parent@Matrix.Translation((tr[9],level+h*.5,tr[11]))
        return False
    if n=='Shelf':
        world=parent
        Y=tr[10]
        objmesh(bay_board(Y),'Walnut','SplayedShelf')
        # Round-over nosing with mitres at the two changes of direction.
        objmesh(pipe([(-.288,Y,.049),(-.191,Y,.179),(.191,Y,.179),(.288,Y,.049)],.004,16),'Sapele','ShelfLip')
        for x in [-.283,.283]:
            for z in [-.121,.021]:
                objmesh(aligned(cyl(.005,.023),[1,0,0],[x,Y-.014,z]),'Bronze','ShelfRest')
        return True
    if n in ('Apothecary','Lid','Label','Jar'):
        world=parent
        i=int(p[-1])-1 if p[-1].isdigit() else 0
        if n=='Jar':
            # Rear row, short bottles with glass rims and fitted stoppers.
            world=parent@Matrix.Translation((-.212+i*.106,1.429,-.065+.012*sin(i*4)))
            objmesh(closed_bottle(.046,h*1.36)*[.69,1/1.36,.69],'LabGlass','VialGlass')
            objmesh(cyl(.0126,.021,(0,h+.001,0),32,.0145),'Oak','Stopper')
            objmesh(tor(.014,.0015,(0,h+.008,0)),'Brass','Seal')
            return True
        H=[.16,.111,.206][i]
        world=parent@Matrix.Translation(([-.156,-.041,.1][i],1.429,[.095,.115,.091][i]))
        if n=='Apothecary':
            section=[(0,0),(.034,0),(.038,.001),(.041,.005),(.041,H-.019),(.04,H-.013),(.036,H-.008),(.035,H),(0,H)]
            objmesh(turn(section,64),['Copper','Bronze','Indigo'][i],'Canister')
            objmesh(tor(.04,.0016,(0,.006,0),64),'Bronze','FootRing')
        elif n=='Lid':
            objmesh(profile_mm([(0,-6),(41,-6),(43,-4),(43,5),(41,8),(34,9),(31,11),(17,12),(0,12)])+[0,H,0],'Brass','Lid')
            objmesh(tor(.041,.0016,(0,H-.006,0),64),'Bronze','Seam')
        else:
            low=(H-h)*.48
            objmesh(turn([(.0411,low),(.0415,low),(.0415,low+h),(.0411,low+h),(.0411,low)],80),'Paper','CanisterLabel')
        return True
    if n=='Pane':
        objmesh(box((.141,1.002,.004),radius=.00065),'Glass','SideLite')
        for y in [-.509,.509]:
            objmesh(box((.135,.023,.023),(0,y,0),.002),'Walnut','GlazingRail')
        return True
    if n=='Glass':
        world=parent
        objmesh(box((.15,.992,.004),(sign*.112,1.24,.203),.00062),'Glass','DoorLite')
        for y in [.731,1.749]:
            objmesh(box((.152,.029,.025),(sign*.112,y,.205),.002),'Walnut','Rail')
        for x in [.038,.186]:
            objmesh(box((.007,.982,.007),(sign*x,1.24,.208),.0015),'Sapele','Bead')
        for y in [.848,1.64]:
            objmesh(cyl(.006,.065,(sign*.193,y,.223)),'Bronze','Hinge')
            for t in [-.029,0,.029]:
                objmesh(tor(.006,.001,(sign*.193,y+t,.223),24),'Brass','Knuckle')
        return True
    if n=='Stile' and '/Bevel' not in p:
        world=parent
        objmesh(box((.038,1.075,.031),(sign*.021,1.24,.207),.003),'Walnut','LockStile')
        return True
    if n=='Grip':
        world=parent
        x=sign*.021
        # Both posts return into a solid stile, outside the glass opening.
        path=[(x,1.13,.224),(x,1.13,.239)]
        path+=[(x,1.145-.015*cos(t),.239+.015*sin(t)) for t in np.linspace(.12,pi/2,12)]
        path+=[(x,1.225+.015*sin(t),.239+.015*cos(t)) for t in np.linspace(0,pi/2,13)]
        path.append((x,1.24,.224))
        objmesh(pipe(path,.0055,24),'Brass','Bail')
        for y in [1.13,1.24]:
            objmesh(aligned(cyl(.012,.005),[0,0,1],[x,y,.224]),'Bronze','Rose')
        return True
    return False

