extends SceneTree
func _initialize():run.call_deferred()
func run():
	var room=load("res://Arts/Scenes/L_MainRoom/L_MainRoom.tscn").instantiate()
	root.add_child(room)
	await process_frame
	var dest="../SteampunkArt/SourceArt/Furnishing/room_faces"
	var bin=FileAccess.open(dest+".bin",FileAccess.WRITE)
	var entries=[]
	for node in room.find_children("*","MeshInstance3D",true,false):
		if not node.mesh or not node.is_visible_in_tree():continue
		var verts=node.global_transform*node.mesh.get_faces()
		if verts.is_empty():continue
		bin.store_buffer(verts.to_byte_array())
		entries.append([str(room.get_path_to(node)),verts.size()])
	bin.close()
	var index=FileAccess.open(dest+".json",FileAccess.WRITE)
	index.store_string(JSON.stringify(entries))
	index.close()
	print("Saved ",entries.size()," visible instances")
	quit()
