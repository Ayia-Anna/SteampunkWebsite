extends SceneTree
const SRC="../SteampunkArt/SourceArt/Furnishing/"
const DEST="res://Arts/Scenes/L_MainRoom/"
func _initialize():
	var input=OS.get_environment("TEMP")+"/sop" if "--sop" in OS.get_cmdline_user_args() else SRC
	var batches=JSON.parse_string(FileAccess.get_file_as_string(input+"manifest.json"))[1]
	var f=FileAccess.open(input+"interior.bin",FileAccess.READ)
	var id=0
	for batch in batches:
		if "--writing" in OS.get_cmdline_user_args() and batch[0]!="WhiteBox/Furniture/Desk":
			for entry in batch[3]:f.seek(f.get_position()+int(entry[1])*56)
			continue
		if "--wood" in OS.get_cmdline_user_args() and not batch[3].any(func(item):return item[0] in ["Walnut","Oak","Sapele"]):
			for entry in batch[3]:f.seek(f.get_position()+int(entry[1])*56)
			continue
		if "--seating" in OS.get_cmdline_user_args() and not (batch[0]=="WhiteBox/Props/LeftWall/Shelves" or "/ReadingChair" in batch[0]):
			for entry in batch[3]:
				f.seek(f.get_position()+int(entry[1])*56)
			continue
		if "--cases" in OS.get_cmdline_user_args() and not (batch[0] in ["WhiteBox/Entry/TravelCase","WhiteBox/Entry/TravelCase/Grip","WhiteBox/Entry/TravelCase/Volume","WhiteBox/Entry/TravelCase/Volume2","WhiteBox/Furniture/Chair","WhiteBox/Furniture/TeaCorner/ReadingChair","WhiteBox/Furniture/Desk/Archives/SampleBox","WhiteBox/Pipes/Distribution/RoofReturn2"]):
			for entry in batch[3]:
				f.seek(f.get_position()+int(entry[1])*56)
			continue
		if "--hardware" in OS.get_cmdline_user_args() and not (batch[0]=="WhiteBox/Entry" or batch[0].begins_with("WhiteBox/Pipes/") or batch[0].begins_with("WhiteBox/Windows/Curtains") or batch[0].begins_with("WhiteBox/Furniture/Boiler")):
			for entry in batch[3]:
				f.seek(f.get_position()+int(entry[1])*56)
			continue
		if "--botanical" in OS.get_cmdline_user_args() and not (batch[0].ends_with("/Chair") or "/PedestalTable" in batch[0] or batch[0].ends_with("/Distribution") or batch[0].ends_with("/HallBench") or batch[0].ends_with("/Desk/Joinery") or batch[0].ends_with("/FernStand") or "/ReadingChair" in batch[0] or "/BoilerRiser" in batch[0] or batch[3].any(func(item):return item[0] in ["Leaf","Stem"])):
			for entry in batch[3]:
				f.seek(f.get_position()+int(entry[1])*56)
			continue
		if "--display" in OS.get_cmdline_user_args() and not (batch[0].contains("/ChartQuiver/") or batch[0].contains("/Cabinet") or batch[0].contains("/Shelves")):
			for entry in batch[3]:
				f.seek(f.get_position()+int(entry[1])*56)
			continue
		if "--library" in OS.get_cmdline_user_args() and not (batch[0] in ["WhiteBox/Entry","WhiteBox/Props/DeskProps"] or batch[0].contains("/ChartQuiver/") or batch[0].contains("/Cabinet") or batch[0].contains("/Volume") or batch[0].contains("/Planter") or batch[0].contains("/WardianCase") or batch[0].contains("/Shelves") or batch[0].contains("/Journal/Page")):
			for entry in batch[3]:
				f.seek(f.get_position()+int(entry[1])*56)
			continue
		if "--tea-lamp" in OS.get_cmdline_user_args() and not ("/TeaService/Tea" in batch[0] or "/ArticulatedLamp" in batch[0] or (batch[0].ends_with("/DeskProps") and batch[2]==1)):
			for entry in batch[3]:
				f.seek(f.get_position()+int(entry[1])*56)
			continue
		var mesh=ArrayMesh.new()
		for item in batch[3]:
			var finish="CabinetGlass" if item[0]=="Glass" and batch[0].contains("/Cabinet/") else item[0]
			if item[0]=="Glass" and batch[0].ends_with("/ObservatoryClock"):finish="ClockCrystal"
			if item[0]=="Leaf" and batch[0].contains("/WardianCase/"):finish="Fern"
			if item[0]=="Leather" and batch[0]=="WhiteBox/Furniture/Chair":finish="SaddleHide"
			if "--sop" in OS.get_cmdline_user_args():
				if item[0] in ["Sapele","Walnut"] and "/Wardrobe" in batch[0]:finish="WardrobeFrame"
				if item[0]=="Sapele" and batch[0].contains("/Wardrobe/Door"):finish="Armoire"
				if "/Pipes/" in batch[0]:
					if item[0]=="Copper":finish="Gunmetal" if batch[0].ends_with("/RidgeCircuit/West") else "AgedPipe"
					if item[0] in ["Brass","Bronze"]:finish="Union"
				if item[0]=="Leather" and batch[0]=="WhiteBox/Entry/TravelCase":finish="TravelHide"
				if item[0]=="Walnut" and batch[0].ends_with("/LeftWall/Shelves"):finish="ShelfStock"
			var mat=load(DEST+"Materials/Furnishing/"+finish+".tres")
			if mat==null:
				quit(1)
				return
			var st=SurfaceTool.new()
			st.begin(Mesh.PRIMITIVE_TRIANGLES)
			st.set_material(mat)
			st.set_custom_format(0,SurfaceTool.CUSTOM_RGBA_FLOAT)
			var a=f.get_buffer(int(item[1])*56).to_float32_array()
			for i in range(0,a.size(),14):
				var n=Vector3(a[i+3],a[i+4],a[i+5])
				st.set_normal(n)
				st.set_uv(Vector2(a[i+6],a[i+7]))
				var v=a[i+8]
				st.set_color(Color(v,v,v,a[i+11]))
				st.set_custom(0,Color(a[i+9],a[i+10],a[i+12],a[i+13]))
				st.add_vertex(Vector3(a[i],a[i+1],a[i+2]))
			st.generate_tangents()
			st.index()
			var arrays=st.commit_to_arrays()
			var tangents: PackedFloat32Array=arrays[Mesh.ARRAY_TANGENT]
			var normals: PackedVector3Array=arrays[Mesh.ARRAY_NORMAL]
			for j in normals.size():
				var normal=normals[j]
				var k=j*4
				var tangent=Vector3(tangents[k],tangents[k+1],tangents[k+2])
				if not tangent.is_finite() or abs(normal.dot(tangent))>.001 or tangent.length_squared()<.99:
					tangent=normal.cross(Vector3.UP if abs(normal.y)<.9 else Vector3.RIGHT).normalized()
					for axis in 3:tangents[k+axis]=tangent[axis]
			arrays[Mesh.ARRAY_TANGENT]=tangents
			var before=mesh.get_surface_count()
			mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES,arrays,[],{},Mesh.ARRAY_CUSTOM_RGBA_FLOAT<<Mesh.ARRAY_FORMAT_CUSTOM0_SHIFT)
			if mesh.get_surface_count()!=before+1:
				quit(1)
				return
			mesh.surface_set_material(mesh.get_surface_count()-1,mat)
		var name=batch[0].trim_prefix("WhiteBox/").replace("/","_")+"_%d_%d.res"%[batch[1],batch[2]]
		if ResourceSaver.save(mesh,DEST+"Models/Furnishing/"+name,ResourceSaver.FLAG_COMPRESS)!=OK:
			quit(1)
			return
		id+=1
	print("Saved ",id," batches, bytes ",f.get_position(),"/",f.get_length())
	quit()
