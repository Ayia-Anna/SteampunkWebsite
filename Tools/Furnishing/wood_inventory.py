"""Identify rectangular solid blanks by connected components in existing asset streams."""
from pathlib import Path
import json,numpy as np,os
D=Path('../SteampunkArt/SourceArt/Furnishing')
def components(a):
    xyz,indices=np.unique(a[:,:3],axis=0,return_inverse=True)
    ids=indices.reshape(-1,3)
    root=np.arange(len(xyz))
    while True:
        old=root.copy()
        np.minimum.at(root,ids.ravel(),np.repeat(root[ids].min(1),3))
        root=root[root]
        if np.array_equal(old,root):break
    for i,k in enumerate(np.unique(root)):
        tri=np.repeat(root[ids[:,0]]==k,3)
        pts=xyz[root==k]
        yield i,tri,pts
if __name__=='__main__':
    found=[]
    with open(D/'interior.bin','rb') as f:
        for j,(p,gi,cast,items) in enumerate(json.loads((D/'manifest.json').read_text())[1]):
            for m,count in items:
                a=np.fromfile(f,'<f4',count*14).reshape(-1,14)
                if m not in ('Walnut','Oak','Sapele') or p.endswith('/LeftWall/Shelves'):continue
                for i,tri,q in components(a):
                    size=np.ptp(q,0)
                    if min(size)<.004:continue
                    center=(q.min(0)+q.max(0))/2
                    b=a[tri,:3].reshape(-1,3,3)
                    vol=abs((np.cross(b[:,1]-b[:,0],b[:,2]-b[:,0])*(b[:,0]-center)).sum()/6)
                    ratio=float(vol/size.prod())
                    if .981<ratio<=1.0001 and (len(q) in (8,24,32,48,72,80,120,168)):
                        found.append([f'{j}_{m}_{i}',m,len(q),size.tolist(),center.tolist(),p])
    (Path(os.environ['TEMP'])/'blanks.json').write_text(json.dumps(found))

