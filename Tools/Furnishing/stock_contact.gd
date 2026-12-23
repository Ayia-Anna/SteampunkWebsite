extends SceneTree
func _initialize():run.call_deferred()
func run():
 var room=load("res://Arts/Scenes/L_MainRoom/L_MainRoom.tscn").instantiate()
 root.add_child(room)
 var floor_node=room.get_node("Finished/Architecture/FloorPlanks/FloorFinish")
 var surface=TriangleMesh.new()
 surface.create_from_faces(floor_node.global_transform*floor_node.mesh.get_faces())
 var supports={}
 for obj in room.get_node("Finished").find_children("*","MeshInstance3D",true,false):
  if not obj.mesh or not "/Models/Furnishing/" in obj.mesh.resource_path:continue
  var base=(obj.global_transform*obj.get_aabb()).position.y
  if abs(base)>.01:continue
  var lowest=INF
  var highest=-INF
  var count=0
  for i in obj.mesh.get_surface_count():
   for point in obj.mesh.surface_get_arrays(i)[Mesh.ARRAY_VERTEX]:
    var p=obj.global_transform*point
    if abs(p.y-base)>.0002:continue
    if abs(p.y)<.003 and obj.get_parent().name!="Rugs":
     var point_id=Vector2i(roundi(p.x*50),roundi(p.z*50))
     supports[point_id]=[p.x,p.z]
    var hit=surface.intersect_segment(p+Vector3.UP*.03,p-Vector3.UP*.03)
    if not hit or hit.position.y<-.004:continue
    var diff=(p.y-hit.position.y)*1000.
    lowest=minf(lowest,diff)
    highest=maxf(highest,diff)
    count+=1
  if count:print(obj.mesh.resource_path.get_file()," ",count," base ",snapped(base*1000,.01)," signed clearance mm ",snapped(lowest,.01)," to ",snapped(highest,.01))
 if "--survey" in OS.get_cmdline_user_args():
  var f=FileAccess.open("../SteampunkArt/SourceArt/Blender/Footings.json",FileAccess.WRITE)
  f.store_string(JSON.stringify(supports.values()))
 quit()
