"""Test joinery in assembled coordinates, including actual visibility through door gaps."""
from pathlib import Path
import json,os,numpy as np
tmp=Path(os.environ['TEMP'])
runs={}
for p,m,v,t,*_ in json.loads((tmp/'sopjoinery.json').read_text()):
    if m!='Floor':continue
    pts=np.reshape(v,(-1,8))[:,:3]*1000+np.array(t[9:])*1000
    runs.setdefault(t[9],[]).append((pts.min(0),pts.max(0)))
lengthwise=[];ends=[];peak=[]
previous=[]
for row in sorted(runs):
    current=sorted(runs[row],key=lambda pair:pair[0][2])
    peak.extend(hi[1] for lo,hi in current)
    ends.extend(b[0][2]-a[1][2] for a,b in zip(current,current[1:]))
    for l,h in previous:
        for u,v in current:
            if min(h[2],v[2])>max(l[2],u[2]):lengthwise.append(u[0]-h[0])
    previous=current
for name,data in [('long edges (conservative)',lengthwise),('ends',ends),('board peaks',peak)]:
    print(name,len(data),'mm min/median/max',np.round(np.percentile(data,[0,50,100]),3))
assert min(ends)>0 and min(lengthwise)>0 and max(peak)<3
with (tmp/'sopinterior.bin').open('rb') as f:
    wood=[]
    for j,batch in enumerate(json.loads((tmp/'sopmanifest.json').read_text())[1]):
        for mat,n in batch[3]:
            if j not in (90,91,93) or mat not in ('Sapele','Walnut'):
                f.seek(n*56,1);continue
            a=np.fromfile(f,'<f4',n*14).reshape(-1,14)[:,:3].astype(float)*1000
            if j!=90:a+=[-194 if j==91 else 194,1185,257]
            wood.append(a.reshape(-1,3,3))
# Project actual triangles onto the ray plane; test front and side incidence.
mesh=np.vstack(wood)
for slope in [-1.8,-.8,0,.8,1.8]:
    for side in (-1,1):
        tri=mesh[:,:,[0,1]].copy()
        tri[:,:,0]+=slope*(mesh[:,:,2]-278.5)
        low,high=tri.min(1),tri.max(1)
        for y in np.linspace(444,1907,21):
            for x in (384.9,385.5,386,386.6,387.1):
                q=[x*side,y]
                d=tri[((low<=q)&(high>=q)).all(1)]-q
                b=np.roll(d,1,axis=1)
                cross=d[:,:,0]*b[:,:,1]-d[:,:,1]*b[:,:,0]
                hit=(cross.min(1)>=-1e-8)|(cross.max(1)<=1e-8)
                assert hit.any(),(slope,q)
print("1050 rays blocked at both rebates")
