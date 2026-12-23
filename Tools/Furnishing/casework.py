"""Luggage and field specimen chest. Millimetres, front is +Z in the shop."""
def casework():
    global world
    folder=p.rsplit('/',1)[0]
    chest=folder.endswith('/Desk/Archives/SampleBox')
    grip=folder.endswith('/Entry/TravelCase/Grip')
    if not (chest or grip or folder.endswith('/Entry/TravelCase')):return False
    if n in ('Rest','Sphere'):return False
    if n!=('Body' if chest else 'Seg' if grip else 'Base') or grip and not p.endswith('/Seg'):return True
    world=xf(wt)@xf(tr).inverted()
    if chest:world=world@Matrix.Rotation(pi/2,4,'Y')
    def emit(v,m,t):
        objmesh(np.asarray(v)*.001,m,t)
    def block(x,y,z,w,h,d,r,m,t):
        emit(box((w,h,d),(x,y,z),r),m,t)
    def knob(x,y,z,r,d,m='Brass',t='Rivet',axis=(0,0,1)):
        emit(aligned(cyl(r,d,N=32),axis,[x,y,z]),m,t)
    def screw(x,y,z,r=2.4):
        knob(x,y,z+.65,r,1.3)
        v=box((1.38*r,.22*r,.22),radius=.08)
        t=.33*sin(x+y)
        emit(v@np.array([[cos(t),sin(t),0],[-sin(t),cos(t),0],[0,0,1]])+[x,y,z+1.32],'Iron','Slot')
    def loft(w,d,r,levels,m,t):
        # Rounded plan with a separate edge profile. Side grain follows the perimeter.
        rows=[]
        for y,off in levels:
            pts=[]
            for j in range(4):
                a=j*pi/2
                sx=np.sign(cos(a+.7));sz=np.sign(sin(a+.7))
                for b in np.linspace(a,a+pi/2,17):
                    pts.append([sx*(w/2-r)+(r+off)*cos(b),y,sz*(d/2-r)+(r+off)*sin(b)])
            rows.append(np.array(pts))
        u=np.array(rows[:-1]);b=np.array(rows[1:])
        e=np.roll(u,-1,1);f=np.roll(b,-1,1)
        shell=np.stack((u,b,e,e,b,f),2).reshape(-1,3)
        faces=[shell]
        for i in (0,-1):
            ring=rows[i]
            mid=np.tile([0,levels[i][0],0],(len(ring),1))
            faces.append(np.stack((mid,ring,np.roll(ring,-1 if i==0 else 1,0)),1).reshape(-1,3))
        emit(np.vstack(faces),m,t)
    def hinge(x,y,z,s):
        for sign in [-1,1]:
            block(x,y+sign*11*s,z-1.4,36*s,18*s,3,1,'Bronze','HingeLeaf')
            for dx in [-11,11]:knob(x+dx*s,y+sign*13*s,z-3.4,2*s,1)
        for i in range(-2,3):knob(x+7.4*i*s,y,z-3,3.7*s,7.3*s,'Brass' if i%2 else 'Bronze','Knuckle',[1,0,0])
    if chest:
        # Recessed front, framed sides, plinth, overhanging lid, stepped label pocket.
        block(0,116,0,327,206,385,4,'Walnut','Carcass')
        for sign in [-1,1]:
            block(sign*166,116,0,5,182,368,2,'Sapele','SideField')
            for z in [-190,190]:block(sign*167,116,z,9,205,20,2,'Walnut','Stile')
            for y in [23,209]:block(sign*167,y,0,9,18,360,2,'Walnut','Rail')
            block(0,116,sign*194.5,298,165,4,2,'Sapele','InsetPanel')
            for y in [25,208]:block(0,y,sign*196.5,314,21,8,2,'Walnut','Rail')
            for x in [-153,153]:block(x,116,sign*196,9,162,7,2,'Walnut','Stile')
        loft(347,405,7,[(.8,-3),(3,0),(12,0),(16,-3)],'Walnut','Plinth')
        loft(344,401,6,[(217,-2),(219,0),(223,0),(225,-2)],'Walnut','LowerLip')
        loft(339,396,6,[(225,0),(227,0)],'Indigo','Rebate')
        loft(349,405,7,[(227,-2),(229,0),(233,0),(234,-2),(235,-3),(248,-3),(250,0)],'Walnut','Lid')
        loft(352,410,9,[(250,-2),(252,0),(258,0),(262,-2),(266,-8)],'Sapele','Ogee')
        for x in [-119,119]:
            hinge(x,226,-200,1.)
            block(x,195,201,32,28,9,3,'Bronze','Keeper')
            block(x,239,202,31,19,5,2,'Brass','LatchPlate')
            for a in [-10,10]:
                screw(x+a,242,204.5,1.7)
                screw(x+a,187,205.5,1.7)
            knob(x,233,207,4.1,28,'Bronze','LatchPin',[1,0,0])
            block(x,216,209,12,29,4,1.4,'Brass','LatchTongue')
            knob(x,201,209,5,11,'Brass','Catch')
            knob(x,201,215,3,1.7,'Iron')
            knob(x,201,216.5,1.25,13,'Bronze','TurnButton',[1,0,0])
        block(0,119,198,122,53,3,2,'Bronze','Pocket')
        block(0,119,199.8,94,42,.6,.25,'Paper','Card')
        for x in [-51,51]:
            block(x,120,201,10,44,3,1,'Brass','CardChannel')
            for y in [105,133]:screw(x,y,202.5,1.8)
        block(0,96,201,112,4,3,1,'Brass','CardStop')
        block(0,139,201,92,3,3,1,'Brass','CardStop')
        # Small letterpress specimen mark and ruled index lines.
        for y,w in [(126,36),(120,49),(114,43),(108,27)]:block(11,y,200.15,w,.74,.1,.02,'Umber','Rule')
        def ink(a,b,r):
            q=np.array([*a,200.18]);e=np.array([*b,200.18])
            emit(aligned(cyl(r,np.linalg.norm(e-q),N=10),e-q,(q+e)/2),'Umber','Sprig')
        ink((-34,106),(-27,133),.46)
        for i in range(5):
            for s in [-1,1]:
                u=-33+i;v=110+i*4
                ink((u,v),(u+s*(8-i),v+4),.63)
        return True
    if grip:
        # Pivoted brass bails with a wrapped bow. Sections flatten along the hand grip.
        for s in [-1,1]:
            x=100*s
            block(x,142,226,68,23,6,3,'Bronze','Anchor')
            for dx in [-23,23]:screw(x+dx,142,229,3.6)
            knob(x,142,231,8,18,'Brass','Knuckle',[1,0,0])
            # Bail folds down under gravity, captured at the knuckle.
            emit(aligned(tor(14,2.85,N=52),[1,0,0],[x,132,241]),'Brass','DropRing')
        path=bezier([-100,121,250],[-82,74,274],[82,74,274],[100,121,250])
        u=np.gradient(path,axis=0);u/=np.linalg.norm(u,axis=1)[:,None]
        a=np.array([0,.79,.613]);b=np.cross(u,a)
        rows=[]
        for j,q in enumerate(path):
            t=j/(len(path)-1)
            factor=.69+.31*sin(pi*t)**.6
            rows.append([q+factor*(15*a*cos(v)+10*b[j]*sin(v)) for v in np.arange(32)*pi/16])
        # Arc-length wrap around the grip, closed at the ferrules.
        r=np.array(rows);k=r[:-1];l=r[1:];e=np.roll(k,-1,1);f=np.roll(l,-1,1)
        caps=[np.stack((np.tile(path[j],(32,1)),r[j],np.roll(r[j],1 if j==0 else -1,0)),1).reshape(-1,3) for j in [0,-1]]
        emit(np.vstack([np.stack((k,e,l,e,f,l),2).reshape(-1,3),*caps]),'Leather','BowGrip')
        seam=r[:,18,:]
        stitches=[]
        for a,b in zip(seam,seam[1:]):
            stitches.append(aligned(cyl(.63,np.linalg.norm(b-a)*.74,N=8),b-a,(a+b)/2))
        emit(np.vstack(stitches),'Umber','GripThread')
        return True
    loft(742,446,46,[(11,-24),(12,-17),(15,-10),(20,-5),(27,-1.6),(36,0),(167,0),(171,-1),(173,-3)],'Leather','CaseShell')
    loft(735,439,43,[(173,0),(176,0)],'Umber','Split')
    loft(744,448,47,[(176,-3),(177,0),(179,1),(184,1),(186,-1),(187,-2)],'Cordovan','UpperWelt')
    loft(744,448,47,[(187,-2),(190,0),(231,0),(234,1.6),(239,1.6),(241,0),(249,-1),(257,-4),(264,-10),(270,-18),(272,-26)],'Leather','CaseLid')
    stitches=[]
    for s in [-1,1]:
        for y,off in [(39,223),(236,225.6)]:
            for x in range(-287,288,7):
                stitches.append(aligned(cyl(.62,4.8,N=8),[1,0,0],[x,y,s*off]))
            for z in range(-139,140,7):
                stitches.append(aligned(cyl(.62,4.8,N=8),[0,0,1],[s*(off+148),y,z]))
        for sign in [-1,1]:
            for y in range(63,167,7):
                stitches.append(aligned(cyl(.6,4.7,N=8),[0,1,0],[s*297,y,sign*223]))
        hinge(s*233,175,-223,1.24)
        x=s*245
        block(x,141,226,98,53,6,3,'Brass','LockPlate')
        for dx in [-41,41]:
            for y in [122,160]:screw(x+dx,y,229,2.7)
        k=x+s*15
        knob(k,141,231,15,5,'Bronze','Lock')
        knob(k,141,234,12,2,'Brass','Escutcheon')
        knob(k,143,235.32,3.6,.66,'Iron','Keyhole')
        block(k,138,235.29,3.2,7,.6,.2,'Iron','Keyway')
        x-=s*22
        plate=box((60,25,6),(x,202,227),2.8)
        plate[:,0]=x+(plate[:,0]-x)*(.82+.18*np.tanh((plate[:,1]-199)/4))
        emit(plate,'Brass','Hasp')
        for dx in [-20,20]:screw(x+dx,206,230,3)
        for j in [-1,0,1]:knob(x+j*12,188,231,5.6,11.85,'Bronze' if j else 'Brass','LatchPin',[1,0,0])
        tongue=box((22,48,5),(x,163,231.5),2.4)
        tongue[:,0]=x+(tongue[:,0]-x)*(1+.31*np.clip((tongue[:,1]-174)/9,0,1))
        emit(tongue,'Brass','Bridge')
    emit(np.vstack(stitches),'Umber','LinenThread')
    # Fitted curved guards wrap from the front around to the ends.
    for sx in [-1,1]:
        for sz in [-1,1]:
            knob(sx*289,5.5,sz*169,14,11,'Bronze','Foot',[0,1,0])
            for y,h in [(39,54),(242,56)]:
                rad=46 if y==39 else 47
                # Paired inner and outer rings follow the same fold lines including end caps.
                heights=[12,13,15,20,27,36,48,58,65,66] if y==39 else [214,215,232,234,239,241,249,257,264,269,270]
                profile=[(a-y,2.35 if a in (heights[0],heights[-1]) else 3.6) for a in heights]
                profile.extend((a-y,-.35) for a in reversed(heights))
                strips=np.array([[[x,yy,zz-1.8] for yy,zz in profile] for x in np.linspace(-66,66,69)])
                l=strips[:-1];u=strips[1:]
                b0=np.roll(l,-1,1);d0=np.roll(u,-1,1)
                skin=np.stack([l,b0,u,b0,d0,u],2).reshape(-1,3)
                cap=[idx for k in range(len(heights)-1) for idx in (k,k+1,-1-k,k+1,-2-k,-1-k)]
                ends=[strips[i][cap][::step] for i,step in [(0,-1),(-1,1)]]
                v=np.vstack([skin,*ends])
                t=v[:,0];rr=rad+1.8+v[:,2]
                arc=np.clip(t/(rad+1.8)+pi/4,0,pi/2)
                extra=np.maximum(abs(t)-(rad+1.8)*pi/4,0)
                xx=325+rr*np.sin(arc)-extra*(t<0)
                zz=177+rr*np.cos(arc)-extra*(t>0)
                # Skived corner patches follow both the vertical and the rolled edge.
                tip=np.clip((abs(t)-36)/30,0,1)**2
                yy=y+v[:,1]+(-1 if y==39 else 1)*tip*(12+(-1 if y==242 else 1)*v[:,1]*12/(h/2))
                edge=np.interp(yy,[12,15,20,27,36,241,249,257,264,270],[-17,-10,-5,-1.6,0,0,-1,-4,-10,-18])
                guard=np.column_stack((sx*(xx+edge*np.sin(arc)),yy,sz*(zz+edge*np.cos(arc))))
                # Preserve outward normals on mirrored pieces.
                emit(guard[::-sx*sz],'Cordovan','Corner')
                for dy in [6 if y==39 else -17]:
                    knob(sx*308,y+dy,sz*(177+rad+4),3.8,2,'Brass','GuardStud')
                    knob(sx*(325+rad+4),y+dy,sz*159,3.8,2,'Brass','GuardStud',[1,0,0])
    return True
