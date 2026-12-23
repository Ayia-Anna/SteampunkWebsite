def fitting():
    global world
    def put(v,m,t):objmesh(v,m,t)
    def parent():
        global world
        world=xf(wt)@xf(tr).inverted()
    def face(v,z=0):return aligned(v,[0,0,1],[0,0,z])
    if '/Curtains/Tieback/' in p and n=='Runner':
        parent()
        i=int(p.split('Runner')[1] or 1)-1
        x,y,z=runners(1 if i>=9 else -1)[i%9]
        # Counter the heritage tieback scale for a circular section.
        def at(v):return (v+[x,y+.005928734,z])/[1,1.0174375,1]
        put(at(aligned(tor(.022,.0032,N=80),[1,0,0],[0,0,0])),'Brass','Runner')
        put(at(cyl(.0044,.006,(0,-.022,0),32)),'Bronze','Clasp')
        put(at(box((.013,.009,.004),(0,-.026,0),.001)),'Brass','CurtainClip')
        return True
    if '/Windows/Curtains/' in p and n=='RodBracket':
        parent()
        x=tr[9]
        put(face(cyl(.025,.009,(x,0,-3.024),64),-2.044),'Bronze','WallRose')
        put(aligned(cyl(.008,.196,N=36),[0,0,1],[x,3.024,-1.942]),'Brass','Standoff')
        put(aligned(tor(.018,.003,N=64),[1,0,0],[x,3.024,-1.824]),'Bronze','RodSaddle')
        return True
    if p.rsplit('/',1)[0]=='WhiteBox/Entry' and n in ['Peg','Ring','Key','Bit']:
        if n in ['Key','Bit']:return True
        parent()
        x=tr[9]
        if n=='Peg':
            shaft=profile_mm([(0,0),(16,0),(17,1),(17,4),(15,6),(10,7),(8,10),(7,16),(7,56),(9,59),(12,61),(13,64),(12,67),(9,69),(0,70)])
            put(aligned(shaft,[0,0,1],[x,1.55,.0855]),'Brass','Peg')
        else:
            i=int(p.split('Ring')[1] or 1)-1
            R=[.032,.028,.024][i];wire=.0036
            y=1.55+.007+wire-R
            def k(v,m,t):put(v+[x,y,.120],m,t)
            k(face(tor(R,wire,N=80)),'Brass','Bow')
            H=.126-.021*i
            a0=-R-wire
            # Shoulder coped around lower curve of bow.
            key=turn([(0,-H),(.005,-H),(.006,-H+.002),(.006,-H+.033),(.007,-H+.034),(.007,-H+.037),(.005,-H+.039),(.005,-.024),(.008,-.021),(.008,-.018),(.006,-.016),(.006,-.013),(.010,-.010),(.010,-.006),(.008,-.004),(.008,0),(0,0)],48)
            top=key[:,1]==0
            key[top,1]=R-np.sqrt(R**2-key[top,0]**2)+wire-np.sqrt(np.maximum(0,wire**2-key[top,2]**2))-.0001
            k(key+[0,a0,0],'Bronze' if i==1 else 'Brass','KeyBarrel')
            for j,(off,lenx) in enumerate([(5,20),(12,14+i*2),(19,22-i*3),(25,17)]):
                tooth=box((lenx,5,6),(lenx/2,off,0),.55)*.001
                tooth[:,0]+=np.sqrt(.006**2-tooth[:,2]**2)-.00005
                k(tooth+[0,a0-H,0],'Brass','Ward')
        return True
    if '/Boiler/Manometer/' in p:
        if n!='Bezel':return True
        parent()
        def dial(rows,finish,name):put(face(profile_mm(rows,112)),finish,name)
        dial([(0,-19),(57,-19),(61,-18),(63,-16),(63,9),(66,11),(67,13),(67,17),(66,19),(62,20),(59,19),(57,16),(57,11),(0,11)],'Bronze','GaugeHousing')
        dial([(0,11),(56.9,11),(56.9,13),(0,13)],'Ivory','Dial')
        for z,r0,t,m0 in [(.018,.062,.0018,'Brass'),(.0132,.052,.00045,'Bronze'),(.0132,.036,.00027,'Bronze'),(-.012,.063,.0012,'Brass')]:
            put(face(tor(r0,t,N=112),z),m0,'BezelRing')
        for i in range(61):
            t=pi*(1.25-i*1.5/60);major=i%5==0
            tick=box((.009 if major else .004,.0018 if major else .0008,.00045),(.044 if major else .046,0,.01324),.00009)
            put(tick@np.array([[cos(t),sin(t),0],[-sin(t),cos(t),0],[0,0,1]]),'Copper' if i>=51 else 'Black','ScaleMark')
        put(aligned(profile_mm([(0,-15),(2,-15),(3,-12),(3,-8),(1.6,-6),(1.5,8),(.45,44),(0,45)],24),[.56,.83,0],[0,0,.0166]),'Black','Pointer')
        put(face(cyl(.005,.007,N=48),.0165),'Brass','Pivot')
        put(face(cyl(.0028,.001,N=36),.0205),'Iron','Screw')
        for s in [-1,1]:put(face(cyl(.0018,.0006,(s*.018,0,.023),32),.0133),'Brass','DialStud')
        return True
    if p.endswith('/Boiler/Stem'):
        parent()
        put(profile_mm([(0,-11),(8,-11),(9,-10),(9,-6),(11,-5),(11,3),(8,5),(8,10),(0,10)],8)+[.093,.864,.253],'Brass','PressureNut')
        return True
    if p.endswith('/Boiler/Capillary'):
        parent()
        # Follow the takeoff with a single eased bend into the shoulder of the drum.
        path=bezier([.093,.853,.253],[.093,.792,.253],[.112,.778,.253],[.112,.778,.204])
        put(pipe(path,.0045,40),'Copper','GaugeFeed')
        put(aligned(cyl(.010,.023,N=8),[0,0,1],[.112,.778,.213]),'Brass','TailUnion')
        return True
    return False
