extends SceneTree
const BASE="res://Arts/Scenes/L_MainRoom/"
const STUDY={128:"BleedValve",25: "MelissaDecanter", 26: "MelissaStopper", 27: "RosaDecanter", 28: "RosaStopper", 29: "GentianaDecanter", 30: "GentianaStopper", 44: "BotanicalSamples", 45: "CabinetWithEditions", 51: "DispensaryBay", 116: "Graduates", 117: "WritingSet", 122: "CrystalInk", 125: "RetortStand", 126: "SwanNeck", 127: "MossGarden", 130: "WardianDial"}
func _initialize():
 var tmp=OS.get_environment("TEMP")+"/"
 var optics_only=OS.get_cmdline_user_args().has("--optics-only")
 var f=FileAccess.open(tmp+("optics.bin" if optics_only else "botany.bin"),FileAccess.READ)
 var meshes={}
 while f.get_position()<f.get_length():
  var i=f.get_32()
  var n=f.get_32()
  var size=f.get_32()
  var mat=f.get_buffer(n).get_string_from_ascii()
  var has_profile=mat.ends_with("+uv2")
  mat=mat.trim_suffix("+uv2")
  if not meshes.has(i):meshes[i]=ArrayMesh.new()
  var st=SurfaceTool.new()
  st.begin(Mesh.PRIMITIVE_TRIANGLES)
  if i==122 and mat=="Optical":mat="InkCrystal"
  if i==122 and mat=="LabInner":mat="InkLining"
  st.set_material(load(BASE+"Materials/Furnishing/"+mat+".tres"))
  for j in size/(40 if has_profile else 32):
   var v=Vector3(f.get_float(),f.get_float(),f.get_float())
   st.set_normal(Vector3(f.get_float(),f.get_float(),f.get_float()).normalized())
   st.set_uv(Vector2(f.get_float(),f.get_float()))
   if has_profile:st.set_uv2(Vector2(f.get_float(),f.get_float()))
   st.add_vertex(v)
  st.index()
  st.generate_tangents()
  st.commit(meshes[i])
 var old_paths={117:"Props_DeskProps_0_1_Edition",45:"Furniture_Cabinet_1_1_Edition",51:"Furniture_Cabinet_Bay_1_1_Edition",127:"Props_DeskProps_WardianCase_0_1"}
 if optics_only:
  for i in meshes:
   if i==122:continue # Export the complete assembly without legacy rod or plug.
   var old=load(BASE+"Models/Furnishing/"+STUDY[i]+"Glass.res")
   # Preserve the exact packed vertex data of labels and hardware.
   var surfaces=meshes[i].get("_surfaces")
   var replaced=["Optical","BottleGreen","LabInner","Honey","Viridian","Wine","InkBlue","LabContact","InnerDew"]
   for surface in surfaces:
    replaced.append(surface.material.resource_path.get_file().get_basename())
   for surface in old.get("_surfaces"):
    var key=surface.material.resource_path.get_file().get_basename()
    if key not in replaced:
     surfaces.append(surface)
   var updated=ArrayMesh.new()
   updated.set("_surfaces",surfaces)
   meshes[i]=updated
  old_paths.clear()
 for i in old_paths:
  var old=load(BASE+"Models/Furnishing/"+old_paths[i]+".res")
  if not meshes.has(i):meshes[i]=ArrayMesh.new()
  var mesh=meshes[i]
  for k in old.get_surface_count():
   var mat=old.surface_get_material(k)
   var m=mat.resource_path.get_file().get_basename()
   if i==127 and m!="Copper":continue
   if i==45 and m=="Oak":continue
   if i==51 and m in ["Copper","Paper"]:continue
   var ar=old.surface_get_arrays(k)
   if i==117 and m=="Paper":
    # Move the upper loose sheet beneath the book, retaining both complete meshes.
    var vertices=ar[0]
    var first_upper=vertices.size()/2
    assert(first_upper==184)
    for j in range(first_upper,vertices.size()):
     vertices[j]+=Vector3(.045,0,-.34)
    ar[0]=vertices
   if i==117 and m in ["Copper","Walnut"] or i==45 and m=="Brass" or i==51 and m in ["Brass","Bronze","Indigo"]:
    var ids=PackedInt32Array()
    var ind=ar[Mesh.ARRAY_INDEX]
    for j in range(0,ind.size(),3):
     var v=ar[0][ind[j]]
     if i==117 and v.z>-.8:continue
     if i==45 and v.y>1.5:continue
     if i==51 and v.y>1.422 and v.z<.168:continue
     ids.append_array(ind.slice(j,j+3))
    if ids.is_empty():continue
    ar[Mesh.ARRAY_INDEX]=ids
   mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES,ar,[],{},old.surface_get_format(k))
   mesh.surface_set_material(mesh.get_surface_count()-1,mat)
 for i in meshes:
  var err=ResourceSaver.save(meshes[i],BASE+"Models/Furnishing/"+("WardianGarden.res" if i==127 else STUDY[i]+"Glass.res"),ResourceSaver.FLAG_COMPRESS)
  if err:push_error("Save error ",i)
 print("CHECK ",meshes.keys())
 quit()
