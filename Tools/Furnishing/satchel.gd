extends SceneTree

const DIR = "res://Arts/Scenes/L_MainRoom/"
const TARGET = DIR+"Models/Furnishing/SatchelGame.res"
const FINISH = ["TravelHide","SaddleHide","Brass","WaxedFlax","Iron","SatchelLeather"]

func _initialize():
	var file=FileAccess.open(ProjectSettings.globalize_path("res://").path_join("../SteampunkArt/SourceArt/Blender/Satchel.bin"),FileAccess.READ)
	assert(file)
	var surfaces=[]
	for name in FINISH:
		var st=SurfaceTool.new()
		st.begin(Mesh.PRIMITIVE_TRIANGLES)
		st.set_custom_format(0,SurfaceTool.CUSTOM_RGBA_FLOAT)
		var mat=load(DIR+"Materials/Furnishing/"+name+".tres")
		assert(mat)
		st.set_material(mat)
		surfaces.append(st)
	var tris=0
	while file.get_position()<file.get_length():
		var id=file.get_32()
		var count=file.get_32()
		var st:SurfaceTool=surfaces[id]
		tris+=count
		for i in count*3:
			var p=Vector3(file.get_float(),file.get_float(),file.get_float())
			var n=Vector3(file.get_float(),file.get_float(),file.get_float())
			var uv=Vector2(file.get_float(),file.get_float())
			var bevel=file.get_float()
			var tone=1.0
			var wear=0.0
			var recess=0.0
			if id<2 or id==5:
				# Buffing follows the moulded pocket shoulders and the lip below the hand.
				var corner=Vector2((abs(p.x)-.113)/.029,(p.y-.044)/.035)
				var curl=exp(-corner.length_squared())*smoothstep(.077,.083,p.z)
				var fold=exp(-pow((p.y-.15-.02*pow(p.x/.14,2))/.014,2))*smoothstep(.09,.097,p.z)
				var variation=curl*.94+fold*.65
				var edge=max(smoothstep(.138,.161,abs(p.x)),1.-smoothstep(.006,.054,p.y))
				var touch=smoothstep(.25,.35,p.y)*.7+smoothstep(.094,.112,p.z)
				wear=clamp((edge*.78+touch*.55+bevel*4.)*(.65+.34*variation)+.52*curl+.34*fold,0.,1.)
				recess=clamp((.154-abs(p.x))*60.,0.,1.)*(1.-smoothstep(.05,.07,abs(p.z)))*(1.-smoothstep(.29,.33,p.y))
				tone=(.75 if id==1 else .94)+variation*.32
			st.set_color(Color(tone,tone*(.78 if id<2 or id==5 else 1.),tone*(.71 if id<2 or id==5 else 1.),wear*.24))
			st.set_custom(0,Color(uv.x,uv.y,1.+wear,recess))
			st.set_normal(n.normalized())
			st.set_uv(uv)
			st.add_vertex(p)
	var mesh=ArrayMesh.new()
	for st in surfaces:
		st.index()
		st.generate_tangents()
		st.commit(mesh)
	print(tris," triangles ",mesh.get_aabb())
	quit(ResourceSaver.save(mesh,TARGET,ResourceSaver.FLAG_COMPRESS))

