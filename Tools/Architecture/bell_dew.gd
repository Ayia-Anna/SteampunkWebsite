extends SceneTree
# A seamless map on the inside of the cloche. RG = slopes, B = height, A = wet coverage.
const W = 3072
const H = 2048
func _initialize():
	var img = Image.create(W,H,false,Image.FORMAT_RGBA8)
	img.fill(Color(.5,.5,0,0))
	var rng = RandomNumberGenerator.new()
	rng.seed = 903721
	for i in 18500:
		var x = rng.randi_range(0,W-1)
		var y = rng.randi_range(85,1660)
		var u = float(x)/W
		var v = float(y)/H
		var clump = .5 + .24*sin(u*69. + v*10.) + .18*sin(u*132. - v*34.) + .11*sin(u*294.+v*61.)
		var wet = .14 + .82*exp(-pow(abs(v-.155)*7.,2.)) + .71*exp(-pow(abs(v-.70)*6.8,2.))
		if rng.randf() > clump*wet: continue
		var r = 1.25 + 7.2 * pow(rng.randf(),4.)
		if rng.randf()<.026: r+=4.4
		var stretch = 1.04 + .6 * smoothstep(4.,12.,r) * rng.randf()
		var rx = r*(1.+smoothstep(.59,.83,v)*.48)
		var ry = r*stretch
		var lean = rng.randf_range(-.24,.24)
		for j in range(-ceili(ry),ceili(ry)+1):
			var b = j/ry
			for k in range(-ceili(rx*1.35),ceili(rx*1.35)+1):
				var a = (k/rx - lean*b) * (1.+b*(stretch-1.)*.54)
				var d = a*a+b*b
				if d>=1.: continue
				var ix = posmod(x+k,W)
				var depth = sqrt(1.-d)
				if img.get_pixel(ix,y+j).b > depth: continue
				img.set_pixel(ix,y+j,Color(.5+.5*a,.5+.5*b,depth,smoothstep(0.,1.,(1.-d)*r)))
	img.generate_mipmaps()
	var tex = ImageTexture.create_from_image(img)
	quit(ResourceSaver.save(tex,"res://Arts/Scenes/L_MainRoom/Textures/BellDew.res",ResourceSaver.FLAG_COMPRESS))
