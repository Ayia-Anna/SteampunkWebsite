extends Node3D

var focus_offset := Vector3.ZERO
var side_view := 0.0
var was_casting := false
var framing := 0.0
var orbit := 0.0
var elevation := atan2(2.09,6.3)
var follow := Vector3.ZERO
var camera := Camera3D.new()
var mat := ShaderMaterial.new()

func _ready() -> void:
	# The preview desk already draws its own shadow and caustic.
	$HoneySlime/Contact.hide()
	add_child(camera)
	camera.position = Vector3(0,2.93,6.3)
	camera.look_at(Vector3(0,0.84,0))
	camera.fov = 26
	get_viewport().msaa_3d = Viewport.MSAA_DISABLED
	get_viewport().scaling_3d_scale = clampf(1620.0/get_viewport().size.y,1.0,1.5)
	get_viewport().screen_space_aa = Viewport.SCREEN_SPACE_AA_FXAA
	$HoneySlime.lod_bias = 4.0
	var env := Environment.new()
	env.glow_enabled = true
	env.glow_intensity = 0.45
	camera.environment = env
	var desk := MeshInstance3D.new()
	desk.mesh = PlaneMesh.new()
	desk.mesh.size = Vector2(240,240)

	mat.shader = preload("res://Arts/Shaders/HoneySlime/desk.gdshader")
	mat.set_shader_parameter("paper",preload("res://Arts/Scenes/L_MainRoom/Textures/Furnishing/Paper001Base.png"))
	mat.set_shader_parameter("wood",preload("res://Arts/Scenes/L_MainRoom/Textures/Architecture/Wood026Base.png"))
	desk.material_override = mat
	add_child(desk)

func _physics_process(dt: float) -> void:
	var body = $HoneySlime
	var pos: Vector3 = body.position
	var altitude: float = body.flight.height
	var casting: bool = body.gesture.action == body.Gestures.Action.CAST
	framing = move_toward(framing,1.0 if casting else 0.0,dt*2.65)
	var aim := Vector3(sin(body.rotation.y),0,cos(body.rotation.y))
	if casting and not was_casting:
		focus_offset = to_local(body.spell.target)-body.position if body.spell.targeted else aim*4.4
		focus_offset.y = 0.0
		var angle := angle_difference(orbit,atan2(focus_offset.x,focus_offset.z))
		var side := PI/2 if angle >= 0 else -PI/2
		side_view = angle-side*0.75
	was_casting = casting
	pos.y -= altitude*0.16
	pos += focus_offset*framing*0.54
	camera.fov = 26
	mat.set_shader_parameter("altitude",altitude)
	mat.set_shader_parameter("spell",Vector3(aim.x,aim.z,body.spell.energy))
	orbit += Input.get_axis("ui_left","ui_right")*dt*1.3
	elevation = clampf(elevation+Input.get_axis("ui_down","ui_up")*dt,0.14,1.35)
	follow = follow.lerp(pos*0.78,1.0-exp(-dt*4.8))
	var target := Vector3(0,0.84+altitude*0.12,0)+follow
	var arm := Vector3(0,2.09,6.3).length()*Vector3(0,sin(elevation),cos(elevation))
	var zoom := 1.0+framing*focus_offset.length()*0.12+altitude*0.225
	camera.position = target+arm.rotated(Vector3.UP,orbit+side_view*smoothstep(0,1,framing))*zoom
	camera.look_at(target)
	mat.set_shader_parameter("center",Vector2(body.position.x,body.position.z))
	mat.set_shader_parameter("travel",Vector2(sin($HoneySlime.rotation.y),cos($HoneySlime.rotation.y))*$HoneySlime/Wander.stretch)

func _unhandled_key_input(event: InputEvent) -> void:
	if event.pressed and not event.echo and event.keycode == KEY_SPACE:
		$HoneySlime/Wander.enabled = not $HoneySlime/Wander.enabled
	if event.pressed and not event.echo and event.keycode == KEY_B:
		var material: ShaderMaterial = $HoneySlime.material_override
		var bump := not bool(material.get_shader_parameter("bump_offset"))
		material.set_shader_parameter("bump_offset",bump)
		print("HoneySlime: ", "BumpOffset" if bump else "7-step volume")
	if event.pressed and not event.echo:
		match event.keycode:
			KEY_1: $HoneySlime.listen()
			KEY_0:
				$HoneySlime.resume_walk()
				$HoneySlime/Wander.enabled = true
			KEY_F:
				$HoneySlime.cast()
			KEY_J, KEY_K, KEY_L:
				var dir := Vector2(float(Input.is_physical_key_pressed(KEY_D))-float(Input.is_physical_key_pressed(KEY_A)),float(Input.is_physical_key_pressed(KEY_S))-float(Input.is_physical_key_pressed(KEY_W)))
				var level := [KEY_J,KEY_K,KEY_L].find(event.keycode)
				var offset := Vector3(dir.x,0,dir.y).normalized().rotated(Vector3.UP,orbit)
				$HoneySlime.jump(offset*[0.87,1.45,2.1][level],[0.38,0.91,1.65][level])
			KEY_2: $HoneySlime.doze()
			KEY_3: $HoneySlime.welcome_home(camera.global_position)

func _notification(what: int) -> void:
	if what == NOTIFICATION_APPLICATION_FOCUS_IN and is_node_ready():
		$HoneySlime.welcome_home(camera.global_position)

func _unhandled_input(event: InputEvent) -> void:
	if event is InputEventMouseButton and event.pressed and event.button_index == MOUSE_BUTTON_RIGHT:
		var plane := Plane(global_basis.y.normalized(),global_position)
		var hit = plane.intersects_ray(camera.project_ray_origin(event.position),camera.project_ray_normal(event.position))
		if hit == null:
			return
		if event.shift_pressed:
			$HoneySlime.jump_to(hit,0.65+0.14*$HoneySlime.global_position.distance_to(hit))
		else:
			$HoneySlime.cast_at(hit)
		get_viewport().set_input_as_handled()
