extends SceneTree
func _initialize(): run.call_deferred()
func run():
	var source="/sopjoinery.json" if "--sop" in OS.get_cmdline_user_args() else "/joinery.json"
	var entries=JSON.parse_string(FileAccess.get_file_as_string(OS.get_environment("TEMP")+source))
	var strips=JSON.parse_string(FileAccess.get_file_as_string("res://Tools/Architecture/strips.json"))
	var wood="--wood" in OS.get_cmdline_user_args()
	var only="--timber" in OS.get_cmdline_user_args()
	var batches={}
	for entry in entries:
		var p:String=entry[0]
		if p.get_file().begins_with("RoofSeam"):continue
		if only and not strips.has(p):continue
		if wood and not entry[1] in ["Floor","Beam","Walnut","Panel","Oak","Ceiling"] and not p.ends_with("/TrussIron"):continue
		var a=entry[3]
		var tr=Transform3D(Vector3(a[0],a[1],a[2]),Vector3(a[3],a[4],a[5]),Vector3(a[6],a[7],a[8]),Vector3(a[9],a[10],a[11]))
		var tile=region(p)
		var offset=Vector3.ZERO
		if "/Lock/" in p:offset=Vector3(.836,.942,.04)
		if "/Fanlight/" in p:offset.y=.046
		var key=p.get_base_dir()+"/"+entry[1]
		if not batches.has(key):
			var tool=SurfaceTool.new()
			tool.begin(Mesh.PRIMITIVE_TRIANGLES)
			tool.set_custom_format(0,SurfaceTool.CUSTOM_RGBA_FLOAT if strips.has(p) or ("/Windows/Window_" in p and entry[1]=="Walnut") else SurfaceTool.CUSTOM_RG_FLOAT)
			batches[key]=tool
		var st:SurfaceTool=batches[key]
		var buf=entry[2]
		var normal_basis: Basis = tr.basis.inverse().transposed()
		var fillet:=0.0
		for i in range(0,buf.size(),8):
			if i%24==0:
				var a0=Vector3(buf[i],buf[i+1],buf[i+2])
				var a1=Vector3(buf[i+8],buf[i+9],buf[i+10])
				var a2=Vector3(buf[i+16],buf[i+17],buf[i+18])
				var span=maxf(a0.distance_to(a1),maxf(a1.distance_to(a2),a0.distance_to(a2)))
				var width=(a1-a0).cross(a2-a0).length()/maxf(span,1e-8)
				var n0=Vector3(buf[i+5],buf[i+6],buf[i+7])
				var n1=Vector3(buf[i+13],buf[i+14],buf[i+15])
				var n2=Vector3(buf[i+21],buf[i+22],buf[i+23])
				var bend=maxf(n0.distance_to(n1),maxf(n1.distance_to(n2),n0.distance_to(n2)))
				fillet=(1.-smoothstep(.0025,.007,width))*smoothstep(.025,.31,bend)
			var shade := 1.0
			if entry[1]=="Floor":
				var bevel=1.0-smoothstep(.52,.95,buf[i+6])
				shade=(.76+.24*posmod(p.hash()*47,101)/100.0)*lerpf(1,.78,bevel)
			elif entry[1]=="Panel" and "/Wainscot/" in p:
				var course=buf[i+4] - buf[i+1]/1.24
				shade=.92+.074*sin(course*21.2)
			elif entry[1]=="Ceiling":
				var board=floori((buf[i]+1.5966)*12/3.1932)
				var bevel=clampf((buf[i+1]+.113)/.0025,0,1)
				shade=(.78+.22*((board*17)%11)/10.0)*lerpf(1,.76,bevel)
			var wear := 0.0
			var v=tr*Vector3(buf[i],buf[i+1],buf[i+2])
			var attrib=mask_uv(tile,v+offset)
			if entry.size()>4 and not entry[4].is_empty():
				attrib.b=entry[4][i>>2]
				attrib.a=entry[4][(i>>2)+1]
			if strips.has(p):
				var slot=strips[p]
				var pt=Vector3(buf[i],buf[i+1],buf[i+2])
				attrib.b=pt.dot(Vector3(slot[0][0],slot[0][1],slot[0][2]))+slot[2]
				attrib.a=pt.dot(Vector3(slot[1][0],slot[1][1],slot[1][2]))+slot[3]
			st.set_custom(0,attrib)
			# Only narrow faces with turning normals qualify, irrespective of slope.
			if entry[1] in ["Walnut","Panel","Floor","Oak","Beam","Ceiling"]:
				var curvature=float(entry[5][i>>3]) if entry.size()>5 else fillet
				wear=curvature*(.27 if entry[1] in ["Floor","Ceiling"] else .46)
			st.set_color(Color(shade,shade,shade,wear))
			st.set_normal((normal_basis*Vector3(buf[i+5],buf[i+6],buf[i+7])).normalized())
			st.set_uv(Vector2(buf[i+3],buf[i+4]))
			st.add_vertex(tr*Vector3(buf[i],buf[i+1],buf[i+2]))
	for key in batches:
		var st:SurfaceTool=batches[key]
		st.generate_tangents()
		st.index()
		var mesh=ArrayMesh.new()
		var arrays=st.commit_to_arrays()
		# Mikk can return an axis fallback at tiny fillets. Reproject it
		# onto the split normal's tangent plane, retaining handedness.
		var normals:PackedVector3Array=arrays[Mesh.ARRAY_NORMAL]
		var tangents:PackedFloat32Array=arrays[Mesh.ARRAY_TANGENT]
		for j in normals.size():
			var n=normals[j]
			var k=4*j
			var t=Vector3(tangents[k],tangents[k+1],tangents[k+2])
			if absf(n.dot(t))<.001:continue
			t=t.slide(n)
			if t.length_squared()<1e-10:
				t=n.cross(Vector3.UP if absf(n.y)<.9 else Vector3.RIGHT)
			t=t.normalized()
			tangents[k]=t.x
			tangents[k+1]=t.y
			tangents[k+2]=t.z
		arrays[Mesh.ARRAY_TANGENT]=tangents
		mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES,arrays,[],{},st.get_custom_format(0)<<Mesh.ARRAY_FORMAT_CUSTOM0_SHIFT)
		var path="res://Arts/Scenes/L_MainRoom/Models/Architecture/"+key.trim_prefix("WhiteBox/").replace("/","_")+".res"
		if only:
			var old=load(path)
			if old.get_faces()!=mesh.get_faces():
				push_error(path)
				quit(1)
				return
			print("Matched ",key)
		if ResourceSaver.save(mesh,path,ResourceSaver.FLAG_COMPRESS)!=OK:
			quit(1)
			return
	if only or wood:
		quit()
		return
	# Single shared fanlight pane. Separate glazing from opaque GI geometry.
	var glass=SurfaceTool.new()
	glass.begin(Mesh.PRIMITIVE_TRIANGLES)
	for i in 96:
		for v in [Vector2.ZERO,Vector2.from_angle(PI*(i+1)/96.0),Vector2.from_angle(PI*i/96.0)]:
			glass.set_uv(v*.5+Vector2(.5,.5))
			glass.set_normal(Vector3.BACK)
			glass.add_vertex(Vector3(v.x,v.y,0)*.571)
	glass.generate_tangents()
	glass.index()
	if ResourceSaver.save(glass.commit(),"res://Arts/Scenes/L_MainRoom/Models/Architecture/FanPane.res")!=OK:
		quit(1)
		return
	print(batches.size()," batches + shared fanlight glass")
	quit()

# Planar projections for patina.py. UV2 is reserved for the GI baker.
const REGIONS = [
	Vector4(-2.4,-2.4,4.8,5.8), Vector4(-2.4,-.3,5.8,3.3), Vector4(-2.75,-2.75,5.5,6.5),
	Vector4(-2.5,-.3,5,4.6), Vector4(-2.5,-.3,5,4.6), Vector4(-.06,-.06,1.02,2.24),
	Vector4(-.04,.60,.65,1.80), Vector4(-.8,.55,1.6,2.65), Vector4(-1.6,0,3.2,.35)]
func region(p:String)->int:
	if "/FloorPlanks/" in p:return 0
	if "/Wall_Left" in p or "/Wall_Right" in p or "Panel_Side" in p or "Cap_Side" in p:return 1
	if "/Roof/" in p:return 2
	if "/DoorHinge/" in p:return 5
	if "Wall_Front" in p or "/Entry/" in p:return 3
	if "Wall_Back" in p:return 4
	if "/Leaf_" in p:return 6
	if "/Window_" in p:return 7
	if "OakCill" in p:return 8
	return -1

func mask_uv(tile:int, v:Vector3)->Color:
	if tile<0:return Color(-1,-1,0,0)
	var a=REGIONS[tile]
	var st=Vector2(v.x,v.y)
	if tile in [0,2,8]:st=Vector2(v.x,v.z)
	if tile==1:st=Vector2(v.z,v.y)
	if tile==6:st.x=absf(st.x)
	st=((st-Vector2(a.x,a.y))/Vector2(a.z,a.w)).clamp(Vector2(.009,.009),Vector2(.991,.991))
	st=(st+Vector2(tile%3,floori(tile/3.0)))/3.0
	return Color(st.x,st.y,0,0)
