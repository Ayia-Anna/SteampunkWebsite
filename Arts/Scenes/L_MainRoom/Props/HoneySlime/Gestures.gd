extends RefCounted

enum Action { NONE, LISTEN, DOZE, WELCOME, CAST }
var action := Action.NONE
var pending := Action.NONE
var target := Vector3.ZERO
var time := 0.0
var idle_delay := 5.0
var next_idle := Action.LISTEN

var crown := Vector3.ZERO
var tilt := 0.0
var ears := [Vector3.ZERO,Vector3.ZERO]
var gaze := Vector2.ZERO
var eyes := 1.0
var smile := 0.0

func pulse(a: float, b: float, c: float, d: float) -> float:
	return smoothstep(a,b,time)*(1.0-smoothstep(c,d,time))

func update(body: MeshInstance3D, dt: float, standing: bool, busy: bool, automatic: bool) -> void:
	var old_crown := crown
	var old_tilt := tilt
	var old_gaze := gaze
	var old_ears := ears.duplicate()
	var old_eyes := eyes
	var old_smile := smile
	_sample(body,dt,standing,busy,automatic)
	var weight := 1.0-exp(-dt*24.0)
	crown = old_crown.lerp(crown,weight)
	tilt = lerpf(old_tilt,tilt,weight)
	gaze = old_gaze.lerp(gaze,weight)
	eyes = lerpf(old_eyes,eyes,weight)
	smile = lerpf(old_smile,smile,weight)
	for i in 2:
		ears[i] = old_ears[i].lerp(ears[i],weight)

func _sample(body: MeshInstance3D, dt: float, standing: bool, busy: bool, automatic: bool) -> void:
	crown = Vector3.ZERO
	tilt = 0.0
	ears.fill(Vector3.ZERO)
	gaze = Vector2.ZERO
	eyes = 1.0
	smile = 0.0
	if busy:
		action = Action.NONE
		idle_delay = 4.0
		return
	if action == Action.NONE and automatic:
		idle_delay -= dt
		if idle_delay <= 0.0 and pending == Action.NONE:
			pending = next_idle
			next_idle = Action.DOZE if next_idle == Action.LISTEN else Action.LISTEN
	if pending != Action.NONE:
		action = pending
		pending = Action.NONE
		time = 0.0
		idle_delay = 5.5
	time += dt
	match action:
		Action.LISTEN:
			# Eyes dart first. One ear flicks and the opposite side rises.
			var scan := pulse(0.24,0.57,1.14,1.61)-0.73*pulse(1.26,1.62,2.06,2.62)
			var perk := pulse(0.02,0.17,0.26,0.5)+0.72*pulse(0.46,0.55,0.63,0.83)
			tilt = -0.23*scan
			crown = Vector3(0.24*scan,0.065*absf(scan),0.04*scan)
			ears[1] = Vector3(-0.105,0.108,0.025)*perk
			ears[0] = Vector3(0.11,0.088,0)*pulse(1.11,1.26,1.4,1.64)
			gaze = Vector2(0.088*(pulse(0.09,0.2,1.07,1.23)-pulse(1.11,1.3,2.12,2.38)),0.028*scan)
			eyes = 1.0-pulse(1.13,1.19,1.22,1.30)
			if time >= 2.8:
				action = Action.NONE
		Action.DOZE:
			var sleep := pulse(0.24,1.02,2.12,2.43)
			var nod := pulse(0.45,0.79,0.84,1.15)+pulse(1.33,1.81,2.06,2.37)
			var wake := pulse(2.22,2.42,2.49,2.86)
			eyes = 1.0-pulse(0.08,0.38,0.49,0.67)*0.76-pulse(0.68,0.91,2.21,2.34)+0.21*wake
			crown = Vector3(-0.086*sleep,-0.25*sleep-0.1*nod+0.105*wake,0.17*nod)
			tilt = 0.105*sleep
			gaze.y = -0.091*nod
			for i in 2:
				ears[i] = Vector3((2*i-1)*0.138,-0.081,0.109)*sleep
			if time >= 3.1:
				action = Action.NONE
		Action.WELCOME:
			var local := body.get_parent_node_3d().to_local(target) if body.get_parent_node_3d() else target
			var delta := local-body.position
			if time > 0.16 and delta.length_squared() > 0.001:
				body.rotation.y = rotate_toward(body.rotation.y,atan2(delta.x,delta.z),dt*7.8)
			var perk := pulse(0.02,0.2,0.57,0.81)
			var joy := pulse(0.63,0.92,1.88,2.28)
			var wag := sin((time-0.68)*12.5)*joy
			var nuzzle := pulse(2.01,2.38,2.62,3.13)
			smile = pulse(0.63,0.78,1.98,2.13)+pulse(2.18,2.35,2.67,2.97)
			eyes = (1.0+0.27*perk)*(1.0-smile)
			gaze.y = 0.058*perk+0.045*nuzzle
			tilt = -0.15*wag
			crown = Vector3(0.205*wag,0.145*perk-0.16*pulse(0.54,0.69,0.73,0.92)+0.105*joy*cos(time*12.5)-0.12*nuzzle,0.12*joy+0.32*nuzzle)
			for i in 2:
				ears[i] = Vector3((1-2*i)*0.077*perk-0.09*wag,0.09*perk,0.065*nuzzle)
			if time >= 3.4:
				action = Action.NONE
		Action.CAST:
			var charge := pulse(0.0,0.45,0.5,0.65)
			var thrust := pulse(0.45,0.58,0.6,0.78)
			var kick := pulse(0.58,0.73,0.85,1.36)
			crown = Vector3(0,-0.21*charge+0.13*thrust+0.04*kick,-0.13*charge+0.24*thrust-0.23*kick)
			eyes = 1.0-0.65*charge+0.18*thrust
			gaze.y = -0.04*charge
			for i in 2:
				ears[i] = Vector3((1-2*i)*0.085*charge,0.08*charge,-0.17*kick)
			if time >= 1.72:
				action = Action.NONE
