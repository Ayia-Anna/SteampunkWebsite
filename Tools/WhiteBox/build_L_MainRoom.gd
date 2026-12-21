extends SceneTree
## White-box builder for res://Arts/Scenes/L_MainRoom/L_MainRoom.tscn (steampunk attic bedroom).
## Proportioned around a true 90cm x 190cm single mattress (interior bed size).
##
## Run from the project folder (windowed, NOT --headless, so VoxelGI can bake):
##   godot --path . --script res://Tools/WhiteBox/build_L_MainRoom.gd
## Optional user args (after `--`):
##   --no-bake     Skip VoxelGI bake
##   --regen-mats  Overwrite existing res://Arts/Scenes/L_MainRoom/Materials/WhiteBox/*.tres
##
## All sizes are meters. Room axes: +X = right, -Z = towards the window wall.

const SCENE_PATH := "res://Arts/Scenes/L_MainRoom/L_MainRoom.tscn"
const MAT_DIR := "res://Arts/Scenes/L_MainRoom/Materials/WhiteBox/"
const ENV_PATH := "res://Arts/Scenes/L_MainRoom/Environments/MainEnvironment.tres"
const VGI_DATA_PATH := "res://Arts/Scenes/L_MainRoom/L_MainRoom.VoxelGI_data.res"

# --- Cozy European attic layout: 2.60m knee walls, wide symmetric arched windows, 90x190 bed ---
const HW := 2.15         # half inner width -> room is 4.30 m wide
const Z_BACK := -2.05    # window (gable) wall
const Z_FRONT := 3.05    # camera breathing room behind bed & boiler
const T := 0.2           # wall thickness
const KNEE := 2.60       # side (knee) wall height -> snug, cozy attic feel matching concept art!
const RIDGE := 4.05      # ridge height (34 deg attic roof pitch)
const SILL := 0.74
const SPRING := 2.34     # where the window arch starts (crown = 2.98 m -> 2.15:1 classic window ratio!)
const WIN_W := 1.28
const WIN_R := 0.64
# Strictly centered on the back wall: outer margins = 2.15 - (0.72 + 0.64) = 0.79 m on BOTH sides.
const WIN_X := [-0.72, 0.72]
const TRUSS_Z := 0.48
const RAFTER_Z := [-1.35, -0.45, 0.48, 1.48, 2.45]

var K := (RIDGE - KNEE) / HW
var THETA := atan2(RIDGE - KNEE, HW)

var scene_root: Node3D
var M := {}
var mesh_cache := {}
var vgi: VoxelGI
var do_bake := true
var regen_mats := false
var frame := 0


func _initialize() -> void:
	var uargs := OS.get_cmdline_user_args()
	do_bake = DisplayServer.get_name() != "headless" and not uargs.has("--no-bake")
	regen_mats = uargs.has("--regen-mats")
	DirAccess.make_dir_recursive_absolute(ProjectSettings.globalize_path(MAT_DIR))
	_make_materials()
	var env := _update_environment()

	scene_root = Node3D.new()
	scene_root.name = "L_MainRoom"
	var white_box := _group(scene_root, "WhiteBox")
	_build_architecture(_group(white_box, "Architecture"))
	_build_windows(_group(white_box, "Windows"))
	var furn := _group(white_box, "Furniture")
	_build_desk_area(furn)
	_build_bed_area(furn)
	_build_pipes(_group(white_box, "Pipes"))
	_build_props(_group(white_box, "Props"))
	_build_outside(_group(white_box, "Outside"))
	_build_camera_and_lights(env)

	get_root().add_child(scene_root)
	_set_owner_recursive(scene_root, scene_root)


func _process(_delta: float) -> bool:
	frame += 1
	if frame < 4:
		return false
	if do_bake:
		print("[WhiteBox] Baking VoxelGI (Subdiv 256) ...")
		vgi.bake(scene_root)
		if vgi.data:
			vgi.data.bias = 1.5
			vgi.data.normal_bias = 1.25
			vgi.data.use_two_bounces = true
			vgi.data.energy = 1.0
			vgi.data.propagation = 0.55
			var err := ResourceSaver.save(vgi.data, VGI_DATA_PATH, ResourceSaver.FLAG_CHANGE_PATH | ResourceSaver.FLAG_COMPRESS)
			print("[WhiteBox] VoxelGI data saved: ", err)
			vgi.data = ResourceLoader.load(VGI_DATA_PATH, "VoxelGIData", ResourceLoader.CACHE_MODE_REPLACE)
	var ps := PackedScene.new()
	var err2 := ps.pack(scene_root)
	if err2 != OK:
		push_error("pack failed %s" % err2)
	print("[WhiteBox] Scene saved: ", ResourceSaver.save(ps, SCENE_PATH))
	return true


# ---------------------------------------------------------------- helpers
func _set_owner_recursive(n: Node, owner_node: Node) -> void:
	for c in n.get_children():
		c.owner = owner_node
		_set_owner_recursive(c, owner_node)


func _disable_gi_recursive(n: Node, keep_name := "") -> void:
	for c in n.get_children():
		if c.name == keep_name:
			continue
		if c is GeometryInstance3D:
			(c as GeometryInstance3D).gi_mode = GeometryInstance3D.GI_MODE_DISABLED
		_disable_gi_recursive(c, keep_name)


func _set_gi_mode_recursive(n: Node, mode: GeometryInstance3D.GIMode) -> void:
	if n is GeometryInstance3D:
		(n as GeometryInstance3D).gi_mode = mode
	for c in n.get_children():
		_set_gi_mode_recursive(c, mode)


func _group(parent: Node, n: String, pos := Vector3.ZERO, rot := Vector3.ZERO) -> Node3D:
	var g := Node3D.new()
	g.name = n
	g.position = pos
	g.rotation_degrees = rot
	parent.add_child(g, true)
	return g


func _mi(parent: Node, n: String, mesh: Mesh, pos: Vector3, rot: Vector3) -> MeshInstance3D:
	var mi := MeshInstance3D.new()
	mi.name = n
	mi.mesh = mesh
	mi.position = pos
	mi.rotation_degrees = rot
	parent.add_child(mi, true)
	return mi


func box(parent: Node, n: String, size: Vector3, pos: Vector3, mat: String, rot := Vector3.ZERO) -> MeshInstance3D:
	var key := "B%s%s" % [size, mat]
	if not mesh_cache.has(key):
		var m := BoxMesh.new()
		m.size = size
		m.material = M[mat]
		mesh_cache[key] = m
	return _mi(parent, n, mesh_cache[key], pos, rot)


func cyl(parent: Node, n: String, r: float, h: float, pos: Vector3, mat: String, rot := Vector3.ZERO, r_top := -1.0, sides := 24) -> MeshInstance3D:
	var rt := r if r_top < 0.0 else r_top
	var key := "C%s_%s_%s_%s_%s" % [r, rt, h, sides, mat]
	if not mesh_cache.has(key):
		var m := CylinderMesh.new()
		m.bottom_radius = r
		m.top_radius = rt
		m.height = h
		m.radial_segments = sides
		m.rings = 1
		m.material = M[mat]
		mesh_cache[key] = m
	return _mi(parent, n, mesh_cache[key], pos, rot)


func sph(parent: Node, n: String, r: float, pos: Vector3, mat: String, scl := Vector3.ONE, rot := Vector3.ZERO) -> MeshInstance3D:
	var key := "S%s_%s" % [r, mat]
	if not mesh_cache.has(key):
		var m := SphereMesh.new()
		m.radius = r
		m.height = r * 2.0
		m.radial_segments = 24
		m.rings = 12
		m.material = M[mat]
		mesh_cache[key] = m
	var mi := _mi(parent, n, mesh_cache[key], pos, rot)
	mi.scale = scl
	return mi


func cap(parent: Node, n: String, r: float, h: float, pos: Vector3, mat: String, rot := Vector3.ZERO, scl := Vector3.ONE) -> MeshInstance3D:
	var key := "K%s_%s_%s" % [r, h, mat]
	if not mesh_cache.has(key):
		var m := CapsuleMesh.new()
		m.radius = r
		m.height = h
		m.radial_segments = 20
		m.rings = 6
		m.material = M[mat]
		mesh_cache[key] = m
	var mi := _mi(parent, n, mesh_cache[key], pos, rot)
	mi.scale = scl
	return mi


## Torus lying in the local XZ plane (axis = local Y).
func torus(parent: Node, n: String, r_in: float, r_out: float, pos: Vector3, mat: String, rot := Vector3.ZERO) -> MeshInstance3D:
	var key := "T%s_%s_%s" % [r_in, r_out, mat]
	if not mesh_cache.has(key):
		var m := TorusMesh.new()
		m.inner_radius = r_in
		m.outer_radius = r_out
		m.rings = 32
		m.ring_segments = 8
		m.material = M[mat]
		mesh_cache[key] = m
	return _mi(parent, n, mesh_cache[key], pos, rot)


## Basis whose Y axis points along dir.
func _align_y(dir: Vector3, ref := Vector3.UP) -> Basis:
	var y := dir.normalized()
	var a := ref
	if absf(y.dot(a.normalized())) > 0.98:
		a = Vector3.BACK if absf(y.dot(Vector3.BACK)) < 0.98 else Vector3.RIGHT
	var x := a.cross(y).normalized()
	var z := x.cross(y).normalized()
	return Basis(x, y, z)


func rod(parent: Node, n: String, a: Vector3, b: Vector3, r: float, mat: String, sides := 12) -> MeshInstance3D:
	var mi := cyl(parent, n, r, a.distance_to(b), (a + b) * 0.5, mat, Vector3.ZERO, -1.0, sides)
	mi.basis = _align_y(b - a)
	return mi


## Rectangular beam from a to b; `ref` picks the beam's depth direction.
func beam(parent: Node, n: String, a: Vector3, b: Vector3, w: float, d: float, mat: String, ref := Vector3.BACK) -> MeshInstance3D:
	var mi := box(parent, n, Vector3(w, a.distance_to(b), d), (a + b) * 0.5, mat)
	mi.basis = _align_y(b - a, ref)
	return mi


## Pipe run through a list of points, with fittings at the bends.
func pipe(parent: Node, n: String, pts: Array, r: float, mat: String) -> Node3D:
	var g := _group(parent, n)
	for i in range(pts.size() - 1):
		rod(g, "Seg", pts[i], pts[i + 1], r, mat, 16)
		if i > 0:
			sph(g, "Elbow", r * 1.32, pts[i], mat)
	return g


func ry(x: float) -> float:
	return RIDGE - K * absf(x)


# ---------------------------------------------------------------- materials
func _mat(n: String, color: Color, rough := 0.8, metal := 0.0, extra := {}) -> void:
	var p := MAT_DIR + "M_WB_%s.tres" % n
	if not regen_mats and ResourceLoader.exists(p):
		M[n] = load(p)
		return
	var m := StandardMaterial3D.new()
	m.resource_name = "M_WB_" + n
	m.albedo_color = color
	m.roughness = rough
	m.metallic = metal
	for k in extra:
		m.set(k, extra[k])
	ResourceSaver.save(m, p, ResourceSaver.FLAG_CHANGE_PATH)
	M[n] = m


func _make_materials() -> void:
	_mat("Wall", Color(0.27, 0.34, 0.32), 0.92)
	_mat("CeilingWood", Color(0.35, 0.23, 0.14), 0.78)
	_mat("Beam", Color(0.19, 0.12, 0.07), 0.72)
	_mat("Floor", Color(0.29, 0.18, 0.10), 0.43, 0.0, {"metallic_specular": 0.45})
	_mat("FloorAlt", Color(0.25, 0.15, 0.08), 0.48, 0.0, {"metallic_specular": 0.40})
	_mat("Wainscot", Color(0.24, 0.14, 0.08), 0.56)
	_mat("WoodDark", Color(0.20, 0.11, 0.06), 0.54)
	_mat("WindowFrame", Color(0.58, 0.53, 0.44), 0.60)
	_mat("Copper", Color(0.68, 0.35, 0.21), 0.36, 0.92)
	_mat("Brass", Color(0.80, 0.62, 0.32), 0.28, 0.94)
	_mat("Iron", Color(0.11, 0.11, 0.12), 0.50, 0.80)
	_mat("Leather", Color(0.22, 0.12, 0.07), 0.56)
	_mat("Fabric", Color(0.93, 0.91, 0.87), 0.92)
	_mat("Felt", Color(0.13, 0.10, 0.09), 0.90)
	_mat("Coat", Color(0.40, 0.36, 0.30), 0.94)
	_mat("Paper", Color(0.84, 0.76, 0.58), 0.88)
	_mat("Book", Color(0.34, 0.15, 0.10), 0.72)
	# Subsurface green backlight so sunlit fern & window leaves glow vividly like concept art!
	_mat("Plant", Color(0.22, 0.40, 0.13), 0.65, 0.0, {
		"backlight_enabled": true,
		"backlight": Color(0.55, 0.78, 0.22),
	})
	_mat("Terracotta", Color(0.54, 0.29, 0.18), 0.84)
	# Distinct darker exterior value tiers so distance fog separates foreground/midground/far city cleanly!
	_mat("CityNear", Color(0.30, 0.29, 0.28), 0.90)
	_mat("City", Color(0.38, 0.36, 0.34), 0.90)
	_mat("CityRoof", Color(0.18, 0.19, 0.21), 0.82)
	_mat("Airship", Color(0.42, 0.39, 0.36), 0.72)
	_mat("Steam", Color(0.96, 0.95, 0.92, 0.55), 1.0, 0.0, {
		"transparency": BaseMaterial3D.TRANSPARENCY_ALPHA,
		"backlight_enabled": true,
		"backlight": Color(1.0, 0.98, 0.94),
	})
	_mat("Curtain", Color(0.97, 0.96, 0.93, 0.64), 0.92, 0.0, {
		"transparency": BaseMaterial3D.TRANSPARENCY_ALPHA,
		"cull_mode": BaseMaterial3D.CULL_DISABLED,
		"backlight_enabled": true,
		"backlight": Color(0.76, 0.74, 0.70),
		"emission_enabled": true,
		"emission": Color(0.95, 0.94, 0.91),
		"emission_intensity": 140.0,
	})
	_mat("Glass", Color(0.86, 0.94, 0.94, 0.26), 0.05, 0.0, {
		"transparency": BaseMaterial3D.TRANSPARENCY_ALPHA,
	})
	_mat("Bulb", Color(1.0, 0.86, 0.60), 0.4, 0.0, {
		"emission_enabled": true,
		"emission": Color(1.0, 0.74, 0.38),
		"emission_intensity": 16000.0,
	})


func _update_environment() -> Environment:
	var env: Environment = load(ENV_PATH)
	env.background_mode = Environment.BG_SKY
	env.background_intensity = 7800.0
	var sky := Sky.new()
	var sm := PhysicalSkyMaterial.new()
	sm.turbidity = 7.5
	sm.rayleigh_coefficient = 1.6
	sm.rayleigh_color = Color(0.34, 0.50, 0.70)
	sm.mie_coefficient = 0.008
	sm.mie_color = Color(0.96, 0.94, 0.88)
	sm.ground_color = Color(0.45, 0.44, 0.42)
	sm.sun_disk_scale = 1.6
	sky.sky_material = sm
	env.sky = sky
	env.ambient_light_source = Environment.AMBIENT_SOURCE_SKY
	env.ambient_light_color = Color(0.28, 0.32, 0.36)
	env.ambient_light_energy = 0.24
	env.ambient_light_sky_contribution = 0.35  # Let real VoxelGI bounce & sunlight shafts drive interior mood!
	env.reflected_light_source = Environment.REFLECTION_SOURCE_SKY
	env.tonemap_mode = Environment.TONE_MAPPER_AGX
	env.ssr_enabled = true
	env.ssao_enabled = true
	env.ssao_radius = 0.42
	env.ssao_intensity = 1.2
	env.ssao_power = 1.8
	env.ssao_detail = 0.30
	# Refined tight bloom: crisp mullions & curtains, soft luminous glow on window highlights & lamps
	env.glow_enabled = true
	env.glow_normalized = true
	env.glow_intensity = 0.26
	env.glow_strength = 0.85
	env.glow_bloom = 0.015
	env.glow_hdr_threshold = 1.50
	# Graduated exterior-only depth fog using physical sky aerial perspective (never darkens sky or interior!)
	env.fog_enabled = true
	env.fog_mode = Environment.FOG_MODE_DEPTH
	env.fog_depth_end = 340.0
	env.fog_depth_begin = 42.0
	env.fog_depth_curve = 1.25
	env.fog_density = 0.32
	env.fog_light_color = Color(0.96, 0.95, 0.92)
	env.fog_sun_scatter = 0.18
	env.fog_sky_affect = 0.0
	env.fog_aerial_perspective = 0.95
	# Volumetric fog strictly for subtle dusty interior sun shafts (GI inject very low -> shadowed air stays crystal clear!)
	env.volumetric_fog_enabled = true
	env.volumetric_fog_density = 0.0
	env.volumetric_fog_albedo = Color(1.0, 0.97, 0.91)
	env.volumetric_fog_anisotropy = 0.78
	env.volumetric_fog_length = 10.0
	env.volumetric_fog_detail_spread = 1.0
	env.volumetric_fog_sky_affect = 0.0
	env.volumetric_fog_ambient_inject = 0.0
	env.volumetric_fog_gi_inject = 0.04
	ResourceSaver.save(env, ENV_PATH)
	return env


# ---------------------------------------------------------------- architecture
func _gable_polygon() -> PackedVector2Array:
	var xo := HW + T
	return PackedVector2Array([
		Vector2(-xo, -0.2), Vector2(xo, -0.2), Vector2(xo, ry(xo) + 0.15),
		Vector2(0.0, RIDGE + 0.15), Vector2(-xo, ry(xo) + 0.15)])


func _build_architecture(g: Node3D) -> void:
	var depth := Z_FRONT - Z_BACK + 2.0 * T
	var zc := (Z_FRONT + Z_BACK) * 0.5
	# Structural subfloor + subtle beveled wooden floorboards running front-to-back to catch sunlit window sheen!
	box(g, "SubFloor", Vector3(2.0 * HW + 2.0 * T, 0.18, depth), Vector3(0, -0.11, zc), "WoodDark")
	var planks := _group(g, "FloorPlanks")
	var plank_count := 20
	var pw := (2.0 * HW) / plank_count
	for i in plank_count:
		var px := -HW + pw * (i + 0.5)
		var mat_name := "Floor" if i % 2 == 0 else "FloorAlt"
		box(planks, "Plank", Vector3(pw - 0.005, 0.02, Z_FRONT - Z_BACK), Vector3(px, -0.01, zc), mat_name)

	box(g, "Wall_Left", Vector3(T, KNEE + 0.2, depth), Vector3(-HW - T * 0.5, KNEE * 0.5 - 0.1, zc), "Wall")
	box(g, "Wall_Right", Vector3(T, KNEE + 0.2, depth), Vector3(HW + T * 0.5, KNEE * 0.5 - 0.1, zc), "Wall")

	# Gable wall with two strictly symmetric arched openings (CSG). CSGPolygon3D extrudes along -Z.
	var back := CSGPolygon3D.new()
	back.name = "Wall_Back_Gable"
	back.polygon = _gable_polygon()
	back.depth = T
	back.position = Vector3(0, 0, Z_BACK)
	back.material = M["Wall"]
	g.add_child(back, true)
	for i in WIN_X.size():
		var cx: float = WIN_X[i]
		var cut := CSGBox3D.new()
		cut.name = "WindowCut_%d" % (i + 1)
		cut.operation = CSGShape3D.OPERATION_SUBTRACTION
		cut.size = Vector3(WIN_W, SPRING - SILL + 0.01, 1.0)
		cut.position = Vector3(cx, (SILL + SPRING) * 0.5, -T * 0.5)
		cut.material = M["Wall"]
		back.add_child(cut, true)
		var arch := CSGCylinder3D.new()
		arch.name = "ArchCut_%d" % (i + 1)
		arch.operation = CSGShape3D.OPERATION_SUBTRACTION
		arch.radius = WIN_R
		arch.height = 1.0
		arch.sides = 48
		arch.rotation_degrees = Vector3(90, 0, 0)
		arch.position = Vector3(cx, SPRING, -T * 0.5)
		arch.material = M["Wall"]
		back.add_child(arch, true)

	var front := CSGPolygon3D.new()
	front.name = "Wall_Front_Gable"
	front.polygon = _gable_polygon()
	front.depth = T
	front.position = Vector3(0, 0, Z_FRONT + T)
	front.material = M["Wall"]
	g.add_child(front, true)

	# Roof slabs (inner face = plank ceiling).
	var slope_len := sqrt(HW * HW + (RIDGE - KNEE) * (RIDGE - KNEE))
	var n_left := Vector2(-sin(THETA), cos(THETA))
	var mid := Vector2(-HW * 0.5, (KNEE + RIDGE) * 0.5)
	var roof := _group(g, "Roof")
	for side in [-1.0, 1.0]:
		var c := Vector2(mid.x * -side, mid.y) + Vector2(n_left.x * -side, n_left.y) * 0.1
		var nm := "Roof_Left" if side < 0 else "Roof_Right"
		box(roof, nm, Vector3(slope_len + 0.6, 0.2, depth + 0.6), Vector3(c.x, c.y, zc), "CeilingWood",
			Vector3(0, 0, rad_to_deg(THETA) * -side))

	# Timber: rafters, ridge beam, wall plates, curved-arch front truss.
	var tim := _group(g, "Timber")
	for z in RAFTER_Z:
		for side in [-1.0, 1.0]:
			var c := Vector2(mid.x * -side, mid.y) - Vector2(n_left.x * -side, n_left.y) * 0.08
			box(tim, "Rafter", Vector3(slope_len - 0.10, 0.16, 0.13), Vector3(c.x, c.y, z), "Beam",
				Vector3(0, 0, rad_to_deg(THETA) * -side))
	box(tim, "RidgeBeam", Vector3(0.18, 0.24, Z_FRONT - Z_BACK), Vector3(0, RIDGE - 0.15, zc), "Beam")
	for side in [-1.0, 1.0]:
		box(tim, "WallPlate", Vector3(0.16, 0.16, Z_FRONT - Z_BACK), Vector3(side * (HW - 0.08), KNEE - 0.08, zc), "Beam")
		box(tim, "TrussPost", Vector3(0.20, KNEE, 0.20), Vector3(side * (HW - 0.10), KNEE * 0.5, TRUSS_Z), "Beam")
		var arch_pts := [
			Vector3(side * (HW - 0.16), 1.88, TRUSS_Z),
			Vector3(side * (HW - 0.22), 2.22, TRUSS_Z),
			Vector3(side * (HW - 0.40), 2.54, TRUSS_Z),
			Vector3(side * (HW - 0.72), 2.86, TRUSS_Z),
			Vector3(side * (HW - 1.12), ry(HW - 1.12) - 0.11, TRUSS_Z),
		]
		for k in range(arch_pts.size() - 1):
			beam(tim, "ArchBrace", arch_pts[k], arch_pts[k + 1], 0.14, 0.13, "Beam")
	var collar_y := 3.40
	var collar_half := (RIDGE - collar_y) / K + 0.14
	box(tim, "CollarTie", Vector3(collar_half * 2.0, 0.16, 0.14), Vector3(0, collar_y, TRUSS_Z), "Beam")
	box(tim, "KingPost", Vector3(0.13, RIDGE - collar_y - 0.14, 0.13), Vector3(0, (RIDGE + collar_y) * 0.5 - 0.07, TRUSS_Z), "Beam")

	# Wainscot (dado panelling) + cap rail.
	var wain := _group(g, "Wainscot")
	var wh := 0.92
	var len_side := Z_FRONT - Z_BACK
	for side in [-1.0, 1.0]:
		box(wain, "Panel_Side", Vector3(0.025, wh, len_side), Vector3(side * (HW - 0.0125), wh * 0.5, zc), "Wainscot")
		box(wain, "Cap_Side", Vector3(0.05, 0.045, len_side), Vector3(side * (HW - 0.025), wh, zc), "WoodDark")
	box(wain, "Panel_Front", Vector3(2.0 * HW, wh, 0.025), Vector3(0, wh * 0.5, Z_FRONT - 0.0125), "Wainscot")
	box(wain, "Cap_Front", Vector3(2.0 * HW, 0.045, 0.05), Vector3(0, wh, Z_FRONT - 0.025), "WoodDark")
	var w1l: float = WIN_X[0] - WIN_W * 0.5
	var w1r: float = WIN_X[0] + WIN_W * 0.5
	var w2l: float = WIN_X[1] - WIN_W * 0.5
	var w2r: float = WIN_X[1] + WIN_W * 0.5
	for seg in [[-HW, w1l], [w1r, w2l], [w2r, HW]]:
		var w: float = seg[1] - seg[0]
		var cx: float = (seg[0] + seg[1]) * 0.5
		box(wain, "Panel_Back", Vector3(w, wh, 0.025), Vector3(cx, wh * 0.5, Z_BACK + 0.0125), "Wainscot")
		box(wain, "Cap_Back", Vector3(w, 0.045, 0.05), Vector3(cx, wh, Z_BACK + 0.025), "WoodDark")
	for seg in [[w1l, w1r], [w2l, w2r]]:
		box(wain, "Panel_UnderSill", Vector3(seg[1] - seg[0], SILL, 0.025), Vector3((seg[0] + seg[1]) * 0.5, SILL * 0.5, Z_BACK + 0.0125), "Wainscot")

	# Floor vent grate in front of the desk & boiler.
	var grate := _group(g, "FloorGrate", Vector3(-1.02, 0.006, 0.78))
	box(grate, "Frame", Vector3(0.96, 0.012, 0.22), Vector3.ZERO, "Iron")


# ---------------------------------------------------------------- windows + curtains
func _arch_ring(parent: Node, n: String, pos: Vector3, r_out: float, r_in: float, d: float) -> void:
	var comb := CSGCombiner3D.new()
	comb.name = n
	comb.position = pos
	parent.add_child(comb, true)
	var outer := CSGCylinder3D.new()
	outer.radius = r_out
	outer.height = d
	outer.sides = 48
	outer.rotation_degrees = Vector3(90, 0, 0)
	outer.material = M["WindowFrame"]
	comb.add_child(outer, true)
	var inner := CSGCylinder3D.new()
	inner.operation = CSGShape3D.OPERATION_SUBTRACTION
	inner.radius = r_in
	inner.height = d + 0.1
	inner.sides = 48
	inner.rotation_degrees = Vector3(90, 0, 0)
	inner.material = M["WindowFrame"]
	comb.add_child(inner, true)
	var half := CSGBox3D.new()
	half.operation = CSGShape3D.OPERATION_SUBTRACTION
	half.size = Vector3(r_out * 2.0 + 0.1, r_out + 0.05, d + 0.2)
	half.position = Vector3(0, -(r_out + 0.05) * 0.5, 0)
	half.material = M["WindowFrame"]
	comb.add_child(half, true)


func _leaf(parent: Node, n: String, hinge_x: float, dir: float, open_deg: float, zf: float) -> void:
	var lw := (WIN_W - 0.14) * 0.5
	var lh := SPRING - 0.04 - SILL
	var lg := _group(parent, n, Vector3(hinge_x, 0, zf), Vector3(0, open_deg, 0))
	box(lg, "Stile_Hinge", Vector3(0.04, lh, 0.045), Vector3(dir * 0.02, SILL + lh * 0.5, 0), "WindowFrame")
	box(lg, "Stile_Free", Vector3(0.04, lh, 0.045), Vector3(dir * (lw - 0.02), SILL + lh * 0.5, 0), "WindowFrame")
	box(lg, "Rail_Bottom", Vector3(lw, 0.065, 0.045), Vector3(dir * lw * 0.5, SILL + 0.0325, 0), "WindowFrame")
	box(lg, "Rail_Top", Vector3(lw, 0.04, 0.045), Vector3(dir * lw * 0.5, SILL + lh - 0.02, 0), "WindowFrame")
	beam(lg, "CornerBracket_L", Vector3(dir * 0.035, SILL + lh - 0.14, 0), Vector3(dir * 0.14, SILL + lh - 0.035, 0), 0.022, 0.028, "WindowFrame")
	beam(lg, "CornerBracket_R", Vector3(dir * (lw - 0.035), SILL + lh - 0.14, 0), Vector3(dir * (lw - 0.14), SILL + lh - 0.035, 0), 0.022, 0.028, "WindowFrame")


func _curtain_ribbon(parent: Node, n: String, pts: Array, widths: Array, twists: Array) -> void:
	var g := _group(parent, n)
	for i in range(pts.size() - 1):
		var a: Vector3 = pts[i]
		var b: Vector3 = pts[i + 1]
		var seg_len := a.distance_to(b)
		var w: float = (widths[i] + widths[i + 1]) * 0.5
		var tw: float = (twists[i] + twists[i + 1]) * 0.5
		for p in range(-1, 2):
			var mi := box(g, "Pleat", Vector3(w * 0.42, seg_len + 0.04, 0.008), (a + b) * 0.5, "Curtain")
			var bas := _align_y(b - a, Vector3.BACK)
			bas = bas.rotated(bas.y, deg_to_rad(tw + p * 16.0))
			mi.basis = bas
			mi.position += bas.x * (p * w * 0.28) + bas.z * (absf(p) * 0.015)
			mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF


func _build_windows(g: Node3D) -> void:
	var zf := -T * 0.5
	for i in WIN_X.size():
		var cx: float = WIN_X[i]
		var w := _group(g, "Window_%d" % (i + 1), Vector3(cx, 0, Z_BACK))
		var hh := SPRING - SILL
		box(w, "Jamb_L", Vector3(0.07, hh, 0.16), Vector3(-WIN_W * 0.5 + 0.035, SILL + hh * 0.5, zf), "WindowFrame")
		box(w, "Jamb_R", Vector3(0.07, hh, 0.16), Vector3(WIN_W * 0.5 - 0.035, SILL + hh * 0.5, zf), "WindowFrame")
		box(w, "Sill", Vector3(WIN_W + 0.12, 0.045, 0.30), Vector3(0, SILL - 0.0225, -0.04), "WindowFrame")
		box(w, "Transom", Vector3(WIN_W, 0.068, 0.16), Vector3(0, SPRING, zf), "WindowFrame")
		_arch_ring(w, "ArchFrame", Vector3(0, SPRING, zf), WIN_R, WIN_R - 0.07, 0.16)
		_arch_ring(w, "ArchTraceryRing", Vector3(0, SPRING, zf), 0.23, 0.20, 0.055)
		for a in [25.0, 52.0, 78.0, 102.0, 128.0, 155.0]:
			var rm := (0.215 + WIN_R - 0.055) * 0.5
			var p := Vector3(cos(deg_to_rad(a)) * rm, SPRING + sin(deg_to_rad(a)) * rm, zf)
			box(w, "Spoke", Vector3(0.024, WIN_R - 0.055 - 0.215, 0.045), p, "WindowFrame", Vector3(0, 0, a - 90.0))
		var lw := WIN_W * 0.5 - 0.07
		_leaf(w, "Leaf_L", -lw, 1.0, 0.0, zf + 0.03)
		_leaf(w, "Leaf_R", lw, -1.0, 36.0 if i == 1 else 0.0, zf + 0.03)

	# Single continuous symmetric brass curtain rod ABOVE both wider window arches (tucked neatly under the 2.6m eave!).
	var cur := _group(g, "Curtains")
	var zc := Z_BACK + 0.14
	var rod_y := 3.05
	var rod_half := WIN_X[1] + WIN_R + 0.06  # 1.42 m -> symmetric [-1.42, +1.42], clears roof slope (3.09m)!
	rod(cur, "Rod", Vector3(-rod_half, rod_y, zc), Vector3(rod_half, rod_y, zc), 0.015, "Brass")
	sph(cur, "Finial_L", 0.026, Vector3(-rod_half - 0.02, rod_y, zc), "Brass")
	sph(cur, "Finial_R", 0.026, Vector3(rod_half + 0.02, rod_y, zc), "Brass")
	for bx in [-rod_half + 0.05, 0.0, rod_half - 0.05]:
		box(cur, "RodBracket", Vector3(0.02, 0.02, 0.14), Vector3(bx, rod_y, Z_BACK + 0.07), "Brass")

	_curtain_ribbon(cur, "Curtain_Left", [
		Vector3(WIN_X[0] - 0.54, rod_y - 0.02, zc + 0.02),
		Vector3(WIN_X[0] - 0.56, 2.18, zc + 0.04),
		Vector3(WIN_X[0] - 0.62, 1.32, zc + 0.05),
		Vector3(WIN_X[0] - 0.56, 0.08, zc + 0.06),
	], [0.44, 0.40, 0.26, 0.40], [10.0, 12.0, 16.0, 10.0])

	_curtain_ribbon(cur, "Curtain_Right_Blowing", [
		Vector3(WIN_X[1] + 0.54, rod_y - 0.02, zc + 0.02),
		Vector3(WIN_X[1] + 0.52, 2.18, zc + 0.08),
		Vector3(WIN_X[1] + 0.40, 1.56, zc + 0.20),
		Vector3(WIN_X[1] + 0.18, 1.06, zc + 0.40),
		Vector3(WIN_X[1] - 0.14, 0.68, zc + 0.58),
	], [0.46, 0.50, 0.56, 0.60, 0.58], [-10.0, -16.0, -24.0, -30.0, -34.0])
	# Curtains & brass curtain rod receive VoxelGI without baking into the octree (ZERO per-frame cost!).
	_set_gi_mode_recursive(cur, GeometryInstance3D.GI_MODE_DISABLED)


# ---------------------------------------------------------------- left side: substantial workbench desk, chair, upright boiler
func _build_desk_area(furn: Node3D) -> void:
	# Hefty craftsman workbench matching concept art: 0.80m deep x 1.84m long x 0.79m top height.
	# Spans x = [-2.15, -1.35] (clear of Window 1 left edge -1.23), z = [-1.45, +0.39] (just behind truss post at +0.48).
	var d := _group(furn, "Desk", Vector3(-HW + 0.40, 0, -0.53))
	box(d, "Top", Vector3(0.80, 0.058, 1.84), Vector3(0, 0.761, 0), "WoodDark")
	box(d, "Pedestal", Vector3(0.70, 0.72, 0.50), Vector3(0, 0.375, -0.62), "WoodDark")
	for y in [0.17, 0.39, 0.61]:
		box(d, "Drawer", Vector3(0.022, 0.19, 0.45), Vector3(0.36, y, -0.62), "Wainscot")
		sph(d, "Knob", 0.016, Vector3(0.378, y, -0.62), "Brass")
	for x in [0.32, -0.32]:
		box(d, "Leg", Vector3(0.075, 0.74, 0.075), Vector3(x, 0.37, 0.84), "WoodDark")
	box(d, "Apron_End", Vector3(0.66, 0.095, 0.035), Vector3(0, 0.685, 0.85), "WoodDark")
	box(d, "CenterDrawer", Vector3(0.024, 0.135, 1.18), Vector3(0.37, 0.665, 0.22), "Wainscot")
	for z in [-0.16, 0.09, 0.34, 0.59]:
		cyl(d, "Dial", 0.040, 0.024, Vector3(0.388, 0.665, z), "Brass", Vector3(0, 0, 90))
		cyl(d, "DialFace", 0.032, 0.027, Vector3(0.392, 0.665, z), "Paper", Vector3(0, 0, 90))
	box(d, "BackPanel", Vector3(0.022, 0.52, 1.72), Vector3(-0.36, 0.47, 0), "WoodDark")
	pipe(d, "UnderPipes", [
		Vector3(0.22, 0.0, 0.76), Vector3(0.22, 0.62, 0.76), Vector3(0.22, 0.25, 0.76),
		Vector3(0.22, 0.25, 0.04), Vector3(-0.26, 0.25, 0.04)
	], 0.019, "Copper")
	torus(d, "Valve", 0.052, 0.068, Vector3(0.27, 0.42, 0.54), "Brass", Vector3(0, 0, 90))
	for child in d.get_children():
		if child.name.begins_with("Dial") or child.name.begins_with("Knob") or child.name in ["UnderPipes", "Valve"]:
			_set_gi_mode_recursive(child, GeometryInstance3D.GI_MODE_DISABLED)

	# Stool/drafting chair scaled & positioned for the deeper 0.80m x 0.79m desk.
	var c := _group(furn, "Chair", Vector3(-1.08, 0, -0.82), Vector3(0, 22, 0))
	for sx in [-1.0, 1.0]:
		for sz in [-1.0, 1.0]:
			rod(c, "Leg", Vector3(sx * 0.18, 0, sz * 0.18), Vector3(sx * 0.048, 0.42, sz * 0.048), 0.012, "Iron")
	rod(c, "Column", Vector3(0, 0.38, 0), Vector3(0, 0.49, 0), 0.030, "Iron")
	torus(c, "FootRing", 0.125, 0.145, Vector3(0, 0.19, 0), "Iron")
	cyl(c, "Seat", 0.19, 0.048, Vector3(0, 0.51, 0), "Leather")
	rod(c, "BackSupport", Vector3(0.135, 0.51, 0), Vector3(0.19, 0.79, 0), 0.013, "Iron")
	box(c, "BackRest", Vector3(0.040, 0.17, 0.34), Vector3(0.20, 0.83, 0), "Leather", Vector3(0, 0, 8))
	_set_gi_mode_recursive(c, GeometryInstance3D.GI_MODE_DISABLED)

	# Taller, sleeker upright Victorian copper boiler (r = 0.215m, dome crown y = 1.22m — rises clearly above the desk!).
	var b := _group(furn, "Boiler", Vector3(-1.78, 0, 0.82))
	for a in [0.0, 120.0, 240.0]:
		var p := Vector3(cos(deg_to_rad(a)) * 0.16, 0, sin(deg_to_rad(a)) * 0.16)
		rod(b, "Leg", p, p + Vector3(0, 0.14, 0), 0.022, "Iron")
	sph(b, "BottomDome", 0.215, Vector3(0, 0.16, 0), "Copper", Vector3(1, 0.36, 1))
	cyl(b, "Body", 0.215, 0.96, Vector3(0, 0.64, 0), "Copper")
	sph(b, "TopDome", 0.215, Vector3(0, 1.12, 0), "Copper", Vector3(1, 0.48, 1))
	for y in [0.24, 0.64, 1.06]:
		cyl(b, "Band", 0.228, 0.032, Vector3(0, y, 0), "Brass")
	cyl(b, "Gauge", 0.048, 0.022, Vector3(0.222, 0.90, -0.04), "Brass", Vector3(0, 0, 90))
	cyl(b, "GaugeFace", 0.040, 0.025, Vector3(0.226, 0.90, -0.04), "Paper", Vector3(0, 0, 90))
	torus(b, "Wheel", 0.075, 0.095, Vector3(0.255, 0.44, 0.04), "Brass", Vector3(0, 0, 90))
	rod(b, "WheelStem", Vector3(0.20, 0.44, 0.04), Vector3(0.255, 0.44, 0.04), 0.011, "Brass")
	# Curved top exhaust pipe curving neatly into the left wall below the wall telephone (y = 1.54).
	pipe(b, "TopOutlet", [
		Vector3(0.0, 1.21, 0.0), Vector3(0.0, 1.35, 0.0), Vector3(-0.37, 1.35, 0.0)
	], 0.028, "Copper")
	rod(b, "SidePipe", Vector3(0.0, 0.32, -0.20), Vector3(0.0, 0.32, -0.60), 0.024, "Copper")
	# Curved metallic boiler & gauges use GI_MODE_DISABLED: receives smooth VoxelGI at zero per-frame cost, no self-voxel smudges!
	_set_gi_mode_recursive(b, GeometryInstance3D.GI_MODE_DISABLED)


# ---------------------------------------------------------------- right side: 90cm x 190cm single bed, cabinet, nightstand
func _build_bed_area(furn: Node3D) -> void:
	# Exact 90cm x 190cm interior mattress!
	# Frame centerline: 0.96m wide (bw=0.48) x 1.96m long (bl=0.98). Headboard z=-1.06, footboard z=+0.90.
	var bed := _group(furn, "Bed", Vector3(1.56, 0, -0.08))
	var bw := 0.48   # half frame width -> 0.96 m centerline
	var bl := 0.98   # half frame length -> 1.96 m centerline
	for x in [-bw, bw]:
		rod(bed, "Post_Head", Vector3(x, 0, -bl), Vector3(x, 1.08, -bl), 0.024, "Brass")
		rod(bed, "Post_Foot", Vector3(x, 0, bl), Vector3(x, 0.88, bl), 0.024, "Brass")
		sph(bed, "Knob", 0.040, Vector3(x, 1.10, -bl), "Brass")
		sph(bed, "Knob", 0.040, Vector3(x, 0.90, bl), "Brass")
		box(bed, "SideRail", Vector3(0.036, 0.075, bl * 2.0), Vector3(x * 0.96, 0.29, 0), "Iron")
	for y in [1.00, 0.84, 0.33]:
		rod(bed, "HeadRail", Vector3(-bw, y, -bl), Vector3(bw, y, -bl), 0.015, "Brass")
	for y in [0.80, 0.66, 0.33]:
		rod(bed, "FootRail", Vector3(-bw, y, bl), Vector3(bw, y, bl), 0.015, "Brass")
	for i in range(1, 9):
		var x := -bw + i * (bw * 2.0 / 9.0)
		rod(bed, "HeadSpindle", Vector3(x, 0.33, -bl), Vector3(x, 1.00, -bl), 0.0085, "Brass", 8)
		rod(bed, "FootSpindle", Vector3(x, 0.33, bl), Vector3(x, 0.80, bl), 0.0085, "Brass", 8)

	# Mattress: EXACT 0.90 m x 1.90 m (90cm x 190cm) — kept STATIC so sunlit bedding bounces light!
	# Thin brass bedframe rods/spindles/knobs use GI_MODE_DISABLED (receive GI, zero per-frame voxelization cost).
	for child in bed.get_children():
		_set_gi_mode_recursive(child, GeometryInstance3D.GI_MODE_DISABLED)
	box(bed, "Mattress", Vector3(0.90, 0.19, 1.90), Vector3(0, 0.425, 0), "Fabric")
	box(bed, "Duvet_Base", Vector3(0.95, 0.10, 1.38), Vector3(0, 0.555, 0.21), "Fabric")
	for s in [-1.0, 1.0]:
		box(bed, "DuvetDrape", Vector3(0.028, 0.28, 1.38), Vector3(s * 0.475, 0.43, 0.21), "Fabric")
	cap(bed, "DuvetRoll", 0.08, 0.92, Vector3(0, 0.60, -0.41), "Fabric", Vector3(0, 0, 90), Vector3(1.0, 1.0, 1.35))
	sph(bed, "DuvetMound_1", 0.30, Vector3(-0.14, 0.58, 0.12), "Fabric", Vector3(1.05, 0.24, 1.35), Vector3(0, 8, 0))
	sph(bed, "DuvetMound_2", 0.28, Vector3(0.16, 0.59, 0.44), "Fabric", Vector3(1.0, 0.26, 1.20), Vector3(0, -12, 0))
	sph(bed, "DuvetMound_3", 0.27, Vector3(-0.10, 0.57, 0.68), "Fabric", Vector3(1.08, 0.22, 0.90), Vector3(0, 5, 0))
	sph(bed, "Pillow", 0.29, Vector3(0.0, 0.60, -0.69), "Fabric", Vector3(1.10, 0.34, 0.62), Vector3(-12, 0, 0))

	# Compact nightstand tucked beside the bed headboard.
	var ns := _group(furn, "Nightstand", Vector3(1.12, 0, -1.32))
	box(ns, "Body", Vector3(0.34, 0.52, 0.34), Vector3(0, 0.26, 0), "WoodDark")
	box(ns, "Top", Vector3(0.38, 0.028, 0.38), Vector3(0, 0.534, 0), "WoodDark")
	box(ns, "Drawer", Vector3(0.27, 0.12, 0.015), Vector3(0, 0.43, 0.175), "Wainscot")
	sph(ns, "Knob", 0.013, Vector3(0, 0.43, 0.19), "Brass")
	cyl(ns, "Saucer", 0.048, 0.01, Vector3(-0.09, 0.553, 0.05), "Paper")
	cyl(ns, "Cup", 0.028, 0.048, Vector3(-0.09, 0.580, 0.05), "Paper")
	cyl(ns, "GyroBase", 0.038, 0.028, Vector3(0.05, 0.562, -0.04), "Brass")
	rod(ns, "GyroStem", Vector3(0.05, 0.575, -0.04), Vector3(0.05, 0.65, -0.04), 0.009, "Brass")
	torus(ns, "GyroRingV", 0.080, 0.090, Vector3(0.05, 0.74, -0.04), "Brass", Vector3(90, 20, 0))
	torus(ns, "GyroRingH", 0.066, 0.076, Vector3(0.05, 0.74, -0.04), "Brass", Vector3(22, 0, 0))

	# Face the aisle beyond the foot of the bed.
	var cab := _group(furn, "Cabinet", Vector3(1.90, 0, 1.68), Vector3(0, -90, 0))
	box(cab, "Plinth", Vector3(0.66, 0.07, 0.42), Vector3(0, 0.035, 0), "WoodDark")
	box(cab, "LowerCupboard", Vector3(0.62, 0.62, 0.39), Vector3(0, 0.38, 0), "WoodDark")
	for x in [-0.145, 0.145]:
		box(cab, "LowerDoor", Vector3(0.27, 0.52, 0.02), Vector3(x, 0.38, 0.20), "Wainscot")
		sph(cab, "LowerKnob", 0.012, Vector3(x * 0.25, 0.38, 0.215), "Brass")
	box(cab, "Back", Vector3(0.62, 1.10, 0.02), Vector3(0, 1.24, -0.185), "WoodDark")
	for x in [-0.30, 0.30]:
		box(cab, "Side", Vector3(0.02, 1.10, 0.39), Vector3(x, 1.24, 0), "WoodDark")
	box(cab, "Top", Vector3(0.64, 0.038, 0.40), Vector3(0, 1.80, 0), "WoodDark")
	box(cab, "Cornice", Vector3(0.70, 0.055, 0.45), Vector3(0, 1.845, 0), "WoodDark")
	for y in [1.04, 1.42]:
		box(cab, "Shelf", Vector3(0.58, 0.018, 0.34), Vector3(0.0, y, 0), "WoodDark")
	for i in 5:
		cyl(cab, "Jar", 0.032, 0.11 + 0.025 * (i % 2), Vector3(-0.21 + i * 0.105, 1.485 + 0.012 * (i % 2), 0.02), "Glass")
		box(cab, "BookC", Vector3(0.044, 0.20, 0.14), Vector3(-0.21 + i * 0.085, 1.15, 0.0), "Book")
	box(cab, "GlassDoors", Vector3(0.58, 1.04, 0.01), Vector3(0, 1.24, 0.195), "Glass")
	for x in [-0.29, 0.0, 0.29]:
		box(cab, "DoorStile", Vector3(0.032, 1.06, 0.028), Vector3(x, 1.24, 0.202), "WoodDark")
	for y in [0.71, 1.78]:
		box(cab, "DoorRail", Vector3(0.62, 0.032, 0.028), Vector3(0, y, 0.202), "WoodDark")
	cyl(cab, "HatBrim", 0.22, 0.013, Vector3(0, 1.88, 0.02), "Felt", Vector3(4, 0, -5))
	cyl(cab, "HatConeLower", 0.12, 0.18, Vector3(0.01, 1.97, 0.02), "Felt", Vector3(0, 0, -8), 0.05)
	cyl(cab, "HatConeTip", 0.05, 0.16, Vector3(0.045, 2.11, 0.01), "Felt", Vector3(0, 0, -28), 0.005)

	# Coat hooks on right wall above the bed (adjusted cleanly for 2.60m knee wall).
	var hooks := _group(furn, "CoatHooks")
	box(hooks, "Rail", Vector3(0.028, 0.075, 0.50), Vector3(HW - 0.014, 1.72, -0.58), "WoodDark")
	for z in [-0.76, -0.58, -0.40]:
		rod(hooks, "Hook", Vector3(HW - 0.028, 1.70, z), Vector3(HW - 0.085, 1.75, z), 0.0075, "Brass")
	sph(hooks, "CoatShoulders", 0.155, Vector3(HW - 0.075, 1.64, -0.57), "Coat", Vector3(0.32, 0.42, 1.05))
	var cb := cyl(hooks, "CoatBody", 0.155, 0.72, Vector3(HW - 0.075, 1.27, -0.57), "Coat", Vector3(0, 0, 2), 0.092)
	cb.scale = Vector3(0.42, 1.0, 1.08)
	var cs := cyl(hooks, "CoatSleeve", 0.05, 0.50, Vector3(HW - 0.09, 1.37, -0.42), "Coat", Vector3(8, 0, 2), 0.038)
	cs.scale = Vector3(0.65, 1.0, 1.0)
	cyl(hooks, "HatBrim", 0.135, 0.011, Vector3(HW - 0.11, 1.73, -0.76), "Felt", Vector3(0, 0, 72))
	cyl(hooks, "HatCrown", 0.084, 0.12, Vector3(HW - 0.145, 1.75, -0.76), "Felt", Vector3(0, 0, 72))
	torus(hooks, "GoggleL", 0.020, 0.028, Vector3(HW - 0.165, 1.78, -0.72), "Brass", Vector3(0, 0, 72))
	torus(hooks, "GoggleR", 0.020, 0.028, Vector3(HW - 0.165, 1.78, -0.80), "Brass", Vector3(0, 0, 72))
	_set_gi_mode_recursive(hooks, GeometryInstance3D.GI_MODE_DISABLED)

	# Ornate steampunk staff leaning against the front-right bed footboard corner.
	var st := _group(furn, "Staff")
	var a := Vector3(1.82, 0.0, 1.08)
	var b2 := Vector3(1.98, 1.58, 0.50)
	var sdir := (b2 - a).normalized()
	rod(st, "Shaft", a, b2, 0.016, "WoodDark")
	cyl(st, "Collar", 0.030, 0.065, b2, "Brass")
	torus(st, "GearRing", 0.042, 0.054, b2 - sdir * 0.075, "Brass", Vector3(90, 0, 0))
	sph(st, "Crystal", 0.044, b2 + sdir * 0.075, "Glass", Vector3(0.8, 1.45, 0.8))
	_set_gi_mode_recursive(st, GeometryInstance3D.GI_MODE_DISABLED)


# ---------------------------------------------------------------- pipes (aligned to 2.60m knee wall & wider windows)
func _build_pipes(g: Node3D) -> void:
	var zw := Z_BACK + 0.08
	pipe(g, "Pipe_LeftUpper", [
		Vector3(-HW + 0.12, 2.38, 1.85),
		Vector3(-HW + 0.12, 2.38, zw),
		Vector3(-HW + 0.12, 2.38, Z_BACK),
	], 0.038, "Copper")
	for z in [1.0, 0.0, -0.9, -1.65]:
		box(g, "Clamp_L", Vector3(0.13, 0.028, 0.036), Vector3(-HW + 0.06, 2.38, z), "Iron")

	pipe(g, "Pipe_RightUpper", [
		Vector3(HW - 0.12, 2.38, 1.85),
		Vector3(HW - 0.12, 2.38, zw),
		Vector3(1.40, 2.38, zw),
	], 0.040, "Copper")
	for z in [1.0, 0.0, -0.9, -1.65]:
		box(g, "Clamp_R", Vector3(0.13, 0.028, 0.036), Vector3(HW - 0.06, 2.38, z), "Iron")

	pipe(g, "Pipe_OverheadMain", [
		Vector3(-0.16, 4.05, zw),
		Vector3(-0.16, 3.36, zw),
		Vector3(1.40, 3.36, zw),
		Vector3(1.40, 2.38, zw),
		Vector3(1.40, 0.0, zw),
	], 0.042, "Copper")
	cyl(g, "FloorFlange", 0.065, 0.028, Vector3(1.40, 0.014, zw), "Brass")
	torus(g, "Valve_Back", 0.055, 0.068, Vector3(1.40, 1.12, zw + 0.07), "Brass", Vector3(90, 0, 0))

	torus(g, "RightWallWheel", 0.072, 0.090, Vector3(HW - 0.075, 1.84, 0.18), "Iron", Vector3(0, 0, 90))
	rod(g, "RightWallWheelStem", Vector3(HW, 1.84, 0.18), Vector3(HW - 0.075, 1.84, 0.18), 0.014, "Iron")
	# Thin curved copper pipes & valves use GI_MODE_DISABLED (receive GI, no wall smudges, zero per-frame voxel cost).
	_set_gi_mode_recursive(g, GeometryInstance3D.GI_MODE_DISABLED)


# ---------------------------------------------------------------- small props (re-anchored to larger 0.80m x 1.84m x 0.79m desk!)
func _build_props(g: Node3D) -> void:
	var top := 0.79
	var dp := _group(g, "DeskProps")
	# Iconic large spherical glass fern terrarium on near end of workbench (+Z)
	var terr_p := Vector3(-1.74, top, 0.14)
	cyl(dp, "Terrarium_Base", 0.125, 0.07, terr_p + Vector3(0, 0.035, 0), "Brass")
	rod(dp, "Terrarium_Stem", terr_p + Vector3(0, 0.07, 0), terr_p + Vector3(0, 0.18, 0), 0.024, "Brass")
	cyl(dp, "Terrarium_Gauge1", 0.032, 0.018, terr_p + Vector3(0.085, 0.13, 0.02), "Paper", Vector3(0, 0, 90))
	cyl(dp, "Terrarium_Gauge2", 0.026, 0.018, terr_p + Vector3(0.085, 0.07, 0.02), "Paper", Vector3(0, 0, 90))
	sph(dp, "Terrarium_Globe", 0.205, terr_p + Vector3(0, 0.375, 0), "Glass")
	torus(dp, "Terrarium_RimEq", 0.199, 0.209, terr_p + Vector3(0, 0.375, 0), "Brass")
	torus(dp, "Terrarium_RimV", 0.199, 0.208, terr_p + Vector3(0, 0.375, 0), "Brass", Vector3(90, 0, 0))
	for ang in [0.0, 60.0, 120.0, 180.0, 240.0, 300.0]:
		var rdir := Vector3(cos(deg_to_rad(ang)), 0.0, sin(deg_to_rad(ang)))
		sph(dp, "FernFrond", 0.068, terr_p + Vector3(0, 0.33, 0) + rdir * 0.06, "Plant", Vector3(1.1, 0.55, 0.7), Vector3(0, -ang, 25))
	torus(dp, "Terrarium_Cap", 0.055, 0.078, terr_p + Vector3(0, 0.565, 0), "Brass")
	cyl(dp, "Terrarium_Finial", 0.022, 0.08, terr_p + Vector3(0, 0.615, 0), "Brass", Vector3.ZERO, 0.005)

	# Alchemical glassware & condenser spaced naturally across the deeper workbench
	cyl(dp, "Condenser_Tall", 0.032, 0.35, Vector3(-1.92, top + 0.175, -0.26), "Glass")
	cyl(dp, "Condenser_Coil", 0.018, 0.25, Vector3(-1.92, top + 0.185, -0.26), "Brass")
	sph(dp, "Flask_A", 0.066, Vector3(-1.75, top + 0.066, -0.18), "Glass")
	cyl(dp, "Flask_A_Neck", 0.015, 0.13, Vector3(-1.75, top + 0.17, -0.18), "Glass")
	cyl(dp, "Beaker_A", 0.044, 0.115, Vector3(-1.66, top + 0.058, -0.36), "Glass")
	box(dp, "TubeRack", Vector3(0.08, 0.06, 0.22), Vector3(-1.96, top + 0.03, -0.52), "WoodDark")
	for i in 3:
		cyl(dp, "TestTube", 0.012, 0.16, Vector3(-1.96, top + 0.10, -0.59 + i * 0.07), "Glass")

	# Warm brass desk lamp casting golden amber pool onto open blueprints
	var lamp_base := Vector3(-1.96, top, -0.96)
	var elbow := Vector3(-1.89, top + 0.44, -0.96)
	var head := Vector3(-1.71, top + 0.42, -0.88)
	cyl(dp, "Lamp_Base", 0.08, 0.03, lamp_base + Vector3(0, 0.015, 0), "Brass")
	rod(dp, "Lamp_Arm1", lamp_base + Vector3(0, 0.03, 0), elbow, 0.01, "Brass")
	rod(dp, "Lamp_Arm2", elbow, head, 0.01, "Brass")
	var shade := cyl(dp, "Lamp_Shade", 0.11, 0.12, head + Vector3(0, -0.04, 0), "Brass", Vector3(0, 0, -14), 0.032)
	shade.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	var lamp_bulb := sph(dp, "Lamp_Bulb", 0.028, head + Vector3(0, -0.07, 0), "Bulb")
	lamp_bulb.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	var spot := SpotLight3D.new()
	spot.name = "DeskLamp_Light"
	dp.add_child(spot, true)
	spot.position = head + Vector3(0, -0.11, 0)
	spot.basis = Basis.looking_at(Vector3(-1.62, top, -0.66) - spot.position, Vector3.FORWARD)
	spot.light_intensity_lumens = 9800.0
	spot.light_temperature = 2400.0
	spot.spot_range = 3.8
	spot.spot_angle = 72.0
	spot.shadow_enabled = true

	box(dp, "Paper_A", Vector3(0.46, 0.004, 0.36), Vector3(-1.64, top + 0.002, -0.68), "Paper", Vector3(0, 6, 0))
	box(dp, "Paper_B", Vector3(0.34, 0.004, 0.26), Vector3(-1.68, top + 0.006, -0.34), "Paper", Vector3(0, -10, 0))
	cyl(dp, "Instrument_Base", 0.06, 0.04, Vector3(-1.88, top + 0.02, -1.18), "Brass")
	rod(dp, "Instrument_Stem", Vector3(-1.88, top + 0.04, -1.18), Vector3(-1.88, top + 0.13, -1.18), 0.01, "Brass")
	torus(dp, "Instrument_RingV", 0.095, 0.105, Vector3(-1.88, top + 0.23, -1.18), "Brass", Vector3(90, 28, 0))
	torus(dp, "Instrument_RingH", 0.095, 0.105, Vector3(-1.88, top + 0.23, -1.18), "Brass", Vector3(16, 0, 0))
	sph(dp, "Instrument_Core", 0.028, Vector3(-1.88, top + 0.23, -1.18), "Brass")
	for i in 3:
		box(dp, "Book", Vector3(0.20, 0.04, 0.28), Vector3(-1.90, top + 0.02 + i * 0.04, 0.28), "Book", Vector3(0, i * 8.0, 0))

	# Left wall: vintage wall telephone (raised cleanly above the taller boiler!), sconce on truss post, blueprints, shelves.
	var lw := _group(g, "LeftWall")
	var wx := -HW
	box(lw, "Phone_Box", Vector3(0.055, 0.25, 0.15), Vector3(wx + 0.028, 1.54, 0.72), "WoodDark")
	sph(lw, "Phone_Bell_1", 0.032, Vector3(wx + 0.065, 1.69, 0.675), "Brass")
	sph(lw, "Phone_Bell_2", 0.032, Vector3(wx + 0.065, 1.69, 0.765), "Brass")
	cyl(lw, "Phone_Mouthpiece", 0.023, 0.075, Vector3(wx + 0.09, 1.56, 0.72), "Iron", Vector3(0, 0, 90))
	box(lw, "Phone_Handset", Vector3(0.036, 0.17, 0.036), Vector3(wx + 0.075, 1.50, 0.63), "Iron")

	var sc := Vector3(wx + 0.28, 1.80, TRUSS_Z - 0.12)
	cyl(lw, "Sconce_Plate", 0.044, 0.018, Vector3(wx + 0.20, 1.86, TRUSS_Z - 0.12), "Brass", Vector3(0, 0, 90))
	rod(lw, "Sconce_Arm", Vector3(wx + 0.20, 1.86, TRUSS_Z - 0.12), sc + Vector3(0, 0.088, 0), 0.009, "Brass")
	var sc_glass := cyl(lw, "Sconce_Glass", 0.052, 0.16, sc, "Glass")
	sc_glass.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	var sc_cap := cyl(lw, "Sconce_Cap", 0.064, 0.052, sc + Vector3(0, 0.105, 0), "Brass", Vector3.ZERO, 0.011)
	sc_cap.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	var sc_bot := cyl(lw, "Sconce_Bottom", 0.054, 0.022, sc + Vector3(0, -0.09, 0), "Brass")
	sc_bot.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	var sc_bulb := sph(lw, "Sconce_Bulb", 0.028, sc, "Bulb")
	sc_bulb.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	var omni := OmniLight3D.new()
	omni.name = "Sconce_Light"
	lw.add_child(omni, true)
	omni.position = sc + Vector3(0.05, 0, 0)
	omni.light_intensity_lumens = 7800.0
	omni.light_temperature = 2250.0
	omni.omni_range = 6.2
	omni.light_size = 0.045
	omni.shadow_enabled = true

	var posters := [
		[-0.02, 1.94, 0.29, 0.37], [-0.06, 1.40, 0.32, 0.30], [-0.48, 1.84, 0.43, 0.52],
		[-0.52, 1.28, 0.34, 0.28], [-0.92, 1.90, 0.27, 0.38], [-0.94, 1.36, 0.30, 0.36]]
	var tilt := 1.2
	for p in posters:
		box(lw, "Blueprint", Vector3(0.004, p[3], p[2]), Vector3(wx + 0.003, p[1], p[0]), "Paper", Vector3(tilt, 0, 0))
		tilt = -tilt

	var sh := _group(lw, "Shelves", Vector3(wx, 0, -1.54))
	for y in [1.42, 1.82]:
		box(sh, "Board", Vector3(0.22, 0.028, 0.78), Vector3(0.11, y, 0), "WoodDark")
		for z in [-0.30, 0.30]:
			box(sh, "Bracket", Vector3(0.16, 0.09, 0.018), Vector3(0.08, y - 0.06, z), "Iron")
	var bz := 0.32
	var bw := [0.036, 0.045, 0.032, 0.054, 0.040, 0.036, 0.045, 0.028, 0.050]
	var bh := [0.22, 0.20, 0.24, 0.18, 0.23, 0.21, 0.19, 0.24, 0.20]
	for i in bw.size():
		bz -= bw[i] * 0.5
		box(sh, "Book", Vector3(0.155, bh[i], bw[i] - 0.004), Vector3(0.095, 1.434 + bh[i] * 0.5, bz), "Book")
		bz -= bw[i] * 0.5
	for z in [0.16, -0.16]:
		cyl(sh, "Pot", 0.060, 0.092, Vector3(0.11, 1.88, z), "Terracotta", Vector3.ZERO, 0.072)
		for f in range(5):
			var fa := f * 72.0
			sph(sh, "LeafCluster", 0.068, Vector3(0.12 + cos(deg_to_rad(fa)) * 0.045, 1.96 + (f % 2) * 0.035, z + sin(deg_to_rad(fa)) * 0.055), "Plant", Vector3(1.1, 0.65, 1.1))
		for k in 4:
			box(sh, "Vine", Vector3(0.016, 0.34 + k * 0.10, 0.022), Vector3(0.185 + k * 0.01, 1.70 - k * 0.065, z - 0.08 + k * 0.055), "Plant", Vector3(0, 0, 5 - k * 3))

	# Right wall blueprint
	box(g, "Blueprint_Right", Vector3(0.004, 0.44, 0.31), Vector3(HW - 0.003, 1.58, -0.05), "Paper")

	# Potted floor plants nestled right at the left window corner (sunlit translucent leaves!)
	var fp := _group(g, "FloorPlants")
	var big_p := Vector3(-0.96, 0.0, Z_BACK + 0.40)
	cyl(fp, "BigPot", 0.12, 0.28, big_p + Vector3(0, 0.14, 0), "Terracotta", Vector3.ZERO, 0.155)
	for k in range(7):
		var a := k * 51.4
		var rad := 0.09 if k > 0 else 0.0
		var hy := 0.39 + (k % 3) * 0.11
		rod(fp, "Stem", big_p + Vector3(0, 0.26, 0), big_p + Vector3(cos(deg_to_rad(a)) * rad, hy, sin(deg_to_rad(a)) * rad), 0.0075, "Plant", 6)
		sph(fp, "Leaf", 0.088, big_p + Vector3(cos(deg_to_rad(a)) * (rad + 0.045), hy + 0.028, sin(deg_to_rad(a)) * (rad + 0.045)), "Plant", Vector3(1.25, 0.45, 0.9), Vector3(15, -a, 20))
	var med_p := Vector3(-0.60, 0.0, Z_BACK + 0.34)
	cyl(fp, "SmallPot", 0.078, 0.16, med_p + Vector3(0, 0.08, 0), "Terracotta", Vector3.ZERO, 0.095)
	for k in range(5):
		var a := k * 72.0
		sph(fp, "SmallLeaf", 0.060, med_p + Vector3(cos(deg_to_rad(a)) * 0.055, 0.22 + (k % 2) * 0.055, sin(deg_to_rad(a)) * 0.055), "Plant", Vector3(1.1, 0.5, 0.9))
	sph(fp, "FloorTerrarium", 0.105, Vector3(-0.35, 0.105, Z_BACK + 0.32), "Glass")
	sph(fp, "FloorTerrarium_Plant", 0.055, Vector3(-0.35, 0.068, Z_BACK + 0.32), "Plant", Vector3(1.0, 0.75, 1.0))
	# All small props use GI_MODE_DISABLED (receive smooth VoxelGI, no static voxel clumps, zero per-frame cost).
	_set_gi_mode_recursive(g, GeometryInstance3D.GI_MODE_DISABLED)


# ---------------------------------------------------------------- outside steampunk city vista (layered depth!)
func _build_outside(g: Node3D) -> void:
	box(g, "Ground", Vector3(600, 0.4, 600), Vector3(0, -24.2, -260), "CityRoof")
	box(g, "HouseBelow", Vector3(2.0 * HW + 2.0 * T, 23.8, Z_FRONT - Z_BACK + 2.0 * T), Vector3(0, -12.1, 0.1), "CityNear")

	# Layer 1: Crisp dark lower Victorian rooftops in the near valley (z = -24..-44, outside fog_depth_begin=35m!)
	var fg := _group(g, "ForegroundRoofs")
	for rb in [
		[Vector3(-11.5, -16.0, -26.0), Vector3(6.8, 14.0, 7.2)],
		[Vector3(-3.8, -17.5, -32.0), Vector3(7.2, 13.0, 6.8)],
		[Vector3(4.5, -17.0, -30.0), Vector3(7.0, 13.5, 7.0)],
		[Vector3(-15.0, -15.0, -42.0), Vector3(8.2, 16.0, 7.8)],
		[Vector3(11.0, -15.5, -40.0), Vector3(7.8, 15.5, 7.6)],
		[Vector3(-1.5, -16.5, -44.0), Vector3(7.8, 14.5, 7.2)],
	]:
		var pos: Vector3 = rb[0]
		var sz: Vector3 = rb[1]
		box(fg, "LowHouse", sz, pos, "CityNear")
		cyl(fg, "PitchedRoof", sz.x * 0.46, sz.z + 0.4, pos + Vector3(0, sz.y * 0.5 + sz.x * 0.18, 0), "CityRoof", Vector3(90, 0, 45), -1.0, 4)
		box(fg, "RoofChimney", Vector3(0.65, 2.2, 0.65), pos + Vector3(sz.x * 0.24, sz.y * 0.5 + 1.8, 0), "CityNear")

	# Layer 2: Crisp slender dark-iron steel railway viaduct at z = -58 (aligned to lowered window height!)
	var via := _group(g, "Viaduct", Vector3(0, 0, -58.0))
	var deck_y := 2.50
	box(via, "Deck", Vector3(240, 0.85, 3.8), Vector3(0, deck_y, 0), "Iron")
	box(via, "TrussLower", Vector3(240, 0.45, 3.4), Vector3(0, deck_y - 3.2, 0), "Iron")
	var px := -112.0
	while px <= 112.0:
		box(via, "Pier", Vector3(1.8, 28.0, 3.6), Vector3(px, deck_y - 14.2, 0), "CityNear")
		for s in range(4):
			var bx := px + 1.2 + s * 2.9
			beam(via, "BraceA", Vector3(bx, deck_y - 3.1, 1.6), Vector3(bx + 2.8, deck_y - 0.3, 1.6), 0.28, 0.28, "Iron")
			beam(via, "BraceB", Vector3(bx + 2.8, deck_y - 3.1, 1.6), Vector3(bx, deck_y - 0.3, 1.6), 0.28, 0.28, "Iron")
		px += 14.0

	# Steam train crossing cleanly through Window 2 at z = -58, puffing luminous white steam!
	var tr := _group(via, "Train", Vector3(0.4, deck_y + 0.45, 0))
	cyl(tr, "Boiler", 1.0, 5.6, Vector3(0.4, 1.45, 0), "Iron", Vector3(0, 0, 90))
	box(tr, "Cab", Vector3(2.6, 2.9, 2.3), Vector3(4.0, 1.65, 0), "Iron")
	cyl(tr, "Smokestack", 0.34, 1.4, Vector3(-1.5, 2.75, 0), "Iron")
	box(tr, "Chassis", Vector3(8.4, 0.75, 2.2), Vector3(0.9, 0.45, 0), "Iron")
	for i in 4:
		box(tr, "Carriage", Vector3(8.2, 2.4, 2.2), Vector3(9.6 + i * 8.8, 1.4, 0), "CityRoof")
	for k in range(9):
		var t_k := float(k)
		sph(tr, "SteamPuff", 0.85 + t_k * 0.42, Vector3(-1.3 + t_k * 1.9, 3.6 + t_k * 0.95, 0.3), "Steam", Vector3(1.35, 0.85, 0.9))

	# Layer 3: Mid-distance hero Victorian gabled buildings (roofs stay low so bright sky stays open under 2.98m arches!)
	var mid_city := _group(g, "MidgroundHeroCity")
	for hb in [
		[Vector3(-23.0, -24.0, -76.0), Vector3(10.0, 27.5, 9.0)],
		[Vector3(-11.0, -24.0, -88.0), Vector3(9.5, 25.5, 9.0)],
		[Vector3(12.0, -24.0, -84.0), Vector3(10.5, 27.0, 9.5)],
		[Vector3(-35.0, -24.0, -96.0), Vector3(11.0, 28.5, 10.0)],
		[Vector3(2.0, -24.0, -104.0), Vector3(10.0, 26.0, 9.5)],
	]:
		var bp: Vector3 = hb[0]
		var bs: Vector3 = hb[1]
		box(mid_city, "GableHall", bs, bp + Vector3(0, bs.y * 0.5, 0), "City")
		cyl(mid_city, "GableRoof", bs.x * 0.48, bs.z + 0.5, bp + Vector3(0, bs.y + bs.x * 0.22, 0), "CityRoof", Vector3(90, 0, 45), -1.0, 4)

	# Far city skyline behind the midground (low sprawling Victorian rooftops so bright sky dominates upper windows!)
	var rng := RandomNumberGenerator.new()
	rng.seed = 2026
	var unit := BoxMesh.new()
	unit.material = M["City"]
	var roof_unit := BoxMesh.new()
	roof_unit.material = M["CityRoof"]
	var xforms: Array[Transform3D] = []
	var roofs: Array[Transform3D] = []
	var z := -108.0
	while z > -245.0:
		var x := -130.0
		while x < 120.0:
			if rng.randf() > 0.28:
				var w := rng.randf_range(6.0, 12.0)
				var d := rng.randf_range(6.0, 11.0)
				var h := rng.randf_range(20.0, 31.0) + absf(z) * 0.03
				var p := Vector3(x + rng.randf_range(-1.5, 1.5), -24.0 + h * 0.5, z + rng.randf_range(-2.5, 2.5))
				xforms.append(Transform3D(Basis.from_scale(Vector3(w, h, d)), p))
				roofs.append(Transform3D(Basis.from_scale(Vector3(w + 0.6, 1.6, d + 0.6)), p + Vector3(0, h * 0.5 + 0.8, 0)))
			x += rng.randf_range(12.0, 16.0)
		z -= rng.randf_range(16.0, 22.0)
	for pair in [[unit, xforms, "Buildings"], [roof_unit, roofs, "BuildingRoofs"]]:
		var mm := MultiMesh.new()
		mm.transform_format = MultiMesh.TRANSFORM_3D
		mm.mesh = pair[0]
		var arr: Array[Transform3D] = pair[1]
		mm.instance_count = arr.size()
		for i in arr.size():
			mm.set_instance_transform(i, arr[i])
		var mmi := MultiMeshInstance3D.new()
		mmi.name = pair[2]
		mmi.multimesh = mm
		g.add_child(mmi, true)

	# Slender Victorian factory smokestacks & Gothic spire poking crisply into the open bright sky!
	for ch in [
		[Vector3(-25.5, -24.0, -78.0), 1.05, 39.0],
		[Vector3(-15.0, -24.0, -96.0), 0.95, 37.0],
		[Vector3(7.5, -24.0, -90.0), 1.00, 38.0],
		[Vector3(17.5, -24.0, -110.0), 1.15, 41.0],
		[Vector3(-37.0, -24.0, -114.0), 1.20, 42.0],
	]:
		var cp: Vector3 = ch[0]
		var cr: float = ch[1]
		var ch_h: float = ch[2]
		cyl(g, "Chimney", cr, ch_h, cp + Vector3(0, ch_h * 0.5, 0), "City", Vector3.ZERO, cr * 0.55, 16)

	# Layer 4: 3 Distant Steampunk Airships clearly silhouetted against the open luminous sky!
	for a in [
		[Vector3(7.2, 23.7, -105.0), 0.74, -14.0],   # Prominent airship in Window 2 upper-right
		[Vector3(-30.0, 26.5, -138.0), 0.58, 10.0],  # Mid-distant airship in Window 1
		[Vector3(-7.4, 26.3, -155.0), 0.50, -6.0],   # Far airship in Window 2 left
	]:
		var s: float = a[1]
		var ship := _group(g, "Airship", a[0], Vector3(0, a[2], 0))
		sph(ship, "Hull", 1.0, Vector3.ZERO, "Airship", Vector3(6.8, 2.4, 2.4) * s)
		box(ship, "Gondola", Vector3(3.0, 0.85, 1.1) * s, Vector3(0, -2.9 * s, 0), "WoodDark")
		rod(ship, "CableF", Vector3(1.5 * s, -1.9 * s, 0), Vector3(1.0 * s, -2.6 * s, 0), 0.08 * s, "Iron")
		rod(ship, "CableB", Vector3(-1.5 * s, -1.9 * s, 0), Vector3(-1.0 * s, -2.6 * s, 0), 0.08 * s, "Iron")
		box(ship, "FinV", Vector3(2.1, 2.3, 0.18) * s, Vector3(-6.0 * s, 0, 0), "Airship")
		box(ship, "FinH", Vector3(1.9, 0.18, 2.3) * s, Vector3(-6.0 * s, 0, 0), "Airship")

	_disable_gi_recursive(g, "HouseBelow")


# ---------------------------------------------------------------- camera, lights, interior godray FogVolume, GI
func _build_camera_and_lights(env: Environment) -> void:
	var attr := CameraAttributesPhysical.new()
	attr.frustum_focal_length = 21.0
	attr.frustum_focus_distance = 3.4
	attr.exposure_aperture = 11.0       # Crisp front-to-back without noisy single-frame Bokeh stippling
	attr.exposure_shutter_speed = 15.0  # 1/15 s, ISO 100 -> EV100 ~10.83
	attr.exposure_sensitivity = 100.0

	# Camera positioned to the RIGHT (+X) and angled slightly LEFT -> cozy 2.60m attic framing!
	var cam := Camera3D.new()
	cam.name = "Camera3D"
	cam.attributes = attr
	cam.current = true
	cam.position = Vector3(0.50, 1.22, 2.74)
	cam.basis = Basis.looking_at(Vector3(-0.40, 1.28, Z_BACK) - cam.position, Vector3.UP)
	scene_root.add_child(cam, true)

	var lights := _group(scene_root, "Lights")
	var we := WorldEnvironment.new()
	we.name = "WorldEnvironment"
	we.environment = env
	we.camera_attributes = attr
	lights.add_child(we, true)

	# Luminous warm-crisp daylight (5100K, 68000 lux) angled cleanly onto central floorboards, plants & 90x190 bed!
	var sun := DirectionalLight3D.new()
	sun.name = "Sun"
	lights.add_child(sun, true)
	var elev := deg_to_rad(27.0)
	var azim := deg_to_rad(-16.0)
	var travel := Vector3(-sin(azim) * cos(elev), -sin(elev), cos(azim) * cos(elev))
	sun.basis = Basis.looking_at(travel, Vector3.UP)
	sun.position = Vector3(-4, 6, -6)
	sun.light_intensity_lux = 68000.0
	sun.light_temperature = 5100.0
	sun.light_angular_distance = 0.65
	sun.shadow_enabled = true
	sun.directional_shadow_max_distance = 55.0

	# Delicate interior FogVolume -> crisp dusty sun shafts in the window-beam zone without washing out desk/floor!
	var fv := FogVolume.new()
	fv.name = "SunbeamFogVolume"
	fv.shape = RenderingServer.FOG_VOLUME_SHAPE_BOX
	fv.size = Vector3(3.4, 3.1, 3.2)
	fv.position = Vector3(0.20, 1.65, -0.35)
	var fm := FogMaterial.new()
	fm.density = 0.0085
	fm.albedo = Color(1.0, 0.97, 0.90)
	fm.edge_fade = 0.30
	fv.material = fm
	lights.add_child(fv, true)

	# Interior box-projected ReflectionProbe (AMBIENT_DISABLED -> crisp reflections on metals/wood WITHOUT muddying wall color!)
	var rp := ReflectionProbe.new()
	rp.name = "RoomReflectionProbe"
	rp.position = Vector3(0.0, 1.80, 0.40)
	rp.size = Vector3(2.0 * HW + 0.2, 4.1, Z_FRONT - Z_BACK + 0.2)
	rp.box_projection = true
	rp.interior = false
	rp.ambient_mode = ReflectionProbe.AMBIENT_DISABLED
	rp.intensity = 0.90
	rp.enable_shadows = true
	rp.update_mode = ReflectionProbe.UPDATE_ONCE
	rp.blend_distance = 0.2
	lights.add_child(rp, true)

	# VoxelGI at scene root (kept at Subdiv 256 as requested; saved externally to .res!).
	vgi = VoxelGI.new()
	vgi.name = "VoxelGI"
	vgi.subdiv = VoxelGI.SUBDIV_256
	vgi.position = Vector3(0, 2.05, 0.45)
	vgi.size = Vector3(2.0 * HW + 0.3, 4.4, Z_FRONT - Z_BACK + 0.5)
	scene_root.add_child(vgi, true)
