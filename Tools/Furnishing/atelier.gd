extends SceneTree
func _initialize():run.call_deferred()
func run():
	var prefix=OS.get_cmdline_user_args()[0]
	var room=load("res://Arts/Scenes/L_MainRoom/L_MainRoom.tscn").instantiate()
	root.add_child(room)
	var cam=root.get_camera_3d()
	var views={
		"Clock":[Vector3(1.39,1.74,1.24),Vector3(2,1.742,1.223)],
		"Rim":[Vector3(1.62,1.81,1.83),Vector3(2.055,1.742,1.223)],
		"Tea":[Vector3(.05,1.059,-.963),Vector3(-.107,.849,-1.529)],
		"Loop":[Vector3(.141,.93,-1.303),Vector3(-.012,.862,-1.596)],
		"Spout":[Vector3(-.5,1.03,-1.26),Vector3(-.181,.852,-1.565)],
		"Cup":[Vector3(.202,.917,-1.25),Vector3(.13,.802,-1.427)],
		"Tap":[Vector3(-1.226,.61,1.084),Vector3(-1.53,.463,.94)],
		"Valve":[Vector3(-1.408,.596,1.218),Vector3(-1.526,.457,.938)],
		"Stove":[Vector3(-.85,.87,1.31),Vector3(-1.64,.71,.89)],
		"Desk":[Vector3(-.93,.46,-1.07),Vector3(-1.36,.44,-1.15)]}
	for mode in (["Masks"] if "--masks" in OS.get_cmdline_user_args() else ["","Base"]):
		if mode=="Masks":
			var debug=ShaderMaterial.new()
			debug.shader=Shader.new()
			debug.shader.code="""shader_type spatial;
render_mode unshaded, cull_disabled, fog_disabled;
varying vec2 signal_rg;
void vertex(){signal_rg = vec2(max(0.0,CUSTOM0.z-1.0),CUSTOM0.w)*step(.99,CUSTOM0.z);}
void fragment(){ALBEDO=vec3(signal_rg.x,0.22*signal_rg.x+0.35*signal_rg.y,signal_rg.y)+vec3(.015);}"""
			for node in room.get_node("Finished").find_children("*","MeshInstance3D",true,false):
				if not node.mesh or not "/Models/Furnishing/" in node.mesh.resource_path:continue
				node.material_override=debug
			room.get_node("Finished/Props/ObservatoryClock/Craft_0_0").hide()
		if mode=="Base":
			for node in room.get_node("Finished").find_children("*","MeshInstance3D",true,false):
				if not node.mesh or not "/Models/Furnishing/" in node.mesh.resource_path:continue
				for i in node.mesh.get_surface_count():
					var m=node.mesh.surface_get_material(i)
					if m is ShaderMaterial:m.set_shader_parameter("geometry_finish",0.)
		for key in views:
			if mode!="" and not key in ["Tap","Clock","Desk","Stove"]:continue
			cam.position=views[key][0]
			cam.look_at(views[key][1])
			for j in 28:await RenderingServer.frame_post_draw
			print(key,root.get_texture().get_image().save_png("res://Docs/Previews/Attic/"+prefix+mode+key+".png"))
	quit()
