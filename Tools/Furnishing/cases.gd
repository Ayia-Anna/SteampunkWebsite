extends SceneTree
func _initialize():run.call_deferred()
func run():
	var room=load("res://Arts/Scenes/L_MainRoom/L_MainRoom.tscn").instantiate()
	root.add_child(room)
	var cam=root.get_camera_3d()
	var views={
		"Sample":[Vector3(-1.03,.34,.245),Vector3(-1.793,.179,.064)],
		"Card":[Vector3(-1.265,.158,.033),Vector3(-1.6,.161,.077)],
		"Travel":[Vector3(.734,.65,2.218),Vector3(1.32,.253,1.611)],
		"Latch":[Vector3(1.225,.299,2.344),Vector3(1.28,.152,1.858)],
		"Stool":[Vector3(-.56,.91,.20),Vector3(-1.06,.406,-.123)],
		"Seam":[Vector3(-.79,.607,.016),Vector3(-.941,.506,-.052)],
		"Windsor":[Vector3(.245,1.063,-1.123),Vector3(.538,.506,-1.562)],
		"Side":[Vector3(-.156,.837,-.961),Vector3(.591,.591,-1.56)],
		"Detail":[Vector3(1.398,.248,2.09),Vector3(1.504,.162,1.878)],
		"Chair":[Vector3(-.504,1.126,-.328),Vector3(.538,.49,-1.562)],
		"Rear":[Vector3(.08,1.69,-.73),Vector3(0,1.88,3.04)],
		"ClockWall":[Vector3(-.75,1.748,1.34),Vector3(2.11,1.72,1.34)],
		"West":[Vector3(-.341,1.63,.554),Vector3(-1.27,3.012,.554)],
		"Inspection":[Vector3(.946,.384,2.386),Vector3(1.31,.155,1.687)]}
	for key in views:
		# Temporary raking light for checking the grain in shadow.
		if key=="Inspection":
			var soft=OmniLight3D.new()
			soft.light_energy=.56
			soft.omni_range=1.7
			soft.light_size=.31
			soft.position=Vector3(.86,.84,2.12)
			room.add_child(soft)
		cam.position=views[key][0]
		cam.look_at(views[key][1])
		for j in 18:await RenderingServer.frame_post_draw
		print(key,root.get_texture().get_image().save_png("res://Docs/Previews/Attic/Works"+key+".png"))
	quit()
