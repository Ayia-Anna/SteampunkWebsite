"""Install fitted carcasses, runners and complete drawer assemblies, in metres."""
import json,numpy as np
from pathlib import Path
from wood_inventory import components
stock=json.loads(Path('../SteampunkArt/SourceArt/Blender/FittedStock.json').read_text())

def piece(key):
    q=np.reshape(stock[key],(-1,8))
    b=np.zeros((len(q),14),'<f4')
    b[:,:8]=q[:,[0,1,2,5,6,7,3,4]]
    b[:,8]=.94
    b[:,9:11]=-.5
    return b

def exclude(a,ids):
    return np.vstack([a[tri] for i,tri,q in components(a) if i not in ids])

def fit(j,m,a):
    if 12<=j<=23 and m=='Brass':
        knob=piece('IndexButton')
        knob[:,:3]+=[0,-.027,.019]
        return np.vstack((a[a[:,1]>0],knob))
    if j==45 and m=='Brass':
        knobs=[a[a[:,1]>1]]
        for x in (-.036,.036):
            knob=piece('BayButton')
            knob[:,:3]+=[x,.38,.21]
            knobs.append(knob)
        return np.vstack(knobs)
    if j==96 and m=='Iron':
        plate=piece('WallPlate')
        plate[:,1]+=.1
        return plate
    replace={11:(0,'Index'),45:(3,'Lower'),65:(3,'Desk'),90:(3,'Armoire')}
    if j in replace and m=='Walnut':
        i,key=replace[j]
        if j==65:
            a=np.vstack((exclude(a,[0,i]),piece(key)))
        else:
            a=np.vstack((exclude(a,[i]),piece(key)))
        if j==90:a=np.vstack((a,piece('Linen')))
    if 12<=j<=23 and m=='Sapele':
        box=piece('Specimen')
        box[:,7]+=j*.147
        a=np.vstack((a,box))
    if j==65 and m=='Sapele':
        a[:,0]+=.015
    if j==90 and m=='Sapele':
        # Side fields sit proud of the carcass. Keep their back faces on the cheeks.
        for i,tri,q in components(a):
            if np.ptp(q[:,1])<1.5:continue
            side=np.sign(q[:,0].mean())
            depth=side*a[tri,0]
            a[tri,0]=side*(.419+.011*(depth-depth.min())/np.ptp(depth))
            a[tri,3]*=np.ptp(depth)/.011
            a[tri,3:6]/=np.linalg.norm(a[tri,3:6],axis=1,keepdims=True)
    if j==72:
        if m=='Walnut':
            a=exclude(a,[0])
            a=np.vstack((a[a[:,0]<.37],piece('GripWood'),piece('KnobWood'),piece('Pencil'),piece('Pedestal')))
        if m=='Brass':
            a=np.vstack((a[a[:,1]>.72],piece('PullEnds'),piece('KnobFoot')))
            a[(a[:,1]>.72)&(a[:,1]<.74),1]+=.012
    if j in (99,100) and m=='Bronze':
        a=np.vstack((a,piece('Main'+str(j))))
    if j in (113,114) and m=='Bronze':
        a=np.vstack((a,piece('Bracket'+str(j))))
    if j in (91,93) and m=='Sapele':
        x,y,z=a[:,:3].T
        a[:,6:8]=a[:,6:8]*[.84,.73]+([.14,.22] if j==91 else [.52,.33])
        a[:,9]=(.25 if j==91 else .75)+x*1.19
        a[:,10]=.5+y*.635
    if j in (91,93) and m=='Brass':
        # Keep the original pull. Fit each hinge pair in the door pivot's frame.
        side=-1 if j==91 else 1
        hardware=piece('Straps')
        hardware=hardware[hardware[:,0]*side>0].copy()
        hardware[:,:3]-=[side*.194,1.185,.257]
        pull=[]
        for part in ('PullEnds','GripWood'):
            g=piece(part)
            g=g[g[:,2]<0].copy()
            g[:,:3]=(g[:,[1,2,0]]-[.6675,-.073,.386])*[.76,.76,.76]+[-side*.164,-.076,.0215]
            g[:,3:6]=g[:,[4,5,3]]
            pull.append(g)
        a=np.vstack((*pull,hardware))
    if j in (92,94) and m=='Walnut':
        a[:,6:8]+=[.1 if j==92 else .61,.29]
    if 97<=j<=114 and m in ('Copper','Bronze','Brass'):
        x,y,z=a[:,:3].T
        a[:,9]=(z+2.2)/5.5
        a[:,10]=.5+.15*x+.04*(y-2)
    return a

def package(stream,meta):
    # Original sole heights in mm. Keep the joints above the foot unchanged.
    soles={'Herbarium':.5,'SampleBox':.8,'Chair':1,'FernStand':1,
           'PedestalTable/Foot':.5,'PedestalTable/Foot2':.5,'PedestalTable/Foot3':.5,
           'ReadingChair/Joinery':1}
    for j,batch in enumerate(meta[1]):
        mm=next((v for k,v in soles.items() if batch[0].endswith('/'+k)),0)
        if not mm:continue
        y0=min(a[:,1].min() for a in stream[j].values())
        for a in stream[j].values():
            t=np.clip((a[:,1]-y0)/.008,0,1)
            a[:,1]-=mm*.001*(1-t)**2
            a[:,4]/=1+mm*.25*(1-t)
            a[:,3:6]/=np.maximum(np.linalg.norm(a[:,3:6],axis=1,keepdims=True),1e-8)
    # Keep the original pivots. Desk/Joinery owns all five drawers and every pull.
    body,drawers=stream[65],stream[72]
    top=piece('WritingTop')
    import rigid_finish
    rigid_finish.finish(top,'Walnut',65)
    body['WritingTop']=top
    drawers['Sapele']=np.vstack((drawers['Sapele'],body.pop('Sapele')))
    strip=drawers['Brass'][:,1]>.72
    body['Brass']=np.vstack((body['Brass'],drawers['Brass'][strip]))
    drawers['Brass']=drawers['Brass'][~strip]
    # Only the low cross rail returns to the fixed frame.
    for i,tri,q in components(drawers['Walnut']):
        if q[:,0].max()<-.27 and q[:,1].max()<.2 and np.ptp(q[:,2])>1:
            body['Walnut']=np.vstack((body['Walnut'],drawers['Walnut'][tri]))
            drawers['Walnut']=drawers['Walnut'][~tri]
            break
    for j,batch in enumerate(meta[1]):batch[3]=[[k,len(v)] for k,v in stream[j].items()]

