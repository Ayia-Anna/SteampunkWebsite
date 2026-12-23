# Embedded Houdini Python SOP. World-space metres, Y up.
import hou, random
import numpy as np
from math import pi,sin,cos
g=hou.pwd().geometry()
g.clear()
g.addAttrib(hou.attribType.Point,'uv',(0.,0.,0.))
rand=random.Random(species).uniform
V=np.array
up=V([0.,1.,0.])
def unit(x):return x/np.linalg.norm(x)
def ray(a):return V([cos(a),0.,sin(a)])
def strip(rows):
    prev=None
    for row in rows:
        pts=[]
        for pos,uv in row:
            p=g.createPoint()
            p.setPosition(tuple(pos))
            p.setAttribValue('uv',tuple(float(v) for v in uv));pts.append(p)
        if prev:
            for i in range(len(pts)-1):
                for tri in [(prev[i],pts[i],prev[i+1]),(prev[i+1],pts[i],pts[i+1])]:
                    poly=g.createPolygon()
                    for pt in tri:poly.addVertex(pt)
        prev=pts
def twig(path,r):
    rows=[]
    b=ray(.35)
    for i,p in enumerate(path):
        t=unit(path[min(i+1,len(path)-1)]-path[max(0,i-1)])
        b=unit(b-t*np.dot(t,b));c=np.cross(b,t)
        f=i/(len(path)-1)
        rows.append([(p+r*(1-.64*f)*(b*cos(j*pi/3)+c*sin(j*pi/3)),(j/6.,f,-1)) for j in range(7)])
    strip(rows)
def blade(o,d,side,L,W,k,bend,tilt=0):
    # Align the measured root of each scan to the tip of the petiole.
    o=o-unit(d)*L*(.025 if k in (1,2) else .04)
    d=unit(d);side=unit(side-d*np.dot(side,d))
    N=np.cross(d,side)
    side=side*cos(tilt)+N*sin(tilt)
    N=np.cross(d,side)
    tint=rand(.61,1.06)
    if species=='EnglishIvy':tint*=np.clip(.61+(o[0]+2.04)*1.45-(o[2]+1.526)*1.68,.46,1.42)
    if species=='CoffeeTree':tint*=np.clip(.82+(o[1]-.8)*1.5,.7,1.38)
    if species in ('Maidenhair','Understory'):tint=rand(1.37,1.81)
    rows=[]
    for t in np.linspace(0,1,13 if k in (0,3) else 8):
        mid=o+L*(d*t+up*(bend*t*(1-t)))
        row=[]
        for u in [-1,-.45,0,.45,1]:
            p=mid+side*(u*W*.5)+N*W*(.12*abs(u)**1.6+.05*u*sin(t*5)+(.026*sin(27*t+u)*u*u if k==2 else 0))
            if species=='CoffeeTree' and p[2]<-1.853:p[2]=-1.853-.045*np.tanh((-1.853-p[2])/.045)
            if species=='EnglishIvy' and p[0]<-2.108:p[0]=-2.108-.024*np.tanh((-2.108-p[0])/.024)
            row.append((p,((k%2+.5+u*.482)*.5,(k//2+.986-.97*t)*.5,tint*(.83+.17*t))))
        rows.append(row)
    strip(rows)
if species in ('Maidenhair','Understory','WindowB'):
    small=species=='Understory'
    window=species=='WindowB'
    o=V([-.458,.759,-2.029]) if window else V([-1.745,.909,.135])
    # Single species, clasped young fronds and longer arching outer fronds.
    for i in range(4 if small else 6 if window else 9):
        a=i*2.399+(.95 if small else 0)+rand(-.23,.23)
        u=ray(a);side=ray(a+pi/2)
        f=(i+.25)/(4 if small else 6 if window else 9)
        scale=.52 if window else .64 if small else 1
        reach=(.076+.064*f)*scale
        h=(.175-.14*f if small else .33-.269*f)*scale
        start=o+u*rand(.004,.013)
        def axis_point(t):
            return start+reach*u*(.26*t+.74*t*t)+up*(h*t+scale*(.12+.24*f)*t*(1-t))+side*.014*scale*sin(pi*t)
        twig([axis_point(t) for t in np.linspace(0,1,36)],.0015*scale)
        for j in range(24):
            t=.19+j*.033
            length=scale*(.009+.029*sin(pi*(t-.16)/.86)**.83)*(1-.26*t)
            tangent=unit(axis_point(t+.01)-axis_point(t-.01))
            blade(axis_point(t),side*(-1)**j+tangent*(.39+.88*t)+up*rand(.01,.33),up-u*.83,length,length*.52,2,.17,rand(-.31,.27)+.34*sin(a+t*4))
        blade(axis_point(.963),axis_point(1)-axis_point(.94),side,.023*scale,.009*scale,2,.12)
elif species=='EnglishIvy':
    base=V([-2.024,2.053,-1.526])
    # Each runner has a distinct crown, drape over the shelf nose and hanging catenary.
    runners=[(-.234,.37,.215,.136,-.032),(-.177,.54,.281,.115,.037),(-.133,.29,.246,.07,-.014),
             (-.082,.21,.192,.147,.022),(-.036,.355,.312,.092,-.035),(.057,.18,.206,.06,.045),
             (.232,.737,.268,.155,-.065),(.206,.411,.349,.134,.026),(.125,.25,.193,.116,-.015)]
    for i,(z,drop,depth,rise,swing) in enumerate(runners):
        def vine(t):
            f=min(1,t/.34)
            q=max(0,(t-.34)/.66)
            x=depth*sin(f*pi/2)+swing*(1-cos(q*pi))*.5+.020*sin(t*9+i)*f
            # Keep long runners outside the lower shelf even on their inward swing.
            x=max(x,.181*min(1,t/.34))
            y=rise*sin(pi*.77*f)-drop*q
            return base+V([x,y,z*f+.031*sin(10*t+i)*t])+ray(i*2.4)*.024*(1-f)
        path=[vine(t) for t in np.linspace(0,1,46)]
        twig(path,.0021)
        j=1
        side=1
        while j<46:
            t=j/45
            side=-side
            az=side*rand(.58,2.21)
            d=unit(V([cos(az),rand(-1.05,-.22) if t>.34 else rand(.12,1.22),sin(az)]))
            tip=path[j]+d*rand(.012,.028)
            twig([path[j],tip],.00091)
            L=rand(.035,.064)*(1-.48*t*t)
            blade(tip,d,ray(az+pi/2),L,L*rand(.84,1.19),1,rand(.12,.39),rand(-1.18,1.18))
            j+=1 if rand(0,1)<drop*1.27 else 2
    for i in range(43):
        a=2.39*i;d=ray(a);d[0]=max(-.49,d[0])
        origin=base+d*rand(.009,.056)
        tip=base+d*rand(.065,.125)+up*rand(.04,.157)
        twig([origin,tip],.0016)
        blade(tip,d+up*rand(-.4,.84),ray(a+pi/2),.052,.062,1,.27,rand(-.6,.6))
else:
    base,scale={'CoffeeTree':([-.968,.702,-1.662],1.),'WindowA':([-.677,.784,-2.014],.39),'Herbarium':([1.542,1.004,2.747],.63)}[species]
    base=V(base)
    # A leaning leader and spreading, staggered side shoots reaching for window light.
    for i in range(6 if species=='CoffeeTree' else 4):
        a=[-1.28,1.02,2.96,-.38,2.14,-2.26][i]+rand(-.15,.15)
        h=scale*[.438,.337,.296,.255,.172,.196][i]
        reach=scale*[.052,.103,.136,.148,.114,.091][i]
        u=ray(a);side=ray(a+pi/2)
        def shoot(t):
            return base+up*(h*t+.137*scale*t*(1-t))+u*(scale*.018+reach*(.25*t+.75*t*t))+side*scale*(.024*sin(t*5.2+i)-.012*t)+ray(-1.3)*scale*.023*t
        path=[shoot(t) for t in np.linspace(0,1,33)]
        twig(path,.0041*scale)
        for j in range(8 if i<2 else 6):
            t=.32+(.083 if i<2 else .113)*j+rand(-.02,.02)
            point=shoot(t)
            angle=a+(-1)**j*(1.32+.53*sin(j*1.21+i))+rand(-.37,.37)
            d=ray(angle)
            tip=point+(d*rand(.017,.036)+up*rand(.009,.032))*scale
            twig([point,tip],.00153*scale)
            L=scale*rand(.127,.178)*(1-.23*t)*(.81 if i>=3 else 1)
            blade(tip,d+up*rand(-.78+.65*t,.46*t),ray(angle+pi/2),L,L*rand(.38,.55),2,rand(.44,1.04),rand(-.79,.84))
        for sign in (-1,1):
            angle=a+sign*rand(.69,1.54)
            blade(path[-1],ray(angle)+up*rand(.38,1.25),ray(angle+pi/2),scale*rand(.067,.117),scale*.041,2,.26,rand(-.4,.42))
