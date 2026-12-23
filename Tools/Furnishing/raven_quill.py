"""Goose quill and amber glass. Dimensions in mm relative to the inkwell foot."""
from math import sin, cos, pi, atan, tan, radians
from random import Random
import bpy

def build_quill(sc, part, sweep, hollow, contact, profiles, art, save):
    previous=set(sc.objects)
    # Continuous amber glass, including rolled lip and two raised neck beads.
    outer=[(17,.65),(29,.45),(32,0),(34,0),(35.7,.4),(37,1.5),(37.8,3),(38,5),
           (38,8),(38,34),(37.8,37),(37,39),(35.6,40.5),(33,41.6),(29,42.1),
           (27,43),(26,44.2),(26,46),(27,46.6),(29,47.1),(29.5,48.1),
           (29.2,49.1),(27.5,50),(27,50.7),(27,51.4),(28.9,52.1),(29.5,53.2),
           (29,54.1),(27.6,54.7),(27.5,55.4),(28.3,56.1),(31.3,56.9),(32.2,58),
           (32.3,60),(31.8,61.3),(30.6,62.3),(28.4,62.7),(23,62.7),(21,62.2)]
    # Round the glass profile with a cubic B-spline before revolving it.
    # Flat bearing rings keep the base on the tabletop.
    outer[2:4]=[(31,0),(32,0),(33,0),(34,0)]
    controls=outer+[(20,61),(20,59),(20,44),(21,41),(24,39),(30,37),(32,35)]
    wall=[]
    for i in range(1,len(controls)-2):
        for j in range(4):
            t=j/4
            weights=((1-t)**3,4-6*t*t+3*t**3,1+3*t+3*t*t-3*t**3,t**3)
            wall.append(tuple(sum(w*p[k] for w,p in zip(weights,controls[i-1:i+3]))/6 for k in (0,1)))
    segments=160
    profiles['Inkwell']=((len(outer)-2)*4,segments)
    # Seat the nib in a shallow annular recess opposite the lip contact.
    lean=radians(25.5)
    tip_h=4.5+.18*sin(lean)
    tip_z=max((h-tip_h)*tan(lean)+2.22/cos(lean)-r for r,h in wall if h>42)+.001
    floor=[(32.5,32),(32.5,11),(32,9),(30,7),(27,6),(tip_z+2,6),
           (tip_z+.6,4.5),(tip_z-.55,4.5),(tip_z-1.7,6),(4,6)]
    def ring(r,h):
        return [(r*sin(j*2*pi/segments),h,r*cos(j*2*pi/segments)) for j in range(segments)]
    sweep('Inkwell','Optical',[ring(*p) for p in [(17,.65)]+wall+floor])
    contact(0,0,0,38)
    sweep('Writing ink','InkBlue',[ring(*p) for p in [(16,6.15),(26.8,6.15),
          (29.8,7.2),(31.8,9.1),(32.35,11),(32.35,31.8),(32,32),(31,31.4),(12,31.4)]])
    # Rigidly tilt the entire feather around the nib, preserving its length.
    delta=lean-atan(.21)
    def rest(p):
        x,y,z=p
        y-=6.06
        z+=6.04+.21*.06
        return (x,tip_h+y*cos(delta)+z*sin(delta),tip_z+z*cos(delta)-y*sin(delta))
    def center(t):
        return (4*t*t, 90+209*t-19*t**3, -23.68-43.89*t-58*t*t)
    def frame(t,w,d):
        x,h,z=center(t)
        a=atan((43.89+116*t)/(209-57*t*t))
        twist=.27-.45*t
        b=w*cos(twist)-d*sin(twist)
        return rest((x+w*sin(twist)+d*cos(twist),h+b*sin(a),z+b*cos(a)))
    spine=[]
    for h,r in [(6.06,.18),(12,1.42),(17,2.35),(28,2.47),(60,2.22),(72,2.22),(82,2.09)]:
        a=atan(.21)
        spine.append([rest((r*cos(q*pi/10),h-r*sin(q*pi/10)*sin(a),-6.04-.21*(h-6)-r*sin(q*pi/10)*cos(a))) for q in range(20)])
    for j in range(81):
        t=j/80
        r=.1+1.96*(1-t)**1.32
        spine.append([frame(t,r*cos(q*pi/10),r*sin(q*pi/10)) for q in range(20)])
    sweep('Natural quill','QuillShaft',spine)
    rng=Random(401)
    vs=[]; faces=[]; uv=[]
    def strip(t,w,d,offset):
        vs.append(frame(t,w,d))
        uv.append((w/32,offset))
    for side in [-1,1]:
        cuts=[(.32,.009,.46),(.43,.006,.35),(.56,.007,.78),(.60,.004,.53),(.77,.008,.76),(.83,.004,.23)] if side<0 else [(.45,.006,.45),(.59,.005,.34),(.71,.006,.49)]
        # The outline closes to a rounded tip, and opens into separate barbs at the root.
        for j in range(481):
            t=.212+.7878*j/480
            s=j/481
            width=(27 if side<0 else 21)*sin(pi*s)**.49*(.9+.21*s)
            width*=1+.019*sin(t*39)+rng.uniform(-.018,.018)
            for y,span,amp in cuts:
                width*=1-amp*max(0,1-abs(t-y)/span)**1.4
            for k in range(7):
                u=k/6
                w=width*u
                strip(t+1.6*w/220*(1-t**4),side*w,-.008*w*w+.042*w*sin(t*37+u),t)
                b=len(vs)-1
                if j and k:faces.append([b-8,b-7,b,b-1])
        # Individual down and swept filaments. Ends taper below a pixel.
        for j in range(118):
            t=rng.uniform(.008,.36) if j<80 else rng.uniform(.34,.82)
            L=(6+18*min(1,t/.27))*rng.uniform(.53,1.24)
            if side>0:L*=.88
            advance=L*rng.uniform(.75,1.93)/217*(1-t**4)
            curl=rng.uniform(-4,4)
            size=rng.uniform(.31,.73)*(.7 if t<.13 else 1)
            wave=rng.uniform(-.021,.021)
            for k in range(8):
                u=k/7
                for sign in (-1,1):
                    strip(t+advance*(.52*u+.48*u*u)+wave*sin(u*pi)+sign*(size*(1-u)+.013)/210,
                          side*L*u,curl*u,t+sign*.0008)
                b=len(vs)-1
                if k:faces.append([b-3,b-2,b,b-1])
    part('Ivory vanes and down','RavenVane',vs,faces,uv=uv)
    if save:
        scene=bpy.data.scenes.new('Ivory Quill')
        scene.unit_settings.system='METRIC'
        colors={'Optical':(.057,.017,.004,1),'InkBlue':(.008,.006,.005,1),
                'RavenVane':(.83,.73,.55,1),'QuillShaft':(.53,.36,.17,1)}
        for obj in sc.objects:
            if obj in previous:continue
            scene.collection.objects.link(obj)
            mat=obj.active_material
            key=mat.name.split(' ')[1].split('.')[0]
            mat.diffuse_color=colors[key]
            mat.roughness=.16 if key in ('InkBlue','Optical') else .64
        bpy.data.libraries.write(str(art/'IvoryQuill.blend'),{scene},compress=True)
