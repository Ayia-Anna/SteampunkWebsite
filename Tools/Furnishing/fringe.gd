extends SceneTree
func _initialize():
	var rng=RandomNumberGenerator.new()
	rng.seed=43086
	var st=SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	var old=load("res://Arts/Scenes/L_MainRoom/L_MainRoom.tscn").instantiate()
	var count=0
	for source in old.get_node("WhiteBox/Rugs/HearthRug").get_children():
		if not source.name.begins_with("Fringe"):continue
		count+=1
		var side=signf(source.position.z)
		var lean=rng.randf_range(-.005,.005)
		var reach=rng.randf_range(.050,.056)
		for strand in 10:
			var dx=(strand-4.5)*.00123
			var drift=rng.randf_range(-.001,.001)
			var length=reach+rng.randf_range(-.004,.004)
			var shade=rng.randf_range(.82,1.18)
			var phase=rng.randf()*TAU
			var last=[]
			for j in 10:
				var t=j/9.0
				var wave=phase+t*10
				var x=source.position.x+lean*t*t+dx*(1.-.52*sin(minf(t*2.7,1.)*PI)+.58*t*t)+t*drift+.00037*sin(wave)
				var y=.0022+.0045*pow(1.-t,3)+.00055*cos(wave)+.0006*(strand%2)
				var z=side*(.838+t*length)
				var r=(.00077+.00015*sin(t*PI*2))*(.50 if j==9 else 1.)
				var row=[]
				for i in 5:
					var ang=TAU*i/5.+.44*t
					var normal=Vector3(cos(ang),sin(ang),0)
					row.append([Vector3(x,y,z)+normal*r,normal])
				if j>0:
					for i in 5:
						for k in ([0,2,1,1,2,3] if side>0 else [0,1,2,1,3,2]):
							var point=(row if k>=2 else last)[(i+k%2)%5]
							st.set_normal(point[1])
							st.set_uv(Vector2((i+k%2)/5.,(j-1+(k>>1))/9.))
							st.set_color(Color(.134,.107,.074)*Color(shade,shade,shade))
							st.add_vertex(point[0])
				last=row
	assert(count==86)
	var m=StandardMaterial3D.new()
	m.vertex_color_use_as_albedo=true
	m.roughness=.94
	m.cull_mode=BaseMaterial3D.CULL_DISABLED
	st.set_material(m)
	st.generate_tangents()
	st.index()
	var mesh=st.commit()
	var dest="res://Arts/Scenes/L_MainRoom/Models/Furnishing/Fringe.res"
	assert(ResourceSaver.save(mesh,dest,ResourceSaver.FLAG_COMPRESS)==OK)
	print("Saved tassels ",count,"  ",mesh.get_aabb())
	old.free()
	quit()
