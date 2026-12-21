extends "res://Tools/WhiteBox/build_L_MainRoom.gd"
# Run with the custom editor binary and a rendering device. Patch the saved room in place.
const GI_PATH = "res://Arts/Scenes/L_MainRoom/L_MainRoom.AyionphosGIVolume_aygi.res"
var frames := 0

func _initialize() -> void:
	if DisplayServer.get_name() == "headless":
		quit(1)
		return
	scene_root = load(SCENE_PATH).instantiate()
	for key in ["WoodDark","Brass","Iron","Leather","Paper","WindowFrame","Wainscot","Copper","Book","Glass","Felt","Fabric","Plant"]:
		M[key] = load(MAT_DIR+"/M_WB_"+key+".tres")
	var wb = scene_root.get_node("WhiteBox")
	var furn = wb.get_node("Furniture")
	for i in [1,2]:
		var cut = wb.get_node("Architecture/Wall_Back_Gable/WindowCut_"+str(i))
		cut.position.y = (SPRING+SILL)/2
		cut.size.y = SPRING-SILL+0.01
		var panel = wb.get_node("Architecture/Wainscot/Panel_UnderSill"+("2" if i==2 else ""))
		panel.mesh = panel.mesh.duplicate()
		panel.mesh.size.y = SILL
		panel.position.y = SILL/2
		var w = wb.get_node("Windows/Window_"+str(i))
		var lift = SILL-w.get_node("Sill").position.y-0.0225
		for part in w.find_children("*","MeshInstance3D",true,false):
			var label = str(part.name)
			if label.begins_with("Stile_") or label.begins_with("Jamb_"):
				part.mesh = part.mesh.duplicate()
				part.mesh.size.y -= lift
				part.position.y += lift/2
			elif label in ["Sill","Rail_Bottom"]:
				part.position.y += lift
	if furn.has_node("TeaCorner"): furn.get_node("TeaCorner").free()
	var nook = _group(furn,"TeaCorner")
	var table = _group(nook,"PedestalTable",Vector3(-0.059,0,-1.512))
	cyl(table,"Walnut",0.368,0.04,Vector3(0,SILL-0.02,0),"WoodDark",Vector3.ZERO,-1,56)
	cyl(table,"InlaidEdge",0.371,0.008,Vector3(0,SILL-0.029,0),"Brass",Vector3.ZERO,-1,56)
	cyl(table,"Apron",0.31,0.055,Vector3(0,SILL-0.066,0),"Wainscot")
	cyl(table,"Column",0.062,0.57,Vector3(0,0.375,0),"WoodDark",Vector3.ZERO,0.039)
	for y in [0.10,0.16,0.56,0.64]:
		cyl(table,"Collar",0.071,0.019,Vector3(0,y,0),"Brass")
	for i in 3:
		var leg = _group(table,"Foot",Vector3.ZERO,Vector3(0,i*120,0))
		beam(leg,"Sweep",Vector3(0,0.15,0),Vector3(0.265,0.038,0),0.059,0.054,"WoodDark")
		cyl(leg,"Shoe",0.034,0.035,Vector3(0.265,0.018,0),"Brass")
	var tray = _group(table,"TeaService",Vector3(0,SILL,0),Vector3(0,12,0))
	cyl(tray,"Tray",0.295,0.012,Vector3(0,0.006,0),"Copper",Vector3.ZERO,-1,48)
	torus(tray,"Rim",0.287,0.296,Vector3(0,0.014,0),"Brass")
	var pot = _group(tray,"Teapot",Vector3(-0.047,0.012,-0.078))
	cyl(pot,"Foot",0.066,0.019,Vector3(0,0.0095,0),"Brass")
	sph(pot,"Porcelain",0.108,Vector3(0,0.094,0),"Paper",Vector3(1,0.82,1))
	torus(pot,"GiltBand",0.101,0.105,Vector3(0,0.119,0),"Brass")
	cyl(pot,"Neck",0.077,0.023,Vector3(0,0.165,0),"Paper")
	torus(pot,"Lip",0.074,0.08,Vector3(0,0.177,0),"Brass")
	sph(pot,"Lid",0.076,Vector3(0,0.177,0),"Paper",Vector3(1,0.32,1))
	sph(pot,"Finial",0.016,Vector3(0,0.211,0),"Brass")
	torus(pot,"Loop",0.051,0.067,Vector3(0.105,0.106,0),"Paper",Vector3(90,0,0))
	var pts = [Vector3(-0.07,0.069,0),Vector3(-0.127,0.092,0),Vector3(-0.154,0.153,0),Vector3(-0.195,0.174,0)]
	var radii = [0.037,0.025,0.014,0.018]
	for i in 3:
		var v:Vector3 = pts[i+1]-pts[i]
		var spout = cyl(pot,"Spout",radii[i],v.length()+0.007,(pts[i]+pts[i+1])/2,"Paper",Vector3.ZERO,radii[i+1])
		spout.basis = _align_y(v.normalized())
	for sign_x in [-1,1]:
		var cup = _group(tray,"Teacup",Vector3(sign_x*0.122,0.012,0.118))
		cyl(cup,"Saucer",0.065,0.012,Vector3(0,0.006,0),"Paper",Vector3.ZERO,0.087)
		torus(cup,"Trim",0.083,0.087,Vector3(0,0.013,0),"Brass")
		cyl(cup,"Bowl",0.029,0.068,Vector3(0,0.046,0),"Paper",Vector3.ZERO,0.054)
		cyl(cup,"Tea",0.05,0.002,Vector3(0,0.081,0),"Leather")
		torus(cup,"Lip",0.051,0.055,Vector3(0,0.081,0),"Brass")
		torus(cup,"Handle",0.018,0.024,Vector3(sign_x*0.056,0.052,0),"Paper",Vector3(90,0,0))
	_set_gi_mode_recursive(tray,GeometryInstance3D.GI_MODE_DISABLED)
	var chair = _group(nook,"ReadingChair",Vector3(0.538,0,-1.562),Vector3(0,90,0))
	cyl(chair,"Seat",0.212,0.042,Vector3(0,0.421,0),"WoodDark")
	sph(chair,"Cushion",0.205,Vector3(0,0.442,0),"Leather",Vector3(1,0.16,1))
	for x in [-1,1]:
		for z in [-1,1]:
			rod(chair,"Leg",Vector3(x*0.175,0,z*0.17),Vector3(x*0.116,0.42,z*0.112),0.019,"WoodDark")
		rod(chair,"Spindle",Vector3(x*0.135,0.415,0.134),Vector3(x*0.182,0.802,0.205),0.015,"WoodDark")
		sph(chair,"Cap",0.022,Vector3(x*0.182,0.802,0.205),"Brass")
	for x in [-0.086,0,0.086]:
		rod(chair,"Spindle",Vector3(x,0.42,0.17),Vector3(x,0.756,0.221),0.009,"Brass")
	box(chair,"Back",Vector3(0.372,0.075,0.041),Vector3(0,0.755,0.205),"WoodDark",Vector3(8,0,0))
	torus(chair,"Stretcher",0.16,0.173,Vector3(0,0.233,0),"Brass")
	_set_owner_recursive(scene_root,scene_root)
	get_root().add_child(scene_root)

func _process(_delta: float) -> bool:
	frames += 1
	if frames < 8: return false
	var volume = scene_root.get_node("Lights/AyionphosGIVolume")
	volume.data = null
	volume.bake(scene_root)
	if volume.data == null: return true
	if ResourceSaver.save(volume.data,GI_PATH,ResourceSaver.FLAG_COMPRESS|ResourceSaver.FLAG_CHANGE_PATH) != OK: return true
	volume.data = ResourceLoader.load(GI_PATH,"AyionphosGIData",ResourceLoader.CACHE_MODE_REPLACE)
	var packed = PackedScene.new()
	if packed.pack(scene_root)==OK: print("Room saved: ",ResourceSaver.save(packed,SCENE_PATH))
	return true
