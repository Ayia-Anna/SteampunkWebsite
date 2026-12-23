extends SceneTree
func _initialize():run.call_deferred()
func run():
 var room=load("res://Arts/Scenes/L_MainRoom/L_MainRoom.tscn").instantiate()
 root.add_child(room)
 var cam=root.get_camera_3d()
 var views={
 "ShaftSide":[Vector3(-.458,2.16,-1.84),Vector3(0,2.15,-1.99)],
 "ShaftSocket":[Vector3(-.144,1.937,-1.78),Vector3(0,1.896,-1.989)],
 "TableLight":[Vector3(-1.088,1.218,.361),Vector3(-1.627,.79,-.155)],
 "Regulator":[Vector3(-.285,1.79,-1.572),Vector3(0,1.623,-1.975)],
 "Dial":[Vector3(-.11,1.79,-1.606),Vector3(0,1.735,-1.923)],
 "Shaft":[Vector3(-.195,2.015,-1.815),Vector3(0,2.136,-1.996)],
 "Endgrain":[Vector3(-1.136,.833,.835),Vector3(-1.69,.758,.408)],
 "Shellac":[Vector3(-1.19,.989,.629),Vector3(-1.589,.79,-.305)],
 "WritingEdge":[Vector3(-1.087,1.042,.548),Vector3(-1.462,.776,.312)],
 "Pull":[Vector3(-1.078,.712,.101),Vector3(-1.338,.668,-.02)],
 "PullSide":[Vector3(-1.25,.736,.217),Vector3(-1.344,.669,-.021)],
 "Index":[Vector3(1.02,.625,2.07),Vector3(1.22,.523,2.528)],
 "Bank":[Vector3(.89,.844,1.901),Vector3(1.219,.446,2.517)],
 "Corner":[Vector3(-1.236,.92,.594),Vector3(-1.41,.776,.382)],
 "Knob":[Vector3(-1.064,.623,-1.03),Vector3(-1.34,.609,-1.15)],
 "ShelfEdge":[Vector3(-1.661,1.476,-.945),Vector3(-1.91,1.474,-1.17)],
 "TeaWood":[Vector3(-.66,.956,-.86),Vector3(-.1,.735,-1.78)],
 "EntryFace":[Vector3(.27,1.52,1.748),Vector3(0,1.22,2.93)],
 "GripPair":[Vector3(-.97,1.206,2.207),Vector3(-1.517,1.108,1.99)],
 "Work":[Vector3(-.53,.749,.103),Vector3(-1.381,.603,-.46)],
 "Arris":[Vector3(-1.37,2.38,.775),Vector3(-1.678,2.61,.539)],
 "Cap":[Vector3(1.84,1.106,.77),Vector3(2.077,.918,1.04)],
 "Window":[Vector3(.63,2.05,-1.34),Vector3(.78,2.57,-2.36)],
 "Grip":[Vector3(.18,1.55,-1.64),Vector3(0,1.36,-2.27)],
 "Brace":[Vector3(-1.13,2.27,.99),Vector3(-1.72,2.69,.48)],
 "Rail":[Vector3(1.61,1.06,.57),Vector3(2.08,.877,1.06)],
 "Shelf":[Vector3(-1.34,1.53,-.87),Vector3(-1.97,1.73,-1.53)],
 "Rafter":[Vector3(-.49,2.14,-.32),Vector3(-1.03,3.31,.48)],
 "Overview":[cam.global_position,cam.global_position-cam.global_basis.z],
 "Outer":[Vector3(-1.08,1.774,2.548),Vector3(-1.544,1.832,2.386)],
 "Inner":[Vector3(-1.26,1.793,1.33),Vector3(-1.532,1.811,1.604)],
 "Wardrobe":[Vector3(.45,1.344,2.12),Vector3(-1.5,1.17,1.99)],
 "Floor":[Vector3(-.26,1.27,.54),Vector3(.075,0,-.775)],
 "Light":[Vector3(.18,.506,.215),Vector3(.025,0,-.768)],
 "Room":[Vector3(-.29,.89,1.59),Vector3(.04,0,-1.14)],
 "Panels":[Vector3(1.36,.973,.73),Vector3(2.11,.766,1.168)],
 "Lower":[Vector3(.87,.45,-.837),Vector3(1.758,.36,-1.49)],
 "Writing":[Vector3(-1.026,1.43,.613),Vector3(-1.701,.781,-.08)],
 "Desk":[Vector3(-.25,1.12,.54),Vector3(-1.54,.52,-.484)]}
 for k in views:
  cam.global_position=views[k][0]
  cam.look_at(views[k][1])
  for i in 16:await RenderingServer.frame_post_draw
  var prefix="BeforeOak" if "--before" in OS.get_cmdline_user_args() else "Stock"
  root.get_texture().get_image().save_png("res://Docs/Previews/Attic/"+prefix+k+".png")
 quit()
