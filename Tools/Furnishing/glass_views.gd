extends SceneTree
func _initialize(): run.call_deferred()
func run():
	var prefix=OS.get_cmdline_user_args()[0] if OS.get_cmdline_user_args().size() else "Glass"
	var room=load("res://Arts/Scenes/L_MainRoom/L_MainRoom.tscn").instantiate()
	root.add_child(room)
	var cam=root.get_camera_3d()
	var views={
		# Look through the shafts to catch screen refraction erasing the foreground light.
		"ThroughBeam":[Vector3(.55,1.28,-1.35),Vector3(-1.86,.89,-.4),26],
		"Clock":[Vector3(1.39,1.74,1.24),Vector3(2,1.742,1.223),49],
		"Oblique":[Vector3(1.43,1.51,.803),Vector3(2,1.742,1.223),42],
		"Pane":[Vector3(.1,1.65,.7),Vector3(0,1.92,-2.2),54],
		"Side":[Vector3(.65,1.205,-.99),Vector3(-.71,1.77,-2.21),50],
		"Cloche":[Vector3(-.885,1.16,.17),Vector3(-1.865,1.114,.135),43],
		"Vials":[Vector3(1.103,.94,2.37),Vector3(1.234,.937,2.702),34],
		"Shoulder":[Vector3(1.107,.995,2.505),Vector3(1.138,.955,2.69),25],
		"Lab":[Vector3(-1.134,1.071,-.485),Vector3(-1.89,.95,-.41),32],
		"Shut":[Vector3(.1,1.65,.7),Vector3(0,1.92,-2.2),54],
		"DarkFront":[Vector3(1.39,1.74,1.24),Vector3(2,1.742,1.223),49],
		"DarkClock":[Vector3(1.43,1.51,.803),Vector3(2,1.742,1.223),42]}
	for key in views:
		if key=="Shut":room.get_node("Finished/Windows/FanlightDrive").closure=1.
		var controller=room.get_node("Finished/Windows/FanlightDrive")
		if key in ["Clock","Shut"]:
			if controller.panes.size()!=6:push_error("Window count ",controller.panes.size())
			for pane in controller.panes+[controller.bell,controller.crystal]:
				var visibility=pane.get_instance_shader_parameter(&"glass_source_visibility")
				if visibility==null or abs(visibility-(0. if key=="Shut" else 1.))>.001:
					push_error("Check shutter response ",pane.get_path()," ",visibility)
		cam.fov=views[key][2]
		cam.global_position=views[key][0]
		cam.look_at(views[key][1])
		for j in 18:await RenderingServer.frame_post_draw
		root.get_texture().get_image().save_png("res://Docs/Previews/Attic/"+prefix+key+".png")
	quit()
