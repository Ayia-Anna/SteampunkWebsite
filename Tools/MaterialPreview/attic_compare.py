"""Compare C_Wide_20mm renders. Coordinates are on a 1440 x 810 guide."""
from pathlib import Path
import sys
import numpy as np
from PIL import Image, ImageDraw

# Stay inside surfaces. Avoid silhouettes changed by diffusion where possible.
zones = dict(
    rafters=(375,10,690,120), left_wall=(74,175,190,265),
    desk_papers=(329,239,460,407), window=(651,190,966,472),
    boiler=(200,537,290,674), desk_top=(397,476,542,514),
    drawer=(411,527,475,551), desk_void=(367,571,438,620),
    desk_floor=(365,689,474,748), stool=(473,566,519,594),
    shade=(531,685,587,777), sun=(674,700,731,798),
    tea_base=(730,526,885,603), cabinet=(1122,311,1193,432),
    coat=(1241,335,1349,459), pillow=(1010,569,1155,602),
    quilt=(990,620,1200,700), foot=(1051,741,1230,800))
# Use the second reference for surface colour only. Avoid unstable HSV in near-grey pixels.
walls=[[(150,65,226,129),(198,214,229,249),(1100,201,1121,279)],
       [(336,206,409,237),(359,304,384,347),(1290,201,1350,253)]]

def read(path,size):
    with Image.open(path) as im:
        return np.asarray(im.convert('RGB').resize(size, Image.Resampling.LANCZOS),dtype=float)

def roi(im,b):
    x,y,X,Y=b
    return im[y:Y,x:X]

def levels(im):
    return np.percentile(im @ [.2126,.7152,.0722],[10,50,90]).round().astype(int)

def contact(images, labels, target):
    # Context around the actual probes, in matched crops, no exposure correction.
    boxes=[(330,447,622,711),(625,460,917,724),(1105,245,1397,509),
           (291,190,583,454),(931,506,1223,770)]
    sheet=Image.new('RGB',(300*len(images),30+272*len(boxes)),(30,28,27))
    pen=ImageDraw.Draw(sheet)
    for col,(im,label) in enumerate(zip(images,labels)):
        x=300*col+4
        pen.text((x,7),label,fill='white')
        for row,b in enumerate(boxes):
            sheet.paste(Image.fromarray(roi(im,b).astype('uint8')),(x,30+272*row))
    sheet.save(target)

def pigment(im,bounds):
    rgb=np.concatenate([roi(im,b).reshape(-1,3) for b in bounds])
    return np.percentile(rgb[:,[0,2]]-rgb[:,1:2],[10,50,90],axis=0).round().astype(int).T

if __name__=='__main__':
    ref,wall,*renders=sys.argv[1:]
    images=[read(p,(1440,810)) for p in [ref,*renders]]
    print('Display luma P10 / median / P90',*[Path(p).stem[:15] for p in [ref,*renders]])
    # The diffusion reference moves the stool. Follow its seat rather than measuring the leg.
    render_boxes=dict(zones,stool=(516,564,578,580))
    for key,b in zones.items():
        print(key.ljust(12),levels(roi(images[0],b)),*(levels(roi(im,render_boxes[key])) for im in images[1:]))
    print('Wall R-G and B-G percentiles',pigment(read(wall,(1145,637)),walls[0]),*[pigment(i,walls[1]) for i in images[1:]])
    if renders:
        contact(images,['Reference 1',*[Path(p).stem for p in renders]],
                Path(renders[-1]).with_suffix('.compare.png'))
