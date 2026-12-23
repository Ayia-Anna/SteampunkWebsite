extends SceneTree
# Meridian in (radius,height), normals come from the tangent to the profile.
func lathe(profile: PackedVector2Array, segments: int, path: String):
	var tool := SurfaceTool.new()
	tool.begin(Mesh.PRIMITIVE_TRIANGLES)
	var distance := 0.0
	for i in range(profile.size()-1):
		var arc := profile[i].distance_to(profile[i+1])
		for j in segments:
			for k in [0,2,1,2,3,1]:
				var index: int=i+k%2
				var p=profile[index]
				var u=(j+(1 if k>=2 else 0))/float(segments)
				var t=u*TAU
				var slope=(profile[min(index+1,profile.size()-1)]-profile[max(index-1,0)]).normalized()
				var n=Vector3(cos(t)*slope.y,-slope.x,sin(t)*slope.y)
				tool.set_normal(n)
				tool.set_uv(Vector2(u,(distance + arc * (k%2)) / .72))
				var knob=smoothstep(.570,.59,p.y)
				var lip=1.0-smoothstep(.079,.091,p.y)
				tool.set_color(Color(knob,lip,1,max(knob,lip*.38)))
				tool.add_vertex(Vector3(p.x*cos(t),p.y,p.x*sin(t)))
		distance += arc
	tool.generate_tangents()
	tool.index()
	var mesh=tool.commit()
	if ResourceSaver.save(mesh,path,ResourceSaver.FLAG_COMPRESS)!=OK:
		quit(1)

func _initialize():
	# Millimetres. Keep the original sealing diameter and the plant clearance.
	var p=PackedVector2Array()
	for point in [[168,73],[168.5,69],[170,67.3],[172,67],[174.8,67.7],[176.6,69.7],
			[177.2,72],[176.95,74.2],[175.8,76],[174.3,77.4],[173.3,79.3],[173,82],
			[173,89],[173.3,121],[173.5,212],[173.5,332],[173,392]]:
		p.append(Vector2(point[0],point[1])*.001)
	# Elliptical shoulder blended into the foot of a hand-turned button.
	for j in range(1,54):
		var a=j*1.36/53.
		p.append(Vector2(.173*cos(a),.392+.181*sin(a)))
	for point in [[33,570],[30,571],[27,572.5],[25.6,574],[25.2,575.5],[25.7,577],
			[26.6,578.3],[26.8,579.6],[26.1,581],[24.4,582],[20,583],[17.5,584.6],
			[15.8,587],[15.2,590.1],[15.6,593],[17,595.3],[20,597.7],[24,600],
			[27.5,603.2],[29.7,607.2],[30.6,611.7],[30.5,616],[29.3,620.2],
			[26.8,624],[23.3,627.3],[18.4,630],[12.7,631.8],[6.7,632.8],[.01,633.2]]:
		p.append(Vector2(point[0],point[1])*.001)
	lathe(p,192,"res://Arts/Scenes/L_MainRoom/Models/WardianBell.res")
	quit()
