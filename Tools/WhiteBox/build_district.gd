extends SceneTree
# Rebuild only the city in the existing room, preserving its baked interior.
const ROOM = "res://Arts/Scenes/L_MainRoom/L_MainRoom.tscn"
var groups := {}
var palette={"City":"b19b84","CityNear":"92796a","CityRoof":"545564","Iron":"302f35","Brass":"ac7951","Ashlar":"c1ae94","Brick":"82584b","Slate":"444854","Tree":"4a5839","Rail":"292931","Glass":"424552","Cloud":"fff4e1","Smoke":"e6d5c1","Gold":"d6a664"}
var spheres=["Tree","Cloud","Smoke"]

var rng := RandomNumberGenerator.new()

func block(mat, x,y,z, w,h,d, angle=0.0):
	if not groups.has(mat):
		groups[mat] = []
	groups[mat].append(Transform3D(Basis(Vector3.BACK,angle).scaled_local(Vector3(w,h,d)),Vector3(x,y,z)))

func strut(a:Vector2,b:Vector2,z:float,r:float):
	var c = (a+b)/2
	block("Iron",c.x,c.y,z,a.distance_to(b)+0.04,r,r,(b-a).angle())

func house(x,y,z,w,detail):
	var wall = "CityNear" if rng.randf()<0.4 else "City"
	var d = w*0.84
	block(wall,x,(y-26)/2,z,w,y+26,d)
	block("CityRoof",x,y,z,w+0.35,0.32,d+0.4)
	var roof="Slate" if rng.randf()<0.45 else "CityRoof"
	var rise=w*rng.randf_range(0.25,0.38)
	if detail:
		for i in 9:
			block("Slate",x+(i-4)*w*0.063,y+rise/2,z+d*0.5+0.032,0.053,rise,0.08)
	for side in [-1,1]:
		var run=w*0.24
		block(roof,x+side*w*0.39,y+rise/2,z,0.18,sqrt(run*run+rise*rise),d+0.2,side*atan2(run,rise))
	block(roof,x,y+rise,z,w*0.55,0.19,d+0.24)
	for j in (24 if detail else 5):
		var steps=24 if detail else 5
		block(roof,x,y+rise*(j+0.5)/steps,z,w*(1-0.46*j/steps),rise/steps+0.008,d)
	var cx = x+w*0.31
	block("Brick",cx,y+w*0.28,z,w*0.11,w*0.44,w*0.13)
	for k in [-1,1]:
		block("Brick",cx+k*0.22,y+w*0.5+0.34,z,0.28,0.55,0.31)
	block("CityRoof",cx,y+w*0.5,z,w*0.14,0.24,w*0.16)
	if not detail: return
	var f = z+d/2
	var bays=clampi(int(w/2.38),3,6)
	for i in bays:
		var u=x+(i-(bays-1)*0.5)*w*0.89/bays
		block(wall,u,y+0.85,f-0.65,1.24,1.7,1.5)
		block("CityRoof",u,y+1.7,f-0.65,1.52,0.22,1.74)
		block("Iron",u,y+0.85,f+0.12,0.74,1.1,0.09)
		for j in 5:
			var v = y-1.75-j*3.15
			block("Glass",u,v,f,1.03,1.92,0.14)
			block(wall,u,v,f+0.09,0.09,1.94,0.1)
			block(wall,u,v+0.36,f+0.09,1.05,0.11,0.1)
			block("Ashlar",u,v-1,f+0.09,1.36,0.17,0.34)
	for j in 3:
		block("Ashlar",x,y-0.35-j*6.3,f,w+0.25,0.19,0.64)

func district():
	rng.seed = 819
	# Two streets converge below the railway. Leave a view through the centre span.
	for row in 7:
		var z=[-22,-38,-80,-107,-144,-183,-230][row]
		var centre=0.16*z+1
		for side in [-1,1]:
			var x=centre+side*(5.4 if row<3 else 2.5)
			for lot in range(3+row*2):
				var w=rng.randf_range(7.6,11.5)+row*0.63
				var y=[-7.9,-7.3,-2.8,2.3,5.8,8,12][row]+rng.randf_range(-2.4,2.1+row*0.6)
				if row<2 and lot==0: y=-7.6 if row==0 else -8.1
				house(x+side*w/2,y,z+rng.randf_range(-1.9,1.9),w,row<4)
				x+=side*(w+0.36+(4 if lot%3==2 else 0))
	for offset in [0,-4.4,4.4]:
		block("Slate" if offset==0 else "Ashlar",-5.8+offset,-24.09 if offset==0 else -23.94,-42.5,7.3 if offset==0 else 1.5,0.32,81)
		var key="Slate" if offset==0 else "Ashlar"
		var lane=groups[key].back()
		lane.basis=Basis(Vector3.UP,atan(0.16))*lane.basis
		groups[key][-1]=lane
	for i in 9:
		var z=-14-7*i
		var x=z*0.16+1
		for side in [-1,1]:
			block("Iron",x+side*3.82,-21.86,z,0.116,4.15,0.116)
			block("Gold",x+side*3.82,-19.60,z,0.45,0.59,0.45)
			block("Iron",x+side*3.82,-19.24,z,0.61,0.13,0.61)
	for i in 14:
		var z=-12-i*5.0
		for side in [-1,1]:
			var x=0.16*z+1+side*4.1
			if abs(z+58)<4: continue
			var y=rng.randf_range(-13,-8.1)
			block("Brick",x,(y-26)/2,z,0.45,y+26,0.45)
			for j in 6:
				var r=1.82+0.56*sin(i*17+j*1.9)
				block("Tree",x+sin(j+i)*1.17,y+j*0.56,z+cos(j+i)*1.16,r+0.33,r+0.51,r+0.3)
			block("Tree",x,y+1.42,z,2.64,4.54,2.65)
	for side in [-1,1]:
		for z in [32,48,79,114,153]:
			for i in 13:
				house(side*(z*0.62+9+i*12),rng.randf_range(-5,7),-z,10,i<3)
	house(-21,-1.2,-47,8.5,true)
	house(15,1,-71,9,true)
	# Bell towers with lanterns, tapering spires and pinnacles.
	for p in [Vector3(-16.8,11,-89),Vector3(10,13,-96),Vector3(-8,7,-129),Vector3(34,20,-161)]:
		var x=p.x
		var y=p.y
		var z=p.z
		block("City",x,(y-26)/2,z,4,y+26,4)
		for side in [-1,1]:
			block("Ashlar",x+side*1.91,y-2,z+2,0.34,5,0.42)
			block("Slate",x+side*1.91,y+1,z+2,0.19,2.9,0.19)
		block("Gold",x,y-3,z+2.06,1.42,1.42,0.14,PI/4)
		block("Iron",x,y-3,z+2.18,1.18,1.18,0.14,PI/4)
		block("Ashlar",x,y-2.69,z+2.3,0.093,0.65,0.1)
		block("Ashlar",x+0.23,y-3.1,z+2.3,0.52,0.1,0.1,-0.39)
		for j in 3:
			block("CityRoof",x,y-j*2,z,4.6,0.32,4.6)
			block("Iron",x+j-1,y-1,z+2,0.56,1.45,0.12)
		for j in 12:
			block("CityRoof",x,y+0.36+j*0.72,z,4.2-j*0.35,0.74,4.2-j*0.35)
		block("Iron",x,y+9,z,0.16,3,0.16)

const TRAIN_X = 1.32

func railway():
	for i in range(-8,9):
		var x=i*21.0+1.2
		block("CityNear",x,-16,-58,1.96,21,3.8)
		block("Ashlar",x,-5.65,-58,2.55,0.62,4.3)
		for z in [-56.4,-59.6]:
			for j in 20:
				var u=j*1.05
				var a=Vector2(x+u,-0.63-0.051*pow(u-10.5,2))
				var b=Vector2(a.x+1.05,-0.63-0.051*pow(u-9.45,2))
				strut(a,b,z,0.39)
				if j%2==0: strut(a,Vector2(a.x,1.46),z,0.15)
				if j%2==0: strut(a,Vector2(a.x+2.1,1.46),z,0.118)
				block("Rail",a.x,2.39,z,0.067,1.03,0.069)
			for dx in [-0.64,0.64]:
				block("Iron",x+dx,-1.9,z,0.34,7.27,0.42)
			for j in 4:
				strut(Vector2(x-0.64,-5.3+j*1.6),Vector2(x+0.64,-3.7+j*1.6),z,0.16)
				strut(Vector2(x+0.64,-5.3+j*1.6),Vector2(x-0.64,-3.7+j*1.6),z,0.16)
	for y in [1.27,2.21,2.91]:
		block("Rail",3,y,-56.4,357,0.12,0.15)
	block("Iron",3,1.7,-58,357,0.42,3.5)
	for i in 4:
		var x=TRAIN_X+9.6+i*8.8
		block("Brick",x,2.55,-56.88,8.15,0.78,0.075)
		block("Rail",x,4.62,-58,8.48,0.29,2.46)
		for j in 6:
			block("City",x-3+j*1.2,3.75,-56.84,0.82,0.94,0.1)
	for i in 6:
		block("Brass",TRAIN_X-2.45+i*0.91,3.36,-58,0.094,2.03,2.03)
	block("Rail",TRAIN_X+4,5.17,-58,3.12,0.28,2.64)
	block("City",TRAIN_X+4,4.12,-56.82,1.19,1.14,0.14)
	block("Rail",TRAIN_X-1.5,5.42,-58,1.02,0.29,1.02)
	# Broken silhouette along the plume, trailing away from the stack.
	for i in 38:
		var t=i/37.0
		var r=0.49+t*1.82
		block("Cloud",TRAIN_X-1.5+11*t*t+rng.randf_range(-0.29,0.29),5.48+t*6.6+sin(t*11)*0.47+rng.randf_range(-0.38,0.38)*r,-58+rng.randf_range(-0.43,0.43),r*1.6,r*1.22,r)
	for site in [Vector3(-16,5,-84),Vector3(22,7,-98),Vector3(-46,12,-130)]:
		block("Brick",site.x,(site.y-26)/2,site.z,1.25,site.y+26,1.25)
		block("Slate",site.x,site.y,site.z,1.56,0.42,1.56)
		for j in 14:
			var r=0.8+j*0.17
			block("Smoke",site.x+j*j*0.052,site.y+j*0.55+rng.randf_range(-0.42,0.42),site.z,r*1.3,r,r)

func _initialize():
	if DisplayServer.get_name() == "headless":
		push_error("Use a rendering device to serialize MultiMesh buffers.")
		quit(1)
		return
	var room = load(ROOM).instantiate()
	var outside = room.get_node("WhiteBox/Outside")
	var train = outside.get_node_or_null("Viaduct/Train")
	if train:
		train.owner = null
		train.reparent(outside,false)
		train.owner = room
		for child in train.get_children(): child.owner = room
	train = outside.get_node("Train")
	train.position = Vector3(TRAIN_X,1.94,-58)
	for part in train.get_children():
		if part.name.begins_with("SteamPuff"): part.visible=false
	for child in outside.get_children():
		if child.name not in ["Train","Ground","HouseBelow","Airship","Airship2","Airship3"]:
			child.free()
	outside.get_node("Airship").position = Vector3(-0.16,19.38,-96)
	outside.get_node("Airship2").position=Vector3(-20,19.5,-138)
	outside.get_node("Airship3").position=Vector3(-48,28,-155)
	outside.get_node("Airship").scale = Vector3.ONE
	for label in ["Airship","Airship2","Airship3"]:
		var ship=outside.get_node(label)
		var radius=ship.get_node("Hull").scale
		var rig=ship.get_node_or_null("Rigging")
		if rig: rig.free()
		rig=Node3D.new()
		rig.name="Rigging"
		ship.add_child(rig)
		rig.owner=room
		for j in range(-2,3):
			var ring=MeshInstance3D.new()
			var band=TorusMesh.new()
			band.outer_radius=radius.y*sqrt(1.0-pow(j*0.31,2))+0.045
			band.inner_radius=band.outer_radius-0.108
			band.rings=20
			band.ring_segments=6
			band.material=load("res://Arts/Scenes/L_MainRoom/Materials/WhiteBox/M_WB_Iron.tres")
			ring.mesh=band
			ring.position.x=j*radius.x*0.31
			ring.rotation.z=PI/2
			ring.gi_mode=GeometryInstance3D.GI_MODE_DISABLED
			ring.cast_shadow=0
			rig.add_child(ring)
			ring.owner=room
	district()
	railway()
	for mat in groups:
		var node = MultiMeshInstance3D.new()
		node.name = "District"+mat
		var mm = MultiMesh.new()
		mm.transform_format = MultiMesh.TRANSFORM_3D
		mm.mesh = BoxMesh.new()
		if mat in spheres:
			mm.mesh=SphereMesh.new()
			mm.mesh.radial_segments=12
			mm.mesh.rings=6
		var finish=StandardMaterial3D.new()
		finish.albedo_color=Color(palette[mat])
		if mat in ["CityNear","City","Ashlar","CityRoof","Slate"]:
			finish.albedo_color=finish.albedo_color.darkened(0.14)
		if mat in ["Cloud","Smoke"]:
			finish.transparency=BaseMaterial3D.TRANSPARENCY_ALPHA
			finish.albedo_color.a=0.34 if mat=="Cloud" else 0.14
			if mat=="Cloud":
				finish.emission_enabled=true
				finish.emission=Color(1,0.945,0.87)
				finish.emission_intensity=1350.0
			finish.backlight_enabled=true
			finish.backlight=Color(0.94,0.92,0.89)
		mm.mesh.material=finish
		mm.instance_count = groups[mat].size()
		for i in mm.instance_count: mm.set_instance_transform(i,groups[mat][i])
		node.multimesh = mm
		node.gi_mode = GeometryInstance3D.GI_MODE_DISABLED
		node.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		outside.add_child(node)
		node.owner = room
	var scene = PackedScene.new()
	if scene.pack(room)==OK: print("District save: ",ResourceSaver.save(scene,ROOM))
	room.free()
	quit()
