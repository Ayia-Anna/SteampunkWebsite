extends SceneTree
func _initialize():run.call_deferred()
func run():
	var room=load("res://Arts/Scenes/L_MainRoom/L_MainRoom.tscn").instantiate()
	root.add_child(room)
	var cam=root.get_camera_3d()
	var pre=OS.get_cmdline_user_args()[0]
	var views={
		"Room":[],
		"Gauge":[Vector3(-1.264,.981,1.147),Vector3(-1.544,.892,.95)],
		"Keys":[Vector3(-1.12,1.59,2.401),Vector3(-1.102,1.482,2.93)],
		"Rings":[Vector3(1.05,2.83,-1.33),Vector3(1.16,3.008,-1.824)],
		"Railing":[Vector3(-.947,3.046,-1.641),Vector3(-1.115,3.015,-1.824)],
		"Elbows":[Vector3(-.685,2.27,-.59),Vector3(-1.38,2.871,-1.12)],
		"Ceiling":[Vector3(.31,1.6,1.27),Vector3(-1.12,2.942,.302)],
		"Drive":[Vector3(.305,1.638,-1.202),Vector3(0,1.611,-1.95)],
		"Dial":[Vector3(-.073,1.771,-1.62),Vector3(0,1.708,-1.93)],
		"Clock":[Vector3(1.39,1.74,1.24),Vector3(2,1.742,1.223)],
		"Actuator":[Vector3(.125,1.416,-1.523),Vector3(0,1.422,-1.933)],
		"Mat":[Vector3(.19,1.01,2.069),Vector3(0,.01,2.67)],
		"Rug":[Vector3(-.15,1.51,1.48),Vector3(.38,.012,.38)],
		"Hem":[Vector3(.273,.183,-.728),Vector3(.301,.007,-.478)],
		"Pile":[Vector3(.044,.077,-.732),Vector3(.034,.012,-.413)]}
	for key in views:
		if not views[key].is_empty():
			cam.position=views[key][0]
			cam.look_at(views[key][1])
		for j in 15:await RenderingServer.frame_post_draw
		print(key,root.get_texture().get_image().save_png("res://Docs/Previews/Attic/"+pre+key+".png"))
	quit()
