# Prefabricated fittings in centre-line coordinates. Socket bores follow the trunk.
def pipekit():
    global world
    if '/Pipes/' not in p:return False
    base=p.rsplit('/',1)[0]
    def parent():
        global world
        world=xf(wt)@xf(tr).inverted()
    def sleeve(o,d,r,L,tag='Union',m='Bronze',lip=.006):
        a=L/2;t=r+lip
        v=turn([(r,-a),(t,-a),(t+.001,-a+.002),(t+.001,-a+.005),(t,-a+.006),(t,a-.006),(t+.001,a-.005),(t+.001,a-.002),(t,a),(r,a),(r,-a)],64)
        objmesh(aligned(v,d,o),m,tag)
    def socket(o,d,R,r):
        # Saddle cut on cylindrical run, axis perpendicular to the trunk.
        t=min(R-.001,r+.006)
        L=R+.030
        v=turn([(r,0),(t,0),(t,L-.009),(t+.002,L-.007),(t+.002,L-.002),(t,L),(r,L),(r,0)],64)
        v=aligned(v,d,[0,0,0])
        pick=np.abs(v@d)<1e-5
        v[pick]+=np.outer(np.sqrt(np.maximum(0,R**2-(v[pick,:2]**2).sum(1)))-.0001,d)
        objmesh(v+o,'Bronze','BranchSocket')
    if '/Pipe_LeftUpper/' in p or '/Pipe_RightUpper/' in p:
        if n not in ['Seg','Elbow']:return False
        if not p.endswith('/Seg'):return True
        parent()
        s=-1 if 'Left' in p else 1
        r=.038 if s<0 else .040
        start=[2.03*s,2.38,3.05]
        if s==-1:
            objmesh(pipe([start,[-2.03,2.38,-2.05]],r,56),'Copper','Straight')
            sleeve([-2.03,2.38,-1.97],[0,0,1],r,.085)
        else:
            a=[2.03,2.38,-1.97];b=[1.40,2.38,-1.97]
            objmesh(pipe([start]+line_arc(start,a,b,.105)+[b],r,52),'Copper','WallBend')
            sleeve([2.03,2.38,-1.84],[0,0,1],r,.047)
            sleeve([1.90,2.38,-1.97],[1,0,0],r,.047)
            sleeve([1.424,2.38,-1.97],[1,0,0],r,.048,'EndSocket')
        sleeve([s*2.03,2.38,3.015],[0,0,1],r,.07,'WallSocket')
        return True
    if n=='Branch' and base.endswith('/Distribution'):
        parent();o=np.array(tr[9:]);s=int(np.sign(o[0]))
        r=.045 if s<0 else .032 if o[2]<0 or o[2]>2.6 else .044
        sleeve(o,[0,0,1],.038 if s<0 else .04,.119,'ReducingTee','Copper',.016 if s<0 else .014)
        socket(o,[-s,0,0],.054,r)
        return True
    if p.endswith(('/Distribution/Lug9','/Distribution/Saddle9')):
        world.translation.z=2.04
        return False
    if '/RoofReturn' in p and n in ['Elbow','DrawnCopper','Seg']:
        # Both branch legs of return 2 belong to the drawn tube. A second
        # feed would bridge its unrelated endpoints and overshoot the tee.
        if n=='Elbow' or p.endswith('/Seg2') or (n=='Seg' and base.endswith('RoofReturn2')):return True
        parent()
        S=.88023955
        # Cancel inherited scale so the section stays round even on the sloped legs.
        world=world@Matrix.Diagonal((1,1/S,1,1))
        def point(q):return np.array(q)*[1,S,1]
        def bend(q,b,c,r):
            out=line_arc(q,b,c,2.15*r)
            for u in [q,c]:
                d=(u-b)/np.linalg.norm(u-b)
                sleeve(b+d*2.54*r,d,r,.70*r,'ElbowLand','Bronze',.004)
            return out
        if n=='Seg':
            A,B=[point(survey[base+'/'+name][4][9:]) for name in ['Elbow','Seg2']]
            C=2*B-A;R=size[0]/2
            d=(A-C)/np.linalg.norm(A-C)
            e=np.sign(A[0])*np.array([1.,0,0])
            a=A+e*.094
            fillet=[A+.057*(e*(1-u)**2-d*u*u) for u in np.linspace(0,1,19)]
            run=[a]+fillet
            if '/RoofReturn4/' in p:
                # Pass beneath the adjacent circuit. Match the pitch at both unions.
                for f in np.linspace(.10,.84,46):
                    q=A+f*(C-A)
                    q[1]-=.084*sin(pi*(f-.10)/.74)**2
                    run.append(q)
            objmesh(pipe(run+[C+d*(3.1*R)],R,44),'Copper','OffsetFeed')
            sleeve(C+d*3.1*R,d,R,.75*R,'FeedUnion','Brass',.004)
        else:
            B,C=[point(survey[base+'/'+key][4][9:]) for key in ['Elbow','Elbow2']]
            R=size[0]/2
            if base.endswith('2'):
                A,E=[2*point(survey[base+'/'+name][4][9:])-o for name,o in [('Seg',B),('Seg2',C)]]
            else:
                A,E=[o+(q-o)/np.linalg.norm(q-o)*3.1*R for o,q in [(B,point(survey[base+'/Feed/Elbow'][4][9:])),(C,point(survey[base+'/Feed2/Elbow'][4][9:]))]]
            depth=(size[1]-2*R)*S
            if base.endswith('2'):
                for O,T in [(A,B),(E,C)]:
                    direction=(T-O)/np.linalg.norm(T-O)
                    sleeve(O,[0,0,1],.045,.074,'Takeoff','Copper',.008)
                    socket(O,direction,.053,R)
                A=A+(B-A)/np.linalg.norm(B-A)*.051
                objmesh(pipe([E+(C-E)/np.linalg.norm(C-E)*.051,C+(E-C)/np.linalg.norm(E-C)*.043],R,40),'Copper','TeeInlet')
                socket(C,(E-C)/np.linalg.norm(E-C),.046,R)
            path=[A]+bend(A,B,C,R)
            if depth>.001:
                for z in np.linspace(-.208,.998,72):
                    if B[2]+.16<z<C[2]-.16:
                        path.append([B[0],B[1]-depth*(.5+.5*cos(pi*(z-.395)/.603))**2,z])
            if base.endswith('2'):
                path.append(C)
            else:
                path+=bend(B,C,E,R)+[E]
            objmesh(pipe(path,R,48),'Copper','ReturnBends')
        return True
    if '/RidgeCircuit/' in p and n=='Junction':
        parent()
        o=np.array(tr[9:])
        sleeve(o,[0,0,1],.044 if o[0]>0 else .021,.093,'CrossBranch','Copper',.013 if o[0]>0 else .025)
        d=np.array([-.89*np.sign(o[0]),.5,0])
        socket(o,d/np.linalg.norm(d),.057 if o[0]>0 else .046,.034)
        return True
    if '/ValveDrop/' in p:
        if not p.endswith('/Seg'):return True
        parent()
        A=np.array([2.03,2.38,.218]);B=np.array([2.03,1.35,.218]);C=np.array([2.15,1.35,.218])
        sleeve(A,[0,0,1],.04,.072,'ValveTee','Copper',.010)
        socket(A,[0,-1,0],.05,.021)
        objmesh(pipe([A-[0,.037,0],B],.021,44),'Copper','ValveDrop')
        objmesh(pipe([B,C],.021,44),'Copper','ValveTail')
        sleeve(B+[.055,0,0],[1,0,0],.021,.043,'ValveNut')
        return True
    return False
