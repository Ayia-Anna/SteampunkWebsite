"""Run in hython from project root after joinery.py. One texel per point."""
import hou,numpy as np,os,json
from pathlib import Path
dst=Path('../SteampunkArt/SourceArt/Houdini').resolve()
source=Path(os.environ['TEMP'])/'joinery.json'
boards=[]
for path,m,v,tr,*_ in json.loads(source.read_text()):
    if m!='Floor':continue
    q=np.reshape(v,(-1,8))[:,:3]@np.reshape(tr[:9],(3,3))+tr[9:]
    boards.append([*q.min(0)[::2],*q.max(0)[::2]])
assert len(boards)==81
geo=hou.node('/obj').createNode('geo','AtticWear')
grid=geo.createNode('grid','Texel_centres')
grid.parm('rows').set(2048)
grid.parm('cols').set(2048)
def layer(name,code,x,y,src):
    node=geo.createNode('attribwrangle',name)
    node.setInput(0,src)
    node.setPosition(hou.Vector2(x,y))
    node.parm('snippet').set(code)
    return node
st=layer('Board_boundaries',"""
float b[]={BOARDS};
float x=(@ptnum%2048+.5)/2048.*4.8-2.4;
float z=(int(@ptnum/2048)+.5)/2048.*5.8-2.4;
@P=set(x,0,z);
f@edge=.3;
for(int i=0;i<len(b);i+=4){
 if(x<b[i]||x>b[i+2]||z<b[i+1]||z>b[i+3])continue;
 i@plank=i/4;
 f@edge=min(min(x-b[i],b[i+2]-x),min(z-b[i+1],b[i+3]-z));
 v@local=set(x-b[i],z-b[i+1],b[i+3]-b[i+1]);
 break;
}
""".replace('BOARDS',','.join('%.7f'%f for row in boards for f in row)),0,-1.3,grid)
oak=layer('End_checks_knots_and_traffic',"""
float seed=17.7+i@plank*9.71;
vector q=v@local;
float x=@P.x,z=@P.z;
float foot=exp(-pow(abs(x+.15-.15*sin(z*2.)),2.)*3.3)*exp(-z*z*.18);
float grain=noise(set(q.x*175,q.y*9,seed));
float bare=smooth(.42,.68,.58*noise(@P*9)+.42*grain);
float d=f@edge;
float edge=exp(-d*125.)*(.16+.84*bare);
float dx=q.x-.025-.09*rand(seed);
float dy=q.y-q.z*(.15+.7*rand(seed+1));
float knot=length(set(dx,dy*.45)) / (.007+.008*rand(seed+3));
float eye=(1-smooth(.28,1.13,knot))*(.65+.35*sin(knot*18))*float(rand(seed+4)>.58);
float split=abs(q.x-.12*rand(seed+6)-.004*noise(@P*52)-.002*noise(@P*123));
float check=(1-smooth(.0004,.0024,split))*(1-smooth(.004,.12*rand(seed+5)+.01,q.y));
float hit=smooth(.72,.82,noise(@P*set(89,1,48)))*smooth(.52,.65,noise(@P*6));
float pit=hit+eye+.74*check;
float polish=foot*(.34+.5*grain)+.16*rand(seed+22);
v@Cd=clamp(set(.9*pit+.31*exp(-d*290),polish,edge+.17*hit),0,1);
f@relief=clamp(.56-.4*pit-.24*edge+.11*(grain-.5)*foot,0,1);
""",0,-2.6,st)
wall=layer('Four_independent_lime_fields',"""
int a=@ptnum%2048;
int b=int(@ptnum/2048);
int face=a/1024+2*(b/1024);
float x=(a%1024+.5)/1024.*(face<2?5.8:5.)-(face<2?2.4:2.5);
float y=(b%1024+.5)/1024.*(face<2?3.3:4.6)-.3;
vector P=set(x,y,face*7.21+3);
float beam=face<2?min(abs(x-.48),abs(y-2.53)):min(abs(abs(x)-2.09),abs(y-3.89+.58*abs(x)));
float sill=abs(y-.945);
float seam=face<2?beam:min(beam,face==3?max(abs(abs(x)-.54),y-2.2):abs(length(set(abs(x)-.72,max(0.,y-2.386)))-.70));
float streak=noise(P*set(25,2,1));
float flake=smooth(.52,.69,.48*noise(P*19)+.32*noise(P*71)+.2*noise(P*242));
float border=exp(-seam*9)+exp(-sill*11);
float brush=exp(-pow(abs(x-1.5*sin(face+3.)),2)*2.1-abs(y-1.3)*1.4);
float patch=(.12*brush+.44*border)*(.47+streak);
float tide=exp(-max(0.,y-.94)*3.)*smooth(.48,.77,streak);
float dust=.37*exp(-seam*27)+patch*(.49+flake)+.16*tide;
dust+=.11*flake*brush+.065*brush*smooth(.35,.62,streak);
float chalk=flake*(.08*brush+.49*border);
v@Cd=clamp(set(dust,.06*brush,chalk),0,1);
f@relief=clamp(.5-.42*chalk+.12*patch,0,1);
""",4,-1.3,grid)
for node,name in [(oak,'Walk'),(wall,'Calcimine')]:
    g=node.geometry()
    if node.errors():raise RuntimeError(node.errors())
    def attr(k):return np.frombuffer(g.pointFloatAttribValuesAsString(k),dtype=np.float32).reshape(2048,2048,-1)
    rgba=np.concatenate([attr('Cd'),attr('relief')],2)
    print(name,rgba.mean((0,1)),flush=True)
    np.save(str(dst/(name+'.npy')),(rgba*255).astype('uint8'))
oak.setDisplayFlag(True)
hou.hipFile.save(str(dst/'AtticWear.hip'))
