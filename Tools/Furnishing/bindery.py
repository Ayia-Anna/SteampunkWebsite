"""Loaded inside interior.py. All dimensions are in metres."""
def signatures(dim,axis=1,origin=(0,0,0)):
    # A continuous sewn block. Each gathering has recessed edges and a slightly different trim.
    axes=[(axis+1)%3,axis,(axis+2)%3]
    W,T,D=np.array(dim)[axes]
    count=max(8,int(T/.0032))
    rows=[]
    seed=random.Random(p)
    for i in range(count):
        x=seed.uniform(-.00013,.00013)
        z=seed.uniform(-.00017,.00017)
        for t,offset in [(0,-.00014),(.24,0),(.85,-.00002)]:
            y=T*((i+t)/count-.5)
            rows.append([[s*(W*.5+offset+x),y,u*(D*.5+offset+z)] for s,u in [(-1,-1),(-1,1),(1,1),(1,-1)]])
    rows.append([[x,T/2,z] for x,y,z in rows[-1]])
    A=np.array(rows[:-1]);B=np.array(rows[1:])
    C=np.roll(A,-1,1);E=np.roll(B,-1,1)
    faces=np.stack((A,C,B,C,E,B),2).reshape(-1,3)
    V=np.vstack([faces,np.array(rows[0])[[0,2,1,0,3,2]],np.array(rows[-1])[[0,1,2,0,2,3]]])
    # Permutation reverses winding.
    return V.reshape(-1,3,3)[:,::-1,:].reshape(-1,3)[:,np.argsort(axes)]+origin

def rolled_chart(height=.31):
    # One hollow, continuous spiral sheet, with both faces, edge thickness and an exposed tail.
    t=np.linspace(0,4*pi,241)
    r=.0348+.0016*t/t[-1]
    rows=[]
    for k in [1,-1]:
        for j in (range(len(t)) if k==1 else reversed(range(len(t)))):
            u=r[j]+.000365*k
            rows.append([[u*cos(t[j]),s*(height*.5+.00022*sin(.41*t[j])),u*sin(t[j])] for s in [-1,1]])
    a=np.array(rows);b=np.roll(a,-1,0)
    def quad(a,b,c,d):return np.stack((a,b,c,c,b,d),1).reshape(-1,3)
    pieces=[quad(a[:,0],a[:,1],b[:,0],b[:,1])]
    for j in [0,1]:
        U=a[:len(t),j];V=a[::-1][:len(t),j]
        end=quad(U[:-1],U[1:],V[:-1],V[1:])
        pieces.append(end if j==0 else end[::-1])
    sheet=np.vstack(pieces)
    offset=0
    if height!=.31:
        sheet[:,[0,2]]*=.94
        sheet[:,1]+=height*.5
        offset=height-.074
    # Use the same fine end-grain as the sewn books along the two cut edges.
    objmesh(sheet[:len(a)*6],'Paper','Parchment')
    objmesh(sheet[len(a)*6:],'Deckle','CutEdge')
    objmesh(profile_mm([(36,-11),(38,-11),(38,11),(36,11),(36,-11)])*[.94 if offset else 1,1,.94 if offset else 1]+[0,offset,0],'Leather','Tie')
    for y in [-.008,.008]:objmesh(tor(.0357 if offset else .038,.00065,(0,y+offset,0)),'Bronze','Piping')

def library():
    global world
    if '/ChartQuiver/Chart' in p:
        if n=='Parchment':rolled_chart(h)
        return True
    if '/Journal/Page' in p and n=='Paper':
        objmesh(signatures((.251,.020,.182),1,(0,.029,0)),'Paper','Gatherings')
        objmesh(box((.252,.002,.183),(0,.04,0),.0007),'Paper','WrittenSheet')
        return True
    if '/Cabinet/Archives/' in p and n in ('Chart','Tie'):
        if n=='Chart':rolled_chart()
        return True
    if '/Ledger' in p or '/FieldNotes' in p:
        if n!='Binding':return True
        # Leave clearance to rolled charts at the cabinet corner.
        W,H,D=size
        if '/Ledger' in p:W=.297
        else:world=world@Matrix.Rotation(pi/2,4,'Y');W,D=.208,W
        for s in [-1,1]:
            objmesh(box((W,.005,D-.006),(0,s*(H-.005)/2,.003),.0016),mat,'Board')
        objmesh(box((W,H,.014),(0,0,-D/2+.006),.005),mat,'Binding')
        objmesh(signatures((W-.009,H-.01,D-.018),1,(0,0,.0045)),'Paper','Gatherings')
        return True
    if '/Shelves/Volume' in p:
        if n!='Pages':return True
        H=h+.012;T=d+.006
        objmesh(signatures((.164,h,T-.007),2,(-.001,0,0)),'Paper','Gatherings')
        leather=['Indigo','Cordovan','Leather'][sum(map(ord,p))%3]
        for s in [-1,1]:objmesh(box((.17,H,.0035),(0,0,s*(T-.0035)/2),.001),leather,'Board')
        objmesh(box((.018,H,T),(.09,0,0),.007),leather,'Spine')
        for y in [-.42,-.39,.1,.31,.4]:
            objmesh(box((.004,.002,T-.008),(.098,H*y,0),.00065),'Brass','Tooling')
        objmesh(box((.002,H*.14,T*.68),(.099,H*.21,0),.0006),'Umber','Title')
        return True
    if n=='Pages':
        objmesh(signatures((w,h,d-.006),1,(0,0,-.003)),'Paper','Gatherings')
        return True
    if n in ('Folio','Journal','BookC','Book') and kind=='BoxMesh':
        leather=['Leather','Cordovan','Indigo'][sum(map(ord,p))%3]
        if h>w:
            if n=='BookC':
                # Five books must share the shelf with three journals.
                i=int(p[-1]) if p[-1].isdigit() else 1
                world.translation.z=-1.722+.052*(i-1)
            objmesh(signatures((w-.006,h-.009,d-.015),0,(0,0,-.0035)),'Paper','Gatherings')
            for s in [-1,1]:objmesh(box((.003,h,d-.007),(s*(w-.003)/2,0,-.0035),.001),leather,'Board')
            objmesh(box((w,h,.013),(0,0,d/2-.005),.005),leather,'Spine')
            for j in [-.42,-.37,.13,.33,.39]:objmesh(box((w*.81,.002,.002),(0,h*j,d/2+.002),.0007),'Bronze','Rule')
            objmesh(box((w*.76,h*.14,.001),(0,h*.23,d/2+.002)),'Umber','Title')
        else:
            objmesh(signatures((w-.014,h-.006,d-.008),1,(-.003,0,0)),'Paper','Gatherings')
            for s in [-1,1]:objmesh(box((w-.006,.003,d),(-.003,s*(h-.003)/2,0),.001),leather,'Board')
            objmesh(box((.011,h,d),(w/2-.005,0,0),.003),leather,'Spine')
        return True
    return False

