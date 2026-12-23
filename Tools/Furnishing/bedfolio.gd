extends SceneTree
const BASE="res://Arts/Scenes/L_MainRoom/"
func _initialize():
 var tmp=OS.get_environment("TEMP")+"/"
 var data=JSON.parse_string(FileAccess.get_file_as_string(tmp+"folios.json"))
 var f=FileAccess.open(tmp+"casework.bin",FileAccess.READ)
 var meshes={}
 while f.get_position()<f.get_length():
  var i=f.get_32()
  var n=f.get_32()
  var size=f.get_32()
  var mat=f.get_buffer(n).get_string_from_ascii()
  if not meshes.has(i):meshes[i]=ArrayMesh.new()
  var st=SurfaceTool.new()
  st.begin(Mesh.PRIMITIVE_TRIANGLES)
  st.set_material(load(BASE+"Materials/Furnishing/"+mat+".tres"))
  for j in size/32:
   var v=Vector3(f.get_float(),f.get_float(),f.get_float())
   st.set_normal(Vector3(f.get_float(),f.get_float(),f.get_float()).normalized())
   st.set_uv(Vector2(f.get_float(),f.get_float()))
   st.add_vertex(v)
  st.index()
  st.generate_tangents()
  st.commit(meshes[i])
 for i in meshes:
  var mesh=meshes[i]
  var path=data.values()[i][0]
  if i in [6,7,12,13,32]:
   var old=load(path)
   for k in old.get_surface_count():
    var mat=old.surface_get_material(k)
    var m=mat.resource_path.get_file().get_basename()
    if m in ["Deckle","Leather","Cordovan","Umber"] or (m=="Indigo" and i!=7) or (i==13 and m=="Bronze"):continue
    var ar=old.surface_get_arrays(k)
    if (i in [6,7] and m=="Bronze") or (i==7 and m=="Indigo") or (i==32 and m=="Walnut"):
     var ids=PackedInt32Array()
     var ind=ar[Mesh.ARRAY_INDEX]
     for j in range(0,ind.size(),3):
      var v=ar[0][ind[j]]
      if i==32 and v.y>.024:continue
      if m=="Indigo" and v.y<1.31:continue
      if m=="Bronze" and ((i==6 and abs(v.z-.072)<.003) or (i==7 and v.y<1.31 and (abs(v.z-.128)<.003 or abs(v.z-.113)<.003))):continue
      ids.append_array(ind.slice(j,j+3))
     ar[Mesh.ARRAY_INDEX]=ids
     print("CHECK ",i,m," removed ",(ind.size()-ids.size())/3)
    mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES,ar,[],{},old.surface_get_format(k))
    mesh.surface_set_material(mesh.get_surface_count()-1,mat)
  var err=ResourceSaver.save(mesh,path.replace(".res","_Bound.res" if i==11 else "_Edition.res"),ResourceSaver.FLAG_COMPRESS)
  assert(err==OK)
 print("CHECK ",meshes.size())
 quit()
