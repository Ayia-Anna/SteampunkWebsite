extends Node3D

signal arrived(point: Vector3)
var start := Vector3.ZERO
var goal := Vector3.ZERO
var bend := Vector3.ZERO
var duration := 0.0
var elapsed := 0.0
var hit := false
var bits: Array[MeshInstance3D] = []
var size := 1.0

func launch(from: Vector3, to: Vector3, unit: float) -> void:
	top_level = true
	global_transform = Transform3D.IDENTITY
	start = from
	goal = to
	size = unit
	var distance := start.distance_to(goal)
	duration = clampf(distance/(unit*4.65),0.32,1.55)
	var side := (goal-start).cross(Vector3.UP).normalized()
	bend = (Vector3.UP*0.16+side*0.075)*minf(distance,unit*5.0)
	var mesh := QuadMesh.new()
	mesh.material = ShaderMaterial.new()
	mesh.material.shader = preload("res://Arts/Shaders/HoneySlime/mote.gdshader")
	for i in 15:
		var bit := MeshInstance3D.new()
		bit.mesh = mesh
		bit.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		add_child(bit)
		bits.append(bit)
		bit.visible = false
	_process_flight(0.0)

func _physics_process(dt: float) -> void:
	_process_flight(dt)

func _process_flight(dt: float) -> void:
	elapsed += dt
	if elapsed >= duration and not hit:
		hit = true
		arrived.emit(goal)
	var burst := clampf((elapsed-duration)/0.32,0.0,1.0)
	for i in bits.size():
		var bit := bits[i]
		var u := clampf((elapsed-i*0.009)/duration,0.0,1.0)
		var point := start.lerp(goal,u)+bend*(4.0*u*(1.0-u))
		var width := 0.78 if i==0 else 0.29*pow(1.0-i/16.0,1.25)
		if hit:
			var angle := 2.4*i
			var spray := Vector3(cos(angle),0.25+sin(i*7.4),sin(angle)).normalized()
			point = goal if i==0 else goal+spray*size*0.49*(1.0-pow(1.0-burst,3.0))
			width = (1.14 if i==0 else 0.145)*(1.0-burst)
		bit.visible = width > 0.001 and (i==0 or u>0.0)
		bit.position = point
		bit.scale = Vector3.ONE*maxf(width*size,0.0001)
	if burst >= 1.0:
		queue_free()
