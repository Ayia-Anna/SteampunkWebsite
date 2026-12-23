extends SceneTree
const ROOT="../SteampunkArt/SourceArt/Furnishing/"
func info(m):
	if m is BaseMaterial3D:
		return [m.resource_name,m.albedo_color.to_html(),m.metallic,m.roughness,m.emission.to_html(),m.emission_energy_multiplier if m.emission_enabled else 0,m.transparency,m.cull_mode,m.shading_mode]
	return []
func vec(v):return [v.x,v.y,v.z]
func xf(t):return vec(t.basis.x)+vec(t.basis.y)+vec(t.basis.z)+vec(t.origin)
func _initialize():
	var room=load("res://Arts/Scenes/L_MainRoom/L_MainRoom.tscn").instantiate()
	# Never replace the source survey with a partial export after conversion.
	if room.find_child("Craft_*",true,false):
		room.free()
		quit(1)
		return
	var out={}
	var raw=FileAccess.open(ROOT+"original.bin",FileAccess.WRITE)
	for n in room.get_node("WhiteBox").find_children("*","GeometryInstance3D"):
		var path=str(room.get_path_to(n))
		if n is MultiMeshInstance3D:
			var mm=n.multimesh
			print(n.name," ",mm.instance_count," ",mm.mesh.get_class()," ",info(mm.mesh.surface_get_material(0)))
			continue
		if not n is MeshInstance3D or not n.mesh:continue
		var mesh=n.mesh
		var mat=info(n.get_active_material(0))
		if mat.is_empty():continue
		var b=mesh.get_aabb()
		var extra=[]
		if mesh is CylinderMesh:extra=[mesh.bottom_radius,mesh.top_radius]
		if mesh is TorusMesh:extra=[mesh.inner_radius,mesh.outer_radius]
		if mesh is ArrayMesh:
			var faces=mesh.get_faces()
			extra=[raw.get_position(),faces.size()]
			raw.store_buffer(faces.to_byte_array())
		var tr=n.transform
		var parent=n.get_parent()
		while parent!=room:
			tr=parent.transform*tr
			parent=parent.get_parent()
		out[path]=[mesh.get_class(),mat,vec(b.get_center()),vec(b.size),xf(n.transform),xf(tr),extra,n.gi_mode,n.cast_shadow]
	var file=FileAccess.open(ROOT+"survey.json",FileAccess.WRITE)
	file.store_string(JSON.stringify(out))
	file.close()
	room.free()
	quit()
