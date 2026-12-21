extends "res://Tools/WhiteBox/build_L_MainRoom.gd"
# Remodel the existing tea-room scene using the custom Godot renderer.
const GI = "res://Arts/Scenes/L_MainRoom/L_MainRoom.AyionphosGIVolume_aygi.res"
var wb: Node3D
var furniture: Node3D
var ticks := 0

func fresh(parent, label, pos=Vector3.ZERO, yaw=0):
	if parent.has_node(label): parent.get_node(label).free()
	return _group(parent,label,pos,Vector3(0,yaw,0))

func _initialize():
	if DisplayServer.get_name()=="headless":
		quit(1)
		return
	scene_root = load(SCENE_PATH).instantiate()
	wb = scene_root.get_node("WhiteBox")
	furniture = wb.get_node("Furniture")
	for file in DirAccess.get_files_at(MAT_DIR):
		if file.ends_with(".tres"):
			M[file.trim_prefix("M_WB_").trim_suffix(".tres")] = load(MAT_DIR+"/"+file)
	shell()
	workshop()
	sleeping()
	entry()
	layout()
	var sun=scene_root.get_node("Lights/Sun")
	sun.directional_shadow_max_distance=18.0
	sun.directional_shadow_split_1=0.165
	sun.directional_shadow_split_2=0.32
	sun.directional_shadow_split_3=0.53
	sun.directional_shadow_blend_splits=true
	sun.rotation_degrees=Vector3(-34,-159,0)
	sun.light_angular_distance=1.02
	sun.light_intensity_lux=70500.0
	sun.light_temperature=4720.0
	sun.shadow_bias=0.055
	sun.shadow_normal_bias=0.65
	hall()
	wardrobe()
	finish_room()
	var folios=fresh(furniture,"ChartQuiver",Vector3(-1.61,0,-1.715))
	turn(folios,"Hide",Vector3.ZERO,[[0.127,0],[0.14,0.029],[0.143,0.399],[0.146,0.429],[0.131,0.429],[0.128,0.029],[0.001,0.029]],"Leather")
	for h in [0.042,0.405]:
		torus(folios,"Binding",0.14,0.15,Vector3.UP*h,"Copper")
	for j in 4:
		var a=PI*0.5*j+0.34
		var roll=_group(folios,"Chart",Vector3(0.046*cos(a),0.032,0.046*sin(a)),Vector3(4*sin(a),0,-4*cos(a)))
		var h=[0.644,0.521,0.758,0.587][j]
		turn(roll,"Parchment",Vector3.ZERO,[[0.035,0],[0.035,h],[0.028,h],[0.028,h-0.12]],"Paper" if j!=1 else "Coat")
		cyl(roll,"Ribbon",0.036,0.021,Vector3.UP*(h-0.074),"Book")
	_set_owner_recursive(wb,scene_root)
	root.add_child(scene_root)

func _process(_delta:float)->bool:
	ticks += 1
	if ticks<10: return false
	var volume = scene_root.get_node("Lights/AyionphosGIVolume")
	volume.data = null
	volume.bake(scene_root)
	if volume.data==null: return true
	if ResourceSaver.save(volume.data,GI,ResourceSaver.FLAG_COMPRESS)!=OK: return true
	volume.data = ResourceLoader.load(GI,"AyionphosGIData",ResourceLoader.CACHE_MODE_REPLACE)
	var packed = PackedScene.new()
	if packed.pack(scene_root)==OK: print("Attic saved: ",ResourceSaver.save(packed,SCENE_PATH))
	return true

# Indexed rings shared by turned metal, folded cloth and leather cases.
func skin(p,n,rows,mat,closed=true):
	var st = SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	var count = rows[0].size()
	for row in rows:
		for v in row: st.add_vertex(v)
	for j in range(rows.size()-1):
		for i in range(count if closed else count-1):
			var a = j*count+i
			var b = j*count+(i+1)%count
			for k in [a,b,a+count,b,b+count,a+count]: st.add_index(k)
	st.generate_normals()
	st.set_material(M[mat])
	return _mi(p,n,st.commit(),Vector3.ZERO,Vector3.ZERO)

func turn(p,n,pos,profile,mat):
	var rows = []
	for pair in profile:
		var row = []
		for i in 40:
			var a = TAU*i/40
			row.append(pos+Vector3(cos(a)*pair[0],pair[1],sin(a)*pair[0]))
		rows.append(row)
	return skin(p,n,rows,mat)

func rounded(p,n,pos,size,r,mat):
	var rows=[]
	for band in [[-1,0.001,r],[-1,1,r],[-1,1,0.28*r],[-1,1,0],[1,1,0],[1,1,0.28*r],[1,1,r],[1,0.001,r]]:
		var row=[]
		var offset = [0,0,0.29,1,1,0.29,0,0][rows.size()]
		for j in 4:
			for i in 6:
				var a = (j+i/5.0)*PI/2
				var sx=1 if j==0 or j==3 else -1
				var sz=1 if j<2 else -1
				row.append(pos+Vector3((sx*(size.x/2-r)+cos(a)*(r-band[2]))*band[1],band[0]*(size.y/2-offset*r),(sz*(size.z/2-r)+sin(a)*(r-band[2]))*band[1]))
		rows.append(row)
	return skin(p,n,rows,mat)

func dial(p,pos,r):
	var g=_group(p,"Manometer",pos)
	cyl(g,"Bezel",r,r*0.5,Vector3.ZERO,"Brass",Vector3(90,0,0))
	cyl(g,"Enamel",r*0.86,0.004,Vector3(0,0,r*0.26),"Paper",Vector3(90,0,0))
	for j in 13:
		var a=deg_to_rad(-125+j*250.0/12)
		var v=Vector3(sin(a),cos(a),0)*r
		rod(g,"Tick",v*0.64+Vector3.BACK*r*0.34,v*0.79+Vector3.BACK*r*0.34,r*0.018,"Iron",6)
	rod(g,"Needle",Vector3(-0.16,-0.1,0.38)*r,Vector3(0.43,0.48,0.38)*r,r*0.037,"Iron")
	sph(g,"Hub",r*0.095,Vector3.BACK*r*0.39,"Copper")

func fern(p,pos,h):
	var g=_group(p,"Maidenhair",pos)
	for j in 7:
		var dir=Vector3(cos(j*2.4),0,sin(j*2.4))
		var last=Vector3.ZERO
		for i in range(1,9):
			var t=i/8.0
			var pt=(dir*0.32*t+Vector3.UP*(t*(1.42-j*0.09)-0.46*t*t))*h
			rod(g,"Stem",last,pt,h*0.005,"Plant",5)
			if i>2:
				for k in [-1,1]:
					var leaf=dir.cross(Vector3.UP)*k
					sph(g,"Leaflet",h*0.045*(1.25-0.6*t),pt+leaf*h*0.045,"Plant",Vector3(0.68,0.21,1.65),Vector3(k*18,-rad_to_deg(j*2.4),8))
			last=pt
	_set_gi_mode_recursive(g,GeometryInstance3D.GI_MODE_DISABLED)

func shell():
	var a=wb.get_node("Architecture")
	var g=fresh(a,"Joinery")
	var front=a.get_node("Wall_Front_Gable")
	if not front.has_node("DoorCut"):
		var cut=CSGBox3D.new()
		cut.name="DoorCut"
		cut.operation=CSGShape3D.OPERATION_SUBTRACTION
		cut.size=Vector3(0.96,2.18,0.6)
		cut.position=Vector3(0,1.06,-0.1)
		front.add_child(cut)
	for key in ["Panel_Front","Cap_Front"]:
		if a.has_node("Wainscot/"+key): a.get_node("Wainscot/"+key).free()
	for side in [-1,1]:
		box(g,"Panel",Vector3(1.67,0.92,0.028),Vector3(side*1.315,0.46,3.036),"Wainscot")
		box(g,"Rail",Vector3(1.67,0.055,0.055),Vector3(side*1.315,0.925,3.022),"WoodDark")
		for j in 4:
			box(g,"Stile",Vector3(0.036,0.90,0.04),Vector3(side*(0.66+j*0.4),0.45,3.005),"WoodDark")
		for j in 14:
			box(g,"Stile",Vector3(0.035,0.9,0.038),Vector3(side*2.111,0.45,-1.99+j*0.38),"WoodDark")
		for y in [0.06,0.84,2.52]:
			box(g,"Moulding",Vector3(0.065,0.046,5.1),Vector3(side*2.108,y,0.50),"Beam")
		for i in 9:
			var x=side*(0.13+i*0.235)
			box(g,"RoofSeam",Vector3(0.026,0.028,5.1),Vector3(x,ry(x)-0.012,0.5),"Beam",Vector3(0,0,-side*rad_to_deg(THETA)))
		for z in [-1.97,2.96]:
			var end_x=1.55 if z<0 else 1.18
			beam(g,"Brace",Vector3(side*2.06,2.12,z),Vector3(side*end_x,ry(end_x)-0.014,z),0.093,0.11,"Beam")
		for z in [-1.64,-0.93,0,1,1.8,2.51]:
			cyl(g,"PipeUnion",0.057,0.068,Vector3(side*2.03,2.38,z),"Brass",Vector3(90,0,0))
		rod(g,"Return",Vector3(side*2.03,2.38,1.85),Vector3(side*2.03,2.38,3.07),0.039,"Copper")
	wb.get_node("Windows/Window_2/Leaf_R").rotation_degrees.y=-54
	casements()
	fit_window_sill()

func workshop():
	var b=fresh(furniture,"Boiler",Vector3(-1.78,0,0.82),41)
	rounded(b,"Hearth",Vector3(0,0.029,0),Vector3(0.60,0.058,0.59),0.025,"Iron")
	cyl(b,"Firebox",0.263,0.241,Vector3.UP*0.17,"Iron")
	rounded(b,"Hatch",Vector3(0,0.174,0.252),Vector3(0.253,0.156,0.065),0.027,"Iron")
	box(b,"Latch",Vector3(0.176,0.019,0.032),Vector3(-0.036,0.17,0.294),"Brass")
	for y in [0.126,0.222]:
		cyl(b,"Hinge",0.016,0.051,Vector3(0.115,y,0.28),"Copper")
	turn(b,"CopperDrum",Vector3.ZERO,[[0.24,0.278],[0.241,0.96],[0.235,1.005],[0.20,1.04],[0.10,1.07],[0.001,1.076]],"Copper")
	for y in [0.29,0.322,0.62,0.93,0.969]:
		torus(b,"Seam",0.234,0.249 if y!=0.62 else 0.244,Vector3.UP*y,"Brass")
		for i in 24:
			sph(b,"Rivet",0.0065,Vector3(0.246*cos(i*TAU/24),y,0.246*sin(i*TAU/24)),"Copper")
	for j in 12: sph(b,"Stud",0.006,Vector3(-0.104,0.36+j*0.047,0.218),"Brass")
	turn(b,"Flue",Vector3.ZERO,[[0.104,1.055],[0.092,1.11],[0.065,1.15],[0.065,1.39],[0.082,1.42],[0.055,1.425],[0.055,1.31]],"Iron")
	for y in [1.071,1.21,1.38]: cyl(b,"Flange",0.084,0.02,Vector3.UP*y,"Iron")
	dial(b,Vector3(0.093,0.845,0.253),0.067)
	torus(b,"Capillary",0.041,0.05,Vector3(0.114,0.722,0.261),"Copper",Vector3(90,0,0))
	rod(b,"Stem",Vector3(0.093,0.773,0.257),Vector3(0.093,0.79,0.257),0.009,"Brass")
	cyl(b,"SightGlass",0.018,0.24,Vector3(-0.014,0.615,0.28),"Glass")
	for y in [0.49,0.74]:
		rod(b,"Union",Vector3(-0.014,y,0.22),Vector3(-0.014,y,0.303),0.021,"Brass")
		cyl(b,"Ferrule",0.025,0.036,Vector3(-0.014,y,0.28),"Brass")
	for v in [Vector3(-0.14,1.04,0.03),Vector3(0.146,1.025,0.02),Vector3(0.11,0.405,0.265)]:
		if v.y<1: rod(b,"Tap",v-Vector3.BACK*0.08,v,0.021,"Copper")
		cyl(b,"Stem",0.013,0.098,v+Vector3.UP*0.038,"Brass")
		torus(b,"Handwheel",0.038,0.045,v+Vector3.UP*0.084,"Brass")
		for i in 3: rod(b,"Spoke",v+Vector3.UP*0.084,v+Vector3(cos(i*TAU/3)*0.04,0.084,sin(i*TAU/3)*0.04),0.004,"Brass")
	var dp=wb.get_node("Props/DeskProps")
	for item in dp.get_children():
		if str(item.name).begins_with("Terrarium") or str(item.name).begins_with("FernFrond") or str(item.name).begins_with("Lamp_"): item.free()
	var jar=fresh(dp,"WardianCase",Vector3(-1.745,0.79,0.135),41)
	turn(jar,"WalnutBase",Vector3.ZERO,[[0.16,0.0],[0.204,0.013],[0.209,0.032],[0.19,0.047],[0.188,0.069],[0.001,0.069]],"WoodDark")
	for y in [0.022,0.065]: torus(jar,"Inlay",0.181,0.195,Vector3.UP*y,"Brass")
	cyl(jar,"Earth",0.16,0.057,Vector3.UP*0.094,"Leather")
	fern(jar,Vector3.UP*0.12,0.405)
	var profile=[[0.174,0.067],[0.174,0.412]]
	for i in range(1,13):
		var t=i*PI/24
		profile.append([0.174*cos(t),0.412+0.174*sin(t)])
	var glass=turn(jar,"BellGlass",Vector3.ZERO,profile,"Glass")
	glass.cast_shadow=0
	glass.material_override=M.Glass.duplicate()
	glass.material_override.albedo_color=Color(0.77,0.9,0.84,0.109)
	glass.material_override.metallic_specular=0.13
	sph(jar,"Pull",0.022,Vector3.UP*0.602,"Glass")
	dial(jar,Vector3(0,0.091,0.183),0.036)
	pipe(jar,"Bleed",[Vector3(0.165,0.068,0),Vector3(0.216,0.068,0),Vector3(0.216,0.151,0),Vector3(0.175,0.151,0)],0.005,"Copper")
	_set_gi_mode_recursive(jar,GeometryInstance3D.GI_MODE_DISABLED)
	var lamp=fresh(dp,"ArticulatedLamp",Vector3(-1.964,0.79,-0.96))
	turn(lamp,"Base",Vector3.ZERO,[[0.109,0],[0.109,0.018],[0.092,0.026],[0.087,0.039],[0.04,0.05],[0.021,0.077],[0.012,0.103],[0.012,0.39]],"Brass")
	for y in [0.024,0.085,0.30,0.367]: cyl(lamp,"Collar",0.021,0.011,Vector3.UP*y,"Copper")
	var joint=Vector3(0.193,0.495,0.038)
	rod(lamp,"Arm",Vector3.UP*0.383,joint,0.013,"Brass")
	for v in [Vector3.UP*0.383,joint]:
		cyl(lamp,"Pivot",0.03,0.052,v,"Brass",Vector3(90,0,0))
		cyl(lamp,"Screw",0.013,0.065,v,"Copper",Vector3(90,0,0))
	var head=_group(lamp,"Head",joint,Vector3(-17,0,24))
	cyl(head,"Socket",0.033,0.093,Vector3(0,-0.029,0),"Brass")
	turn(head,"Reflector",Vector3.ZERO,[[0.126,-0.192],[0.12,-0.153],[0.101,-0.118],[0.066,-0.087],[0.031,-0.067],[0.001,-0.067]],"Brass").cast_shadow=0
	torus(head,"RolledLip",0.121,0.13,Vector3.DOWN*0.192,"Brass",Vector3.ZERO).cast_shadow=0
	sph(head,"Bulb",0.036,Vector3.DOWN*0.182,"Bulb",Vector3(1,1.34,1)).cast_shadow=0
	for key in ["DeskLamp_Light","DeskLampSpill"]:
		dp.get_node(key).position=lamp.position+head.transform*Vector3(0,-0.211,0)
	var trim=fresh(furniture.get_node("Desk"),"Joinery")
	var desk_top=M["WoodDark"].duplicate()
	desk_top.albedo_color=Color(0.425,0.33,0.266)
	desk_top.roughness=0.36
	rounded(trim,"Worktop",Vector3(0,0.755,0),Vector3(0.823,0.065,1.87),0.022,"WoodDark").material_override=desk_top
	for y in [0.728,0.775]: box(trim,"Inlay",Vector3(0.008,0.006,1.827),Vector3(0.411,y,0),"Brass")
	var stool=fresh(furniture.get_node("Chair"),"Trim")
	torus(stool,"Welt",0.183,0.195,Vector3.UP*0.51,"Brass")
	for y in [0.395,0.463]: cyl(stool,"Collar",0.044,0.022,Vector3.UP*y,"Brass")

func sleeping():
	var bed=fresh(furniture,"Bed",Vector3(1.39,0,0.30))
	for z in [-0.98,0.98]:
		var h=1.02 if z<0 else 0.831
		for x in [-0.48,0.48]:
			rod(bed,"Post",Vector3(x,0,z),Vector3(x,h-0.082,z),0.024,"Brass")
			for y in [0.034,0.26,0.326,h-0.118]:
				cyl(bed,"Ferrule",0.031,0.032,Vector3(x,y,z),"Brass")
			var last=Vector3(x,h-0.082,z)
			for j in range(1,10):
				var t=j*PI/18
				var pt=Vector3(sign(x)*(0.398+0.082*cos(t)),h-0.082+0.082*sin(t),z)
				rod(bed,"Bend",last,pt,0.024,"Brass",16)
				sph(bed,"Joint",0.024,pt,"Brass")
				last=pt
		rod(bed,"Crown",Vector3(-0.398,h,z),Vector3(0.398,h,z),0.024,"Brass",24)
		rod(bed,"Rail",Vector3(-0.48,0.334,z),Vector3(0.48,0.334,z),0.019,"Brass")
		for i in 6:
			var x=(i-2.5)*0.137
			rod(bed,"Spindle",Vector3(x,0.334,z),Vector3(x,h,z),0.011,"Brass")
			for y in [0.334,0.382,h-0.077,h]:
				sph(bed,"Casting",0.027 if y==h else 0.022,Vector3(x,y,z),"Brass")
				cyl(bed,"Lip",0.022,0.008,Vector3(x,y-0.017,z),"Brass")
	for x in [-0.46,0.46]: box(bed,"Base",Vector3(0.035,0.086,1.96),Vector3(x,0.29,0),"Iron")
	rounded(bed,"Mattress",Vector3(0,0.425,0),Vector3(0.9,0.19,1.90),0.065,"Fabric")
	rounded(bed,"Pillow",Vector3(0,0.603,-0.696),Vector3(0.70,0.183,0.397),0.089,"Fabric")
	var rows=[]
	for j in 45:
		var row=[]
		for i in 49:
			var u=(i-24)/24.0
			var v=j/44.0
			var a=abs(u)
			var drop=maxf(0,(a-0.73)/0.27)
			var x=sign(u)*(minf(a,0.73)*0.611+0.064*sin(drop*1.58))
			var y=0.598+0.046*cos(u*2.5)-0.315*drop*drop
			y+=0.018*sin(18*v+u*5)+0.013*cos(32*v-u*4)+0.009*cos(22*u+v*10)
			y+=0.055*exp(-pow((v-0.072)*22,2))
			row.append(Vector3(x+0.013*drop*sin(v*24),y,-0.502+1.405*v+0.031*sin(u*6+v*3)))
		rows.append(row)
	rounded(bed,"Filling",Vector3(0,0.552,0.204),Vector3(0.921,0.107,1.416),0.047,"Fabric")
	var quilt=skin(bed,"Duvet",rows,"Fabric",false)
	quilt.material_override=M.Fabric.duplicate()
	quilt.material_override.cull_mode=BaseMaterial3D.CULL_DISABLED
	for j in [0,44]:
		for i in 48: rod(bed,"BoundEdge",rows[j][i],rows[j][i+1],0.012,"Fabric",6)
	# A folded wool throw follows the duvet folds, with a longer fall on the aisle side.
	var blanket=[]
	for j in range(25,41):
		var strip=[]
		for i in 49:
			var pt=rows[j][i]
			var fall=clampf((7.0-i)/7.0,0,1)
			var right=clampf((i-41.0)/7.0,0,1)
			pt.x+=-0.026*fall+0.016*right
			pt.y+=0.024+0.007*cos(j*1.5+i*0.23)-0.146*fall*fall
			strip.append(pt)
		blanket.append(strip)
	var throw_mesh=skin(bed,"WoolThrow",blanket,"Fabric",false)
	throw_mesh.material_override=quilt.material_override.duplicate()
	throw_mesh.material_override.albedo_color=Color(0.39,0.22,0.19)
	for j in [0,15]:
		for i in 48: rod(bed,"Piping",blanket[j][i],blanket[j][i+1],0.005,"Coat",6)
	var cab=furniture.get_node("Cabinet")
	for c in cab.get_children():
		if str(c.name).begins_with("Door") or c.name in ["GlassDoors","Cornice","Side","Side2"]: c.free()
	var bay=fresh(cab,"Bay")
	for panel in cab.get_children():
		if str(panel.name).begins_with("LowerDoor"):
			for dx in [-0.109,0.109]:
				box(bay,"Beading",Vector3(0.013,0.46,0.009),panel.position+Vector3(dx,0,0.013),"WoodDark")
			for dy in [-0.225,0.225]:
				box(bay,"Beading",Vector3(0.23,0.014,0.009),panel.position+Vector3(0,dy,0.013),"WoodDark")
	for i in 3:
		var z=Vector3(-0.192+i*0.141,1.442,0.117)
		var h=[0.16,0.111,0.206][i]
		cyl(bay,"Apothecary",0.041,h,z+Vector3.UP*h/2,["Copper","Leather","Felt"][i])
		cyl(bay,"Label",0.042,h*0.38,z+Vector3.UP*h/2,"Paper")
		cyl(bay,"Lid",0.044,0.019,z+Vector3.UP*h,"Brass")
	for i in 3:
		box(bay,"Journal",Vector3(0.051,0.23-i*0.024,0.134),Vector3(0.074+0.061*i,1.164-i*0.012,0.044),"Leather",Vector3(0,0,-3))
	for x in [-0.30,0.30]:
		box(bay,"Return",Vector3(0.022,1.1,0.267),Vector3(x,1.24,-0.061),"WoodDark")
		var wing=_group(bay,"Bevel",Vector3(sign(x)*0.252,1.24,0.136),Vector3(0,sign(x)*53,0))
		box(wing,"Pane",Vector3(0.16,1.054,0.012),Vector3.ZERO,"Glass")
		for dx in [-0.077,0.077]: box(wing,"Stile",Vector3(0.022,1.08,0.03),Vector3(dx,0,0),"WoodDark")
	for x in [-0.102,0.102]:
		box(bay,"Glass",Vector3(0.197,1.036,0.011),Vector3(x,1.24,0.203),"Glass")
		box(bay,"Stile",Vector3(0.019,1.075,0.03),Vector3(sign(x)*0.011,1.24,0.207),"WoodDark")
		rod(bay,"Grip",Vector3(sign(x)*0.033,1.125,0.231),Vector3(sign(x)*0.033,1.245,0.231),0.009,"Brass")
	for y in [0.697,1.771,1.825,1.861]:
		rounded(bay,"Cornice",Vector3(0,y,0.008),Vector3(0.67 if y<1.85 else 0.715,0.041,0.455),0.018,"WoodDark")
	for i in 7:
		box(bay,"Folio",Vector3(0.048,0.222+i%3*0.031,0.161),Vector3(i*0.054-0.182,0.827+i%3*0.0155,0.046),["Leather","Felt","Book"][i%3],Vector3(0,0,4))

func entry():
	var g=fresh(wb,"Entry",Vector3(0,0,3.05),180)
	for x in [-0.502,0.502]:
		box(g,"Jamb",Vector3(0.095,2.18,0.26),Vector3(x,1.09,-0.073),"Beam")
		box(g,"Trim",Vector3(0.045,2.18,0.049),Vector3(x,1.09,0.069),"WoodDark")
	box(g,"Lintel",Vector3(1.16,0.141,0.268),Vector3(0,2.161,-0.071),"Beam")
	box(g,"Saddle",Vector3(0.952,0.022,0.245),Vector3(0,0.011,-0.085),"Brass")
	var door=_group(g,"DoorHinge",Vector3(-0.45,0,-0.035))
	box(door,"Door",Vector3(0.898,2.065,0.066),Vector3(0.45,1.056,0),"WoodDark")
	for x in [0.24,0.66]:
		for y in [0.49,1.283]:
			rounded(door,"Inset",Vector3(x,y,0.038),Vector3(0.346,0.685,0.027),0.012,"Wainscot")
			for dx in [-0.17,0.17]: box(door,"Moulding",Vector3(0.024,0.715,0.029),Vector3(x+dx,y,0.056),"Beam")
			for dy in [-0.346,0.346]: box(door,"Moulding",Vector3(0.36,0.025,0.029),Vector3(x,y+dy,0.056),"Beam")
	for y in [0.24,1.04,1.9]:
		cyl(door,"Hinge",0.022,0.145,Vector3(0,y,0.05),"Brass")
		box(door,"Strap",Vector3(0.203,0.042,0.015),Vector3(0.102,y,0.078),"Iron")
	box(door,"Lock",Vector3(0.098,0.223,0.03),Vector3(0.804,0.97,0.081),"Brass")
	sph(door,"Knob",0.041,Vector3(0.804,1.008,0.123),"Brass")
	dial(door,Vector3(0.45,1.86,0.066),0.123)
	var chest=_group(g,"TravelCase",Vector3(-1.32,0,1.439),Vector3(0,170,0))
	rounded(chest,"Base",Vector3(0,0.126,0),Vector3(0.743,0.237,0.446),0.047,"Leather")
	rounded(chest,"Lid",Vector3(0,0.302,0),Vector3(0.745,0.11,0.448),0.041,"Leather")
	for x in [-0.239,0.239]:
		box(chest,"Hasp",Vector3(0.069,0.099,0.018),Vector3(x,0.236,0.228),"Brass")
		sph(chest,"Key",0.014,Vector3(x,0.224,0.241),"Iron")
		for z in [-0.17,0.17]: cyl(chest,"Foot",0.025,0.022,Vector3(x,0.011,z),"Brass")
		box(chest,"Band",Vector3(0.044,0.009,0.382),Vector3(x,0.359,0),"WoodDark")
	pipe(chest,"Grip",[Vector3(-0.102,0.183,0.22),Vector3(-0.082,0.164,0.29),Vector3(0.082,0.164,0.29),Vector3(0.102,0.183,0.22)],0.014,"Leather")
	var bag=_group(g,"Satchel",Vector3(1.435,0.002,0.4),Vector3(0,14,0))
	rounded(bag,"Gusset",Vector3(0,0.179,0),Vector3(0.325,0.356,0.152),0.047,"Leather")
	rounded(bag,"Pocket",Vector3(0,0.131,0.078),Vector3(0.282,0.206,0.052),0.025,"WoodDark")
	rounded(bag,"Flap",Vector3(0,0.269,0.079),Vector3(0.316,0.185,0.068),0.033,"Leather")
	box(bag,"Tongue",Vector3(0.038,0.184,0.013),Vector3(0,0.177,0.119),"Leather")
	torus(bag,"Buckle",0.023,0.029,Vector3(0,0.169,0.127),"Brass",Vector3(90,0,0))
	pipe(bag,"Handle",[Vector3(-0.08,0.35,0),Vector3(-0.062,0.402,0),Vector3(0.062,0.402,0),Vector3(0.08,0.35,0)],0.011,"Leather")
	for side in [-1,1]:
		torus(bag,"Link",0.014,0.019,Vector3(side*0.165,0.298,0),"Brass",Vector3(90,0,0))
	box(g,"PegRail",Vector3(1.025,0.121,0.067),Vector3(1.291,1.55,0.052),"WoodDark")
	for i in 5: rod(g,"Peg",Vector3(0.90+i*0.193,1.55,0.075),Vector3(0.90+i*0.193,1.61,0.164),0.017,"Brass")
	var light=OmniLight3D.new()
	light.name="EntryLight"
	g.add_child(light)
	light.position=Vector3(-1.12,1.85,0.265)
	light.light_intensity_lumens=16200
	light.light_temperature=2920
	light.omni_range=3.2
	light.light_specular=0.08
	sph(g,"Opal",0.092,light.position,"Bulb",Vector3(1,1.4,1)).cast_shadow=0
	for y in [1.72,1.98]: cyl(g,"Cap",0.105,0.045,Vector3(-1.12,y,0.265),"Brass").cast_shadow=0
	rod(g,"Bracket",Vector3(-1.12,1.98,0),Vector3(-1.12,1.98,0.265),0.022,"Brass")
	
	var fill=OmniLight3D.new()
	fill.name="LandingBounce"
	g.add_child(fill)
	fill.position=Vector3(0.85,1.56,1.16)
	fill.light_intensity_lumens=12500
	fill.light_color=Color(1,0.887,0.762)
	fill.light_specular=0.14
	fill.light_indirect_energy=0
	fill.omni_range=3.2
	for i in 3:
		var x=0.90+i*0.193
		torus(g,"Ring",0.037,0.045,Vector3(x,1.543,0.127),"Brass",Vector3(90,0,0))
		rod(g,"Key",Vector3(x,1.51,0.129),Vector3(x,1.36+i*0.032,0.129),0.009,"Brass")
		box(g,"Bit",Vector3(0.036,0.024,0.016),Vector3(x+0.012,1.381+i*0.032,0.129),"Brass")
	for j in 6:
		var a=j*TAU/6
		rod(g,"Cage",Vector3(-1.12+0.1*cos(a),1.71,0.265+0.1*sin(a)),Vector3(-1.12+0.1*cos(a),1.99,0.265+0.1*sin(a)),0.006,"Iron")
	for y in [1.775,1.93]: torus(g,"CageBand",0.097,0.104,Vector3(-1.12,y,0.265),"Iron")
	var rack=_group(g,"HatShelf",Vector3(1.291,1.764,0.16))
	box(rack,"Shelf",Vector3(1.09,0.047,0.31),Vector3.ZERO,"WoodDark")
	for x in [-0.413,0.413]: rod(rack,"Bracket",Vector3(x,-0.22,-0.127),Vector3(x,-0.017,0.114),0.014,"Brass")
	cyl(rack,"Brim",0.192,0.016,Vector3(0.171,0.037,0),"Felt")
	cyl(rack,"Crown",0.12,0.155,Vector3(0.171,0.12,0),"Felt",Vector3.ZERO,0.133)
	cyl(rack,"Hatband",0.124,0.04,Vector3(0.171,0.071,0),"Leather")
	for i in 3:
		rounded(rack,"Atlas",Vector3(-0.249,0.053+i*0.058,0),Vector3(0.28,0.057,0.214),0.009,["Book","Leather","WoodDark"][i])
	# The entrance wall carries the return line from the workshop.
	pipe(g,"Heating",[Vector3(-1.86,0,0.097),Vector3(-1.86,2.29,0.097),Vector3(-1.74,2.407,0.097),Vector3(1.74,2.407,0.097),Vector3(1.86,2.29,0.097),Vector3(1.86,0,0.097)],0.041,"Copper")
	for x in [-1.86,1.86]:
		for y in [0.091,0.98,1.45,2.21]:
			cyl(g,"Clamp",0.059,0.047,Vector3(x,y,0.097),"Brass")
	for x in [-1.31,-0.62,0.62,1.31]:
		cyl(g,"Coupling",0.053,0.067,Vector3(x,2.407,0.097),"Brass",Vector3(0,0,90))
	var wall=wb.get_node("Props/LeftWall")
	var details=fresh(wall,"Ephemera")
	for poster in wall.get_children():
		if not str(poster.name).begins_with("Blueprint"): continue
		var page=_group(details,"StarChart",poster.position+Vector3(0.004,0,0),poster.rotation_degrees)
		if poster.name in ["Blueprint2","Blueprint5","Blueprint6"]:
			page.rotation_degrees.x=5 if poster.name=="Blueprint5" else -4
			var note=poster.mesh.size
			poster.rotation_degrees.x=page.rotation_degrees.x
			for i in 6:
				box(page,"Line",Vector3(0.001,0.003,note.z*(0.47+0.12*sin(i*3.4))),Vector3(0.001,note.y*(0.28-0.081*i),0.019),"Coat")
			box(page,"Clip",Vector3(0.008,0.028,0.037),Vector3(0.002,note.y*0.477,0),"Brass")
			continue
		var r=poster.mesh.size.z*0.32
		for scale_r in [0.39,0.81,1]:
			torus(page,"Orbit",r*scale_r-0.0017,r*scale_r,Vector3.ZERO,"Leather",Vector3(0,0,90))
		for k in 5:
			var a=k*TAU/5+poster.position.y*4
			var b=a+TAU*(1 if poster.position.y<1.5 else 2)/5
			rod(page,"Chord",Vector3(0,sin(a),cos(a))*r,Vector3(0,sin(b),cos(b))*r,0.00165,"WoodDark",5)
		for z in [-r,r]: sph(page,"Tack",0.006,Vector3(0,poster.mesh.size.y*0.436,z),"Brass")
	library(wall)
	_set_gi_mode_recursive(details,GeometryInstance3D.GI_MODE_DISABLED)
	var curtains=wb.get_node("Windows/Curtains")
	for label in ["Curtain_Left","Curtain_Right_Blowing"]:
		if curtains.has_node(label): curtains.get_node(label).free()
	for part in curtains.get_children():
		if part.name.begins_with("Rod") or part.name.begins_with("Finial"):
			part.position.y=2.978
			if part.name=="Rod":
				part.scale.y=1.0
				part.position.z=-1.824
			elif part.name.begins_with("Finial"):
				part.position.x=sign(part.position.x)*1.44
				part.position.z=-1.824
			else:
				part.position.x=sign(part.position.x)*1.37
				part.position.z=-1.937
				part.scale.z=0.226/0.14
	var ties=fresh(curtains,"Tieback")
	M["Voile"]=M["Curtain"].duplicate()
	M["Voile"].albedo_color=Color(1,0.97,0.926,0.45)
	M["Voile"].emission_intensity=285.0
	for side in [-1,1]:
		var rows=[]
		for j in 81:
			var t=j/80.0
			var gather=smoothstep(0.0,0.651,t)-0.38*smoothstep(0.651,1.0,t)
			var breeze=smoothstep(0.08,1.12,t)
			var row=[]
			for i in 97:
				var u=i/96.0
				var phase=u*TAU*8+0.43*sin(16*u+4*t)+side*t*1.3
				var fold=cos(phase)+0.22*sin(phase*2.0)
				var x=1.194+0.156*gather+(u-0.5)*(0.452-0.36*gather)
				var y=2.952-t*2.825+0.015*t*t*fold
				var z=-1.902+0.051*fold*(1-0.83*gather)+0.031*sin(t*PI)
				if side>0:
					x=1.194+0.266*breeze+0.105*sin(t*TAU-0.1)*t+(u-0.5)*(0.452+0.19*breeze)
					y+=t*t*(0.36+0.32*u+0.077*sin(7*u))
					z+=breeze*(0.51+0.125*sin(t*5+u*3))+0.025*t*fold
				x-=0.026*(1.0-smoothstep(0.0,0.245,t))
				z=lerp(-1.824,z,smoothstep(0.0,0.24,t))
				row.append(Vector3(side*x,y,z))
			rows.append(row)
		for i in range(0,97,12):
			torus(ties,"Runner",0.023,0.03,rows[0][i]+Vector3.UP*0.026,"Brass",Vector3(0,0,90))
		var cloth=skin(curtains,"Curtain_Left" if side<0 else "Curtain_Right_Blowing",rows,"Voile",false)
		cloth.gi_mode=GeometryInstance3D.GI_MODE_DISABLED
		cloth.cast_shadow=0
		for k in [0,95]:
			var hem=[]
			for row in rows: hem.append([row[k]+Vector3.BACK*0.001,row[k+1]+Vector3.BACK*0.001])
			skin(ties,"Selvedge",hem,"Curtain",false).cast_shadow=0
		skin(ties,"Hem",[rows[79],rows[80]],"Curtain",false).cast_shadow=0
	for j in 24:
		var a=TAU*j/24
		var b=TAU*(j+1)/24
		rod(ties,"Braid",Vector3(-1.35+0.056*cos(a),1.112,-1.872+0.03*sin(a)),Vector3(-1.35+0.056*cos(b),1.112,-1.872+0.03*sin(b)),0.008,"Brass")
	rod(ties,"Hook",Vector3(-1.393,1.112,-2.05),Vector3(-1.393,1.112,-1.882),0.009,"Brass")
	rod(ties,"Cord",Vector3(-1.35,1.112,-1.84),Vector3(-1.326,0.985,-1.823),0.004,"Coat")
	cyl(ties,"Tassel",0.019,0.068,Vector3(-1.326,0.952,-1.823),"Coat",Vector3.ZERO,0.006)

	var phone_shift=1.348-wall.get_node("Phone_Box").position.z
	for part in wall.get_children():
		if str(part.name).begins_with("Phone_"): part.position.z+=phone_shift
	pipe(details,"Cord",[Vector3(-2.06,1.475,1.256),Vector3(-2.033,1.238,1.252),Vector3(-2.034,1.19,1.311),Vector3(-2.057,1.232,1.369),Vector3(-2.085,1.442,1.357)],0.006,"Iron")
	var dp=wb.get_node("Props/DeskProps")
	for i in 3:
		dp.get_node(["Book","Book2","Book3"][i]).position=Vector3(-1.563,0.81+i*0.04,-1.259)
	discard(dp,["Condenser_Coil"])
	var kit=fresh(dp,"SpecimenStation",Vector3(-1.92,0.79,-0.26))
	for y in [0.018,0.334]:
		cyl(kit,"Cap",0.042,0.029,Vector3.UP*y,"Brass")
	var last=Vector3(0.039,0.041,0)
	for i in range(1,81):
		var t=i/80.0
		var pt=Vector3(0.039*cos(TAU*5*t),0.041+t*0.27,0.039*sin(TAU*5*t))
		rod(kit,"Winding",last,pt,0.004,"Copper",8)
		last=pt
	pipe(kit,"Tube",[Vector3.UP*0.34,Vector3.UP*0.388,Vector3(0.17,0.388,0.08),Vector3(0.17,0.23,0.08)],0.006,"Copper")
	cyl(kit,"Stopper",0.019,0.03,Vector3(0.17,0.232,0.08),"Leather")
	for i in 3:
		cyl(kit,"VialCap",0.014,0.024,Vector3(-0.04,0.181,-0.33+i*0.07),"WoodDark")
	_set_gi_mode_recursive(kit,GeometryInstance3D.GI_MODE_DISABLED)
	var notes=fresh(dp,"Journal",Vector3(-1.625,0.798,-0.699),-9)
	for side in [-1,1]:
		var page=_group(notes,"Page",Vector3(0,0,side*0.096),Vector3(side*5,0,0))
		rounded(page,"Cover",Vector3(0,0.012,0),Vector3(0.266,0.02,0.195),0.008,"Leather")
		rounded(page,"Paper",Vector3(0,0.029,0),Vector3(0.252,0.024,0.183),0.009,"Paper")
		for i in 8:
			box(page,"Rule",Vector3(0.002,0.001,0.115+0.019*sin(i*5)),Vector3(i*0.024-0.084,0.0415,0),"Leather")
	var ink=_group(notes,"Ink",Vector3(0.148,0.0,-0.21))
	cyl(ink,"Bottle",0.039,0.058,Vector3.UP*0.029,"Iron")
	torus(ink,"Lip",0.019,0.029,Vector3.UP*0.062,"Brass")
	rod(ink,"Quill",Vector3.UP*0.044,Vector3(0.063,0.30,0.048),0.003,"Paper")
	sph(ink,"Feather",0.028,Vector3(0.048,0.245,0.039),"Felt",Vector3(0.45,3.13,1),Vector3(12,0,-14))
	var right=wb.get_node("Props/Blueprint_Right")
	var compass=fresh(wb.get_node("Props"),"Navigation",right.position-Vector3(0.006,0,0))
	for r in [0.034,0.087,0.112]: torus(compass,"Compass",r-0.002,r,Vector3.ZERO,"Leather",Vector3(0,0,90))
	for i in 8:
		var a=i*TAU/8
		rod(compass,"Ray",Vector3.ZERO,Vector3(0,cos(a),sin(a))*0.129,0.0019,"Leather",6)
	_set_gi_mode_recursive(notes,GeometryInstance3D.GI_MODE_DISABLED)

func discard(parent,names):
	for key in names:
		if parent.has_node(key): parent.get_node(key).free()

func layout():
	var nook=furniture.get_node("TeaCorner")
	discard(nook,["Orrery"])
	discard(furniture,["Nightstand"])
	furniture.get_node("Staff").position=Vector3(0.065,0,0.47)
	nook.get_node("PedestalTable").position=Vector3(-0.059,0,-1.512)
	var seat=nook.get_node("ReadingChair")
	seat.rotation_degrees=Vector3(0,90,0)
	seat.position=Vector3(0.538,0,-1.562)
	furniture.get_node("Chair").position=Vector3(-1.06,0,-0.123)
	var c=furniture.get_node("Cabinet")
	c.rotation_degrees=Vector3(0,-90,0)
	c.position=Vector3(1.894,0,-1.512)
	discard(c,["HatBrim","HatConeLower","HatConeTip"])
	var top=fresh(c,"Archives",Vector3.UP*1.882)
	for j in 3:
		var book=_group(top,"Ledger",Vector3(-0.091,0.03+j*0.058,0),Vector3(0,8-j*9,0))
		rounded(book,"Binding",Vector3.ZERO,Vector3(0.326,0.058,0.252),0.012,["Leather","Felt","Book"][j])
		box(book,"PageBlock",Vector3(0.301,0.036,0.244),Vector3(0,0,0.008),"Paper")
	for i in 2:
		var v=Vector3(0.152+i*0.083,0.04,0)
		cyl(top,"Chart",0.037,0.315,v,"Paper",Vector3(90,0,0))
		cyl(top,"Tie",0.039,0.027,v,"Leather",Vector3(90,0,0))
	var hooks=furniture.get_node("CoatHooks")
	discard(hooks,["HatBrim","HatCrown","GoggleL","GoggleR"])
	var peg=fresh(hooks,"PegExtension")
	box(peg,"Rail",Vector3(0.028,0.075,0.26),Vector3(2.136,1.72,-0.96),"WoodDark")
	rod(peg,"HatPeg",Vector3(2.136,1.72,-0.9),Vector3(2.013,1.822,-0.9),0.014,"Brass")
	var hat=fresh(hooks,"TravellersHat",Vector3(2.032,1.812,-0.824))
	hat.rotation_degrees=Vector3(-7,-21,73)
	var rows=[]
	for band in [[0.001,-0.013],[0.23,-0.008],[0.236,0.004],[0.13,0.023],[0.123,0.076],[0.083,0.167],[0.055,0.24],[0.023,0.305],[0.003,0.323]]:
		var row=[]
		for j in 48:
			var t=TAU*j/48
			var r=band[0]
			var y=band[1]
			row.append(Vector3(r*cos(t)+0.088*pow(maxf(0,y*3),4),y+0.022*sin(3*t)*pow(r/0.23,3),r*1.08*sin(t)))
		rows.append(row)
	skin(hat,"Felt",rows,"Felt")
	cyl(hat,"Band",0.133,0.049,Vector3.UP*0.053,"Leather",Vector3.ZERO,0.125)
	for side in [-1,1]:
		var lens=_group(hat,"Goggle",Vector3(side*0.046,0.059,0.125),Vector3(-10,side*16,0))
		cyl(lens,"Lens",0.036,0.026,Vector3.ZERO,"Iron",Vector3(90,0,0))
		torus(lens,"Bezel",0.032,0.041,Vector3.BACK*0.014,"Brass",Vector3(90,0,0))
	rod(hat,"Bridge",Vector3(-0.016,0.06,0.144),Vector3(0.016,0.06,0.144),0.006,"Brass")
	var desk=furniture.get_node("Desk")
	discard(desk,["UnderPipes","Valve","Knob","Knob2","Knob3","CenterDrawer"])
	for child in desk.get_children():
		if str(child.name).begins_with("Dial"): child.free()
	var trim=desk.get_node("Joinery")
	for child in trim.get_children():
		if child.name!="Worktop" and not str(child.name).begins_with("Inlay"): child.free()
	for z in [-0.073,0.51]:
		rounded(trim,"Drawer",Vector3(0.37,0.671,z),Vector3(0.032,0.108,0.566),0.008,"Wainscot")
		for side in [-1,1]:
			rod(trim,"Mount",Vector3(0.38,0.67,z+side*0.058),Vector3(0.412,0.67,z+side*0.058),0.008,"Brass")
		rod(trim,"Grip",Vector3(0.412,0.67,z-0.063),Vector3(0.412,0.67,z+0.063),0.011,"WoodDark")
	for y in [0.17,0.39,0.61]:
		rod(trim,"Pull",Vector3(0.365,y,-0.62),Vector3(0.397,y,-0.62),0.009,"Brass")
		sph(trim,"Button",0.018,Vector3(0.397,y,-0.62),"WoodDark")
	box(trim,"Stretcher",Vector3(0.063,0.078,1.22),Vector3(-0.306,0.142,0.232),"WoodDark")
	var wall=wb.get_node("Props/LeftWall")
	for item in wall.get_children():
		if str(item.name).begins_with("Sconce"): item.free()
	var plumbing=wb.get_node("Pipes")
	discard(plumbing,["Pipe_OverheadMain","FloorFlange","Valve_Back"])
	var lines=fresh(plumbing,"Distribution")
	discard(wb.get_node("Entry/HatShelf"),["Brim","Crown","Hatband"])
	discard(plumbing,["RightWallWheel","RightWallWheelStem"])
	pipe(lines,"ValveDrop",[Vector3(2.03,2.38,0.218),Vector3(2.03,1.842,0.218),Vector3(2.144,1.842,0.218)],0.021,"Copper")
	rod(lines,"ValveStem",Vector3(2.03,1.842,0.218),Vector3(1.948,1.842,0.218),0.012,"Brass")
	torus(lines,"Wheel",0.061,0.075,Vector3(1.948,1.842,0.218),"Iron",Vector3(0,0,90))
	for i in 4:
		rod(lines,"WheelSpoke",Vector3(1.948,1.842,0.218),Vector3(1.948,1.842+0.066*cos(i*PI/2),0.218+0.066*sin(i*PI/2)),0.005,"Brass")
	var boiler=furniture.get_node("Boiler")
	discard(boiler,["Exhaust"])
	var bottom=boiler.position+Vector3.UP*1.382
	pipe(lines,"BoilerRiser",[bottom,Vector3(-1.78,2.225,0.82),Vector3(-1.78,2.38,0.82),Vector3(-2.03,2.38,0.82)],0.054,"Iron")
	cyl(lines,"Tee",0.074,0.202,Vector3(-2.03,2.38,0.82),"Brass",Vector3(90,0,0))
	for y in [1.485,1.939,2.294]:
		cyl(lines,"Flange",0.071,0.034,Vector3(-1.78,y,0.82),"Copper")
	roof_network(lines)
	_set_gi_mode_recursive(lines,GeometryInstance3D.GI_MODE_DISABLED)
	finishing()

func finishing():
	var rugs=fresh(wb,"Rugs")
	rounded(rugs,"Doormat",Vector3(0,0.007,2.715),Vector3(0.886,0.012,0.474),0.005,"Leather")
	for i in 17:
		box(rugs,"Rib",Vector3(0.805,0.003,0.009),Vector3(0,0.014,2.524+i*0.024),"Felt")
	var rug=_group(rugs,"HearthRug",Vector3(0.226,0,0.186))
	M["Wool"]=M["Book"].duplicate()
	M["Wool"].resource_name="OatWool"
	M["Wool"].albedo_color=Color(0.46,0.391,0.313)
	rug.scale=Vector3(1.035,1,1.14)
	rounded(rug,"Ground",Vector3(0,0.008,0),Vector3(1.18,0.014,1.68),0.006,"Wool")
	for inset in [0.039,0.066,0.13]:
		var color="Paper" if inset==0.066 else "Book"
		var w=0.59-inset
		var d=0.84-inset
		var thickness=0.006 if inset==0.066 else 0.018
		for side in [-1,1]:
			box(rug,"Border",Vector3(thickness,0.002,2*d),Vector3(side*w,0.016,0),color)
			box(rug,"Border",Vector3(2*w,0.002,thickness),Vector3(0,0.016,d*side),color)
	for side in [-1,1]:
		for i in 43:
			box(rug,"Fringe",Vector3(0.013,0.004,0.059),Vector3(i*0.026-0.546,0.006,side*0.864),"Coat")
		for i in 11:
			box(rug,"Lozenge",Vector3(0.032,0.003,0.032),Vector3(side*0.493,0.016,-0.636+i*0.127),"Coat",Vector3(0,45,0))
	for z in [-0.433,0,0.433]:
		var motif=_group(rug,"CompassRose",Vector3(0,0,z),Vector3(0,45,0))
		for i in 3:
			var w=[0.293,0.261,0.202][i]
			box(motif,"Field",Vector3(w,0.001,w),Vector3(0,0.016+i*0.0012,0),["Felt","Coat","Leather"][i])
		for i in 8:
			var ray=_group(motif,"Ray",Vector3.ZERO,Vector3(0,i*45,0))
			box(ray,"Point",Vector3(0.012,0.001,0.074),Vector3(0,0.020,0.052),"Coat")
	_set_gi_mode_recursive(rugs,GeometryInstance3D.GI_MODE_DISABLED)
	var coat=furniture.get_node("CoatHooks")
	discard(coat,["CoatShoulders","CoatBody","CoatSleeve"])
	apprentice_coat()
	var chair=furniture.get_node("Chair")
	for child in chair.get_children(): child.free()
	cyl(chair,"SeatPan",0.207,0.047,Vector3.UP*0.467,"WoodDark")
	sph(chair,"Pad",0.202,Vector3.UP*0.49,"Leather",Vector3(1,0.183,1))
	torus(chair,"Welt",0.193,0.202,Vector3.UP*0.496,"Copper")
	for side in [-1,1]:
		for dx in [-1,1]:
			rod(chair,"Foot",Vector3(dx*0.16,0.016,side*0.157),Vector3(dx*0.112,0.45,side*0.106),0.023,"WoodDark")
			cyl(chair,"Ferrule",0.025,0.038,Vector3(dx*0.16,0.019,side*0.157),"Brass")
		rod(chair,"Tie",Vector3(-0.145,0.176,side*0.138),Vector3(0.145,0.176,side*0.138),0.012,"Iron")
		rod(chair,"Rung",Vector3(side*0.143,0.207,-0.135),Vector3(side*0.143,0.207,0.135),0.014,"WoodDark")
	var bag=wb.get_node("Entry/Satchel")
	pipe(bag,"Strap",[Vector3(-0.165,0.298,0),Vector3(-0.207,0.148,0.018),Vector3(-0.197,0.014,0.089),Vector3(-0.092,0.01,0.13),Vector3(0.181,0.01,0.123),Vector3(0.209,0.119,0.055),Vector3(0.165,0.298,0)],0.011,"Leather")
	for side in [-1,1]:
		for y in [0.063,0.289]:
			sph(bag,"Stud",0.008,Vector3(side*0.123,y,0.109),"Brass")
	_set_gi_mode_recursive(chair,GeometryInstance3D.GI_MODE_DISABLED)

	var staff=fresh(furniture,"Staff",Vector3(1.956,0.012,1.61))
	staff.rotation_degrees=Vector3(-13,0,-2.4)
	turn(staff,"Shaft",Vector3.ZERO,[[0.018,0],[0.013,0.32],[0.018,1.09],[0.023,1.29],[0.019,1.44],[0.032,1.478]],"WoodDark")
	for y in [0.022,0.075,1.085,1.121,1.315,1.425,1.473]:
		cyl(staff,"Ferrule",0.032 if y>1.2 else 0.023,0.025,Vector3.UP*y,"Brass")
	for i in 9:
		torus(staff,"Binding",0.018,0.024,Vector3.UP*(1.145+i*0.018),"Leather")
	for i in 3:
		torus(staff,"Astrolabe",0.082-i*0.009,0.09-i*0.009,Vector3.UP*1.557,"Brass",Vector3(90,i*57,0))
	sph(staff,"Stone",0.042,Vector3.UP*1.557,"Glass")
	cyl(staff,"Crown",0.021,0.064,Vector3.UP*1.659,"Copper",Vector3.ZERO,0.002)
	var chest=wb.get_node("Entry/TravelCase")
	stack_books(chest,Vector3(-0.049,0.357,0),2)
	cyl(chest,"Rest",0.044,0.012,Vector3(-0.049,0.483,0),"Brass")
	sph(chest,"Sphere",0.056,Vector3(-0.049,0.54,0),"Glass")
	var stores=fresh(furniture.get_node("Desk"),"Archives")
	stack_books(stores,Vector3(-0.084,0,-0.197),4)
	var crate=_group(stores,"SampleBox",Vector3(-0.043,0,0.594),Vector3(0,-4,0))
	rounded(crate,"Body",Vector3(0,0.113,0),Vector3(0.401,0.224,0.343),0.012,"Wainscot")
	rounded(crate,"Lid",Vector3(0,0.246,0),Vector3(0.41,0.04,0.352),0.007,"WoodDark")
	box(crate,"LabelFrame",Vector3(0.008,0.056,0.113),Vector3(0.202,0.121,0),"Brass")
	box(crate,"Card",Vector3(0.005,0.041,0.096),Vector3(0.208,0.121,0),"Paper")
	for side in [-1,1]:
		box(crate,"Clasp",Vector3(0.014,0.062,0.031),Vector3(0.206,0.216,side*0.118),"Brass")
	stack_books(crate,Vector3(0,0.266,0),1)
	for side in [-1,1]:
		for z in [-0.188,0.188]:
			rounded(chest,"Cap",Vector3(side*0.335,0.055,z),Vector3(0.081,0.083,0.087),0.028,"WoodDark")
			for y in [0.06,0.286]:
				sph(chest,"Stud",0.008,Vector3(side*0.329,y,z+sign(z)*0.04),"Brass")
		rod(chest,"Hinge",Vector3(side*0.207,0.245,0.245),Vector3(side*0.271,0.245,0.245),0.009,"Brass")
	_set_gi_mode_recursive(staff,GeometryInstance3D.GI_MODE_DISABLED)

# Folded, pointed leaf blades. One mesh per plant.
func blade(st,base,tip,width,angle):
	var axis=tip-base
	var cross=axis.normalized().cross(Vector3.BACK)
	if cross.length()<0.05: cross=axis.normalized().cross(Vector3.UP)
	cross=cross.normalized().rotated(axis.normalized(),angle)
	var normal=axis.normalized().cross(cross)
	var start=int(st.get_meta("count",0))
	st.set_meta("count",start+24)
	for j in 8:
		var t=j/7.0
		var p=base+axis*t+Vector3.UP*axis.length()*0.162*sin(PI*t)
		var spread=width*(0.018+pow(maxf(0,sin(PI*pow(t,0.71))),0.72))
		for side in [-1,0,1]:
			st.add_vertex(p+cross*side*spread+normal*abs(side)*spread*0.29)
		if j:
			for col in 2:
				var k=start+(j-1)*3+col
				for ix in [k,k+1,k+3,k+1,k+4,k+3]: st.add_index(ix)

func foliage(p,st,tint):
	st.generate_normals()
	var mat=M.Plant.duplicate()
	mat.cull_mode=BaseMaterial3D.CULL_DISABLED
	mat.albedo_color=tint
	st.set_material(mat)
	_mi(p,"Foliage",st.commit(),Vector3.ZERO,Vector3.ZERO)

func planter(parent,pos,s,kind):
	var pot=_group(parent,"Planter",pos)
	pot.scale=Vector3.ONE*s
	var clay=["Terracotta","Wall","WindowFrame"][kind]
	turn(pot,"Saucer",Vector3.ZERO,[[0.085,0],[0.117,0.015],[0.118,0.026],[0.11,0.027],[0.103,0.017],[0.001,0.017]],clay)
	turn(pot,"Vessel",Vector3.ZERO,[[0.067,0.017],[0.074,0.031],[0.099,0.155],[0.108,0.158],[0.108,0.178],[0.099,0.181],[0.091,0.168],[0.087,0.135]],clay)
	cyl(pot,"Compost",0.092,0.012,Vector3.UP*0.155,"WoodDark")
	if parent.name=="WindowSeat":
		for part in pot.get_children():
			part.scale=Vector3(0.89,1,0.89)
	var st=SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	for i in 13:
		var a=i*2.4+kind
		var radial=Vector3(cos(a),0,sin(a))
		var h=0.365-i*0.021
		var origin=Vector3.UP*0.16+radial*0.024
		if kind==1:
			blade(st,origin,origin+radial*(0.06+i*0.012)+Vector3.UP*h,0.041,a)
		else:
			var last=origin
			for j in range(1,10):
				var t=j/9.0
				var v=origin+radial*(0.08+i*0.012)*t+Vector3.UP*(h*t+0.063*sin(PI*t))
				rod(pot,"Stem",last,v,0.002,"Plant",5)
				if j>2:
					for sign_x in [-1,1]:
						var length=0.068*(1.1-t*0.79)
						blade(st,v,v+length*(radial.cross(Vector3.UP)*sign_x+radial*0.51+Vector3.UP*0.42),length*0.32,a*0.63)
				last=v
	foliage(pot,st,[Color(0.23,0.39,0.145),Color(0.14,0.30,0.19),Color(0.32,0.42,0.17)][kind])
	_set_gi_mode_recursive(pot,GeometryInstance3D.GI_MODE_DISABLED)

func library(wall):
	var sh=fresh(wall,"Shelves",Vector3(-2.15,0,-1.526))
	for y in [1.418,1.834]:
		rounded(sh,"Shelf",Vector3(0.135,y,0),Vector3(0.27,0.034,0.82),0.009,"WoodDark")
		box(sh,"Bullnose",Vector3(0.018,0.019,0.815),Vector3(0.266,y-0.013,0),"Wainscot")
		for z in [-0.315,0.315]:
			box(sh,"Backplate",Vector3(0.018,0.18,0.047),Vector3(0.009,y-0.097,z),"Iron")
			rod(sh,"Stay",Vector3(0.015,y-0.164,z),Vector3(0.214,y-0.025,z),0.011,"Iron")
			cyl(sh,"Socket",0.015,0.025,Vector3(0.217,y-0.027,z),"Brass")
	var zpos=-0.09
	for i in 8:
		var w=[0.052,0.041,0.061,0.035,0.053,0.058,0.039,0.043][i]
		var h=[0.247,0.225,0.27,0.219,0.21,0.262,0.237,0.232][i]
		var mat=["Book","Leather","Felt","Wainscot","Wall","Book","Coat","Leather"][i]
		var book=_group(sh,"Volume",Vector3(0.123+sin(i)*0.012,1.435,zpos+w/2),Vector3(-10 if i==7 else 0,0,0))
		box(book,"Pages",Vector3(0.153,h-0.012,w-0.009),Vector3(0,h/2,0),"Paper")
		for side in [-1,1]:
			box(book,"Cover",Vector3(0.175,h,0.005),Vector3(0,h/2,side*(w/2-0.0025)),mat)
		cyl(book,"Spine",w/2,h,Vector3(0.086,h/2,0),mat).scale.x=0.53
		for y in [0.019,h-0.021,h*0.64]:
			if i%3!=1: cyl(book,"RaisedBand",w/2+0.0015,0.004,Vector3(0.086,y,0),"Brass").scale.x=0.56
		if i%2==0: box(book,"Label",Vector3(0.003,0.039,w*0.57),Vector3(0.087+w*0.256,h*0.76,0),"Coat")
		zpos+=w+0.003
	for i in 3:
		var flat=_group(sh,"FieldNotes",Vector3(0.142,1.46+i*0.05,-0.25),Vector3(0,i*6-4,0))
		rounded(flat,"Binding",Vector3.ZERO,Vector3(0.184,0.049,0.227),0.008,["Book","Leather","Wall"][i])
		box(flat,"Pages",Vector3(0.171,0.033,0.214),Vector3(0.008,0,0),"Paper")
	planter(sh,Vector3(0.129,1.851,-0.192),0.82,0)
	planter(sh,Vector3(0.146,1.851,0.174),1.01,1)
	var vine=_group(sh,"TrailingIvy")
	var st=SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	for branch in 3:
		var last=Vector3(0.151,2.019,0.174)
		for i in 17-branch*4:
			var t=i/16.0
			var pt=Vector3(0.299+0.024*sin(t*12+branch),1.93-0.633*t,0.212-branch*0.117+0.041*sin(9*t+branch))
			rod(vine,"Vine",last,pt,0.0026,"Plant",6)
			var side=1 if i%2==0 else -1
			var v=pt+Vector3(0.028,-0.049,side*(0.065-0.027*t))
			blade(st,pt,v,0.029-0.012*t,0.5+0.64*sin(i*4+branch))
			last=pt
	foliage(vine,st,Color(0.16,0.315,0.123))
	_set_gi_mode_recursive(sh,GeometryInstance3D.GI_MODE_DISABLED)

func casements():
	var windows=wb.get_node("Windows")
	discard(wb.get_node("Architecture/Wainscot"),["Panel_UnderSill","Panel_UnderSill2"])
	var base=fresh(windows,"WindowSeat",Vector3(0,0,-2.286))
	box(base,"Dado",Vector3(2.854,0.67,0.216),Vector3(0,0.335,0.144),"Wainscot")
	for j in 6:
		var x=(j-2.5)*0.461
		box(base,"Recess",Vector3(0.419,0.453,0.012),Vector3(x,0.347,0.256),"WoodDark")
		box(base,"Panel",Vector3(0.388,0.421,0.014),Vector3(x,0.347,0.264),"Wainscot")
	box(base,"Skirting",Vector3(2.90,0.092,0.251),Vector3(0,0.046,0.159),"WoodDark")
	box(base,"Apron",Vector3(2.904,0.076,0.274),Vector3(0,0.644,0.149),"WoodDark")
	rounded(base,"OakCill",Vector3(0,0.707,0.1725),Vector3(2.954,0.066,0.277),0.016,"WindowFrame")
	box(base,"Bead",Vector3(2.928,0.021,0.024),Vector3(0,0.672,0.286),"Wainscot")
	for x in [-1.367,0,1.367]:
		box(base,"Reveal",Vector3(0.132,1.62,0.207),Vector3(x,1.551,0.1495),"WoodDark")
		for y in [0.794,2.307]:
			box(base,"Block",Vector3(0.156,0.087,0.16),Vector3(x,y,0.19),"WindowFrame")
		for side in [-1,1]:
			box(base,"Flute",Vector3(0.013,1.43,0.018),Vector3(x+side*0.041,1.55,0.258),"Wainscot")
	for index in [1,2]:
		var w=windows.get_node("Window_"+str(index))
		discard(w,["Sill","ArchTraceryRing"])
		for old in w.get_children():
			if str(old.name).begins_with("Spoke"): old.free()
		var trim=fresh(w,"Fanlight")
		w.position.z=-2.14
		discard(w,["Transom","Casing","Lip"])
		_arch_ring(w,"Casing",Vector3(0,2.34,0.103),0.701,0.609,0.042)
		_arch_ring(w,"Lip",Vector3(0,2.34,0.125),0.633,0.607,0.019)
		var vault=[]
		for j in 49:
			var a=j*PI/48
			var v=Vector3(cos(a),sin(a),0)
			var p=Vector3(0,2.34,0)
			vault.append([p+v*0.626,p+v*0.626+Vector3.BACK*0.092])
			if j>0:
				var prev=Vector3(cos(a-PI/48),sin(a-PI/48),0)
				for r in [0.293]:
					var center=p+Vector3.FORWARD*0.07
					rod(trim,"Arc",center+prev*r,center+v*r,0.009,"WindowFrame")
		M["Lining"]=M["WindowFrame"].duplicate()
		M["Lining"].cull_mode=BaseMaterial3D.CULL_DISABLED
		skin(trim,"Intrados",vault,"Lining",false)
		var hub=Vector3(0,2.34,-0.07)
		for j in range(1,6):
			var a=j*PI/6
			rod(trim,"Ray",hub,hub+Vector3(cos(a),sin(a),0)*0.57,0.01,"WindowFrame")
		cyl(trim,"Boss",0.078,0.034,hub,"WindowFrame",Vector3(90,0,0))
		box(trim,"CrossRail",Vector3(1.28,0.035,0.086),hub+Vector3(0,-0.014,0.0),"WindowFrame")
		for side in [-1,1]:
			var leaf=w.get_node("Leaf_L" if side==1 else "Leaf_R")
			leaf.get_node("Rail_Top").scale.y=0.65
			leaf.get_node("Rail_Top").position.y=2.29
			var detail=fresh(leaf,"Joinery")
			discard(leaf,["CornerBracket_L","CornerBracket_R"])
			for y in [1.174,1.96]:
				box(detail,"GlazingBar",Vector3(0.505,0.023,0.034),Vector3(side*0.285,y,0),"WindowFrame")
			for y in [0.915,2.141]:
				cyl(detail,"Hinge",0.014,0.098,Vector3(side*0.018,y,0.03),"Brass")
			if side<0:
				box(detail,"Escutcheon",Vector3(0.036,0.118,0.012),Vector3(-0.55,1.342,0.029),"Brass")
				rod(detail,"Catch",Vector3(-0.55,1.368,0.031),Vector3(-0.55,1.368,0.069),0.01,"Brass")
				rod(detail,"Grip",Vector3(-0.55,1.368,0.069),Vector3(-0.535,1.28,0.072),0.011,"WoodDark")
	planter(base,Vector3(-0.677,0.74,0.214),0.665,1)
	planter(base,Vector3(-0.458,0.74,0.205),0.506,2)
	var stand=fresh(furniture,"FernStand",Vector3(-0.968,0,-1.662))
	cyl(stand,"Top",0.183,0.036,Vector3.UP*0.494,"Wainscot",Vector3.ZERO,-1,48)
	cyl(stand,"Apron",0.154,0.042,Vector3.UP*0.457,"WoodDark")
	for j in 4:
		var axis=Vector3(cos(j*PI/2+PI/4),0,sin(j*PI/2+PI/4))
		rod(stand,"Leg",axis*0.18+Vector3.UP*0.016,axis*0.12+Vector3.UP*0.465,0.019,"Wainscot")
		cyl(stand,"Foot",0.021,0.036,axis*0.18+Vector3.UP*0.018,"Brass")
		rod(stand,"Brace",axis*0.16+Vector3.UP*0.174,axis.rotated(Vector3.UP,PI/2)*0.16+Vector3.UP*0.174,0.011,"WoodDark")
	planter(stand,Vector3.UP*0.512,1.21,0)


func stack_books(parent,pos,count):
	for i in count:
		var vol=_group(parent,"Volume",pos+Vector3.UP*i*0.06,Vector3(0,[4,-7,2,9][i],0))
		var w=0.29-i*0.018
		var d=0.214-i*0.011
		var cover=["Leather","Felt","Book","WoodDark"][i]
		box(vol,"Pages",Vector3(w-0.012,0.048,d-0.012),Vector3.UP*0.03,"Paper")
		for h in [0.003,0.057]:
			box(vol,"Cover",Vector3(w,0.006,d),Vector3.UP*h,cover)
		rounded(vol,"Spine",Vector3(0,0.03,d/2-0.004),Vector3(w,0.059,0.016),0.007,cover)

func hall():
	var g=wb.get_node("Entry")
	var bench=fresh(g,"HallBench",Vector3(1.225,0,0.306))
	for x in [-0.444,0.444]:
		for z in [-0.154,0.154]:
			turn(bench,"Leg",Vector3(x,0,z),[[0.027,0],[0.037,0.043],[0.025,0.072],[0.022,0.25],[0.036,0.31],[0.031,0.43]],"WoodDark")
	rounded(bench,"Seat",Vector3(0,0.441,0),Vector3(1.04,0.052,0.435),0.019,"Wainscot")
	box(bench,"Apron",Vector3(0.89,0.077,0.04),Vector3(0,0.38,0.153),"WoodDark")
	for j in 4:
		box(bench,"Slat",Vector3(0.914,0.025,0.071),Vector3(0,0.107,(j-1.5)*0.087),"WoodDark")
	g.get_node("Satchel").position=Vector3(1.422,0.467,0.291)
	stack_books(bench,Vector3(-0.246,0.467,0),2)
	for x in [-0.24,-0.097]:
		rounded(bench,"Shoe",Vector3(x,0.163,0.034),Vector3(0.113,0.086,0.248),0.04,"Leather")
		turn(bench,"Ankle",Vector3(x,0.181,-0.034),[[0.057,0],[0.043,0.06],[0.057,0.128],[0.061,0.14],[0.045,0.14],[0.04,0.092]],"Leather")
		torus(bench,"Band",0.053,0.058,Vector3(x,0.299,-0.034),"Copper")
	var h=fresh(g,"Herbarium",Vector3(-1.219,0,0.303))
	rounded(h,"Carcass",Vector3(0,0.44,0),Vector3(1.021,0.756,0.398),0.018,"WoodDark")
	for y in [0.066,0.83]:
		rounded(h,"Cornice",Vector3(0,y,0),Vector3(1.084,0.073,0.448),0.015,"Wainscot")
	for x in [-0.44,0.44]:
		for z in [-0.154,0.154]: cyl(h,"Foot",0.045,0.059,Vector3(x,0.03,z),"WoodDark")
	for i in 3:
		for j in 4:
			var d=_group(h,"Drawer",Vector3((i-1)*0.321,0.196+j*0.167,0.209))
			rounded(d,"Front",Vector3.ZERO,Vector3(0.312,0.154,0.038),0.009,"Wainscot")
			box(d,"Frame",Vector3(0.107,0.045,0.008),Vector3(0,0.028,0.023),"Brass")
			box(d,"Label",Vector3(0.092,0.032,0.005),Vector3(0,0.028,0.029),"Paper")
			cyl(d,"Pin",0.008,0.026,Vector3(0,-0.027,0.03),"Brass",Vector3(90,0,0))
			sph(d,"Pull",0.019,Vector3(0,-0.027,0.049),"Brass")
	stack_books(h,Vector3(0.304,0.867,0.019),3)
	planter(h,Vector3(-0.323,0.867,0),0.88,1)
	for i in 3:
		var v=_group(h,"Tincture",Vector3(-0.127+i*0.104,0.867,0.055*cos(i*3)))
		var y=[0.14,0.206,0.104][i]
		turn(v,"Bottle",Vector3.ZERO,[[0.041,0],[0.046,0.012],[0.046,y-0.048],[0.021,y-0.024],[0.022,y],[0.025,y+0.012]],"Glass")
		cyl(v,"Stopper",0.018,0.032,Vector3.UP*(y+0.013),"Leather")
		cyl(v,"Label",0.047,0.037,Vector3.UP*(y-0.046)*0.5,"Paper")
	for key in ["Window_1","Window_2","WindowSeat"]:
		var frame=wb.get_node("Windows/"+key)
		for part in frame.find_children("*","MeshInstance3D",true,false):
			if part.mesh.surface_get_material(0)==M["WindowFrame"]:
				if str(part.name).begins_with("Saucer") or str(part.name).begins_with("Vessel"): continue
				part.material_override=M["WoodDark"] if key!="WindowSeat" else M["WindowFrame"]
		if key!="WindowSeat":
			for rim in ["Casing","Lip","ArchFrame"]:
				frame.get_node(rim).get_child(0).material=M["Brass"] if rim=="Lip" else M["WoodDark"]


func wardrobe():
	var c=fresh(furniture,"Wardrobe",Vector3(-1.81,0,1.993),90)
	for side in [-1,1]:
		for z in [-0.193,0.193]:
			turn(c,"Foot",Vector3(0.348*side,0,z),[[0.039,0],[0.046,0.031],[0.033,0.063],[0.052,0.102]],"WoodDark")
	rounded(c,"Carcass",Vector3(0,1.052,0),Vector3(0.838,1.87,0.501),0.014,"WoodDark")
	for y in [0.128,1.978]:
		rounded(c,"Cornice",Vector3(0,y,0.012),Vector3(0.9,0.078,0.571),0.018,"Wainscot")
		rounded(c,"Bead",Vector3(0,y+0.047,0.012),Vector3(0.864,0.021,0.551),0.008,"WoodDark")
	rounded(c,"Crown",Vector3(0,2.054,0.012),Vector3(0.922,0.055,0.586),0.011,"WoodDark")
	rounded(c,"LinenDrawer",Vector3(0,0.302,0.258),Vector3(0.779,0.218,0.041),0.009,"Wainscot")
	for side in [-1,1]:
		var door=_group(c,"Door",Vector3(side*0.194,1.185,0.257))
		rounded(door,"Frame",Vector3.ZERO,Vector3(0.382,1.507,0.043),0.008,"Wainscot")
		for band in [[-0.498,0.352],[0.211,0.936]]:
			rounded(door,"Border",Vector3(0,band[0],0.023),Vector3(0.29,band[1],0.019),0.008,"WoodDark")
			rounded(door,"Field",Vector3(0,band[0],0.032),Vector3(0.258,band[1]-0.034,0.013),0.006,"Wainscot")
		for y in [-0.58,0.58]:
			cyl(door,"Hinge",0.009,0.091,Vector3(side*0.19,y,0.024),"Brass")
		for y in [-0.126,-0.032]:
			rod(door,"Pin",Vector3(-side*0.164,y,0.02),Vector3(-side*0.164,y,0.056),0.006,"Brass")
		rod(door,"Pull",Vector3(-side*0.164,-0.132,0.056),Vector3(-side*0.164,-0.026,0.056),0.008,"Brass")
		cyl(c,"Stem",0.009,0.041,Vector3(side*0.19,0.3,0.295),"Brass",Vector3(90,0,0))
		sph(c,"Knob",0.021,Vector3(side*0.19,0.3,0.316),"Brass")
		rounded(c,"SidePanel",Vector3(side*0.419,1.056,0),Vector3(0.021,1.645,0.378),0.008,"Wainscot")


func finish_room():
	var city=wb.get_node("Outside")
	var colors={"Ground":"586558","HouseBelow":"865040","Hull":"483c35","FinV":"584943","FinH":"584943","Gondola":"493530"}
	for label in colors:
		var mat=M["CityNear"].duplicate()
		mat.albedo_color=Color(colors[label])
		for obj in city.find_children(label,"GeometryInstance3D",true,false):
			obj.material_override=mat
	var soot=M["CityNear"].duplicate()
	soot.albedo_color=Color("29282a")
	for part in city.get_node("Train").get_children():
		if part is MeshInstance3D and not part.name.begins_with("SteamPuff"):
			part.material_override=soot
	var tea=furniture.get_node("TeaCorner")
	var chair=tea.get_node("ReadingChair")
	var table=tea.get_node("PedestalTable")
	var stool=furniture.get_node("Chair")
	for seat in [chair,table,stool]:
		discard(seat,["WalnutTrim","Welt","Stretcher"])
		for part in seat.get_children():
			if part.name.begins_with("Collar") or part.name.begins_with("Cap"):
				part.free()
			elif part.name.begins_with("Foot") and seat==table:
				part.get_node("Sweep").material_override=M["Wainscot"]
				part.get_node("Shoe").material_override=M["WoodDark"]
			elif part is MeshInstance3D:
				if part.name in ["Seat","SeatPan","Walnut","Back","Column"] or part.name.begins_with("Leg") or part.name.begins_with("Foot") or part.name.begins_with("Spindle"):
					part.material_override=M["Wainscot"]
				elif part.name.begins_with("Tie") or part.name=="Apron":
					part.material_override=M["WoodDark"]
	var joinery=fresh(chair,"Joinery")
	for side in [-1,1]:
		for z in [-1,1]:
			cyl(joinery,"Foot",0.021,0.036,Vector3(side*0.173,0.018,z*0.168),"Brass")
		rod(joinery,"Brace",Vector3(side*0.15,0.18,-0.145),Vector3(side*0.15,0.18,0.145),0.011,"WoodDark")
		rod(joinery,"Rail",Vector3(-0.147,0.2,side*0.142),Vector3(0.147,0.2,side*0.142),0.011,"WoodDark")



# One swept tube, with tangent-continuous bends where the arch crosses its path.
func roof_sweep(parent,points,r):
	var rings=[]
	for i in points.size():
		var tangent=(points[mini(i+1,points.size()-1)]-points[maxi(0,i-1)]).normalized()
		var u=Vector3.RIGHT if i==0 else (rings[-1][0]-points[i-1]).normalized()
		u=(u-tangent*u.dot(tangent)).normalized()
		var v=u.cross(tangent)
		var ring=[]
		for k in 20:
			var a=k*TAU/20.0
			ring.append(points[i]+r*(u*cos(a)+v*sin(a)))
		rings.append(ring)
	skin(parent,"DrawnCopper",rings,"Copper")

func roof_network(lines):
	for child in lines.get_children():
		for prefix in ["RoofReturn","Saddle","Lug","Branch","RidgeCircuit"]:
			if child.name.begins_with(prefix):
				child.free()
				break
	# Retain the original high runs and their end stations.
	for run in [[-1.34,-1.12,2.16,0.045],[-1.12,-0.76,1.87,0.021],[1.49,-0.98,2.75,0.032],[0.89,0.92,2.50,0.044]]:
		var x:float=run[0]
		var z0:float=run[1]
		var z1:float=run[2]
		var r:float=run[3]
		var y=ry(x)-0.27
		var edge=sign(x)*2.03
		var branch=_group(lines,"RoofReturn")
		var pts=[]
		# Ease down before the truss and recover gradually in the next bay.
		var low=minf(y,2.56 if x>1.4 else (2.68 if x< -1.27 else 2.897))
		for i in 121:
			var z=lerpf(z0,z1,i/120.0)
			var height=lerpf(low,y,smoothstep(0.095,0.625,absf(z-TRUSS_Z))) if z0<TRUSS_Z else y
			pts.append(Vector3(x,height,z))
		roof_sweep(branch,pts,r)
		for z in [z0,z1]:
			var joint=Vector3(x,y,z)
			if x==-1.12:
				rod(branch,"Seg",Vector3(-1.34,ry(-1.34)-0.27,z),joint,r,"Copper")
			else:
				var toe=Vector3(sign(x)*1.865,2.38,z)
				pipe(branch,"Feed",[Vector3(edge,2.38,z),toe,joint],r,"Copper")
				cyl(lines,"Branch",0.054,0.117,Vector3(edge,2.38,z),"Brass",Vector3(90,0,0))
			sph(branch,"Elbow",r*1.14,joint,"Copper")
		for z in RAFTER_Z:
			if z<=z0 or z>=z1 or z==TRUSS_Z: continue
			cyl(lines,"Saddle",r+0.012,0.05,Vector3(x,y,z),"Brass",Vector3(90,0,0))
			rod(lines,"Lug",Vector3(x,y+r,z),Vector3(x,ry(x)-0.16,z),0.013,"Iron")

	# Through mains run parallel to Z. Only the two branch take-offs change X/Y.
	var ridge=fresh(lines,"RidgeCircuit")
	for side in [-1,1]:
		var x=0.205*side
		var h=3.596
		var r=0.059
		var main=_group(ridge,"West" if side<0 else "East")
		rod(main,"Seg",Vector3(x,h,Z_FRONT),Vector3(x,h,Z_BACK),r,"Copper",32)
		for z in [Z_FRONT-0.024,Z_BACK+0.024]:
			cyl(main,"WallFlange",0.093,0.048,Vector3(x,h,z),"Iron",Vector3(90,0,0))
			cyl(main,"Socket",0.07,0.092,Vector3(x,h,z),"Brass",Vector3(90,0,0))
		for z in RAFTER_Z:
			cyl(main,"Band",r+0.008,0.044,Vector3(x,h,z),"Brass",Vector3(90,0,0))
			rod(main,"Mount",Vector3(x,h+r,z),Vector3(x,ry(x)-0.164,z),0.013,"Iron")
		var tap_z=1.87 if side<0 else 2.24
		var end_x=-1.12 if side<0 else 0.89
		var start=Vector3(x,h,tap_z)
		var end=Vector3(end_x,ry(end_x)-0.27,tap_z)
		cyl(main,"Tee",0.069,0.15,start,"Copper",Vector3(90,0,0))
		rod(main,"Seg",start,end,0.034,"Copper",20)
		var axis=(end-start).normalized()
		rod(main,"Ferrule",start+axis*0.086,start+axis*0.133,0.043,"Brass")
		sph(main,"Junction",0.043,end,"Copper")
	_set_gi_mode_recursive(lines,GeometryInstance3D.GI_MODE_DISABLED)

func garment_band(p,label,profile,mat):
	# Cross-sections: elevation, half width, depth, gathers, centre Z, hem bias.
	var rows=[]
	for section in profile:
		var row=[]
		for i in 80:
			var a=TAU*i/80
			var fold=section[3]*(sin(9*a+section[0]*2)+0.37*sin(14*a))
			var hem=section[5]*(0.7*cos(a)+0.26*sin(4*a)-0.48*abs(cos(a)))
			row.append(Vector3((section[1]+fold)*cos(a),section[0]+hem,section[4]+(section[2]+fold)*sin(a)))
		rows.append(row)
	return skin(p,label,rows,mat)

func apprentice_coat():
	var rail=furniture.get_node("CoatHooks")
	rail.get_node("Hook2").position.z=-0.492
	var c=fresh(rail,"Greatcoat",Vector3(2.029,1.711,-0.492),-90)
	for pair in [["InkWool","273940"],["SeaWool","356064"],["Linen","ebd9b9"],["Braid","b98b50"],["Cordovan","693932"],["Jade","599f91"]]:
		var m=M["Coat"].duplicate()
		m.albedo_color=Color(pair[1])
		m.cull_mode=BaseMaterial3D.CULL_DISABLED
		M[pair[0]]=m
	torus(c,"Loop",0.023,0.029,Vector3(0,0.023,-0.032),"Leather",Vector3(90,0,0))
	garment_band(c,"RidingCoat",[
		[-0.782,0.206,0.077,0.015,0.006,0.033],[-0.74,0.21,0.076,0.014,0.006,0.029],
		[-0.545,0.167,0.069,0.011,0.01,0.017],[-0.364,0.117,0.057,0.005,0.012,0],
		[-0.306,0.101,0.05,0.002,0.012,0],[-0.14,0.148,0.068,0.004,0.008,0],
		[-0.075,0.153,0.056,0,0,0],[-0.018,0.049,0.037,0,0,0]],"InkWool")
	for h in [-0.77,-0.75]:
		garment_band(c,"Hem",[[h,0.211,0.08,0.014,0.006,0.031],[h+0.005,0.211,0.08,0.014,0.006,0.031]],"Braid")
	for side in [-1,1]:
		var arm=_group(c,"Sleeve",Vector3(side*0.131,-0.105,0.013),Vector3(-8,0,side*7))
		garment_band(arm,"GatheredWool",[
			[-0.42,0.034,0.033,0.002,0.022,0],[-0.392,0.051,0.047,0.005,0.017,0],
			[-0.355,0.052,0.044,0.004,0.011,0],[-0.207,0.039,0.039,0.004,0,0],
			[-0.076,0.047,0.05,0.003,0,0],[-0.01,0.052,0.047,0,0,0],[0.051,0.016,0.021,0,0,0]],"SeaWool")
		cyl(arm,"Cuff",0.036,0.063,Vector3(0,-0.44,0.023),"InkWool")
		for y in [-0.467,-0.412]:
			torus(arm,"Binding",0.034,0.038,Vector3(0,y,0.023),"Braid")
		garment_band(arm,"Ruffle",[[-0.496,0.043,0.04,0.003,0.026,0.005],[-0.468,0.034,0.033,0.001,0.023,0]],"Linen")
		for j in 3: sph(arm,"Button",0.0045,Vector3(0,-0.423-j*0.016,0.059),"Brass")
	garment_band(c,"Capelet",[
		[-0.182,0.202,0.102,0.007,0.009,0.013],[-0.161,0.201,0.102,0.007,0.009,0.012],
		[-0.105,0.19,0.088,0.005,0.008,0.009],[-0.068,0.168,0.075,0.002,0.004,0],
		[-0.026,0.078,0.051,0,0.004,0],[-0.012,0.051,0.042,0,0.004,0]],"SeaWool")
	garment_band(c,"CapeBinding",[[-0.183,0.204,0.104,0.007,0.009,0.013],[-0.176,0.204,0.104,0.007,0.009,0.013]],"Braid")
	garment_band(c,"Collar",[[-0.071,0.091,0.075,0.002,0.012,0],[-0.021,0.057,0.052,0.001,0.009,0],[0,0.047,0.04,0.001,0.004,0]],"Linen")
	for side in [-1,1]:
		var ribbon=[]
		for q in [[0.004,-0.085,0.103],[0.022,-0.153,0.128],[0.035,-0.185,0.121],[0.049,-0.222,0.092]]:
			ribbon.append([Vector3(side*q[0],q[1],q[2]),Vector3(side*(q[0]+0.019),q[1]-0.01,q[2]+0.002)])
		skin(c,"Ribbon",ribbon,"Cordovan",false)
		sph(c,"Bow",0.028,Vector3(side*0.031,-0.084,0.103),"Cordovan",Vector3(1.31,0.68,0.45))
	torus(c,"Brooch",0.015,0.02,Vector3(0,-0.09,0.12),"Brass",Vector3(90,0,0))
	sph(c,"Cabochon",0.014,Vector3(0,-0.09,0.121),"Jade")
	for j in 12:
		var a=1.04+j*0.35
		var b=a+0.35
		rod(c,"Moon",Vector3(0.018*cos(a),-0.143+0.018*sin(a),0.126),Vector3(0.018*cos(b),-0.143+0.018*sin(b),0.126),0.001+0.003*sin((j+0.5)*PI/12),"Brass")
	rod(c,"Drop",Vector3(0,-0.108,0.121),Vector3(0,-0.125,0.126),0.0018,"Brass")
	garment_band(c,"Belt",[[-0.345,0.118,0.063,0,0.011,0],[-0.302,0.107,0.058,0,0.011,0]],"Leather")
	for side in [-1,1]:
		box(c,"Buckle",Vector3(0.005,0.038,0.006),Vector3(0.027*side,-0.324,0.077),"Brass")
		box(c,"Buckle",Vector3(0.058,0.005,0.006),Vector3(0,-0.324+0.017*side,0.077),"Brass")
	for j in 3: sph(c,"Fastening",0.006,Vector3(0,-0.21-j*0.031,0.081-j*0.004),"Brass")
	var pouch=_group(c,"ReagentPouch",Vector3(-0.087,-0.381,0.071),Vector3(0,-19,-7))
	rounded(pouch,"Pouch",Vector3.ZERO,Vector3(0.092,0.106,0.048),0.016,"Leather")
	rounded(pouch,"Flap",Vector3(0,0.02,0.024),Vector3(0.095,0.05,0.016),0.007,"Cordovan")
	sph(pouch,"Catch",0.007,Vector3(0,0.004,0.035),"Brass")
	for j in 2:
		var vial=Vector3(0.058+j*0.027,-0.345,0.075-j*0.012)
		cyl(c,"Vial",0.011,0.065,vial,"Jade" if j==0 else "Linen")
		cyl(c,"Bung",0.009,0.014,vial+Vector3.UP*0.037,"Leather")
		cyl(c,"Loop",0.012,0.02,vial+Vector3.UP*0.013,"Leather")
	_set_gi_mode_recursive(c,GeometryInstance3D.GI_MODE_DISABLED)
	return c

func fit_window_sill():
	var base=wb.get_node("Windows/WindowSeat")
	var sill=base.get_node("OakCill")
	var dy=sill.position.y+sill.get_aabb().end.y-0.68
	for n in base.get_children():
		if n.name.begins_with("Planter") or n.name in ["Bead","Apron","OakCill"] or (n.name.begins_with("Block") and n.position.y<1):
			n.position.y-=dy
		elif n.name=="Dado" or n.name.begins_with("Reveal") or n.name.begins_with("Flute") or n.name.begins_with("Panel") or n.name.begins_with("Recess"):
			var delta=-dy if n.position.y<1 else dy
			n.scale.y+=delta/n.get_aabb().size.y
			n.position.y-=dy/2
	for i in [1,2]:
		var cut=wb.get_node("Architecture/Wall_Back_Gable/WindowCut_"+str(i))
		cut.position.y=1.51
		cut.size.y=1.67
		var w=wb.get_node("Windows/Window_"+str(i))
		for n in w.find_children("*","MeshInstance3D",true,false):
			if n.name.begins_with("Jamb_") or n.name.begins_with("Stile_"):
				var top=2.34 if n.name.begins_with("Jamb_") else 2.3
				n.scale.y=(top-0.68)/n.get_aabb().size.y
				n.position.y=(top+0.68)/2
			elif n.name=="Rail_Bottom":
				n.position.y=0.7125
