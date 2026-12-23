extends SceneTree

# A_clean is the edited Infinite Canvas A capture. Ignore the 2 px overscan
# and pack into the same linear key/fill/environment channels as the glass shaders.
const SOURCE = "../SteampunkArt/SourceArt/Furnishing/GlassMatcap/A_clean.png"
const TARGET = "res://Arts/Scenes/L_MainRoom/Textures/LabMatcap.res"

func _initialize():
	var path = ProjectSettings.globalize_path("res://").path_join(SOURCE).simplify_path()
	var img = Image.load_from_file(path)
	if img == null or img.get_width() != img.get_height():
		push_error("Missing square capture ",path)
		quit(1)
		return
	var size = img.get_width() - 4
	img = img.get_region(Rect2i(2,2,size,size))
	img.convert(Image.FORMAT_RGB8)
	img.resize(1024,1024,Image.INTERPOLATE_LANCZOS)
	img.save_png("res://Docs/Previews/Attic/GlassMatcapA.png")
	# Preserve the unseparated capture for the tutorial's two-look-up vessel shader.
	var raw = img.duplicate()
	raw.generate_mipmaps()
	if ResourceSaver.save(ImageTexture.create_from_image(raw), TARGET.replace("LabMatcap","GlassCapture"), ResourceSaver.FLAG_COMPRESS)!=OK:
		quit(1)
		return
	for y in 1024:
		for x in 1024:
			var p = (Vector2(x,y) + Vector2(.5,.5))/512. - Vector2.ONE
			var lum = img.get_pixel(x,y).srgb_to_linear().get_luminance()
			var value = maxf(lum - .012, 0.)
			var key = smoothstep(.24,.42,lum) * smoothstep(-.18,.08,p.x)
			var fill = smoothstep(.07,.18,lum) * (1.-smoothstep(-.42,-.14,p.x))
			var room = maxf(0., 1. - key - fill)
			img.set_pixel(x,y,Color(value*key*1.34,value*fill*3.55,value*room*2.1))
	img.generate_mipmaps()
	quit(ResourceSaver.save(ImageTexture.create_from_image(img),TARGET,ResourceSaver.FLAG_COMPRESS))
