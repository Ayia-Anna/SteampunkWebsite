extends SceneTree
const DEST="res://Arts/Scenes/L_MainRoom/"
func _initialize():
	var scene=load(DEST+"L_MainRoom.tscn").instantiate()
	for design in ["Hearth","Entry"]:
		var main=design=="Hearth"
		var src=scene.get_node("WhiteBox/Rugs/"+("HearthRug/Ground" if main else "Doormat/Pile"))
		var mesh=ArrayMesh.new()
		var bounds=src.mesh.get_aabb()
		var st=SurfaceTool.new()
		st.begin(Mesh.PRIMITIVE_TRIANGLES)
		var half=bounds.size*.5
		var corner=.019 if main else .026
		var last=[]
		var edge=0.
		var profile=[Vector3(.004,0,-PI/2),Vector3(.0013,.001,-.72),Vector3(0,.0038,0),Vector3(0,bounds.size.y-.004,0),Vector3(.0011,bounds.size.y-.0012,.78),Vector3(.004,bounds.size.y,PI/2)]
		for l in profile.size():
			var row=[]
			if l>0:edge+=Vector2(profile[l].x-profile[l-1].x,profile[l].y-profile[l-1].y).length()
			var along=0.
			for j in 53:
				var q=(j%52)/13
				var u=Vector2.from_angle((q+(j%13)/12.)*PI*.5)
				var anchor=Vector2.from_angle((q+.5)*PI*.5).sign()*Vector2(half.x-corner,half.z-corner)
				var xz=anchor+u*(corner-profile[l].x)
				var v=Vector3(xz.x,bounds.position.y+profile[l].y,xz.y)
				var t=profile[l].z
				if j>0:along+=v.distance_to(row[-1][0])
				row.append([v,Vector3(u.x*cos(t),sin(t),u.y*cos(t)),Vector2(along,.002+edge)/bounds.size.z])
				if j==0:continue
				if l>0:
					for k in [0,1,2,1,3,2]:
						var a=(last if k<2 else row)[j-1+k%2]
						st.set_normal(a[1])
						st.set_uv(a[2])
						st.add_vertex(a[0])
				if l==0 or l==profile.size()-1:
					for a in [Vector3(0,v.y,0),v if l==0 else row[-2][0],row[-2][0] if l==0 else v]:
						st.set_normal(Vector3.DOWN if l==0 else Vector3.UP)
						st.set_uv(Vector2(.5+a.x/(bounds.size.x-.008),.5+a.z/(bounds.size.z-.008)))
						st.add_vertex(a)
			last=row
		st.generate_tangents()
		st.commit(mesh)
		var base:Material
		for j in [2,1,0]:
			var mat=ShaderMaterial.new()
			mat.shader=load("res://Arts/Shaders/Scene/scene.gdshader")
			mat.shader_feature_values={"SHADING_MODEL":"FABRIC","ALPHA_CLIP_ENABLE":"ON" if j>0 else "OFF"}
			mat.set_shader_parameter("main_tex",load(DEST+"Textures/Wool/"+design+".png"))
			mat.set_shader_parameter("material_tex",load(DEST+"Textures/Wool/"+design+"Fiber.png"))
			mat.set_shader_parameter("pile_height_mm",j*(1.25 if main else .94))
			mat.set_shader_parameter("sheen_strength",.21+j*.08)
			mat.set_shader_parameter("normal_intensity",.67)
			if j>0:mat.set_shader_parameter("alpha_cutoff",.47 if j==1 else .73)
			mat.next_pass=base
			base=mat
		var name=DEST+"Materials/Furnishing/"+design+"Wool.tres"
		assert(ResourceSaver.save(base,name)==OK)
		mesh.surface_set_material(0,load(name))
		assert(ResourceSaver.save(mesh,DEST+"Models/Furnishing/"+design+"Wool.res")==OK)
		print("Woven ",design,mesh.get_aabb())
	scene.free()
	quit()
