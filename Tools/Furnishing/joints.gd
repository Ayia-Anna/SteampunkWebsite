extends SceneTree
func _initialize():run.call_deferred()
func run():
	var room=load("res://Arts/Scenes/L_MainRoom/L_MainRoom.tscn").instantiate()
	root.add_child(room)
	var cam=root.get_camera_3d()
	var views={
		"Chart":[Vector3(-1.08,1.66,-.27),Vector3(-2.14,1.67,-.4)],
		"Lamp":[Vector3(-1.16,1.17,-.14),Vector3(-1.86,1.09,-.83)],
		"Peak":[Vector3(-1.15,1.89,2.187),Vector3(-1.52,1.84,2.187)],
		"Mitre":[Vector3(-1.235,1.915,2.23),Vector3(-1.52,1.838,2.09)],
		"Wardrobe":[Vector3(-.26,1.26,1.68),Vector3(-1.55,1.15,2.03)],
		"Cabinet":[Vector3(1.22,.59,-1.33),Vector3(1.9,.39,-1.44)],
		"Drawer":[Vector3(-.93,.46,-1.07),Vector3(-1.36,.44,-1.15)],
		"Bench":[Vector3(-.38,.62,1.59),Vector3(-1.09,.27,2.86)],
		"Boiler":[Vector3(-.85,.87,1.31),Vector3(-1.64,.71,.89)],
		"Plates":[Vector3(.68,.75,1.97),Vector3(1.15,.72,2.89)]}
	for key in views:
		cam.position=views[key][0]
		cam.look_at(views[key][1])
		for j in 16:await RenderingServer.frame_post_draw
		print(key,root.get_texture().get_image().save_png("res://Docs/Previews/Attic/Join"+key+".png"))
	quit()

