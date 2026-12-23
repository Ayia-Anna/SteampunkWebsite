extends SceneTree
func _initialize(): run.call_deferred()
func run():
 var room=load("res://Arts/Scenes/L_MainRoom/L_MainRoom.tscn").instantiate()
 root.add_child(room)
 var cam=root.get_camera_3d()
 var i=0
 for pair in [[Vector3(-.46,1.53,-.41),Vector3(-1.79,.933,-.41)],[Vector3(-.89,1.43,.599),Vector3(-1.865,1.11,.135)],[Vector3(-1.23,1.105,-.193),Vector3(-1.94,.97,-.34)],[Vector3(1.39,1.108,2.15),Vector3(1.24,.952,2.73)],[Vector3(1.19,1.595,-1.505),Vector3(1.966,1.521,-1.514)],[Vector3(-1.586,1.044,-.319),Vector3(-1.864,.855,-.411)],[Vector3(-1.565,.902,-.47),Vector3(-1.864,.855,-.411)],[Vector3(-.885,1.16,.17),Vector3(-1.865,1.114,.135)],[Vector3(-1.32,1.102,.12),Vector3(-1.865,1.069,.135)],[Vector3(-.899,1.21,-.60),Vector3(-1.879,.938,-.39)],[Vector3(-1.134,1.071,-.485),Vector3(-1.89,.95,-.41)],[Vector3(-1.53,1.01,-.461),Vector3(-1.86,.931,-.438)],[Vector3(1.103,.94,2.37),Vector3(1.234,.937,2.702)],[Vector3(1.158,.90,2.345),Vector3(1.232,.944,2.71)],[Vector3(1.19,.972,2.325),Vector3(1.232,.945,2.72)],[Vector3(1.295,1.013,2.35),Vector3(1.232,.943,2.72)]]:
  cam.fov=[53,38,34,28,34,25,30,43,29,40,32,26,34,34,34,34][i]
  cam.global_position=pair[0]
  cam.look_at(pair[1])
  for j in 24:await RenderingServer.frame_post_draw
  root.get_texture().get_image().save_png("res://Docs/Previews/Attic/Optics"+str(i)+".png")
  i+=1
 quit()
