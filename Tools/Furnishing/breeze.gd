extends SceneTree
func _initialize():run.call_deferred()
func run():
	var room=load("res://Arts/Scenes/L_MainRoom/L_MainRoom.tscn").instantiate()
	root.add_child(room)
	var cam=root.get_camera_3d()
	var dir=OS.get_environment("TEMP")+"/attic_breeze/"
	DirAccess.make_dir_recursive_absolute(dir)
	var views=[
		[Vector3(-.486,1.095,-1.107),Vector3(-.968,.958,-1.662)],
		[Vector3(-1.099,1.944,-1.262),Vector3(-1.994,1.88,-1.526)],
		[Vector3(-1.106,1.228,.168),Vector3(-1.745,1.093,.135)]]
	var frame=0
	for v in views:
		cam.position=v[0]
		cam.look_at(v[1])
		for j in 32:await RenderingServer.frame_post_draw
		for j in (75 if v==views[2] else 150):
			await RenderingServer.frame_post_draw
			var img=root.get_texture().get_image()
			if img.save_jpg(dir+"%04d.jpg"%frame,.97)!=OK:
				quit(1)
				return
			frame+=1
	print("Saved ",frame)
	quit()
