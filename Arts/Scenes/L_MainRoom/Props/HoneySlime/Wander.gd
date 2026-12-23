extends Node

# Local +Z is forward. Move each end of the contact patch independently.
@export var enabled := true
@export_range(0.45, 1.4) var period := 0.78
@export_range(0.2, 0.8) var stride := 0.59
@export_range(0.0, 0.32) var forward_lean := 0.20
@export var radius := Vector2(2.1, 1.32)
@onready var body := get_parent() as MeshInstance3D
@onready var home := body.position
var destination: Vector3
var origin: Vector3
var heading: Vector3
var distance := 0.0
var phase := 0.0
var pause := 0.85
var route := 0
var stretch := 0.0
var rng := RandomNumberGenerator.new()

func _ready() -> void:
	# Publish reach and lean before the spring step and the desk shadow.
	process_physics_priority = -1
	destination = home

func _choose_destination() -> void:
	# First show profile, back and face. Then freely explore the desk.
	var stops := [Vector2(0.86,0.4), Vector2(0.13,-0.92), Vector2(-0.85,0.32), Vector2(0,0.87)]
	var point: Vector2
	if route < stops.size():
		point = stops[route]
		route += 1
	else:
		point = Vector2.from_angle(rng.randf_range(0,TAU))*rng.randf_range(0.45,1.0)
	destination = home + Vector3(point.x*radius.x,0,point.y*radius.y)

func _physics_process(dt: float) -> void:
	if not is_equal_approx(body.position.y,home.y) or not enabled or body.flight.queued or body.flight.phase or body.gesture.pending or body.gesture.action:
		distance = 0.0
		body.walking = false
		var fade := exp(-dt*18.0)
		body.drive *= fade
		body.lean *= fade
		stretch *= fade
		body.reach = stretch
		return
	if body.get("held") or body.get("reaction_time") > 0.0:
		return
	if distance == 0.0:
		pause -= dt
		if pause > 0.0:
			return
		if body.position.distance_to(destination) < 0.01:
			_choose_destination()
		var delta := destination-body.position
		var yaw := atan2(delta.x,delta.z)
		body.rotation.y = rotate_toward(body.rotation.y,yaw,dt*5.8)
		if abs(angle_difference(body.rotation.y,yaw)) > 0.001:
			return
		body.walking = true
		origin = body.position
		heading = delta.normalized()
		distance = delta.length()/maxf(1,roundf(delta.length()/stride))
		phase = 0.0

	phase = minf(1.0,phase+dt/period)
	# The face leads, then the front edge reaches out. The rear stays
	# planted for half a stride and only peels forward as the body rises.
	var front := smoothstep(0.12,0.60,phase)
	var back := smoothstep(0.51,0.96,phase)
	stretch = distance*(front-back)*0.5
	body.position = origin + heading*(distance*(front+back)*0.5)
	var pull := smoothstep(0.0,0.27,phase)*(1.0-smoothstep(0.54,0.95,phase))
	var arch := sin(PI*smoothstep(0.49,0.92,phase))
	var lead := forward_lean*minf(1.0,distance/stride)
	body.set("lean",lead*pull)
	body.set("drive",Vector3(0,0.121*arch-0.47*stretch,0.25*lead*pull))
	body.set("reach",stretch)
	if phase >= 1.0:
		distance = 0.0
		body.walking = false
		if body.position.distance_to(destination) < 0.01:
			pause = rng.randf_range(0.38,0.83)
