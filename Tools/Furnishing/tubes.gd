extends SceneTree
func _initialize():run.call_deferred()
func run():
	var prefix=OS.get_cmdline_user_args()[0] if OS.get_cmdline_user_args().size() else "Tubes"
	var room=load("res://Arts/Scenes/L_MainRoom/L_MainRoom.tscn").instantiate()
	root.add_child(room)
	var cam=root.get_camera_3d()
	var views={
		"Cups":[Vector3(-.012,1.122,-1.326),Vector3(-.034,.8,-1.394)],
		"Handle":[Vector3(-.328,.903,-1.214),Vector3(-.18,.803,-1.37)],
		"Lamp":[Vector3(-1.23,1.29,-.53),Vector3(-1.836,1.035,-1.033)],
		"Under":[Vector3(-1.42,.897,-.79),Vector3(-1.729,1.174,-.898)],
		"Pivot":[Vector3(-1.815,1.465,-.52),Vector3(-1.865,1.2,-.928)],
		"Meridian":[Vector3(-1.57,1.112,-1.28),Vector3(-1.88,.987,-1.18)],
		"Room":[],
		"Rail":[Vector3(.85,.86,1.63),Vector3(1.01,.774,1.28)],
		"Bottles":[Vector3(1.24,1.037,2.37),Vector3(1.24,.97,2.74)],
		"Tube":[Vector3(-1.5,1.04,-.29),Vector3(-1.92,.98,-.26)],
		"Glass":[Vector3(-1.32,1.18,-.01),Vector3(-1.82,.956,-.36)],
		"Cord":[Vector3(-1.46,1.55,1.34),Vector3(-2.1,1.46,1.27)]}
	for key in views:
		if views[key]:
			cam.position=views[key][0]
			cam.look_at(views[key][1])
		for j in 22:await RenderingServer.frame_post_draw
		print(key,root.get_texture().get_image().save_png("res://Docs/Previews/Attic/"+prefix+key+".png"))
	quit()
