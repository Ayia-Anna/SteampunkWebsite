"""Transfer native Houdini OBJ outputs to the two existing Godot importers. No shape generation."""
from pathlib import Path
import os,json,numpy as np,gzip,hashlib
import rigid_finish
import fit_assembly
root=Path('../SteampunkArt/SourceArt')
aged=json.loads((root/'Blender/AgedOak.json').read_text())
D=root/'Furnishing'
H=root/'Houdini'
tmp=Path(os.environ['TEMP'])
trim=json.loads((root/'Blender/MillworkUV.json').read_text())
parts=json.loads(Path(__file__).with_name('wood_parts.json').read_text(encoding='utf-8-sig'))
def read(name,scale,offset,grain=None):
    f=(H/(name+'.obj')).read_text().splitlines()
    v=np.array([l.split()[1:] for l in f if l.startswith('v ')],float)
    n=np.array([l.split()[1:] for l in f if l.startswith('vn ')],float)
    t=np.array([[x.split('//') for x in l.split()[1:]] for l in f if l.startswith('f ')],int)-1
    # OBJ is CCW. Store the exact SOP triangles and vertex normals in engine order.
    q=v[t[:,:,0]]
    a,b,c=q.transpose(1,0,2)
    g=np.cross(b-a,c-a)
    assert np.all(np.linalg.norm(g,axis=1)>1e-12),name
    assert np.allclose(np.linalg.norm(n,axis=1),1,atol=.001)
    if grain is None:grain=np.ptp(v,axis=0).argmax()
    proj=np.abs(g).argmax(1)
    uv=np.empty((*q.shape[:2],2))
    for i in range(3):
        axes=sorted([k for k in range(3) if k!=i],key=lambda k:k==grain)
        uv[proj==i]=q[proj==i][:,:,axes]/scale+offset
    return np.concatenate((q,uv,n[t[:,:,1]]),axis=2)[:,::-1].reshape(-1,8).astype('<f4')
def architecture():
    entries=json.loads(gzip.decompress((root/'Blender/StockInput.json.gz').read_bytes()))
    for i,(p,m,v,t) in enumerate(entries):
        if p not in parts:continue
        scale={'Beam':1.85,'Floor':1.95}.get(m,1.42)
        old=np.reshape(v,(-1,8))
        a=read(parts[p],scale,old[0,3:5]%1,1 if m=='Panel' else None)
        assert np.max(abs(np.vstack([a[:,:3].min(0),a[:,:3].max(0)])-np.vstack([old[:,:3].min(0),old[:,:3].max(0)])))<.00001,p
        entries[i][2]=a.ravel().tolist()
    windows=json.loads((root/'Blender/WindowShop.json').read_text())
    active=[]
    for p,m,v,t in entries:
        # New inset panels replace the applied side-wall trim, not the door-wall stiles.
        if '/Joinery/Stile' in p and abs(t[9])>2:continue
        if '/Joinery/Moulding' in p and t[10]<1:continue
        key='/'.join(p.split('/')[3:])
        if '/Roof/Roof_' in p:
            v=np.vstack([windows['Sky'],windows['Lining']]).ravel().tolist()
        if '/Wainscot/' in p and '_Side' in p:
            sign=-1 if p.endswith('2') else 1
            if 'Panel_Side' in p:
                a=np.vstack([windows['Pan'],windows['Skirt']])
                a[:,1]-=.46
                a[:,2]-=.0125
            else:
                a=np.array(windows['Cap'])
                a[:,1]-=.92
                a[:,2]-=.025
            for i in (0,5):
                a[:,[i,i+2]]=a[:,[i+2,i]]*[sign,-sign]
            v=a.ravel().tolist()
        if ('/Windows/Window_' in p and m=='Walnut') or '/Entry/DoorHinge/' in p:
            if key=='Fanlight/Arc' or key.startswith('Fanlight/Ray'):continue
            if key in ('ArchFrame','Fanlight/Intrados'):
                # Seat the arch's terminal ring on the header crown, leaving the arc intact.
                arc=np.reshape(v,(-1,8)).copy()
                crown=max(row[1] for row in windows['Fanlight/CrossRail'])
                if key=='ArchFrame':crown+=.046
                arc[arc[:,1]<arc[:,1].min()+1e-5,1]=crown-t[10]
                v=arc.ravel().tolist()
            if key in windows:
                v=np.array(windows[key])
                if key in ('Jamb_L','Jamb_R'):
                    # L_MainRoom raises Fanlight by 46 mm relative to the window.
                    # Stretch only the straight stock, retaining both end bevels.
                    v[v[:,1]>2.0,1]+=.046
                mat=np.reshape(t[:9],(3,3))
                v[:,:3]=(v[:,:3]-t[9:])@np.linalg.inv(mat)
                v[:,5:]=v[:,5:]@mat.T
                v=v.ravel().tolist()
        item=p.split('/')[-1]
        if item=='TrussIron':
            # The carved post shoulder replaces the bottom iron binding.
            iron=np.reshape(v,(-1,3,8))
            height=iron[:,:,:3]@np.reshape(t[:9],(3,3))[:,1]+t[10]
            assert not np.any((height.min(1)<2.1)&(height.max(1)>2.1))
            v=iron[height.min(1)>2.1].ravel().tolist()
        if item in aged and item not in ('Hide','Shelf'):v=aged[item]
        if item.startswith('ArchBrace') and item in aged:
            world=np.reshape(v,(-1,8)).copy()
            basis=np.reshape(t[:9],(3,3))
            world[:,:3]=(world[:,:3]-t[9:])@np.linalg.inv(basis)
            world[:,5:]=world[:,5:]@basis.T
            world[:,5:]/=np.linalg.norm(world[:,5:],axis=1,keepdims=True)
            v=world.ravel().tolist()
        entry=[p,m,v,t]
        if '/Windows/Window_' in p and m=='Walnut' and key in trim:
            assert len(trim[key])*8==len(v),p
            entry.append(np.ravel(trim[key]).tolist())
        if m in ('Walnut','Panel','Floor','Oak','Beam','Ceiling'):
            if len(entry)==4:entry.append([])
            xyz=np.reshape(v,(-1,8))[:,:3]@np.reshape(t[:9],(3,3))
            entry.append(rigid_finish.arris(xyz).tolist())
        active.append(entry)
    entries=active
    (tmp/'sopjoinery.json').write_text(json.dumps(entries,separators=(',',':')))
def fitted(q,src,side=False,centered=False,profile=None):
    q=np.array(q)
    if side:
        for k in (0,5):q[:,[k,k+2]]=q[:,[k+2,k]]*[1,-1]
    target=(src[:,:3].max(0)+src[:,:3].min(0))*.5
    if not centered:target[0 if side else 2]=src[:,0 if side else 2].max()
    q[:,:3]+=target
    b=np.zeros((len(q),14),'<f4')
    b[:,:8]=q[:,[0,1,2,5,6,7,3,4]]
    b[:,8]=src[0,8]
    if profile in trim:b[:,12:14]=trim[profile]
    b[:,9:11]=-.5
    if src[:,9].min()>=0:
        for k in (9,10):
            axis=np.argmax([abs(np.dot(src[:,i]-src[:,i].mean(),src[:,k]-src[:,k].mean())) for i in range(3)])
            scale,bias=np.polyfit(src[:,axis],src[:,k],1)
            b[:,k]=np.clip(b[:,axis]*scale+bias,src[:,k].min(),src[:,k].max())
    return b
def transfer(j,name,a,turned):
    inset={'45_Sapele_2':'Cabinet door','45_Sapele_3':'Cabinet door',
           '72_Sapele_1':'Desk pull','72_Sapele_2':'Desk pull',
           '90_Sapele_3':'Linen front','90_Sapele_2':'Wardrobe end','90_Sapele_4':'Wardrobe end'}
    for i in range(3):inset[f'65_Sapele_{i}']='Desk bank'
    remove={'51_Walnut_9','51_Walnut_14','90_Walnut_9','72_Walnut_6','72_Walnut_7','65_Walnut_6','65_Walnut_7','65_Walnut_8'}

    from wood_inventory import components
    prefix=f'{j}_{name}_'
    wanted={k for k in parts if k.startswith(prefix)}
    if not wanted and not any(k.startswith(prefix) for k in remove|set(inset)):return a
    new=[]
    for i,tri,pts in components(a):
        key=prefix+str(i)
        src=a[tri]
        if key in remove:continue
        if key in inset:
            new.append(fitted(turned[inset[key]],src,j in (65,72) or inset[key]=='Wardrobe end',inset[key]=='Wardrobe end',inset[key]))
            wanted.discard(key)
            continue
        if key not in parts:
            new.append(src)
            continue
        wanted.remove(key)
        if parts[key] is None:continue
        q=read(parts[key],1.14,src[0,6:8]%1)
        b=np.zeros((len(q),14),'<f4')
        b[:,:8]=q[:,[0,1,2,5,6,7,3,4]]
        # Only transfer attributes from the corresponding stock, never from its neighbours.
        assert np.max(abs(pts.min(0)-q[:,:3].min(0)))<(.072 if key=="90_Walnut_6" else .065),key
        b[:,8]=src[0,8]
        b[:,9:11]=-.5
        if src[:,9].min()>=0:
            axes=np.argsort(np.ptp(q[:,:3],0))[-2:]
            for k in [9,10]:
                c=np.array([np.abs(np.dot(src[:,axis]-src[:,axis].mean(),src[:,k]-src[:,k].mean())) for axis in axes])
                axis=axes[c.argmax()]
                slope,base=np.polyfit(src[:,axis],src[:,k],1)
                b[:,k]=np.clip(q[:,axis]*slope+base,src[:,k].min(),src[:,k].max())
        new.append(b)
    assert not wanted,wanted
    return np.vstack(new) if new else None
def furnishing():
    turned=json.loads((root/"Blender/WindowShop.json").read_text())
    # Old components are addressed by source batch and connected shell index.
    # Stop rather than replacing an unrelated part if the template was regenerated.
    with open(D/'interior.bin','rb') as original:
        if hashlib.file_digest(original,'sha256').hexdigest()!='2914f069031b1d4ae8d026f7f61e5b394319d6dc35068138fc2c608425ef4be2':
            raise ValueError("Furniture template changed. Recheck part IDs before rebuilding.")
    meta=json.loads((D/'manifest.json').read_text())
    with open(D/'interior.bin','rb') as src,open(tmp/'sopinterior.bin','wb') as dst:
        stream=[]
        for j,batch in enumerate(meta[1]):
            stream.append({})
            for name,count in batch[3]:
                a=np.fromfile(src,'<f4',count*14).reshape(-1,14)
                if batch[0]=='WhiteBox/Entry/TravelCase' and name=='Leather':
                    a=rigid_finish.hide(np.reshape(aged['Hide'],(-1,8)))
                elif batch[0].endswith('/LeftWall/Shelves'):
                    if name=='Sapele':continue
                    if name=='Walnut':
                        q=np.reshape(aged['Shelf'],(-1,8))
                        a=np.zeros((len(q),14),'<f4')
                        a[:,:8]=q[:,[0,1,2,5,6,7,3,4]]
                        a[:,8]=.93
                        rigid_finish.shelf(a)
                elif batch[0].endswith('/TeaCorner/PedestalTable') and name in ('Sapele','Brass','Walnut'):
                    q=np.array(turned[dict(Sapele='TableTop',Brass='TableBand',Walnut='TableApron')[name]])
                    b=np.zeros((len(q),14),'<f4')
                    b[:,:8]=q[:,[0,1,2,5,6,7,3,4]]
                    b[:,8]=a[0,8]
                    if name!='Brass':b[:,12:14]=trim['TableTop' if name=='Sapele' else 'TableApron']
                    b[:,9:11]=-.5
                    a=np.vstack((b,a[a[:,1]<.68])) if name=='Sapele' else b
                elif '/Herbarium/Drawer' in batch[0] and name in ('Sapele','Walnut'):
                    if name=='Walnut':continue
                    a=fitted(turned['Index drawer'],a,profile='Index drawer')
                    mask=a[:,12]<-4
                    a[mask,12]-=(j*.381966)%1
                elif batch[0].endswith(('/Wardrobe/Door','/Wardrobe/Door2')) and name=='Sapele':
                    a=fitted(turned['Wardrobe door'],a,centered=True)
                else:a=transfer(j,name,a,turned)
                if a is None:continue
                a=fit_assembly.fit(j,name,a)
                rigid_finish.finish(a,name,j)
                stream[j][name]=a
        fit_assembly.package(stream,meta)
        for batch in stream:
            for surface in batch.values():surface.tofile(dst)
    (tmp/'sopmanifest.json').write_text(json.dumps(meta))
if __name__=='__main__':
    architecture()
    furnishing()
