"""UV-specific shellac, crossbanded ends, and vitreous enamel on the aperture dial."""
from pathlib import Path
import numpy as np
from PIL import Image,ImageDraw,ImageFont
import finishing as f
dest=f.dest
root=f.root/'Materials/Furnishing'
def material(name,tint,ns,rs,metal=1.):
    (root/(name+'.tres')).write_text(f"""[gd_resource type="ShaderMaterial" format=3]
[ext_resource type="Shader" path="res://Arts/Shaders/Scene/scene.gdshader" id="1"]
[ext_resource type="Texture2D" path="res://{dest.as_posix()}/{name}Base.png" id="2"]
[ext_resource type="Texture2D" path="res://{dest.as_posix()}/{name}Surface.png" id="3"]

[resource]
shader = ExtResource("1")
shader_parameter/main_tex = ExtResource("2")
shader_parameter/material_tex = ExtResource("3")
shader_parameter/color = Color({tint}, 1)
shader_parameter/vertex_tint = 0.0
shader_parameter/normal_intensity = {ns}
shader_parameter/roughness_intensity = {rs}
shader_parameter/metallic_intensity = {metal}
""")
def save_table(suffix, pixels):
    # Supersample the hairline inlay and scratches at 0.5 mm, ship 1 mm/texel.
    # Surface alpha is metalness. Filter independently to avoid premultiplying RG.
    samples=np.clip(pixels,0,255).astype(np.float32)/255
    if suffix=='Base':
        samples=np.where(samples<=.04045,samples/12.92,((samples+.055)/1.055)**2.4)
    out=samples.reshape(2048,2,1024,2,-1).mean(axis=(1,3))
    if suffix=='Base':
        out=np.where(out<=.0031308,12.92*out,1.055*out**(1/2.4)-.055)
    f.save('WritingTop'+suffix,np.rint(out*255))

def table():
    f.n=2048
    f.rng=np.random.default_rng(1547)
    X,Z=np.meshgrid((np.arange(2048,dtype='f')-1023.5)*.5,(np.arange(4096,dtype='f')-2047.5)*.5)
    def field(w,h):
        return np.asarray(Image.fromarray(f.rng.normal(size=(h,w)).astype('f')).resize((2048,4096),Image.Resampling.BICUBIC))
    # Quartered strips on the long rails, the short ends turn through 90 degrees.
    x=411.5-abs(X);z=935-abs(Z)
    dist=np.minimum(x,z)
    end=(z<47)&(z<x)
    across=np.where(end,Z,X)
    along=np.where(end,X,Z)
    wear=field(12,24);mottle=field(70,135);fine=field(850,1700)
    def scan(key,scale):
        raw=f.read(key,'Base')
        u=across+2.7*np.sin(along*.012+across*.006)+6*np.sin(along*.004)
        u+=np.where(end,107,np.where(X<-144,46,np.where(X>138,-118,0)))
        return raw[((along+1040)*scale).astype(int)%2048,((u+1100)*scale).astype(int)%2048]
    grain=.83*(scan('Wood039',1.03)-167)+.35*(scan('Wood009',1.82)-168)
    grain-=grain.mean()
    # Polished writing lane, quiet ground beneath the bell and back edge.
    lane=np.exp(-((X-263)/173)**2-((Z+19)/407)**2)
    polished=f.clamp(.27+.17*wear+.45*lane+.08*mottle)
    rubbed=np.exp(-abs(dist-2)/2.4)*f.clamp(.6+.26*wear+.2*fine)
    join=np.minimum(abs(dist-47),np.where(dist>47,np.minimum(abs(X-138),abs(X+144)),999))
    seam=f.clamp((1.07-join)*1.5)
    # Fine brass stringing runs along the crossband, following the corner radius.
    d=16-np.hypot(np.maximum(16-x,0),np.maximum(16-z,0))
    line=f.clamp((1.27-abs(d-12.2))*2.3)
    flecks=f.clamp((field(211,470)+.35*fine-1.42)*1.7)*f.clamp(.48*wear+.24)
    etch=Image.new('L',(2048,4096))
    pen=ImageDraw.Draw(etch)
    for _ in range(590):
        i,j=f.rng.uniform([230,271],[1810,3825])
        length=f.rng.exponential(44)+5
        a=f.rng.normal(0,.44) if f.rng.random()<.8 else f.rng.uniform(0,3.14)
        pen.line((i,j,i+np.sin(a)*length,j+np.cos(a)*length),int(f.rng.integers(78,230)),int(f.rng.choice([1,1,2])))
    scratch=np.asarray(etch,dtype='f')/255*f.clamp(.64+.19*mottle+.16*fine)
    pore=f.clamp((-grain-15)/31)
    # Contact abrasion: the leading rail and writing patch lose shellac first.
    stress=f.clamp(.29+.52*lane+.37*(X>350)+.22*wear)
    chips=f.clamp((field(410,176)+.57*fine+.37*mottle-1.19)*1.9)*stress
    curl=f.clamp(.48+.48*field(12,33))*np.sin(.105*across+1.1*np.sin(along*.016)+3*field(10,12))
    c=150+1.22*grain+8*wear+4*mottle+5*polished+10*lane-7*(dist<47)+rubbed*66-76*seam+51*flecks+85*scratch+47*chips+7*curl
    c+=np.where(dist>47,np.where(X>138,4,np.where(X<-144,-6,0)),0)
    rgb=np.stack([c+4+rubbed*6,c+rubbed*14,c-3+rubbed*18],2)
    rgb+=line[:,:,None]*(np.array([242,237,193])-rgb)
    h=-19*chips+grain*.52+fine*.7-26*seam-18*scratch-13*flecks-6*pore+4*line
    rough=150-67*polished+36*chips+13*mottle+7*fine+43*flecks+32*scratch+13*pore-22*line
    save_table('Base',rgb)
    save_table('Surface',np.stack([128-np.gradient(h,axis=1),128+np.gradient(h,axis=0),np.clip(rough,70,196),line*230],2))
    material('WritingTop','0.48, 0.298, 0.232',.62,1.)
def dial():
    f.n=1024
    f.rng=np.random.default_rng(28)
    y,x=np.mgrid[-512:512,-512:512]
    r=np.hypot(y,x)
    a=np.arctan2(y,x)
    fine=f.noise(832,832);wash=f.noise(18,19)
    cut=(np.cos(a*140+.031*r)*.5+.5)*(r<251)
    c=1+.025*wash+.022*fine-.22*np.exp(-abs(r-485)/39)+.09*cut
    rgb=c[:,:,None]*np.array([49,70,71])
    mask=Image.new('L',(1024,1024))
    ink=ImageDraw.Draw(mask)
    for radius,width in [(479,4),(467,2),(367,2),(260,4),(250,2),(100,2)]:
        ink.ellipse((512-radius,512-radius,512+radius,512+radius),outline=230,width=width)
    font=ImageFont.truetype('C:/Windows/Fonts/times.ttf', 60)
    for k in range(11):
        phi=np.pi*(.75+k*.15)
        ink.text((512+311*np.cos(phi),512+311*np.sin(phi)),str(k*10),font=font,anchor='mm',fill=255)
    for i in range(81):
        phi=np.pi*(.75+1.5*i/80)
        tip=388 if i%8==0 else 410 if i%4==0 else 437
        ink.line([(512+d*np.cos(phi),512+d*np.sin(phi)) for d in [tip,460]],fill=250,width=10 if i%8==0 else 6 if i%4==0 else 3)
    ink.text((512,671),'%',font=font,anchor='mm',fill=230)
    for i in range(5):
        ink.polygon([(512,795+i*22),(461-i*6,804+i*22),(512,805+i*22),(563+i*6,804+i*22)],fill=210)
    ink=np.asarray(mask,dtype='f')/255
    f.save('ApertureBase',rgb+(np.array([235,216,172])-rgb)*ink[:,:,None])
    h=5*cut+fine+ink*12
    f.save('ApertureSurface',np.stack([128-np.gradient(h,axis=1),128+np.gradient(h,axis=0),96+fine*4+wash*4+ink*16,ink*48],2))
    material('Aperture','1, 1, 1',.46,1.)
if __name__=='__main__':
    dial()
    table()
