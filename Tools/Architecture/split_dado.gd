extends SceneTree
const DIR="res://Arts/Scenes/L_MainRoom/"
# Keep the window gable and long side walls on separate finishes. Negative
# atlas coordinates identify Panel_Back and Cap_Back in the Wainscot batch.
# Run after build.gd. Retain all vertex streams, including baked tangents.
func _initialize():
	for k in ["Panel","Walnut"]:
		var mesh=load(DIR+"Models/Architecture/Architecture_Wainscot_"+k+".res")
		var a=mesh.surface_get_arrays(0)
		var dst=ArrayMesh.new()
		for back in [false,true]:
			var b=a.duplicate()
			for start in range(0,a[12].size(),3):
				var sign0=a[6][4*a[12][start]]<0
				for c in [1,2]:
					if (a[6][4*a[12][start+c]]<0)!=sign0:
						push_error("Mixed wall region in a triangle")
						quit(1)
						return
			var idx=PackedInt32Array()
			var remap={}
			for i in a[12]:
				if (a[6][4*i]<0)!=back: continue
				if not remap.has(i):remap[i]=remap.size()
				idx.append(remap[i])
			assert(idx.size()%3==0 and idx.size()>0)
			b[12]=idx
			for c in 12:
				if a[c]==null:continue
				var n=a[c].size()/a[0].size()
				var data=a[c].slice(0,remap.size()*n)
				for i in remap:
					for j in n:data[remap[i]*n+j]=a[c][i*n+j]
				b[c]=data
			dst.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES,b,[],{},mesh.surface_get_format(0))
			dst.surface_set_material(int(back),load(DIR+"Materials/Architecture/"+("Dado" if back else "")+k+".tres"))
		assert(dst.surface_get_array_index_len(0)+dst.surface_get_array_index_len(1)==a[12].size())
		var status=ResourceSaver.save(dst,DIR+"Models/Architecture/Dado"+k+".res",ResourceSaver.FLAG_COMPRESS)
		if status!=OK:
			quit(status)
			return
	quit()
