extends Node3D

signal arrived(point: Vector3)
var disc := MeshInstance3D.new()
var energy := 0.0
var target := Vector3.ZERO
var fired := false
var targeted := false

func _ready() -> void:
	position = Vector3(0,0.92,1.08)
	add_child(disc)
	disc.mesh = QuadMesh.new()
	disc.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	var mat := ShaderMaterial.new()
	mat.shader = preload("res://Arts/Shaders/HoneySlime/sunbeam.gdshader")
	disc.material_override = mat
	disc.mesh.size = Vector2(1.52,1.52)
	visible = false

func advance(t: float, dt: float) -> void:
	var power := smoothstep(0.02,0.54,t)*(1.0-smoothstep(0.59,0.96,t))
	energy = move_toward(energy,power,dt*9.0)
	visible = energy > 0.001
	if t < 0.53:
		fired = false
	elif not fired:
		fired = true
		var mote := preload("res://Arts/Scenes/L_MainRoom/Props/HoneySlime/Mote.gd").new()
		get_parent().add_child(mote)
		mote.arrived.connect(arrived.emit)
		var end := target if targeted else to_global(Vector3.BACK*3.32)
		mote.launch(global_position,end,global_basis.x.length())
	if visible:
		disc.scale = Vector3.ONE*(0.22+0.78*sqrt(energy))
		disc.material_override.set_shader_parameter("power",energy)
		if t > 0.0:
			disc.material_override.set_shader_parameter("age",t)
