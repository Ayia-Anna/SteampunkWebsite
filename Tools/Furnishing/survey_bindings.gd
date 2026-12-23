extends SceneTree
func _initialize():
 var data=JSON.parse_string(FileAccess.get_file_as_string("res://Tools/Furnishing/bindings.json"))
 var room=load("res://Arts/Scenes/L_MainRoom/L_MainRoom.tscn").instantiate()
 for i in data.size():
  var entry=data.values()[i]
  var mesh=load(entry[0]) if i else room.get_node(data.keys()[i]).mesh
  entry.append(range(mesh.get_surface_count()))
  var node=room.get_node(data.keys()[i])
  var t=Transform3D.IDENTITY
  while node!=room:
   if node is Node3D:t=node.transform*t
   node=node.get_parent()
  entry.append([])
  for axis in [t.basis.x,t.basis.y,t.basis.z,t.origin]:entry[2].append([axis.x,axis.y,axis.z])
  var f=FileAccess.open(OS.get_environment("TEMP")+"/folio"+str(i)+".bin",FileAccess.WRITE)
  for s in mesh.get_surface_count():
   var ar=mesh.surface_get_arrays(s)
   for k in [0,12]:
    var b=ar[k].to_byte_array() if ar[k]!=null else PackedByteArray()
    f.store_32(b.size())
    f.store_buffer(b)
 FileAccess.open(OS.get_environment("TEMP")+"/folios.json",FileAccess.WRITE).store_string(JSON.stringify(data,"",false))
 room.free()
 quit()
