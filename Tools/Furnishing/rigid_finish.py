"""Transfer end-grain, convex wear and sheltered concavity from assembled rigid stock."""
import numpy as np

def arris(vertices):
    """Dihedral angles on clockwise triangles, welding UV and split-normal seams."""
    t=np.array(vertices,dtype=np.float64).reshape(-1,3,3)
    _,ix=np.unique(np.rint(t.reshape(-1,3)*1e6).astype('i4'),axis=0,return_inverse=True)
    i=ix.reshape(-1,3)
    j=np.roll(i,-1,1)
    keys=(np.minimum(i,j)*(i.max()+1)+np.maximum(i,j)).ravel()
    order=keys.argsort()
    k=keys[order]
    pairs=np.where(k[1:]==k[:-1])[0]
    l,r=order[pairs],order[pairs+1]
    d=np.roll(t,-1,1)-t
    length=np.linalg.norm(d,axis=2)
    face=np.cross(d[:,1],d[:,0])
    area=np.linalg.norm(face,axis=1)
    face/=np.maximum(area[:,None],1e-14)
    axes=d.reshape(-1,3)[l]/np.maximum(length.ravel()[l,None],1e-10)
    bend=-np.sum(np.cross(face[l//3],face[r//3])*axes,axis=1)
    turns=np.zeros_like(keys,dtype=float)
    turns[l]=turns[r]=bend
    turns=turns.reshape(-1,3)
    # Flat stock has sharp edges too. Restrict transfer to narrow curved strips
    # and their corner patches, never interpolate from a corner across a panel.
    height=area[:,None]/np.maximum(length,1e-9)
    weight=np.clip((.0058-height)/.0036,0,1)
    field=(np.clip(turns*3.8,0,1)*weight).max(1)
    return np.repeat(field,3)

def hide(q):
    a=np.zeros((len(q),14),'<f4')
    a[:,:8]=q[:,[0,1,2,5,6,7,3,4]]
    x,y,z=a[:,:3].T
    a[:,8]=np.where(y>.18,.972,.91)
    a[:,9]=(x+.38)*2000/2048
    a[:,10]=(y+.008)*2000/2048
    # Handling above and beside the handle, buffed toe and rolled top.
    ends=np.exp(-((abs(x)-.339)/.036)**2)
    rubbed=np.exp(-((abs(x)-.112)/.042)**2-((y-.127)/.041)**2)*(z>.207)
    a[:,12]=1+.36*ends+.48*rubbed+.22*((y>.245)|(y<.032))
    a[:,13]=.43*((abs(y-.041)<.001)|(abs(y-.189)<.003))
    return a

def shelf(a):
    x,y,z=a[:,:3].T
    # Use triangle ownership at the underside, where the supports meet the board.
    level=(y>1.56).astype(int)
    dy=1.435+level*.416-y
    support=np.repeat(dy.reshape(-1,3).mean(1)>.028001,3)
    slot=level*2+(z>0)
    a[:,9]=np.where(support,512*slot+20+x*2000,840+z*2000)/2048
    a[:,10]=np.where(support,1676+(.203-dy)*2000,612+524*level+x*2000/1.10)/2048

def finish(a,name,j):
    wood=name in ('Walnut','Sapele','Oak')
    hide=name in ('Leather','Cordovan')
    if not (wood or hide or name in ('Copper','BoilerShell','Brass','Bronze','Iron','Stone','Clay','Ivory')):return
    # Signed distances to incident triangle planes, normalized for edge length.
    # Split normals at UV seams must still share the wear field.
    p=a[:,:3]
    packed=np.ascontiguousarray(np.rint(p*1e6).astype('i4')).view('V12')
    v,idx=np.unique(packed,return_inverse=True)
    idx=idx.ravel()
    n=len(v)
    t=p.reshape(-1,3,3)
    d=np.roll(t,-1,axis=1)-t
    d/=np.maximum(1e-9,np.linalg.norm(d,axis=2,keepdims=True))
    face=np.cross(d[:,1],d[:,0])
    face/=np.maximum(1e-9,np.linalg.norm(face,axis=1,keepdims=True))
    def gather(q):
        return np.stack([np.bincount(idx,weights=k,minlength=n) for k in q.reshape(-1,3).T],axis=1)
    norm=gather(np.repeat(face,3,axis=0))
    norm/=np.maximum(1e-9,np.linalg.norm(norm,axis=1,keepdims=True))
    bend=np.sum(norm*(gather(np.roll(d,1,axis=1)-d)),axis=1)/np.bincount(idx)
    convex=np.clip(bend[idx]*2.35,0,1)
    hollow=np.clip(-bend[idx]*2.1,0,1)
    if wood:
        # Do not interpolate a bright chamfer across a large planar triangle.
        edges=np.roll(t,-1,axis=1)-t
        width=np.linalg.norm(np.cross(edges[:,0],edges[:,1]),axis=1)/np.maximum(1e-9,np.linalg.norm(edges,axis=2).max(1))
        narrow=np.repeat(np.clip((.005-width)/.003,0,1),3)
        convex*=narrow
        a[:,11]=np.maximum(.49*arris(p),.29*convex)
        # One finish per connected piece. Keep mirrored hardware and fitted UV strips intact.
        ids=idx.reshape(-1,3)
        parent=np.arange(n)
        while True:
            before=parent.copy()
            np.minimum.at(parent,idx,np.repeat(parent[ids].min(1),3))
            parent=parent[parent]
            if np.array_equal(before,parent):break
        _,key=np.unique(parent[idx],return_inverse=True)
        key=key.ravel()
        random=np.random.default_rng(4051+j*31+len(name))
        tone=random.uniform(.89,1.045,key.max()+1)
        lustre=random.uniform(.005,.19,key.max()+1)
        a[:,8]*=tone[key]
        clear=a[:,12]>=0
        a[clear,12]=np.maximum(1,a[clear,12])+lustre[key[clear]]
    x,y,z=p.T
    local=np.clip(.43+.31*np.sin(x*29+y*16-z*24+j)+.28*np.cos(83*z+44*x+52*y-j*.2),0,1)
    # Avoid milling UVs and preserve any stronger sculpt masks.
    free=(a[:,12]>=0)&(a[:,13]>=0)
    a[free,12]=np.maximum(a[free,12],1+convex[free]*local[free]*(.6 if wood else .38))
    a[free,13]=np.maximum(a[free,13],hollow[free]*(.69-.34*local[free]))
    a[:,8]*=1.-.086*hollow+(.036 if wood or hide else .018)*(local-.5)

