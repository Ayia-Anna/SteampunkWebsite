extends SceneTree
func _initialize():run.call_deferred()
func run():
	var prefix=OS.get_cmdline_user_args()[0] if OS.get_cmdline_user_args().size() else "Finish"
	var room=load("res://Arts/Scenes/L_MainRoom/L_MainRoom.tscn").instantiate()
	root.add_child(room)
	var cam=root.get_camera_3d()
	var views={
		"Room":[],
		"Desk":[Vector3(-.98,1.08,.17),Vector3(-1.66,.78,-.59)],
		"Wall":[Vector3(-1.06,1.72,.42),Vector3(-2.14,1.68,-.38)],
		"Floor":[Vector3(-.18,1.2,.45),Vector3(-.29,.1,-.3)],
		"Roof":[Vector3(-.58,1.89,1.52),Vector3(-.98,3.13,.43)],
		"Books":[Vector3(-1.22,1.81,-.87),Vector3(-2,1.69,-1.43)],
		"Drawer":[Vector3(-.93,.46,-1.07),Vector3(-1.36,.44,-1.15)],
		"Door":[Vector3(.15,1.35,.1),Vector3(0,1.28,3)],
		"Latch":[Vector3(-.1,1.09,2.61),Vector3(-.39,.97,3)],
		"Boiler":[Vector3(-.85,.87,1.31),Vector3(-1.64,.71,.89)]}
	for key in views:
		if views[key]:
			cam.position=views[key][0]
			cam.look_at(views[key][1])
		for j in 22:await RenderingServer.frame_post_draw
		print(key,root.get_texture().get_image().save_png("res://Docs/Previews/Attic/"+prefix+key+".png"))
	quit()
