"""Build the local review page after wood_catalog.gd and check_oak_scene.gd."""
from pathlib import Path
import json
root=Path('Docs/Previews/Attic')
data=[]
for kind,name in [('Catalog','WoodCoverage'),('Piece','WoodParts')]:
    for i,x in enumerate(json.loads((root/(name+'.json')).read_text())):
        label=x[0].split('Finished/')[-1]+' · '+Path(x[1]).stem if kind=='Catalog' else x.removeprefix('WhiteBox/')
        for side in (0,1):assert (root/f'{kind}{side}_{i//16}.png').is_file()
        data.append([kind,i,label])
html="""<!doctype html><html lang="zh-CN"><meta charset="utf-8">
<title>阁楼木作检查</title>
<style>
body{margin:3vw;background:#181716;color:#f7eedb;font:16px system-ui}header{display:flex;gap:10px;flex-wrap:wrap;position:sticky;top:0;background:#181716;padding:12px 0;z-index:2}select,input,button{font:inherit;background:#34302c;color:inherit;border:1px solid #75685a;padding:9px;border-radius:5px}
main{display:grid;grid-template-columns:repeat(auto-fill,minmax(275px,1fr));gap:16px}
article{overflow-wrap:anywhere;cursor:zoom-in}aside{aspect-ratio:1;background-size:400% 400%;background-repeat:no-repeat;margin-bottom:8px}
dialog{width:min(800px,80vh);background:#201e1b;color:inherit;cursor:zoom-out}dialog::backdrop{background:#000b}a{color:#ffc781;margin-right:16px}
</style><h1>阁楼木作检查</h1>
<p>分图按单件取景，比例各异。建筑分件与场景表面有重叠。点击图片放大，点击放大图返回。</p>
<nav>LINKS</nav>
<header><select id="kind"><option value="Catalog">场景表面</option><option value="Piece">建筑分件</option></select>
<input id="filter" type="search" placeholder="按编号或英文节点名查找"><button id="reverse">切换角度和光照</button><span id="total"></span></header>
<main></main><dialog></dialog>
<script>
const data=DATA, grid=document.querySelector('main'), dialog=document.querySelector('dialog'), mode=document.querySelector('#kind'), q=document.querySelector('#filter');
let side=0;
function draw(){
grid.replaceChildren();
for(const [kind,i,title] of data){
let label=String(i+1).padStart(3,'0')+' · '+title;
if(kind!==mode.value||!label.toLowerCase().includes(q.value.toLowerCase()))continue;
let card=document.createElement('article'),pic=document.createElement('aside');
pic.style.backgroundImage='url('+kind+side+'_'+Math.floor(i/16)+'.png)';
pic.style.backgroundPosition=(i%4*100/3)+'% '+(Math.floor(i/4)%4*100/3)+'%';
card.append(pic,label);grid.append(card);
card.onclick=()=>{dialog.replaceChildren(pic.cloneNode(),label);dialog.showModal()};
}
document.querySelector('#total').textContent=(side?'角度 B':'角度 A')+' · '+grid.childElementCount+' 项';
}
dialog.onclick=()=>dialog.close();q.oninput=mode.onchange=draw;document.querySelector('#reverse').onclick=()=>{side=1-side;draw()};draw();
</script></html>"""
links=''.join(f'<a href="Stock{k}.png">{v}</a>' for k,v in [('TableLight','桌面斜光'),('Endgrain','短边'),('Dial','表盘'),('ShaftSide','传动杆'),('Corner','桌角'),('PullSide','把手侧面'),('Work','书桌'),('Knob','前横档'),('GripPair','衣柜'),('Index','标本柜'),('ShelfEdge','层板'),('Rafter','木梁'),('Floor','地板'),('TeaWood','茶几'),('Window','窗框'),('EntryFace','门')])
(root/'WoodReview.html').write_text(html.replace('LINKS',links).replace('DATA',json.dumps(data)),encoding='utf8')
print(len(data))
