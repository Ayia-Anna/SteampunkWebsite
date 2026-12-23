extends SceneTree
func _initialize():run.call_deferred()
func run():
 var room=load("res://Arts/Scenes/L_MainRoom/L_MainRoom.tscn").instantiate()
 root.add_child(room)
 var cam=root.get_camera_3d()
 var desk=room.get_node("Finished/Furniture/Desk/Joinery")
 var index=room.get_node("Finished/Entry/Herbarium/Drawer3")
 var views={
 "Bench":[Vector3(-.24,.99,.22),Vector3(-1.54,.49,-.615)],
 "Handles":[Vector3(-.863,.732,-.65),Vector3(-1.35,.65,-.835)],
 "Wardrobe":[Vector3(.44,1.25,1.77),Vector3(-1.45,1.14,1.993)],
 "Lancet":[Vector3(-.78,1.59,1.656),Vector3(-1.57,1.572,1.99)],
 "Shelf":[Vector3(-1.47,1.285,-.929),Vector3(-1.996,1.436,-1.32)],
 "EntryDoor":[Vector3(.24,1.49,1.91),Vector3(0,1.482,3.03)],
 "SeatPlate":[Vector3(-1.39,2.235,-.257),Vector3(-2.048,2.461,-.585)],
 "Junction":[Vector3(.534,3.134,-.445),Vector3(.097,3.54,-.973)],
 "Eaves":[Vector3(-1.04,2.165,-.41),Vector3(-2.03,2.49,-1.173)],
 "Steam":[Vector3(.16,2.31,.1),Vector3(.04,3.55,-.97)],
 "Beam":[Vector3(-.47,2.888,.01),Vector3(-.46,3.45,-.47)],
 "Pull":[Vector3(-.47,1.19,.07),Vector3(-1.17,.578,-.74)],
 "Index":[index.global_position+Vector3(.27,.411,-.69),index.global_position+Vector3(0,0,-.10)]}
 for k in views:
  if k=="Pull":desk.position.x+=.261
  if k=="Index":index.position.z+=.219
  cam.global_position=views[k][0]
  cam.look_at(views[k][1])
  for i in 14:await RenderingServer.frame_post_draw
  root.get_texture().get_image().save_png("res://Docs/Previews/Attic/Fit"+k+".png")
 quit()
