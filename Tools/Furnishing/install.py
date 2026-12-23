"""Replace only surveyed rigid nodes; keep light nodes, soft props and scene instances."""
from pathlib import Path
import re,json
src=Path('../SteampunkArt/SourceArt/Furnishing')
root=Path('Arts/Scenes/L_MainRoom')
paths,groups=json.loads((src/'manifest.json').read_text())
pending=set(paths)
edits={}
for name,base in [('L_MainRoom',''),('ObservatoryClock','WhiteBox/Props/ObservatoryClock'),('ValveHousing','WhiteBox/Pipes/Distribution/ValveHousing')]:
    file=root/(name+'.tscn')
    s=file.read_bytes().decode()
    if 'id="Fit_' in s:raise RuntimeError('Already installed; refresh .res files directly for existing batches')
    blocks=re.split(r'(?=^\[(?:node |sub_resource |ext_resource |connection ))',s,flags=re.M)
    refs=[]
    out=[]
    filled=set()
    for b in blocks:
        match=re.match(r'\[node name="([^"]+)" type="MeshInstance3D" parent="([^"]+)"',b)
        if not match:out.append(b);continue
        n,par=match.groups()
        parent='/'.join(i for i in (base,par) if i not in ('','.'))
        path=parent+'/'+n
        if path not in pending:out.append(b);continue
        pending.remove(path)
        if parent in filled:continue
        filled.add(parent)
        for i,(p,gi,cast,parts) in enumerate(groups):
            if p!=parent:continue
            mesh=p[9:].replace('/','_')+f'_{gi}_{cast}.res'
            assert (root/'Models/Furnishing'/mesh).exists()
            refs.append(f'[ext_resource type="ArrayMesh" path="res://{root.as_posix()}/Models/Furnishing/{mesh}" id="Fit_{i}"]\n')
            layer='layers = 524288\n' if any(m=='Glass' for m,_ in parts) else ''
            out.append(f'[node name="Craft_{gi}_{cast}" type="MeshInstance3D" parent="{par}"]\n{layer}gi_mode = {gi}\ncast_shadow = {cast}\nmesh = ExtResource("Fit_{i}")\n\n')
    for _ in range(5):
        used=set(re.findall(r'(?:Ext|Sub)Resource\("([^"]+)"\)',''.join(out)))
        out=[b for b in out if not b.startswith(('[sub_resource ','[ext_resource ')) or re.search(r' id="([^"]+)"',b).group(1) in used]
    out.insert(1,''.join(refs)+'\n')
    edits[file]=''.join(out).rstrip()+'\n'
assert not pending,list(pending)[:4]
for file,s in edits.items():file.write_bytes(s.encode())
