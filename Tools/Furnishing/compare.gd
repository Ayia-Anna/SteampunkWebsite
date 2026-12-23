extends SceneTree
func _initialize():run.call_deferred()
func run():
	DirAccess.make_dir_recursive_absolute(ProjectSettings.globalize_path("res://Docs/Previews/Attic"))
	var room=load("res://Arts/Scenes/L_MainRoom/L_MainRoom.tscn").instantiate()
	root.add_child(room)
	var cam=root.get_camera_3d()
	var start=cam.global_transform
	# Restore the original A set even after the selected hybrid has been installed.
	for item in ["Architecture/Plaster","Furnishing/Walnut","Furnishing/Sapele"]:
		var mat=load("res://Arts/Scenes/L_MainRoom/Materials/"+item+".tres")
		var key="PaintedPlaster011" if item=="Architecture/Plaster" else "Wood009"
		var path="res://Arts/Scenes/L_MainRoom/Textures/Architecture/"+key
		mat.set_shader_parameter("main_tex",load(path+"Base.png"))
		mat.set_shader_parameter("material_tex",load(path+"Surface.png"))
	var variant=0
	for combo in [[],["Wood012","PaintedPlaster003","Wood018","Metal043A","Leather014","Metal008","Paper003"],["Wood039","PaintedPlaster017","Wood028","Metal035","Leather006","Metal007","Paper001"]]:
		var sets=[["Architecture/Walnut","Architecture/Panel","Architecture/Beam","Architecture/Ceiling","Furnishing/Walnut","Furnishing/Sapele"],["Architecture/Plaster"],["Architecture/Floor"],["Furnishing/Copper"],["Furnishing/Leather","Furnishing/Cordovan"],["Furnishing/Brass"],["Furnishing/Paper"]]
		for idx in combo.size():
			for suffix in ["Base","Surface"]:
				var file=combo[idx]+suffix+".png"
				var tex
				if combo[idx]=="Metal007":
					tex=load("res://Arts/Scenes/L_MainRoom/Textures/Architecture/"+file)
				else:
					var im=Image.load_from_file(ProjectSettings.globalize_path("res://").path_join("../SteampunkArt/SourceArt/Furnishing/"+file))
					im.generate_mipmaps()
					tex=ImageTexture.create_from_image(im)
				for sub in sets[idx]:
					var mat=load("res://Arts/Scenes/L_MainRoom/Materials/"+sub+".tres")
					mat.set_shader_parameter("main_tex" if suffix=="Base" else "material_tex",tex)
		for n in ["Room","Desk","Door","Floor"]:
			cam.global_transform=start
			if n=="Desk":
				cam.position=Vector3(-.28,1.47,1.42)
				cam.look_at(Vector3(-1.82,1.29,.26))
			if n=="Door":
				cam.position=Vector3(.15,1.35,.1)
				cam.look_at(Vector3(0,1.28,3))
			if n=="Floor":
				cam.position=Vector3(-.18,1.2,.45)
				cam.look_at(Vector3(-.29,.1,-.3))
			for i in 16:await RenderingServer.frame_post_draw
			print(n,root.get_texture().get_image().save_png("res://Docs/Previews/Attic/Fit"+"ABC"[variant]+n+".png"))
		variant+=1
	quit()
