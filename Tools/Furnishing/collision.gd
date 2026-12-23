extends SceneTree
func _initialize():run.call_deferred()
func run():
	var room=load("res://Arts/Scenes/L_MainRoom/L_MainRoom.tscn").instantiate()
	root.add_child(room)
	var file=FileAccess.open("../SteampunkArt/SourceArt/Curtains/shell.bin",FileAccess.WRITE)
	var data={}
	for m in room.get_node("Finished").find_children("*","MeshInstance3D",true,false):
		var k=str(room.get_node("Finished").get_path_to(m))
		if not m.is_visible_in_tree() or not m.mesh:continue
		if not (k.begins_with("Architecture/") or k.begins_with("Windows/") or k.begins_with("Furniture/Cabinet/") or k.begins_with("Entry/Door") or (k.begins_with("Entry/") and k.ends_with("Finish"))):continue
		if "Planter" in k or "Tieback" in k:continue
		var v=m.global_transform*m.mesh.get_faces()
		data[k]=v.size()
		file.store_buffer(v.to_byte_array())
	file.close()
	FileAccess.open("../SteampunkArt/SourceArt/Curtains/shell.json",FileAccess.WRITE).store_string(JSON.stringify(data,"\t",false))
	quit()
