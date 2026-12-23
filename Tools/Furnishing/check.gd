extends SceneTree
func _initialize():run.call_deferred()
func check_ivy(room):
	var ivy=room.get_node("Finished/Props/LeftWall/Shelves/Stoneware/EnglishIvy/Craft_0_1")
	var bounds=ivy.global_transform*ivy.get_aabb()
	var faces=ivy.global_transform*ivy.mesh.get_faces()
	var hits=0
	for other in room.get_node("Finished").find_children("*","MeshInstance3D",true,false):
		if not other.mesh or "Stoneware" in str(other.get_path()):continue
		if not bounds.intersects(other.global_transform*other.get_aabb()):continue
		var tree=TriangleMesh.new()
		tree.create_from_faces(other.global_transform*other.mesh.get_faces())
		var count=0
		for i in range(0,faces.size(),3):
			for j in 3:
				var hit=tree.intersect_segment(faces[i+j],faces[i+(j+1)%3])
				if hit:
					if count==0:print("Ivy contact ",other.get_path()," ",hit.position)
					count+=1
					break
		hits+=count
	print("Ivy intersecting triangles ",hits)
	return hits==0
func check_clearances(room):
	var shelves=room.get_node("Finished/Props/LeftWall/Shelves")
	var margin=INF
	var previous=-INF
	for i in range(1,9):
		var book=shelves.get_node("Volume"+(str(i) if i>1 else ""))
		var bounds=book.get_node("Craft_0_1")
		var span=(book.transform*bounds.transform)*bounds.get_aabb()
		margin=min(margin,span.position.z-previous)
		previous=span.end.z
	var bell=room.get_node("Finished/Props/DeskProps/WardianCase")
	var clearance=INF
	for key in ["Maidenhair","Understory"]:
		var leaves=bell.get_node(key+"/Craft_0_1")
		var xf=bell.global_transform.affine_inverse()*leaves.global_transform
		for i in leaves.mesh.get_surface_count():
			for v in leaves.mesh.surface_get_arrays(i)[Mesh.ARRAY_VERTEX]:
				var q=xf*v
				# Conservative cylindrical / hemispherical envelope from Tools/Architecture/bell.gd.
				q.y=max(0.0,q.y-.414)
				clearance=min(clearance,.172-q.length())
	print("Minimum gaps (mm), shelf ",margin*1000," dome ",clearance*1000)
	return margin>0 and clearance>0
func run():
	DirAccess.make_dir_recursive_absolute(ProjectSettings.globalize_path("res://Docs/Previews/Attic"))
	var room=load("res://Arts/Scenes/L_MainRoom/L_MainRoom.tscn").instantiate()
	root.add_child(room)
	var count=0
	var bad=0
	for window in room.get_node("Finished/Windows").get_children():
		if not window.has_node("Fanlight/WalnutFinish"):continue
		var header=window.get_node("Fanlight/WalnutFinish")
		var posts=window.get_node("WalnutFinish")
		var seat=(header.global_transform*header.get_aabb()).position.y
		for side in [-1,1]:
			var post_top=-INF
			var arch_bottom=INF
			for v in posts.mesh.surface_get_arrays(0)[Mesh.ARRAY_VERTEX]:
				var pt=posts.transform*v
				# Jamb and outer arch share a surface. Probe their distinct rear edges.
				if pt.x*side>.558 and pt.x*side<.641 and pt.z<-.181 and pt.z>-.187:
					post_top=maxf(post_top,(posts.global_transform*v).y)
				if pt.x*side>.569 and absf(pt.z+.18)<.00001 and pt.y>2.37:
					arch_bottom=minf(arch_bottom,(posts.global_transform*v).y)
			var crown=-INF
			for v in header.mesh.surface_get_arrays(0)[Mesh.ARRAY_VERTEX]:
				if v.x*side>.63:crown=maxf(crown,(header.global_transform*v).y)
			print(window.name," arch ",side," crown gap mm ",(arch_bottom-crown)*1000)
			if absf(arch_bottom-crown)>.00001:bad+=1
			print(window.name," jamb ",side," header gap mm ",(seat-post_top)*1000)
			if absf(seat-post_top)>.00001:bad+=1
	if not check_clearances(room):bad+=1
	if not check_ivy(room):bad+=1
	var vertices=0
	var archive=room.get_node("WhiteBox/Replaced")
	if archive.visible or archive.can_process():bad+=1
	for node in room.get_node("WhiteBox").find_children("*","MeshInstance3D",true,false):
		if node.mesh and ("/Models/Furnishing/" in node.mesh.resource_path or "/Models/Architecture/" in node.mesh.resource_path):
			push_error("Finished asset under WhiteBox: "+str(node.get_path()))
			bad+=1
	for node in room.get_node("Finished").find_children("*","MeshInstance3D",true,false):
		if node.mesh==null or not ("/Models/Furnishing/" in node.mesh.resource_path or "/Models/Architecture/" in node.mesh.resource_path):continue
		for surface in node.mesh.get_surface_count():
			var a=node.mesh.surface_get_arrays(surface)
			count+=1
			var norms=a[Mesh.ARRAY_NORMAL]
			var tans=a[Mesh.ARRAY_TANGENT]
			var uv=a[Mesh.ARRAY_TEX_UV]
			var idx=a[Mesh.ARRAY_INDEX]
			var size=idx.size() if idx!=null else norms.size()
			for k in range(0,size,3):
				var p=uv[idx[k] if idx!=null else k]
				var q=uv[idx[k+1] if idx!=null else k+1]
				var r=uv[idx[k+2] if idx!=null else k+2]
				if not p.is_finite() or (q-p).cross(r-p)==0:
					if bad<5:print("Invalid UV ",node.get_path()," ",surface," ",k)
					bad+=1
			vertices+=norms.size()
			for j in norms.size():
				var t=Vector3(tans[4*j],tans[4*j+1],tans[4*j+2])
				if not t.is_finite() or not norms[j].is_finite() or abs(t.length()-1)>.01 or abs(t.dot(norms[j]))>.02 or abs(norms[j].length()-1)>.01:
					if bad<5:
						print("Invalid tangent frame ",node.get_path()," surface ",surface," vertex ",j," position ",a[Mesh.ARRAY_VERTEX][j]," N ",norms[j]," T ",t)
					bad+=1
	print("MESH QA ",count," verts ",vertices," invalid ",bad)
	var cam=root.get_camera_3d()
	var original=cam.global_transform
	var leaf=room.get_node("Finished/Windows/Window_2/Leaf_R")
	var rest=leaf.transform
	for n in ["Tea","Bell","Desk","Door","Case","Seat","Bed","Boiler","Floor","Room","Closed","Reopen"]:
		if n=="Tea":
			cam.position=Vector3(-.41,1.036,-.992)
			cam.look_at(Vector3(-.117,.846,-1.49))
		if n=="Desk":
			cam.position=Vector3(-.28,1.47,1.42)
			cam.look_at(Vector3(-1.82,1.29,.26))
		if n=="Boiler":
			cam.position=Vector3(-.74,.98,1.74)
			cam.look_at(Vector3(-1.83,.72,1.16))
		if n=="Seat":
			cam.position=Vector3(-.53,1.23,-.54)
			cam.look_at(Vector3(.45,.69,-1.64))
		if n=="Bed":
			cam.position=Vector3(.14,1.46,1.79)
			cam.look_at(Vector3(1.75,.87,-.21))
		if n=="Case":
			cam.position=Vector3(-.34,1.47,.82)
			cam.look_at(Vector3(-1.66,1.07,2.31))
		if n=="Bell" or n=="DarkBell":
			cam.position=Vector3(-1.14,1.22,.54)
			cam.look_at(Vector3(-1.745,1.1,.135))
		if n=="Detail":
			cam.position=Vector3(-1.19,1.13,.42)
			cam.look_at(Vector3(-1.745,1.102,.135))
		if n=="Shoulder":
			cam.position=Vector3(-1.43,1.43,.372)
			cam.look_at(Vector3(-1.745,1.32,.135))
		if n=="BellSide":
			cam.position=Vector3(-1.46,1.26,.92)
			cam.look_at(Vector3(-1.745,1.08,.135))
		if n=="Pane":
			cam.position=Vector3(.81,1.66,-1.18)
			cam.look_at(Vector3(-.42,1.74,-2.24))
		if n=="Floor":room.get_node("Finished/Windows/FanlightDrive").closure=0
		leaf.transform=rest
		if n=="Shut":leaf.rotation.y=0
		if n=="Sill":
			cam.position=Vector3(-.36,1.15,-1.53)
			cam.look_at(Vector3(-.77,.69,-2.11))
		if n=="OpenLeaf":
			cam.position=Vector3(1.08,2.12,-1.94)
			cam.look_at(Vector3(1.25,2.18,-2.17))
		if n=="Wainscot":
			cam.position=Vector3(1.03,1.12,2.91)
			cam.look_at(Vector3(2.1,.76,1.45))
		if n=="Outside":
			cam.position=Vector3(.28,2.46,-3.33)
			cam.look_at(Vector3(.68,2.37,-2.16))
		if n=="Wood":
			cam.position=Vector3(-.58,1.89,1.52)
			cam.look_at(Vector3(-.98,3.13,.43))
		if n=="Beam":
			cam.position=Vector3(.19,2.34,1.87)
			cam.look_at(Vector3(0,3.53,.48))
		if n=="Catch":
			cam.position=Vector3(-.52,1.46,-1.81)
			cam.look_at(Vector3(-.72,1.36,-2.18))
		if n=="Latch":
			cam.position=Vector3(-.16,1.13,2.1)
			cam.look_at(Vector3(-.24,1.15,3.06))
		if n=="Hinge":
			cam.position=Vector3(-.265,2.178,-1.93)
			cam.look_at(Vector3(-.15,2.18,-2.18))
		if n=="Arch":
			cam.position=Vector3(-.59,2.52,-1.47)
			cam.look_at(Vector3(-.84,2.74,-2.17))
		if n=="Knob":
			cam.position=Vector3(-.1,1.09,2.61)
			cam.look_at(Vector3(-.39,.97,3))
		if n=="Room":cam.global_transform=original
		if n=="Door":
			cam.position=Vector3(.15,1.35,.1)
			cam.look_at(Vector3(0,1.28,3))
		if n=="Window":
			cam.position=Vector3(-.34,1.97,-.24)
			cam.look_at(Vector3(-.61,2.62,-2.2))
		if n=="Floor":
			cam.position=Vector3(-.18,1.2,.45)
			cam.look_at(Vector3(-.29,.1,-.3))
		if n in ["Closed","Reopen"]:
			cam.global_transform=original
			room.get_node("Finished/Windows/FanlightDrive").closure=1 if n=="Closed" else 0
		for i in 23:await RenderingServer.frame_post_draw
		print(n,root.get_texture().get_image().save_png("res://Docs/Previews/Attic/FinalFit"+n+".png"))
	quit(1 if bad or not count else 0)
