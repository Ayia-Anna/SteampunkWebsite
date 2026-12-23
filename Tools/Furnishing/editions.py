from PIL import Image,ImageDraw,ImageFont
from math import *
import numpy as np
from pathlib import Path
p=Path('Arts/Scenes/L_MainRoom/Textures/Furnishing')
colors=[(68,82,79),(108,59,45),(58,66,72),(114,73,57),(63,78,68),(77,45,41)]
rng=np.random.default_rng(905)
out=[]
for i,color in enumerate(colors):
 mask=Image.new('L',(1024,1408))
 d=ImageDraw.Draw(mask)
 def loop(x,y,r,n,angle=0,ratio=1):
  return [(x+r*(ratio if k%2 else 1)*cos(angle+2*pi*k/n),y+r*(ratio if k%2 else 1)*sin(angle+2*pi*k/n)) for k in range(n)]
 def ring(x,y,r,w=4):d.ellipse((x-r,y-r,x+r,y+r),outline=255,width=w)
 def line(a,w=4):d.line(a,fill=255,width=w)
 for a,w in [(54,6),(69,3)]:
  d.rounded_rectangle((a,40+a,792-a,1368-a),radius=8+i*4,outline=255,width=w)
 for x in [108,684]:
  for y in [150,1258]:
   d.polygon(loop(x,y,37,8,0,.3),fill=255)
   ring(x,y,24,3)
 for y in [196,232,578,1210,1250]:line([(827,y),(996,y)],9)
 d.rectangle((840,290,984,503),fill=100)
 for y in [970,1020]:line([(190,y),(602,y)],4)
 d.polygon(loop(396,995,17,4),fill=255)
 for x in [160,632]:ring(x,995,8)
 for r in [184,194]:ring(396,665,r)
 for k in range(40):
  t=pi*k/20
  line([(396+r*cos(t),665+r*sin(t)) for r in [163 if k%5==0 else 174,184]],3)
 if i in [0,3]:
  d.polygon(loop(396,665,151,16 if not i else 24,0,.32),outline=255,width=6)
  for x,y in loop(396,665,151,8 if not i else 12):line([(x,y),(396,665)],3)
  ring(396,665,72)
 elif i in [1,4]:
  for x,y in loop(396,665,71,6 if i==1 else 8):ring(x,y,76)
  ring(396,665,40)
 else:
  for t in [0,pi/3,2*pi/3]:
   line([(396+144*cos(u)*cos(t)-55*sin(u)*sin(t),665+144*cos(u)*sin(t)+55*sin(u)*cos(t)) for u in np.linspace(0,2*pi,121)],5)
  d.ellipse((370,639,422,691),fill=255)
 d.rectangle((229,285,563,385),fill=100)
 for y in [271,399]:line([(210,y),(582,y)])
 font=ImageFont.truetype('C:/Windows/Fonts/georgia.ttf',42)
 d.text((396,331),['STELLA','FLORA','ORBIS','AURORA','SILVA','LUMEN'][i],font=font,fill=35,anchor='mm')
 font=ImageFont.truetype('C:/Windows/Fonts/georgia.ttf',51)
 d.text((912,395),['I','II','III','IV','V','VI'][i],font=font,fill=35,anchor='mm')
 m=np.array(mask)
 rgb=np.full((*m.shape,3),color,dtype=float)
 rgb[m==100]=(179,151,116);rgb[m==255]=(209,165,98);rgb[m==35]=(62,42,32)
 noise=rng.normal(0,9,m.shape)
 for size in [18,80,242]:
  noise+=np.array(Image.fromarray(rng.normal(0,3,(size,size)).astype('f')).resize(mask.size,3))
 out.append((Image.fromarray(np.clip(rgb+noise[:,:,None],0,255).astype('uint8')),Image.fromarray(np.uint8(m==255)*255)))
for k,name in enumerate(['Editions','Tooling']):
 a=Image.new(out[0][k].mode,(1536,1408))
 for i,pair in enumerate(out):a.paste(pair[k].resize((512,704),1),(512*(i%3),704*(i//3)))
 a.save(p/(name+'.png'))
