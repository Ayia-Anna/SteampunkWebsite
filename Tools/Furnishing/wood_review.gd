extends SceneTree
func _initialize():run.call_deferred()
func run():
	var room=load("res://Arts/Scenes/L_MainRoom/L_MainRoom.tscn").instantiate()
	var cam=Camera3D.new()
	root.add_child(cam)
	cam.projection=Camera3D.PROJECTION_ORTHOGONAL
	cam.near=.001
	var mark=ShaderMaterial.new()
	mark.shader=Shader.new()
	mark.shader.code="""shader_type spatial;
render_mode unshaded;
void fragment(){
 vec3 n=normalize(NORMAL);
 float key=max(dot(n,normalize(vec3(-.45,.8,.32))),0.);
 float rim=pow(1.-abs(n.z),3.);
 float spec=pow(max(dot(n,normalize(vec3(-.45,.8,1.32))),0.),36.);
 ALBEDO=vec3(.11+.39*key+.16*rim+.24*spec);
}"""
	var dir=OS.get_environment("TEMP")+"/WoodReview/"
	DirAccess.make_dir_recursive_absolute(dir)
	var rows=[]
	for m in room.get_node("Finished").find_children("*","MeshInstance3D",true,false):
		if not m.mesh:continue
		var parts=[]
		var bounds=AABB()
		for i in m.mesh.get_surface_count():
			var mat=m.get_active_material(i)
			if not mat or not mat.resource_path.get_file().get_basename() in ["Walnut","Sapele","Oak","Panel","Beam","Ceiling","Floor"]:continue
			var n=MeshInstance3D.new()
			n.mesh=ArrayMesh.new()
			var arrays=m.mesh.surface_get_arrays(i)
			arrays[Mesh.ARRAY_CUSTOM0]=null
			n.mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES,arrays)
			n.material_override=mark
			root.add_child(n)
			bounds=bounds.merge(n.get_aabb()) if parts else n.get_aabb()
			parts.append(n)
		if not parts:continue
		var side=bounds.size.min_axis_index()
		cam.size=bounds.size.length()*1.02
		cam.position=bounds.get_center()+[Vector3(1,.35,.44),Vector3(.38,1,.51),Vector3(.4,.38,1)][side]*bounds.size.length()
		cam.look_at(bounds.get_center())
		for j in 2:await RenderingServer.frame_post_draw
		root.get_texture().get_image().save_png(dir+str(rows.size())+".png")
		rows.append(str(room.get_path_to(m)))
		for n in parts:n.free()
	FileAccess.open(dir+"index.json",FileAccess.WRITE).store_string(JSON.stringify(rows))
	print("Wood views ",rows.size())
	room.free()
	quit()
