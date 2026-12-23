extends SceneTree

# Exercise every option without generating the entire Cartesian product.
var failed := false
var count := 0

func check(ok: bool, message: String):
	if not ok:
		push_error(message)
		failed = true

func _initialize():
	var masks := ["VERTEX_R","VERTEX_G","VERTEX_B","VERTEX_A","MESH_R","MESH_G","MESH_B","MESH_A","UP"]
	for model in ["Default", "Foliage", "Fabric", "ClearCoat", "Glass"]:
		var path: String = "res://Arts/Shared/Materials/Scene/M_" + model + ".tres"
		var mat := load(path).duplicate() as ShaderMaterial
		check(mat.get_shader_feature("SHADING_MODEL") == model.to_upper(), path)
		check(mat.get_shader_feature("SURFACE_TYPE") == ("TRANSPARENT" if model=="Glass" else "OPAQUE"), path)
		if model == "Foliage":
			check(mat.get_shader_parameter("flip_back_normal") == true, path)
		for i in masks.size():
			var flags := {
				"DETAIL_ENABLE": "ON",
				"GLASS_REFRACTION": "ON" if model=="Glass" and i%2 else "OFF",
				"DETAIL_MASK_TYPE": masks[i],
				"DETAIL_UV_CHANNEL": "UV%d" % (1+i%4),
				"SURFACE_TYPE": "TRANSPARENT" if i%2 else "OPAQUE",
				"ALPHA_CLIP_ENABLE": "ON" if i%3 else "OFF",
				"CULL_MODE": ["ALL","FRONT","BACK"][i%3],
			}
			check(mat.set_shader_features(flags) == OK, str(flags))
			var names := []
			for info in mat.get_active_shader_uniform_list():
				names.append(info.name)
			check(names.has("alpha_cutoff") == (i%3 != 0), str(flags))
			check(names.has("flip_back_normal") == (i%3 != 2), str(flags))
			check(names.has("up_threshold") == (i == 8), str(flags))
			check(names.has("detail_uv_rotation") == (i%4 != 0), str(flags))
			check(names.has("wind_strength") == (model == "Foliage"), model)
			check(names.has("sheen_color") == (model == "Fabric"), model)
			check(names.has("coat_tex") == (model == "ClearCoat"), model)
			check(names.has("glass_ior") == (model == "Glass"), model)
			check(names.has("glass_distortion") == (model == "Glass" and i%2==1), model)
			count += 1
		mat.set_shader_parameter("up_threshold",0.37)
		check(mat.set_shader_feature("DETAIL_ENABLE","OFF") == OK, model)
		check(mat.set_shader_feature("DETAIL_ENABLE","ON") == OK, model)
		check(is_equal_approx(mat.get_shader_parameter("up_threshold"),0.37), model)
	print("Checked %d scene variants. Passed = %s" % [count,not failed])
	quit(int(failed))
