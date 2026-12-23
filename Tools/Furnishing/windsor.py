"""Bent crest, face-seated turned spindles and coped stretchers. Dimensions in mm."""
def windsor():
    global world
    shop='/Furniture/Chair/' in p
    stand=p.rsplit('/',1)[0].endswith('/FernStand')
    if '/ReadingChair/' not in p and not (shop or stand):return False
    if stand and n not in ('Foot','Brace','Leg'):return False
    if shop and n not in ('Foot','Ferrule','Tie','Rung','SeatPan'):return False
    world=world@xf(tr).inverted()
    if '/ReadingChair/' in p and n in ('Seat','Back','Spindle'):
        tea_sidechair()
        return True
    def leg(y):
        if stand:return 130-.094*y,130-.094*y
        if shop:return 163-.115*y,160-.122*y
        return 162-.145*y,110+87*(1-y/400)
    def submit(v,tag,finish='Walnut'):
        if not (stand or shop):v[:,2]+=19*(1-v[:,1]/400)
        objmesh(v*.001,finish,tag)
    if n=='SeatPan':
        submit(turn([(0,443.5),(198,443.5),(202,445),(205,448),(206,451),(206,456),(204,458),(204,462),(206,464),(207,468),(207,483),(205,487),(201,490),(196,490.5),(0,490.5)],128),'StoolRim')
        # Fine-grained hide pulled around a shallow sprung crown, with a corded edge.
        hide=turn([(0,490.5),(182,490.5),(188,491),(192,493),(194,496),(194,501),(193,504),(191,505),(191,509),(190,512),(187,515),(180,518),(169,520),(150,522),(120,523),(90,523.7),(60,523.8),(30,523.6),(0,523.4)],160)
        x,y,z=hide.T
        radius=np.hypot(x,z)
        a=np.arctan2(z,x)
        y+=np.exp(-((radius-177)/12)**2)*(.30*np.sin(44*a)+.21*np.sin(69*a+2)+.28*np.cos(25*a))*np.clip((y-512)/5,0,1)
        submit(hide,'Upholstery','Leather')
        submit(tor(192,2.25,(0,507,0),160),'Piping','Cordovan')
        stitches=[]
        for j in range(160):
            t=2*pi*j/160
            stitches.append(aligned(cyl(.55,4.6,N=8),[cos(t),0,-sin(t)],[183*sin(t),516.94,183*cos(t)]))
        submit(np.vstack(stitches),'SaddleStitch','Umber')
    elif n in ('Leg','Foot','Ferrule'):
        wooden=n==('Foot' if shop else 'Leg')
        if wooden:
            v=turn([(0,36),(12,36),(14,38),(14,62),(12,67),(11,86),(13,123),(16,141),(18,146),(18,221),(16,227),(14,231),(12,248),(13,278),(16,322),(20,338),(21,344),(21,349),(17,356),(16,360),(17,364),(20,370),(20,400),(0,400)],40)
        else:v=turn([(0,1),(13,1),(15,4),(15,31),(16,32),(16,35),(15,36),(0,36)],40)
        if wooden:
            v[:,1]+=np.clip((v[:,1]-221)/179,0,1)*(36 if stand else 43.5 if shop else 0)
        dx,dz=leg(v[:,1])
        v[:,0]+=np.sign(tr[9])*dx;v[:,2]+=np.sign(tr[11])*dz
        submit(v,'TurnedLeg' if wooden else 'SocketFoot','Sapele' if wooden else 'Bronze')
    elif n in ('Brace','Rail','Rung','Tie'):
        horiz=n in ('Tie','Rail') or (stand and abs(tr[11])>.01)
        v=turn([(0,-1),(11,-1),(11,-.93),(9,-.89),(8,-.7),(8,.7),(9,.89),(11,.93),(11,1),(0,1)],36)
        a,f,b=v.T
        y=(201 if horiz else 171)+a
        dx,dz=leg(y)
        # Contact ring follows the turned leg exactly. Keep cut ends open at their mating surfaces.
        extent=(dx if horiz else dz)-np.sqrt(18**2-b*b)
        q=np.column_stack((f*extent,y,np.sign(tr[11])*dz+b)) if horiz else np.column_stack((np.sign(tr[9])*dx+b,y,f*extent))
        if horiz:q=q[::-1]
        tris=q.reshape(-1,3,3)
        submit(tris[np.ptp(f.reshape(-1,3)[::-1] if horiz else f.reshape(-1,3),axis=1)>0].reshape(-1,3),'HousedRail')
    else:raise ValueError(p)
    return True


def tea_sidechair():
    # Millimetres. Front faces -Z. Crest and turned spindles bear on the flat seat perimeter.
    def section(w,d,r):
        a=np.linspace(0,pi/2,7)
        return np.vstack([np.column_stack((sx*(w/2-r)+r*np.cos(a+j*pi/2),sz*(d/2-r)+r*np.sin(a+j*pi/2))) for j,(sx,sz) in enumerate([(1,1),(-1,1),(-1,-1),(1,-1)])])
    def loft(rows):
        q=np.array([np.column_stack((ring[:,0],np.full(len(ring),y),ring[:,1])) for y,ring in rows])
        a,b=q[:-1],q[1:]
        c,d=np.roll(a,-1,1),np.roll(b,-1,1)
        parts=[np.stack((a,b,c,c,b,d),2).reshape(-1,3)]
        for i,step in [(0,-1),(-1,1)]:
            parts.append(np.stack((np.tile(q[i].mean(0),(len(q[i]),1)),q[i],np.roll(q[i],step,0)),1).reshape(-1,3))
        return np.vstack(parts)
    def emit(v,name,m='Walnut'):objmesh(v*.001,m,name)
    if n=='Seat':
        v=turn([(0,400),(200,400),(205,401),(208,404),(209,408),(207,411),(205,413),(205,417),(209,420),(211,424),(212,433),(211,438),(208,441),(204,442)]+[(r,442) for r in range(200,-1,-5)],128)
        X,Y,Z=v.T
        bowl=np.clip(1-(X/161)**2-((Z+18)/155)**2,0,1)
        Y-=(Y>441)*bowl**2*(14.5-5*np.exp(-((X/34)**2+((Z+70)/72)**2)))
        v[:,0]*=1.064
        emit(v,'SaddleSeat')
    if n=='Back':
        rows=[(x,section(62,50,8)) for x in np.linspace(-174,174,89)]
        v=loft([(-180,section(50,38,4)),(-179,section(56,44,6)),(-177,section(60,48,7))]+rows+[(177,section(60,48,7)),(179,section(56,44,6)),(180,section(50,38,4))])
        x=v[:,1].copy()
        v[:,1]=756+(31-v[:,0])*(1+.16*np.cos(pi*x/180))
        v[:,0]=x
        v[:,2]+=178-44*(x/146)**2
        emit(v,'CombCrest','Sapele')
    if n=='Spindle':
        i=int(p[-1]) if p[-1].isdigit() else 1
        x=[-146,146,-73,0,73][i-1]
        foot=[-131,131,-65,0,65][i-1]
        v=turn([(0,442),(14,442),(15,444),(15,448),(13,450),(11,453),(10,462),(10,481),(13,493),(13,499),(11,504),(9,511),(8,582),(8.5,637),(10,657),(13,665),(13,670),(10,677),(10,698),(12,706),(14,710),(14,718),(0,718)],40)
        v[:,0]*=1 if i<3 else 1.68 if i==4 else .74
        v[:,2]*=.86 if i<3 else .72
        t=(v[:,1]-442)/276
        v[:,0]+=foot+(x-foot)*t
        v[:,2]+=(164-56*(foot/131)**2)*(1-t)+(178-44*(x/146)**2)*t-5*np.sin(pi*t)
        v[:,1]+=38*t
        emit(v,'BackTurn','Sapele')
