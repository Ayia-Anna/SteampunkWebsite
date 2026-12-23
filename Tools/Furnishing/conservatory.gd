extends SceneTree
func _initialize():run.call_deferred()
func run():
	var prefix=OS.get_cmdline_user_args()[0] if OS.get_cmdline_user_args().size() else "Green"
	var room=load("res://Arts/Scenes/L_MainRoom/L_MainRoom.tscn").instantiate()
	root.add_child(room)
	var cam=root.get_camera_3d()
	var views={
		"Room":[],
		"Footstool":[Vector3(-.765,.332,-1.119),Vector3(-.968,.274,-1.662)],
		"Chair":[Vector3(1.23,1.01,-.989),Vector3(.647,.542,-1.562)],
		"ChairFront":[Vector3(.034,.944,-1.15),Vector3(.706,.641,-1.56)],
		"Crest":[Vector3(1.165,.865,-1.27),Vector3(.757,.739,-1.56)],
		"Tripod":[Vector3(-.475,.246,-.931),Vector3(-.059,.15,-1.512)],
		"ChairLow":[Vector3(.921,.261,-.99),Vector3(.551,.253,-1.56)],
		"Riser":[Vector3(-1.28,2.09,1.41),Vector3(-1.82,2.43,.82)],
		"Side":[Vector3(-1.797,1.89,-.33),Vector3(-1.835,1.81,-1.52)],
		"Bay":[Vector3(1.094,1.833,-.95),Vector3(1.835,1.352,-1.51)],
		"BayLeft":[Vector3(1.12,1.552,-2.068),Vector3(1.812,1.334,-1.532)],
		"BayFront":[Vector3(.36,1.345,-1.512),Vector3(1.8,1.278,-1.512)],
		"Charts":[Vector3(1.527,2.061,-1.32),Vector3(1.84,1.989,-1.316)],
		"Study":[Vector3(-.797,1.969,-.52),Vector3(-1.985,1.825,-1.53)],
		"Stand":[Vector3(-.725,1.142,-.775),Vector3(-.972,.9,-1.661)],
		"Jar":[Vector3(-1.022,1.141,.275),Vector3(-1.745,1.108,.135)],
		
		"Ledger":[Vector3(1.205,2.118,-1.485),Vector3(1.887,2.014,-1.48)],
		"Stack":[Vector3(1.44,2.119,-1.585),Vector3(1.887,2.003,-1.58)],
		"Shelf":[Vector3(-1.242,1.73,-1.55),Vector3(-2,1.646,-1.522)],
		"Ivy":[Vector3(-1.069,2.008,-1.287),Vector3(-2,1.875,-1.526)],
		"Wall":[Vector3(.752,1.822,2.245),Vector3(1.12,1.875,2.85)],
		"Entry":[Vector3(.3,1.336,.99),Vector3(1.08,1.36,2.89)],
		"Bell":[Vector3(-1.118,1.263,.24),Vector3(-1.745,1.104,.135)],
		"Coffee":[Vector3(-.394,1.209,-.892),Vector3(-.968,.956,-1.662)],
		"Window":[Vector3(-.472,.993,-1.36),Vector3(-.576,.866,-2.044)],
		"Lamp":[Vector3(-1.224,1.086,-.598),Vector3(-1.756,1.047,-.914)],
		"Desk":[Vector3(-1.12,1.164,-.904),Vector3(-1.568,.873,-1.276)]}
	for key in views:
		if views[key]:
			cam.position=views[key][0]
			cam.look_at(views[key][1])
		for j in 22:await RenderingServer.frame_post_draw
		print(key,root.get_texture().get_image().save_png("res://Docs/Previews/Attic/"+prefix+key+".png"))
	quit()
