extends SceneTree
func _initialize():run.call_deferred()
func run():
	var room=load("res://Arts/Scenes/L_MainRoom/L_MainRoom.tscn").instantiate()
	root.add_child(room)
	var cam=root.get_camera_3d()
	var views={
		"Cabinet":[Vector3(.65,1.46,-.39),Vector3(1.84,1.4,-1.49)],
		"Drawers":[Vector3(.99,.76,1.89),Vector3(1.55,.56,2.81)],
		"DeskEdge":[Vector3(-.63,.798,1.22),Vector3(-1.21,.643,.61)],
		"NewFan":[Vector3(.32,2.15,-1.28),Vector3(.72,2.563,-2.15)],
		"Miter":[Vector3(.63,2.08,-1.63),Vector3(.724,2.3,-2.1)],
		"PanelDetail":[Vector3(.05,.252,-1.393),Vector3(.187,.171,-1.817)],
		"Corbel":[Vector3(-1.51,1.298,-.965),Vector3(-1.955,1.423,-1.21)],
		"Pillar":[Vector3(-1.58,2.137,.225),Vector3(-2.036,2.02,.48)],
		"Gable":[Vector3(0,1.83,.53),Vector3(0,2.22,3.05)],
		"Clock":[Vector3(.186,1.76,1.19),Vector3(2.1,1.76,1.19)],
		"Rake":[Vector3(1.628,1.93,.4),Vector3(2.1,1.845,1.53)],
		"Profile":[Vector3(.54,.443,-.41),Vector3(.54,.443,-1.56)],
		"Front":[Vector3(-.345,.71,-.68),Vector3(.534,.45,-1.56)],
		"Shelf":[Vector3(-1.21,1.373,-.988),Vector3(-1.934,1.43,-1.363)],
		"Parquet":[Vector3(.514,.392,.222),Vector3(.098,.002,-.822)],
		"RailCap":[Vector3(1.209,1.2,.54),Vector3(2.067,.915,1.285)],
		"Brace":[Vector3(-.928,2.136,1.33),Vector3(-1.904,2.471,.48)],
		"Suite":[Vector3(-.509,.95,-.318),Vector3(.318,.486,-1.53)],
		"Elm":[Vector3(-1.44,1.168,-.978),Vector3(-1.978,1.398,-1.217)],
		"Landing":[Vector3(.444,.571,-.416),Vector3(.136,0,-1.032)],
		"Post":[Vector3(-1.39,2.376,.252),Vector3(-2.036,2.321,.478)],
		"WindowWall":[Vector3(.06,2.19,.68),Vector3(0,2.7,-2.1)],
		"Rail":[Vector3(1.39,.796,.746),Vector3(1.39,.789,-.68)]}
	var flat="--flat" in OS.get_cmdline_user_args()
	if flat:
		var a=room.get_node("Finished/Architecture/PlasterFinish")
		var m=a.get_active_material(0).duplicate()
		m.set_shader_parameter("patina_strength",0.)
		m.set_shader_parameter("normal_intensity",0.)
		var im=Image.create(4,4,false,Image.FORMAT_RGB8)
		im.fill(Color(.657,.657,.657))
		m.set_shader_parameter("main_tex",ImageTexture.create_from_image(im))
		im.fill(Color(.5,.5,.79))
		m.set_shader_parameter("material_tex",ImageTexture.create_from_image(im))
		a.material_override=m
	for k in views:
		if flat and not k in ["Gable","Clock","Rake"]:continue
		cam.position=views[k][0]
		cam.look_at(views[k][1])
		for i in 26:await RenderingServer.frame_post_draw
		print(k,root.get_texture().get_image().save_png("res://Docs/Previews/Attic/"+("Flat" if flat else "Salon")+k+".png"))
	quit()
