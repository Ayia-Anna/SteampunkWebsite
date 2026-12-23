extends SceneTree
func _initialize():run.call_deferred()
func run():
 var room=load("res://Arts/Scenes/L_MainRoom/L_MainRoom.tscn").instantiate()
 root.add_child(room)
 await process_frame
 var list=[]
 for node in room.get_node("Finished").find_children("*","MeshInstance3D",true,false):
  if not node.mesh:continue
  for i in node.mesh.get_surface_count():
   var mat=node.get_active_material(i) as ShaderMaterial
   if not mat:continue
   var tex=mat.get_shader_parameter("main_tex") as Texture2D
   if not tex or tex.resource_path.get_file() not in ["SawnBase.png","ShellacBase.png","WritingTopBase.png","JoineryBase.png","WaxBase.png"]:continue
   list.append([node,i,mat])
 var unpack="--pieces" in OS.get_cmdline_user_args()
 var holders=[]
 var inventory=[]
 if unpack:
  var exports=JSON.parse_string(FileAccess.get_file_as_string(OS.get_environment("TEMP")+"/sopjoinery.json"))
  var sources={}
  for s in list:sources[s[0].mesh.resource_path.get_file()]=s
  var starts={}
  list=[]
  for line in exports:
   if line.size()<6:continue
   var path=line[0]
   var key=path.get_base_dir().trim_prefix("WhiteBox/").replace("/","_")+"_"+line[1]+".res"
   if not sources.has(key):
    print("Unavailable ",key)
    continue
   var src=sources[key]
   var mesh=src[0].mesh
   var a=mesh.surface_get_arrays(src[1])
   var first=starts.get(key,0)
   var last=first+line[2].size()/8
   starts[key]=last
   a[Mesh.ARRAY_INDEX]=a[Mesh.ARRAY_INDEX].slice(first,last)
   var blank=MeshInstance3D.new()
   var sub=ArrayMesh.new()
   sub.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES,a,[],{},mesh.surface_get_format(src[1]))
   blank.mesh=sub
   holders.append(blank)
   list.append([blank,0,src[2]])
   inventory.append(path)
  var mapping=FileAccess.open("res://Docs/Previews/Attic/WoodParts.json",FileAccess.WRITE)
  mapping.store_string(JSON.stringify(inventory,"  "))
  print("Parts ",list.size())
 root.remove_child(room)
 var cam=Camera3D.new()
 root.add_child(cam)
 cam.projection=Camera3D.PROJECTION_ORTHOGONAL
 cam.size=4.
 cam.attributes=CameraAttributesPractical.new()
 cam.attributes.exposure_multiplier=.000225
 cam.position=Vector3(0,0,9)
 cam.environment=Environment.new()
 cam.environment.background_mode=Environment.BG_COLOR
 cam.environment.background_color=Color(.39,.39,.39)
 cam.environment.ambient_light_source=Environment.AMBIENT_SOURCE_COLOR
 cam.environment.ambient_light_color=Color.WHITE
 cam.environment.ambient_light_energy=.6
 cam.environment.background_intensity=19000.
 var light=DirectionalLight3D.new()
 root.add_child(light)
 light.light_energy=1.85
 var fill=DirectionalLight3D.new()
 root.add_child(fill)
 fill.rotation_degrees=Vector3(21,27,0)
 fill.light_intensity_lux=9200.
 var labels=CanvasLayer.new()
 root.add_child(labels)
 light.light_intensity_lux=24000.
 var group=Node3D.new()
 root.add_child(group)
 for side in 2:
  light.rotation_degrees=Vector3(-32,-46 if not side else 66,0)
  for k in list.size():
   var tag=Label.new()
   labels.add_child(tag)
   tag.text="%03d"%(k+1)
   tag.position=Vector2(k%4,(k%16)/4)*Vector2(root.size)/4.+Vector2(5,5)
   var src=list[k][0]
   var id=list[k][1]
   var inst=MeshInstance3D.new()
   inst.mesh=src.mesh
   for s in inst.mesh.get_surface_count():
    inst.set_surface_override_material(s,list[k][2] if s==id else hidden)
   group.add_child(inst)
   var ar=inst.mesh.surface_get_arrays(id)
   var a=ar[Mesh.ARRAY_VERTEX]
   if unpack:
    var subset=PackedVector3Array()
    for j in ar[Mesh.ARRAY_INDEX]:subset.append(a[j])
    a=subset
   var box=AABB(a[0],Vector3.ZERO)
   for v in a:box=box.expand(v)
   var axis=box.size.min_axis_index()
   if not unpack and str(src.name).contains("Craft") and k in [30,31,32,33,34]:axis=0
   var rot=Basis(Vector3.RIGHT,[.29,.98,.3][axis])*Basis(Vector3.UP,[-1.23,-.32,-.34][axis]+side*PI)
   if axis==1 and side:rot=Basis(Vector3.RIGHT,-1.03)*Basis(Vector3.UP,.2)
   var bb=Transform3D(rot,Vector3.ZERO)*box
   var sc=.88/max(bb.size.x,bb.size.y)
   inst.basis=rot.scaled(Vector3.ONE*sc)
   inst.position=Vector3(k%4-1.5,1.5-(k%16)/4,0)-inst.basis*box.get_center()
   if k%16==15 or k==list.size()-1:
    for _n in 4:await RenderingServer.frame_post_draw
    root.get_texture().get_image().save_png(("res://Docs/Previews/Attic/Piece%d_%d.png" if unpack else "res://Docs/Previews/Attic/Catalog%d_%d.png")%[side,k/16])
    for tag_node in labels.get_children():tag_node.free()
    for n in group.get_children():n.free()
 for item in holders:item.free()
 room.free()
 quit()
var hidden=make_hidden()
func make_hidden():
 var mat=ShaderMaterial.new()
 mat.shader=Shader.new()
 mat.shader.code="shader_type spatial; void fragment(){ discard; }"
 return mat
