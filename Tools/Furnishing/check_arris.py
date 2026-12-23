"""Measure the actual exported wood, before Godot mesh indexing."""
from pathlib import Path
import numpy as np, json, os
root=Path(os.environ['TEMP'])
report=[]
def record(path,mat,w):
    w=np.asarray(w)
    report.append((path,mat,len(w),int((w>.055).sum()),round(float(w.mean()),5)))
for p,m,v,t,*rest in json.loads((root/'sopjoinery.json').read_text()):
    if m in ('Panel','Floor','Oak','Beam','Ceiling','Walnut'):
        assert len(rest)==2 and len(rest[1])*8==len(v),p
        record(p,m,rest[1])
        if '/Timber/ArchBrace' in p:
            points=np.reshape(v,(-1,8))[:,:3]@np.reshape(t[:9],(3,3))+t[9:]
            run=points[(points[:,1]>2.55)&(points[:,1]<2.75)]
            roll=np.unique(abs(run[:,2]-t[11]).round(6))
            print(p,'effective radius mm',round(np.ptp(roll)*1000,3))
            assert len(roll)>=6 and .0023<np.ptp(roll)<.0025,p
with (root/'sopinterior.bin').open('rb') as f:
    for p,_,_,items in json.loads((root/'sopmanifest.json').read_text())[1]:
        for m,n in items:
            a=np.fromfile(f,'<f4',n*14).reshape(-1,14)
            if m in ('Oak','Walnut','Sapele','WritingTop'):record(p,m,a[:,11])
for m in sorted(set(a[1] for a in report)):
    q=[x for x in report if x[1]==m]
    print(m,len(q),'empty',sum(x[3]==0 for x in q),'mean',round(np.mean([x[4] for x in q]),3))
print('empty', [p.split('/')[-1] for p,m,n,w,a in report if not w][:50])
(root/'arris.json').write_text(json.dumps(report,indent=2))
assert all(w for _,_,_,w,_ in report)

