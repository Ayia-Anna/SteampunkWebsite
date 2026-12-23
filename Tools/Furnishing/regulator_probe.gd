extends SceneTree
func _initialize():run.call_deferred()
func run():
 var room=load("res://Arts/Scenes/L_MainRoom/L_MainRoom.tscn").instantiate()
 root.add_child(room)
 var drive=room.get_node("Finished/Windows/FanlightDrive")
 for obj in room.get_node("Finished").find_children("*","MeshInstance3D",true,false):
  if not obj.mesh or drive.is_ancestor_of(obj):continue
  var t=drive.global_transform.affine_inverse()*obj.global_transform
  if not (t*obj.get_aabb()).intersects(AABB(Vector3(-.08,1.3,-.25),Vector3(.16,1.2,.45))):continue
  var shape=TriangleMesh.new()
  shape.create_from_faces(t*obj.mesh.get_faces())
  for h in [1.58,1.87,2.14,2.386]:
   var pt=Vector3(.029,h,.4)
   var hit=shape.intersect_segment(pt,pt-Vector3(0,0,.65))
   if hit:print(obj.get_path()," ",h," ",hit.position)
 quit()
