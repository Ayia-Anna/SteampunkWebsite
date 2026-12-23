extends SceneTree
func _initialize():run.call_deferred()
func run():
 var room=load("res://Arts/Scenes/L_MainRoom/L_MainRoom.tscn").instantiate()
 root.add_child(room)
 var cam=root.get_camera_3d()
 var hero=room.get_node("Finished/Entry/Herbarium/Drawer3/Craft_1_1")
 var counts={}
 var failed=0
 for node in room.get_node("Finished").find_children("*","MeshInstance3D",true,false):
  if not node.mesh is ArrayMesh:continue
  for i in node.mesh.get_surface_count():
   var fmt=node.mesh.surface_get_format(i)
   if not (fmt&Mesh.ARRAY_FORMAT_CUSTOM0):continue
   if ((fmt>>Mesh.ARRAY_FORMAT_CUSTOM0_SHIFT)&7)!=Mesh.ARRAY_CUSTOM_RGBA_FLOAT:continue
   var a=node.mesh.surface_get_arrays(i)
   var attrs=a[Mesh.ARRAY_CUSTOM0]
   var n=0
   for k in range(2,attrs.size(),4):
    if attrs[k]<-4.0 and attrs[k+1]>0.0:n+=1
   if n==0:continue
   var indices=a[Mesh.ARRAY_INDEX]
   for start in range(0,indices.size(),3):
    var rows=[]
    for j in 3:
     var off=indices[start+j]*4
     var v=attrs[off+3]
     rows.append(floori(v*4) if attrs[off+2]<-4.0 and v>0 else -1)
    if rows.min()!=rows.max() or rows.max()>3:
     failed+=1
     print("Cross-band triangle ",node.get_path(),start)
   var mat=node.get_active_material(i)
   if not mat is ShaderMaterial or not mat.get_shader_parameter("millwork_trim"):
    failed+=1
    print("unbound ",node.get_path())
    continue
   var id=str(node.get_path()).split("/")[4]
   counts[id]=counts.get(id,0)+1
   print("trim ",node.get_path()," ",n)
 for group in ["Windows","Furniture","Entry"]:
  if not counts.has(group):failed+=1
 print("TRIM QA ",counts," failures ",failed)
 var pt=hero.global_position
 cam.global_position=pt+hero.global_basis*Vector3(.128,.092,.137)
 cam.look_at(pt+hero.global_basis*Vector3(.09,.05,.014),Vector3.UP)
 var key=OmniLight3D.new()
 room.add_child(key)
 key.global_position=pt+hero.global_basis*Vector3(-.18,.177,.087)
 key.light_energy=.42
 key.omni_range=.54
 for f in 32:await RenderingServer.frame_post_draw
 root.get_texture().get_image().save_png("res://Docs/Previews/Attic/TrimRake.png")
 quit(failed)

