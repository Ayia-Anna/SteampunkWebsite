extends SceneTree
# The shell spans several surfaces. Compare positions across the material boundaries.
const VESSELS = ["MelissaDecanter", "RosaDecanter", "GentianaDecanter", "Graduates", "SwanNeck", "BotanicalSamples", "DispensaryBay", "CrystalInk"]

func _initialize():
	var failures := 0
	for key in VESSELS:
		var mesh = load("res://Arts/Scenes/L_MainRoom/Models/Furnishing/" + key + "Glass.res")
		var normals := {}
		var edges := {}
		var splits := {}
		var invalid := 0
		var flipped := 0
		for k in mesh.get_surface_count():
			var material = mesh.surface_get_material(k).resource_path.get_file()
			# source_color requires Color on disk, even for a vec3 shader uniform.
			var mat = mesh.surface_get_material(k)
			if mat is ShaderMaterial and mat.shader and mat.shader.resource_path.get_file() in ["desk_liquid.gdshader", "lab_vessel.gdshader"]:
				var dye = mat.get_shader_parameter("dye")
				if not (dye is Color) or dye.v <= 0.:
					push_error(key + " invalid editor dye in " + material)
					failures += 1
			if material not in ["Optical.tres", "BottleGreen.tres", "LabInner.tres", "InkCrystal.tres", "InkLining.tres"]:
				continue
			var arrays = mesh.surface_get_arrays(k)
			var vertices = arrays[Mesh.ARRAY_VERTEX]
			var ns = arrays[Mesh.ARRAY_NORMAL]
			var ids = arrays[Mesh.ARRAY_INDEX]
			for j in vertices.size():
				var p = vertices[j]
				var n = ns[j]
				if not n.is_normalized() or not n.is_finite() or not p.is_finite():
					invalid += 1
				if normals.has(p) and normals[p].angle_to(n) > .001:
					splits[p] = true
				normals[p] = n
			for j in range(0,ids.size(),3):
				var a = vertices[ids[j]]
				var b = vertices[ids[j+1]]
				var c = vertices[ids[j+2]]
				var face = (c-a).cross(b-a)
				if face.dot(ns[ids[j]] + ns[ids[j+1]] + ns[ids[j+2]]) <= 0.:
					flipped += 1
				for edge in [[a,b], [b,c], [c,a]]:
					edge.sort()
					edges[edge] = edges.get(edge,0) + 1
		var open_edges = edges.values().filter(func(v): return v != 2).size()
		print(key, " vertices ", normals.size(), " splits ", splits.size(), " invalid ", invalid, " nonmanifold ", open_edges, " reversed ", flipped)
		if normals.is_empty() or splits.size() + invalid + open_edges + flipped > 0:
			failures += 1
	quit(1 if failures else 0)
