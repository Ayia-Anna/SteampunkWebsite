extends SceneTree
func _initialize():run.call_deferred()
func run():
 var room=load("res://Arts/Scenes/L_MainRoom/L_MainRoom.tscn").instantiate()
 root.add_child(room)
 var cam=root.get_camera_3d()
 var label="Before" if "--before" in OS.get_cmdline_user_args() else "Aged"
 var views={
 "Case":[Vector3( .89,.49,2.446),Vector3(1.32,.145,1.61)],
 "Lip":[Vector3(1.36,.312,2.23),Vector3(1.32,.164,1.82)],
 "Planks":[Vector3(.13,.47,.04),Vector3(.1,.0,-.89)],
 "Knee":[Vector3(-1.27,1.49,-.878),Vector3(-1.95,1.32,-1.265)],
 "Brace":[Vector3(-.88,1.86,-.5),Vector3(-1.93,2.35,.48)],
 "Dado":[Vector3(.0,.50,-1.05),Vector3(.15,.51,-2.12)],
 "Rim":[Vector3(1.38,.948,.64),Vector3(2.09,.842,.99)],
 "Loft":[Vector3(-.05,1.24,1.1),Vector3(-1.5,2.8,.25)],
 "Tie":[Vector3(.08,2.44,1.68),Vector3(0,3.46,.48)],
 "Heel":[Vector3(-1.41,2.13,.02),Vector3(-1.95,2.21,.48)],
 "Walk":[Vector3(.23,.258,-.25),Vector3(.015,0,-.61)],
 "Desk":[Vector3(-.61,.978,.785),Vector3(-1.75,.597,.22)],
 "Main":[cam.global_position,cam.global_position-cam.global_basis.z]}
 for k in views:
  cam.global_position=views[k][0]
  cam.look_at(views[k][1])
  for i in 14:await RenderingServer.frame_post_draw
  root.get_texture().get_image().save_png("res://Docs/Previews/Attic/"+label+k+".png")
 quit()

