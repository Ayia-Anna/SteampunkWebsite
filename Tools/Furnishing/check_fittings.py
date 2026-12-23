"""Measure assembled parts in the final import stream rather than on separate blanks."""
import json,os
from pathlib import Path
import numpy as np
from wood_inventory import components
tmp=Path(os.environ['TEMP'])
meta=json.loads((tmp/'sopmanifest.json').read_text())[1]
surfaces={}
with (tmp/'sopinterior.bin').open('rb') as f:
    for j,batch in enumerate(meta):
        for name,count in batch[3]:
            if j in (11,45,65,72,90,91,93,96,113,114) or 12<=j<=23:
                a=np.fromfile(f,'<f4',count*14).reshape(-1,14)
                assert np.isfinite(a).all()
                surfaces[j,name]=a
            else:f.seek(count*56,1)
    assert not f.read(1)
def bounds(j,name):
    for i,tri,q in components(surfaces[j,name]):
        yield q.min(0)*1000,q.max(0)*1000
def close(a,b):
    assert abs(a-b)<.03,(a,b)
def under(j,x,y,z):
    tri=surfaces[j,'Walnut'][:,:3].reshape(-1,3,3)*1000
    tri=tri[(tri[:,:,1].max(1)<y)&(np.ptp(tri[:,:,1],axis=1)<.001)]
    p=tri[:,:,[0,2]]-[x,z]
    q=np.roll(p,1,axis=1)
    cross=p[:,:,0]*q[:,:,1]-p[:,:,1]*q[:,:,0]
    inside=(cross.min(1)>=0)|(cross.max(1)<=0)
    return tri[inside,0,1].max()
desk=list(bounds(72,'Walnut'))
pulls=list(bounds(72,'Brass'))
faces=list(bounds(72,'Sapele'))
assert len(faces)==5 and len(pulls)==7
for lo,hi in faces:
    y,z=((lo+hi)*.5)[1:]
    box=[(l,h) for l,h in desk if l[0]<0 and l[2]<z<h[2] and l[1]<y<h[1]]
    assert len(box)==1
    l,h=box[0]
    close(h[0],lo[0])
    close(hi[0],391)
    pins=[p for p,q in pulls if lo[1]<p[1]<hi[1] and lo[2]<p[2]<hi[2]]
    assert len(pins)==(2 if z>-370 else 1)
    for p in pins:close(p[0],386)
    support=under(65,0,l[1],z)
    close(l[1]-support,.1)
for j in range(12,24):
    parts=list(bounds(j,'Sapele'))
    front=max(parts,key=lambda q:q[1][2])
    tray=min(parts,key=lambda q:q[0][2])
    close(front[0][2],tray[1][2])
    assert tray[1][2]-tray[0][2]>350
    name=meta[j][0].split('/')[-1]
    row=(int(name[6:] or 1)-1)%4
    base=tray[0][1]+196+row*167
    close(base-under(11,0,base,0),.1)
for j in (91,93):
    u=surfaces[j,'Sapele'][:,9]
    assert (u.min()>0 and u.max()<.5) if j==91 else (u.min()>.5 and u.max()<1)
for j in (113,114):
    for lo,hi in bounds(j,'Bronze'):
        if hi[1]-lo[1]<95:continue
        z=(lo[2]+hi[2])/2
        assert min(abs(z-k) for k in [-1120,2160,820,920,2500,2750,-980])>90
print('5 desk boxes, 7 handle seats, 12 specimen trays, runner heights, separate door masks and clamp stations OK')

def front(j,mat,u,v,axis=2):
    a=surfaces[j,mat][:,:3].astype(float).reshape(-1,3,3)*1000
    p=a[:,:,[i for i in range(3) if i!=axis]]-[u,v]
    q=np.roll(p,1,axis=1)
    w=p[:,:,0]*q[:,:,1]-p[:,:,1]*q[:,:,0]
    area=w.sum(1)
    ok=(abs(area)>.00001)&((w.min(1)>=-1e-6)|(w.max(1)<=1e-6))
    return (np.roll(w[ok],-1,axis=1)*a[ok,:,axis]).sum(1)/area[ok]

# Verify full handle centrelines, not only pin depth.
for l,h in faces:
    y,z=((l+h)/2)[1:]
    grips=[(a,b) for a,b in desk if a[0]>399 and l[2]<a[2]<h[2] and l[1]<a[1]<h[1]]
    assert len(grips)==1
    a,b=grips[0]
    close((a[1]+b[1])/2,y)
    close((a[2]+b[2])/2,z)
    seats=[(c,d) for c,d in pulls if l[1]<c[1]<h[1] and l[2]<c[2]<h[2]]
    for c,d in seats:
        close((c[1]+d[1])/2,y)
        pin_z=z if len(seats)==1 else z+np.sign(c[2]-z)*58
        close(front(72,'Sapele',y,pin_z,0).max(),c[0])
        if len(seats)==1:close(d[0],a[0])
        else:close(d[2] if c[2]<z else c[2],a[2] if c[2]<z else b[2])
for j in range(12,24):
    close(front(j,'Sapele',0,-27).max(),min(a[2] for a,b in bounds(j,'Brass') if a[1]<0))
for x in (-36,36):
    close(front(45,'Sapele',x,380).max(),min(a[2] for a,b in bounds(45,'Brass') if a[0]<x<b[0] and a[1]<500))
for j,x in [(91,164),(93,-164)]:
    for y in (-76-44.08,-76+44.08):
        close(front(j,'Sapele',x,y).max(),min(a[2] for a,b in bounds(j,'Brass') if a[0]<x<b[0]))
for y in [280,500]:
    close(front(65,'Walnut',y,-620,0).max(),386)
print("Desk grips, divider faces, herbarium, cabinet and wardrobe contacts OK")
