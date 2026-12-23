extends SceneTree
const BASE="res://Arts/Scenes/L_MainRoom/"
const OUT=BASE+"Models/Furnishing/HallBenchCrossStrap.res"
func _initialize():
	var old=load(BASE+"Models/Furnishing/Entry_HallBench_1_1.res")
	var mesh=ArrayMesh.new()
	for i in [2,3]:
		mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES,old.surface_get_arrays(i),[],{},old.surface_get_format(i))
		mesh.surface_set_material(i-2,old.surface_get_material(i))
	var f=FileAccess.open(ProjectSettings.globalize_path("res://").path_join("../SteampunkArt/SourceArt/Blender/Court.bin"),FileAccess.READ)
	var names=["CourtPatent","CourtLining","CourtSole","Brass","CourtBinding"]
	for name in names:
		var st=SurfaceTool.new()
		st.begin(Mesh.PRIMITIVE_TRIANGLES)
		st.set_material(load(BASE+"Materials/Furnishing/"+name+".tres"))
		for j in f.get_32():
			var p=Vector3(f.get_float(),f.get_float(),f.get_float())
			st.set_normal(Vector3(f.get_float(),f.get_float(),f.get_float()).normalized())
			st.set_uv(Vector2(f.get_float(),f.get_float()))
			st.add_vertex(p+Vector3.UP*.1195)
		st.index()
		st.generate_tangents()
		st.commit(mesh)
	assert(f.get_position()==f.get_length())
	print(mesh.get_surface_count(),mesh.get_aabb())
	quit(ResourceSaver.save(mesh,OUT,ResourceSaver.FLAG_COMPRESS))
