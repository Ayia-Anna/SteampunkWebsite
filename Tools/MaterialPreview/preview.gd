extends Node3D

const MATERIALS = [
	preload("res://Arts/Shared/Materials/Scene/M_Default.tres"),
	preload("res://Arts/Shared/Materials/Scene/M_Foliage.tres"),
	preload("res://Arts/Shared/Materials/Scene/M_Fabric.tres"),
	preload("res://Arts/Shared/Materials/Scene/M_ClearCoat.tres"),
]
var foliage: ShaderMaterial
var transmission := true
var close_up := false
var camera := Camera3D.new()

func frame_plant(enabled: bool):
	close_up = enabled
	camera.set_cull_mask_value(3,not enabled)
	camera.position = Vector3(-0.69,1.65,2.35) if enabled else Vector3(0,1.73,5.2)
	camera.look_at(Vector3(-0.69,1.16,0) if enabled else Vector3(0,0.8,0))

func _input(event: InputEvent):
	if not event is InputEventKey or not event.pressed or event.echo:
		return
	if event.keycode == KEY_F:
		frame_plant(not close_up)
	if event.keycode == KEY_T:
		transmission = not transmission
		foliage.set_shader_parameter("transmission_strength", 1.65 if transmission else 0.0)

func _ready():
	var env := Environment.new()
	env.background_mode = Environment.BG_COLOR
	env.background_color = Color("363331")
	env.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	env.ambient_light_color = Color("e1e6ff")
	env.ambient_light_energy = 0.24
	env.ssao_enabled = true
	env.ssao_radius = 0.42
	env.ssao_intensity = 3.0
	env.glow_enabled = true
	env.glow_intensity = 0.22
	get_viewport().msaa_3d = Viewport.MSAA_4X
	env.tonemap_mode = Environment.TONE_MAPPER_FILMIC
	add_child(camera)
	camera.environment = env
	camera.fov = 33
	frame_plant(false)
	light(Vector3(1.7,2.1,-4), Color("ffe5ad"), 6.0, true)
	light(Vector3(-3,4,3), Color("fff6eb"), 1.7, false)
	var dark := StandardMaterial3D.new()
	dark.albedo_color = Color("292827")
	var brass := StandardMaterial3D.new()
	brass.albedo_color = Color("ab7942")
	brass.metallic = 0.6
	brass.roughness = 0.38
	var wall := BoxMesh.new()
	wall.size = Vector3(30,9,0.2)
	place(wall,dark,Vector3(0,3,-2.5)).cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	var wood := StandardMaterial3D.new()
	wood.albedo_color = Color("544031")
	var panel := BoxMesh.new()
	panel.size = Vector3(1.42,4,0.06)
	for i in range(-4,5):
		var board = place(panel,wood,Vector3(i*1.46,2,-2.36))
		board.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		board.layers = 2
	var lamp := OmniLight3D.new()
	lamp.position = Vector3(-1.2,2.4,-1.0)
	lamp.light_color = Color("ffdfb3")
	lamp.light_cull_mask = 2
	lamp.light_energy = 2.0
	lamp.omni_range = 4.0
	lamp.light_intensity_lumens = 32.0
	add_child(lamp)
	var rail := BoxMesh.new()
	rail.size = Vector3(30,0.025,0.03)
	place(rail,brass,Vector3(0,0.2,-2.31)).cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	var floor_mesh := BoxMesh.new()
	floor_mesh.size = Vector3(30,0.1,30)
	place(floor_mesh, dark, Vector3(0,-0.05,0))
	for i in [0,2,3]:
		var x: float = [-2.0,-0.6,0.63,1.94][i]
		var mat := MATERIALS[i].duplicate() as ShaderMaterial
		mat.set_shader_parameter("color",Color("97442f"))
		mat.set_shader_parameter("roughness_intensity",0.49)
		if i == 2:
			mat.set_shader_parameter("sheen_strength",0.78)
			mat.set_shader_parameter("sheen_color",Color("ffd8ae"))
		var sphere := SphereMesh.new()
		sphere.radial_segments = 96
		sphere.rings = 64
		place(sphere,mat,Vector3(x,0.68,0)).layers = 4
		cylinder(x,0.09,0.18,0.49,0.5,dark)
		cylinder(x,0.15,0.016,0.5,0.5,brass)
	cylinder(-0.69,0.29,0.58,0.37,0.26,brass)
	cylinder(-0.69,0.56,0.065,0.39,0.39,brass)
	cylinder(-0.69,0.59,0.016,0.35,0.35,dark)
	foliage = MATERIALS[1].duplicate()
	foliage.set_shader_parameter("color",Color("82a952"))
	var tint := GradientTexture2D.new()
	tint.gradient = Gradient.new()
	tint.gradient.colors = PackedColorArray([Color("819077"),Color.WHITE])
	tint.fill_to = Vector2(0,1)
	foliage.set_shader_parameter("main_tex",tint)
	foliage.set_shader_parameter("wind_data",1)
	foliage.set_shader_parameter("wind_strength",0.025)
	place(fern(),foliage,Vector3(-0.69,0.59,0))
	if "--test-wind" in OS.get_cmdline_user_args():
		frame_plant(true)
		var frames := []
		for sample in 2:
			for frame in 20:
				await RenderingServer.frame_post_draw
			frames.append(get_viewport().get_texture().get_image())
		var diff := 0
		var size: Vector2i = frames[0].get_size()
		for y in range(size.y/2):
			for x in range(size.x/3,2*size.x/3):
				var delta: Color = frames[0].get_pixel(x,y)-frames[1].get_pixel(x,y)
				if absf(delta.g)>0.08:
					diff += 1
		print("Moving canopy pixels: ",diff)
		get_tree().quit(int(diff<100))
	elif "--capture" in OS.get_cmdline_user_args():
		foliage.set_shader_parameter("wind_strength",0.0)
		for label in ["lit","control","leaf","leaf_control"]:
			if label == "leaf":
				frame_plant(true)
				foliage.set_shader_parameter("transmission_strength",1.65)
			for frame in 8:
				await RenderingServer.frame_post_draw
			get_viewport().get_texture().get_image().save_png("res://Docs/Previews/scene_" + label + ".png")
			foliage.set_shader_parameter("transmission_strength",0.0)
		get_tree().quit()

func light(pos: Vector3, tint: Color, energy: float, shadows: bool):
	var sun := DirectionalLight3D.new()
	add_child(sun)
	sun.position = pos
	sun.look_at(Vector3.ZERO)
	sun.light_color = tint
	sun.light_energy = energy
	sun.light_intensity_lux = 1.0
	sun.light_angular_distance = 2.0
	sun.shadow_enabled = shadows
	sun.directional_shadow_max_distance = 12.0
	sun.shadow_bias = 0.11

func place(mesh: Mesh, mat: Material, pos: Vector3):
	var item := MeshInstance3D.new()
	item.mesh = mesh
	item.material_override = mat
	item.position = pos
	item.extra_cull_margin = 0.1
	add_child(item)
	return item

func cylinder(x: float, y: float, h: float, top: float, bottom: float, mat: Material):
	var mesh := CylinderMesh.new()
	mesh.height = h
	mesh.top_radius = top
	mesh.bottom_radius = bottom
	place(mesh,mat,Vector3(x,y,0))

# Each frond shares a pivot. Alpha follows arc progress, even past the crest.
func fern() -> ArrayMesh:
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	st.set_custom_format(0,SurfaceTool.CUSTOM_RG_FLOAT)
	for i in 22:
		var angle := i * 2.39996
		var out := Vector3(cos(angle),0,sin(angle))
		var side := out.cross(Vector3.UP)
		var spread := (i+1.0)/22.0
		var root := out * 0.105*spread
		var prev := root
		for j in range(1,22):
			var t := j/21.0
			var p := root + out*(0.13+0.48*spread)*pow(t,1.4) + Vector3.UP*t*(1.21-0.26*spread-0.83*spread*t)
			var along := (p-prev).normalized()
			ribbon(st,root,prev,p,side*0.005,(j-1)/21.0,t)
			if j > 3:
				for sign_dir in [-1,1]:
					var length := (0.05+0.15*sin(t*PI))* (0.89+0.11*sin(i*8.0+j))
					var tip: Vector3 = p + (side*sign_dir*0.77+along*0.62+Vector3.UP*0.26)*length
					var width: Vector3 = (along-side*sign_dir*0.45)*length*0.15
					var last := p
					var radius := 0.05
					for step in range(1,7):
						var f := step/6.0
						var bulge := sin(f*PI)
						var next := p.lerp(tip,f)+Vector3.UP*bulge*0.018
						var size := 0.02+bulge*(1.3-0.65*f)
						ribbon(st,root,last,next,width,t,t,radius,size)
						last = next
						radius = size
			prev = p
	st.generate_normals()
	return st.commit()

func ribbon(st: SurfaceTool, root: Vector3, a: Vector3, b: Vector3, width: Vector3, start: float, end: float, wa := 1.0, wb := 1.0):
	for k in [0,1,2,2,1,3]:
		var u: int = k%2
		var v := int(k>=2)
		st.set_uv(Vector2(u,0.02+0.96*(end if v else start)))
		st.set_custom(0,Color(root.x,root.z,0,0))
		st.set_color(Color(1,1,1,end if v else start))
		st.add_vertex((b if v else a)+width*(wb if v else wa)*(2*u-1))
