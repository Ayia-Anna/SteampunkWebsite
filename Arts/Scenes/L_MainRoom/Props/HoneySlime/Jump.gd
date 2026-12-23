extends RefCounted

# Vertical locomotion is independent of facial gestures and casting.
enum Phase { GROUND, COIL, FLIGHT, LAND }
var phase := Phase.GROUND
var height := 0.0
var squash := 0.0
var pitch := 0.0
var clock := 0.0
var peak := 0.0
var travel := Vector3.ZERO
var origin := Vector3.ZERO
var duration := 0.0
var absolute := false
var destination := Vector3.ZERO
var rise_time := 0.0
var top := 0.0
var queued := false
var next_height := 0.0
var next_travel := Vector3.ZERO

func request(offset: Vector3, apex: float) -> void:
	absolute = false
	next_travel = offset
	next_height = maxf(apex,0.025)
	queued = true

func request_target(point: Vector3, clearance: float) -> void:
	request(point,clearance)
	absolute = true

func interrupt() -> void:
	queued = false
	if phase == Phase.COIL:
		phase = Phase.GROUND

func update(body: MeshInstance3D, dt: float) -> void:
	if queued and phase != Phase.FLIGHT:
		queued = false
		phase = Phase.COIL
		origin = body.global_position
		destination = next_travel if absolute else origin+next_travel
		travel = destination-origin
		peak = next_height
		top = maxf(origin.y,destination.y)+peak
		rise_time = sqrt(2.0*(top-origin.y)/13.5)
		var fall_time := sqrt(2.0*(top-destination.y)/13.5)
		duration = maxf(rise_time+fall_time,Vector2(travel.x,travel.z).length()/5.2)
		rise_time *= duration/(rise_time+fall_time)
		clock = 0.0
	clock += dt
	var strength := clampf(sqrt(peak),0.5,1.42)
	var shape := 0.0
	var lean := 0.0
	match phase:
		Phase.COIL:
			var prep := 0.15+0.065*strength
			var local := body.get_parent_node_3d().global_basis.inverse()*travel if body.get_parent_node_3d() else travel
			if Vector2(local.x,local.z).length_squared() > 0.00001:
				body.rotation.y = rotate_toward(body.rotation.y,atan2(local.x,local.z),dt*22.0)
			shape = -0.29*strength*sin(PI*pow(minf(clock/prep,1.0),1.45))
			if clock >= prep:
				phase = Phase.FLIGHT
				clock = 0.0
				body.poke(Vector3.UP*1.45*strength)
		Phase.FLIGHT:
			var t := minf(1.0,clock/duration)
			var point := origin.lerp(destination,t)
			var before := clock < rise_time
			var u := (clock-rise_time)/(rise_time if before else duration-rise_time)
			var y := top-(top-(origin.y if before else destination.y))*u*u
			height = maxf(0.0,y-point.y)
			point.y = y
			body.global_position = point if t < 1.0 else destination
			shape = strength*(0.16-0.23*sin(PI*t))
			lean = minf(0.16,travel.length()*0.12)*sin(PI*t)
			if t >= 1.0:
				height = 0.0
				phase = Phase.LAND
				clock = 0.0
				body.poke(Vector3.DOWN*2.1*strength)
				body.emit_signal("landed",destination)
		Phase.LAND:
			shape = -strength*0.24*sin(PI*minf(clock/0.18,1.0))
			if clock >= 0.25:
				phase = Phase.GROUND
	squash = lerpf(squash,shape,1.0-exp(-dt*36.0))
	pitch = lerpf(pitch,lean,1.0-exp(-dt*22.0))
