extends SceneTree


func _initialize() -> void:
	call_deferred("_capture")


func _capture() -> void:
	var room = load("res://Arts/Scenes/L_MainRoom/L_MainRoom.tscn").instantiate()
	root.add_child(room)
	var camera: Camera3D = room.get_node("CameraStudies/C_Wide_20mm")
	camera.make_current()
	var env: Environment = room.get_node("Lights/WorldEnvironment").environment
	if env.volumetric_fog_enabled or root.size != Vector2i(1440, 810):
		push_error("Expected 1440x810 with volumetric fog off.")
		quit(1)
		return
	var folder := "res://Docs/Previews/Attic/"
	DirAccess.make_dir_recursive_absolute(ProjectSettings.globalize_path(folder))
	for view in ["AtticCheck", "AtticCheckWall"]:
		if view == "AtticCheckWall":
			camera.position = Vector3(-0.32, 1.65, 0.83)
			camera.look_at(Vector3(-2.1, 1.75, -0.15))
		for frame in 65:
			await process_frame
		await RenderingServer.frame_post_draw
		if root.get_texture().get_image().save_png(folder + view + ".png") != OK:
			quit(1)
			return
	quit()
