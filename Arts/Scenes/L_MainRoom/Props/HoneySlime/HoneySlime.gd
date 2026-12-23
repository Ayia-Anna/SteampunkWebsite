extends MeshInstance3D

@export_range(0.25, 2.0) var stiffness := 1.0
@export_range(1.0, 16.0) var damping := 5.5
@export var interactive := true
@export var idle_motion := true

# Three horizontal squares, then two independent ear tips. Units are local.
var rest := PackedVector3Array()
var displacement := PackedVector3Array()
var velocity := PackedVector3Array()
var force := PackedVector3Array()
var links: Array[Vector2i] = []
var lengths := PackedFloat32Array()
const Gestures = preload("res://Arts/Scenes/L_MainRoom/Props/HoneySlime/Gestures.gd")
var gesture := Gestures.new()
var walking := false
var flight := preload("res://Arts/Scenes/L_MainRoom/Props/HoneySlime/Jump.gd").new()
var spell := preload("res://Arts/Scenes/L_MainRoom/Props/HoneySlime/Sunbeam.gd").new()

signal magic_arrived(point: Vector3)
signal landed(point: Vector3)

# World-space offset. A second jump buffers until landing.
func jump(offset := Vector3.ZERO, height := 0.88) -> void:
	gesture.action = Gestures.Action.NONE
	gesture.pending = Gestures.Action.NONE
	gesture.idle_delay = 5.0
	flight.request(offset,height)

func jump_to(point: Vector3, clearance := 0.65) -> void:
	jump(Vector3.ZERO,clearance)
	flight.request_target(point,clearance)

func cast_at(point: Vector3) -> void:
	cast()
	spell.targeted = true
	spell.target = point

func cast() -> void:
	spell.targeted = false
	flight.interrupt()
	gesture.pending = Gestures.Action.CAST

func resume_walk() -> void:
	flight.interrupt()
	gesture.pending = Gestures.Action.NONE
	gesture.action = Gestures.Action.NONE
	gesture.idle_delay = 5.0


func listen() -> void:
	flight.interrupt()
	gesture.pending = Gestures.Action.LISTEN

func doze() -> void:
	flight.interrupt()
	gesture.pending = Gestures.Action.DOZE

func welcome_home(owner_position: Vector3) -> void:
	flight.interrupt()
	gesture.target = owner_position
	gesture.pending = Gestures.Action.WELCOME

var elapsed := 0.0
var held := false
var drive := Vector3.ZERO
var lean := 0.0
var reach := 0.0
var reaction_time := 0.0
var dent_center := Vector3.ZERO
var dent_origin := Vector3.ZERO
var dent_axis := Vector3.ZERO
var dent := 0.0
var dent_speed := 0.0
var pose := PackedVector3Array()
var start := Vector3.ZERO
var drag := Vector3.ZERO
var pointer := -1

func _ready() -> void:
	add_child(spell)
	spell.arrived.connect(magic_arrived.emit)
	for y in [0.0, 0.725, 1.45]:
		for z in [-1.0, 1.0]:
			for x in [-1.0, 1.0]:
				rest.append(Vector3(x,y,z))
	for sign_x in [-1, 1]:
		rest.append(Vector3(-0.423 if sign_x < 0 else 0.372,1.77,0))
	for i in rest.size():
		for j in i:
			var body_link := i < 12 and (i >> 2) - (j >> 2) <= 1
			var ear_link := i >= 12 and j >= 8 and j < 12 and j%2 == i%2
			if body_link or ear_link:
				links.append(Vector2i(i,j))
				lengths.append(rest[i].distance_to(rest[j]))
	for data in [displacement,velocity,force,pose]:
		data.resize(rest.size())

func poke(impulse := Vector3(0.8,-3.8,0)) -> void:
	for i in rest.size():
		velocity[i] += impulse.limit_length(6.0)*rest[i].y/1.45

func _physics_process(delta: float) -> void:
	elapsed += delta
	if not held:
		flight.update(self,delta)
	elif flight.phase == flight.Phase.FLIGHT:
		flight.update(self,delta)
	gesture.update(self,delta,not walking,held or reaction_time > 0.0,idle_motion and not flight.phase)
	if gesture.action == Gestures.Action.CAST and spell.targeted and gesture.time < 0.53:
		var aim: Vector3 = spell.target-global_position
		if get_parent_node_3d():
			aim = get_parent_node_3d().global_basis.inverse()*aim
		if Vector2(aim.x,aim.z).length_squared() > 0.00001:
			rotation.y = rotate_toward(rotation.y,atan2(aim.x,aim.z),delta*11.0)
	spell.advance(gesture.time if gesture.action == Gestures.Action.CAST else 0.0,delta)
	material_override.set_shader_parameter("spell_power",spell.energy)
	material_override.set_shader_parameter("airborne",smoothstep(0.0,0.33,flight.height))
	var shape := gesture.crown+Vector3(0,flight.squash,flight.pitch)
	shape.y = clampf(shape.y,-0.46,0.34)
	var steps := ceili(delta*120.0)
	for s in steps:
		_step(delta/steps)
	reaction_time = maxf(0.0,reaction_time-delta)
	pose = displacement.duplicate()
	# Keep the contact patch behind the crown. Lean drives a shear of
	# the cage while the ear masses and squashing motion remain dynamic.
	for i in 12:
		var h := rest[i].y/1.45
		pose[i] += shape*h
		pose[i].y += rest[i].x*gesture.tilt*h
		pose[i] -= Vector3(rest[i].x,0,rest[i].z)*shape.y*0.32*(1.0-h)
		pose[i].z += lean*lerpf(-0.33,1.0,h)
		pose[i].y -= lean*rest[i].z*h*0.26
	for i in [12,13]:
		var anchor := (displacement[i-4]+displacement[i-2])*0.5
		pose[i] = (displacement[i]-anchor).limit_length(0.116)
		pose[i].y *= 0.32
		pose[i].z -= 0.18*lean
		pose[i] += gesture.ears[i-12]
	material_override.set_shader_parameter("offset",pose)
	material_override.set_shader_parameter("reach",reach)
	material_override.set_shader_parameter("dent_center",dent_center)
	material_override.set_shader_parameter("dent_origin",dent_origin+drag+Vector3.UP*0.26)
	material_override.set_shader_parameter("dent_delta",dent_axis*dent)
	var blink := smoothstep(0.015,0.095,abs(fmod(elapsed,4.3)-3.7))
	var squint := maxf(gesture.smile,smoothstep(0.01,0.085,dent))
	if reaction_time > 0.0:
		squint = maxf(squint,smoothstep(0.0,0.14,reaction_time)*smoothstep(0.0,0.045,0.34-reaction_time))
	material_override.set_shader_parameter("open_eye",(blink if idle_motion and not gesture.action else gesture.eyes)*(1.0-squint))
	material_override.set_shader_parameter("squint",squint)
	material_override.set_shader_parameter("gaze",gesture.gaze)

func _step(dt: float) -> void:
	# Keep a short tap visible even when both events arrive in one frame.
	var depth := 0.125 if held or reaction_time > 0.25 else 0.0
	dent_speed += ((depth-dent)*620.0-dent_speed*29.0)*dt
	dent += dent_speed*dt
	var breath := 0.019*sin(elapsed*2.65) if idle_motion else 0.0
	for i in rest.size():
		var h := rest[i].y/1.45
		var target := Vector3(0,breath*h,0)
		if i < 12:
			target += drive*h*1.65
		if i >= 12:
			target -= gesture.crown*0.22
			target += (displacement[i-4]+displacement[i-2])*0.5
		else:
			# Lateral expansion compensates for vertical compression.
			var squeeze := -(displacement[8].y+displacement[9].y+displacement[10].y+displacement[11].y)*0.1
			target += Vector3(rest[i].x,0,rest[i].z)*squeeze*(1.0-h)
		var k := 90.0 if i >= 12 else 145.0
		force[i] = (target-displacement[i])*k*stiffness - velocity[i]*damping
		if held and i < 12:
			force[i] += ((drag*h-displacement[i])*550.0-velocity[i]*24.0)*h
	for idx in links.size():
		var pair := links[idx]
		var a := pair.x
		var b := pair.y
		var axis := rest[b]+displacement[b]-rest[a]-displacement[a]
		var stretch := axis.length()-lengths[idx]
		axis = axis.normalized()
		var pull := axis*(stretch*85.0*stiffness+axis.dot(velocity[b]-velocity[a])*1.3)
		force[a] += pull
		force[b] -= pull
	for i in rest.size():
		velocity[i] += force[i]*dt
		if i < 4:
			velocity[i].y = 0.0
		displacement[i] += velocity[i]*dt

# Undo the shader's cage warp near the ray to locate the press in rest
# space. Only evaluated on button down, never during normal movement.
func _rest_point(p: Vector3) -> Vector3:
	var q := p
	for iteration in 4:
		var h := clampf(q.y/1.45,0.0,1.0)
		var x := q.x*0.5+0.5
		var z := q.z*0.5+0.5
		var delta := Vector3.ZERO
		for i in [0,4,8]:
			var weight := (1.0-h)*(1.0-h) if i == 0 else (h*h if i == 8 else 2.0*h*(1.0-h))
			var near_row := pose[i].lerp(pose[i+1],x)
			var far_row := pose[i+2].lerp(pose[i+3],x)
			delta += weight*near_row.lerp(far_row,z)
		delta.z += reach*(2.0*smoothstep(-0.58,0.58,q.z)-1.0)*(1.0-h)
		delta += pose[12 if q.x < 0 else 13]*smoothstep(1.44,1.755,q.y)
		q = p-delta
	return q

func _press(camera: Camera3D, pixel: Vector2) -> bool:
	var origin := to_local(camera.project_ray_origin(pixel))
	var ray := (global_basis.inverse()*camera.project_ray_normal(pixel)).normalized()
	var center := Vector3.UP*0.75
	var t := maxf(0.0,(center-origin).dot(ray)-1.65)
	var end := t+3.3
	while t < end:
		var p := _rest_point(origin+ray*t)
		var radius := 0.903-0.176*(p.y-0.68)
		var local := (p-Vector3.UP*0.668)/Vector3(radius,0.825,radius*0.946)
		var gap := maxf((local.length()-1.0)*0.8,-p.y)
		var ear := Vector3(-0.423 if p.x < 0 else 0.372,1.603 if p.x < 0 else 1.623,-0.014)
		gap = minf(gap,p.distance_to(ear)-0.16)
		if gap < 0.008:
			flight.interrupt()
			dent_origin = origin+ray*t
			dent_center = p
			dent_axis = (ray-(p-center).normalized()-Vector3.UP*0.4).normalized()
			dent_speed = 0.0
			dent = 0.0
			reaction_time = 0.34
			poke(Vector3(-p.x*1.8,-3.9,-p.z*1.15))
			return true
		t += maxf(0.012,gap*0.55)
	return false

func _input(event: InputEvent) -> void:
	# Even a release over a UI control must end an active grab.
	if event is InputEventMouseButton and pointer == -1 and event.button_index == MOUSE_BUTTON_LEFT and not event.pressed:
		held = false
	if event is InputEventScreenTouch and event.index == pointer and not event.pressed:
		held = false

func _unhandled_input(event: InputEvent) -> void:
	if not interactive or not is_visible_in_tree():
		return
	var camera := get_viewport().get_camera_3d()
	if not camera:
		return
	if event is InputEventMouseButton and event.button_index != MOUSE_BUTTON_LEFT:
		return
	if not (event is InputEventMouse or event is InputEventScreenTouch or event is InputEventScreenDrag):
		return
	var id: int = event.index if event is InputEventScreenTouch or event is InputEventScreenDrag else -1
	if held and id != pointer:
		return
	var button := event is InputEventMouseButton or event is InputEventScreenTouch
	if button and not event.pressed:
		held = false
		return
	if not held and not button:
		return
	var plane := Plane(camera.global_basis.z, to_global(Vector3.UP*0.8))
	var hit = plane.intersects_ray(camera.project_ray_origin(event.position),camera.project_ray_normal(event.position))
	if hit == null:
		return
	var p := to_local(hit)
	if button:
		if not _press(camera,event.position):
			return
		start = p
		pointer = id
		held = true
	drag = (p-start-Vector3.UP*0.26).limit_length(0.68)
	get_viewport().set_input_as_handled()

func _notification(what: int) -> void:
	if what == NOTIFICATION_APPLICATION_FOCUS_OUT:
		held = false
