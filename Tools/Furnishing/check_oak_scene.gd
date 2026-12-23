extends SceneTree
func _initialize():run.call_deferred()
func run():
 var room=load("res://Arts/Scenes/L_MainRoom/L_MainRoom.tscn").instantiate()
 root.add_child(room)
 var fails=0
 var count=0
 var report=[]
 for node in room.get_node("Finished").find_children("*","MeshInstance3D",true,false):
  if not node.mesh:continue
  for i in node.mesh.get_surface_count():
   var mat=node.get_active_material(i) as ShaderMaterial
   if not mat:continue
   var tex=mat.get_shader_parameter("main_tex") as Texture2D
   if not tex or tex.resource_path.get_file() not in ["SawnBase.png","ShellacBase.png","WritingTopBase.png","JoineryBase.png","WaxBase.png"]:continue
   var cols=node.mesh.surface_get_arrays(i)[Mesh.ARRAY_COLOR]
   var high=0.
   var low=1.
   if cols!=null:
    for c in cols:
     high=maxf(high,c.a)
     low=minf(low,c.a)
   var entry=[str(node.get_path()),mat.resource_path,low,high]
   report.append(entry)
   if high<.05 or low>.98 or (tex.resource_path.get_file()!="WritingTopBase.png" and mat.get_shader_parameter("detail_main_tex")==null):
    print("Missing ",entry)
    fails+=1
   count+=1
 print("Installed wood surfaces ",count," failed ",fails)
 var out=FileAccess.open("res://Docs/Previews/Attic/WoodCoverage.json",FileAccess.WRITE)
 out.store_string(JSON.stringify(report,"  "))
 quit(1 if fails or count==0 else 0)
