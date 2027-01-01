# PROTOTYPE - NOT FOR PRODUCTION
class_name Game
extends Node3D
## One mission: builds the villa, runs alarm clocks, goals, bullets, noise and the final grade.

static var me: Game
static var T := {}
static var sens := 1.0
static var pace := 1.0         ## movement speed from the settings
static var foes := 1           ## how the suspects behave: 0 cautious, 1 realistic, 2 hard
static var D: Dictionary: get = _foe_level
static func _foe_level() -> Dictionary: return T.foe_levels[foes]
static var rng := RandomNumberGenerator.new()
static var _fm: ShaderMaterial

signal ended(report: Dictionary)

var mission := {}
var player: Player
var enemies: Array[Enemy] = []
var hostages: Array = []     ## {node, name, safe, dead}
var doors: Array[Door] = []
var hud: Hud
var team: Team
var props: Props
var snipe: Sniper = null     ## only on precision missions
var city: District = null     ## only in the open world
var war: War = null          ## only in the field
var art: Artillery = null    ## the guns behind the lines, with war
var twist: Twist
var op: Op = null            ## only on missions in several steps
var grace := 1.0            ## above 0 nobody notices him: 5 s, up to 30 s while he stays where he started; over once he fires
var _home := Vector3.ZERO    ## where he started
var _settled := false
var _left := false
var friendly := 0            ## times a colleague was hit by the officer
var team_door: Door = null   ## door the officer could send them through
var villa: Node3D
var time := 0.0
var over := false
var alarm_on := false
var evidence_t := 0.0
var hostage_t := 0.0
var evidence_pos := Vector3.ZERO ## the piece they burn first
var objs: Array = []         ## {type, node, pos, st: open / safe / burnt}
var escape_t := 90.0
var bomb_t := 0.0
var voice_t := 0.0
var _help_t := 4.0
var _beep := 0.0
var shots := 0
var shout_cd := 0.0
var rooms_dirty := true
var cam_room := "aussen"
var shown := {}
var use := {}                ## what the use button would do now
var use_t := 0.0
var use_held := false
var door_use: Door = null
var hold_input := false
var _astar := AStarGrid2D.new()
var _holes: Array[MeshInstance3D] = []
var _hi := 0
var _flashes: Array[OmniLight3D] = []
var _rain: GPUParticles3D
var _end_t := -1.0
var _thunder := 14.0
var _light_i := 0
var _mission_t := 0.0

static func load_tuning() -> void:
	if T.is_empty(): T = JSON.parse_string(FileAccess.get_file_as_string("res://data/tuning.json"))

static func flash_mat() -> ShaderMaterial:
	if _fm: return _fm
	_fm = ShaderMaterial.new(); var s := Shader.new()
	s.code = "shader_type spatial; render_mode unshaded, blend_add, cull_disabled, depth_draw_never, shadows_disabled;\nvoid vertex(){ MODELVIEW_MATRIX = VIEW_MATRIX * mat4(INV_VIEW_MATRIX[0]*length(MODEL_MATRIX[0].xyz), INV_VIEW_MATRIX[1]*length(MODEL_MATRIX[1].xyz), INV_VIEW_MATRIX[2], MODEL_MATRIX[3]); }\nvoid fragment(){ vec2 p=UV*2.0-1.0; float r=length(p); float a=atan(p.y,p.x); float st=pow(abs(cos(a*2.5)),6.0); float v=smoothstep(0.35+0.6*st,0.0,r); ALBEDO=mix(vec3(1.0,0.35,0.08),vec3(1.0,0.9,0.65),v)*3.0; ALPHA=v*v; }"
	_fm.shader = s; return _fm

func start(m: Dictionary) -> void:
	me = self; load_tuning(); GameAssets.load_level(m.map, is_gold(m)); mission = Missions.vary(m); m = mission; Loadout.sniper = m.has("spot"); Loadout.war = m.has("war"); rng.seed = int(Time.get_ticks_msec())
	add_child(GameAssets.make_env()); GameAssets.night_vision(false); villa = GameAssets.build_villa(); add_child(villa)
	if GameAssets.level.has("open"): # long streets: door frames and kerbs far away need few triangles
		for q in villa.find_children("*", "MeshInstance3D", true, false):
			var n := String(q.name) + String(q.get_parent().name)
			if "rahmen" in n: q.lod_bias = 0.25
			elif "feld" in n: q.lod_bias = 0.5
	_build_solids(); props = Props.new(); add_child(props); props.setup(self, m)
	if m.has("war"): war = War.new(); add_child(war); art = Artillery.new(); add_child(art); art.g = self; war.setup(self, m)
	for d in GameAssets.level.doors:
		var q := Door.new(); add_child(q); q.setup(d); doors.append(q)
		if m.get("ajar", []).has(d.id): q.stand_open()
	player = Player.new(); add_child(player); player.setup(m.start); _home = player.position
	team = Team.new(); add_child(team)
	for d in m.enemies:
		var e := Enemy.new(); add_child(e); e.init_enemy(d); enemies.append(e)
	for e in enemies: # a weapon lies within reach of whoever has none in hand
		if e.cfg.has("unarmed") and randf() < 0.85: var at := free_pos(e.position + Vector3(randf_range(1.6, 3.6), 0, 0).rotated(Vector3.UP, randf() * TAU)); if room_at(at) == room_at(e.position): props.lay(["pistol", "pistol45", "mp"][randi() % 3], at)
	for i in enemies.size(): if enemies[i].kind_heavy(): enemies[i].voice = 2
	if m.has("spot"): snipe = Sniper.new(); add_child(snipe); snipe.setup(self, m)
	for h in m.hostages:
		var p := Person.new(); add_child(p); p.setup(h.kind); p.pose = "bound"; p.position = free_pos(Vector3(h.pos[0], 0, h.pos[1])); p.rotation.y = deg_to_rad(h.pos[2]); p._cur = p._want(); p.apply(0.0); p.set_light(GameAssets.light_at(p.position + Vector3(0, 0.8, 0)) * 1.15)
		hostages.append({"node": p, "name": h.name, "safe": false, "dead": false, "v": 0 if h.kind == "hostage_f" else 1})
	for o in m.objects:
		var n: Node3D = (load("res://assets/models/%s.glb" % Op.MODEL[o.type]) as PackedScene).instantiate(); GameAssets.dress(n); add_child(n)
		n.position = Vector3(o.pos[0], o.pos[1], o.pos[2]); n.rotation.y = deg_to_rad(o.pos[3]); GameAssets.set_probe(n, GameAssets.light_at(n.position + Vector3(0, 0.3, 0)))
		objs.append({"type": o.type, "node": n, "pos": n.position, "st": "open", "needs": o.get("needs", "")})
	if war: war.begin()
	_next_evidence(); twist = Twist.new(); add_child(twist); twist.setup(self, m)
	if m.has("stages"): op = Op.new(); add_child(op); op.setup(self, m)
	if m.has("city"): city = District.new(); add_child(city); city.setup(self, m)
	for i in 3:
		var o := OmniLight3D.new(); o.light_color = Color(1, 0.72, 0.4); o.omni_range = 7.0; o.light_energy = 0.0; add_child(o); _flashes.append(o)
	_make_rain(); _make_holes(); escape_t = T.escape_time; bomb_t = m.get("bomb_time", 300.0)
	evidence_t = T.evidence_time; hostage_t = T.hostage_time
	_air(true); Sfx.loop("tension", -80.0)
	team.setup(0 if snipe else 3 if war else int(Loadout.kit.team), player.position, player.yaw)
	if war: war.men = Platoon.new(); add_child(war.men); war.men.setup(self)
	hud = Hud.new(); add_child(hud); hud.setup(self)
	var bm := Beams.new(); add_child(bm); bm.setup(self)
	Sfx.warm(enemies.map(func(e): return e.gunk.get("sound", "")) + ["rifle", "rifle_s", "ak"] + ["rifle", "pistol"].filter(func(k): return player.W.has(k)).map(func(k): return player.W[k].sound + ("_s" if player.W[k].suppressed else "")))
	hq(m.get("radio", "start"))
	if op: voice_t = 3.2; op.begin()

## he has not set off yet
func waiting() -> bool:
	if not _left: _left = alarm_on or player.position.distance_to(_home) > 1.5
	return not _left

## with the walls, windows and team in place: nobody stands or patrols in sight of the start. How many had to give way
func _settle() -> int:
	if war: return war.settle()
	if mission.has("raw"): return 0
	var fixed := enemies.filter(func(e): return e.info.has("holds") or e.info.has("sham")) # they stay, so the team stands where they cannot see it
	var ok := func(p: Vector3) -> bool: return fixed.all(func(e): return not clear(p + Vector3(0, 1.6, 0), e.position + Vector3(0, 1.55, 0)))
	for q in team.alive():
		if not ok.call(q.position): var to := team._beside(_home, q.position - _home, ok); q.position = to if ok.call(to) else q.position
	var eyes := [player.head()]; for q in team.alive(): eyes.append(q.head())
	var bad := func(p: Vector3) -> bool: return p.distance_to(_home) < 6.5 or eyes.any(func(h): return h.distance_to(p) < 30.0 and (clear(h, Vector3(p.x, p.y + 1.55, p.z)) or clear(h - Vector3(0, 0.75, 0), Vector3(p.x, p.y + 1.55, p.z))))
	var spots := []; var n := 0
	if city == null: for f in Missions.place(mission.map, mission.get("parts", [])).foes: spots.append(Vector3(f[0], 0, f[1]))
	for e in enemies: spots.append_array(e.route.map(func(w): return Vector3(w[0], 0, w[1])))
	spots = spots.filter(func(p): return not bad.call(p)); spots.shuffle()
	for e in enemies:
		if e.info.has("civ") or e.info.has("holds") or e.info.has("sham") or not e.st in [Enemy.S.IDLE, Enemy.S.SUSPECT]: continue
		if bad.call(e.position):
			for p in spots: if enemies.all(func(o): return o == e or o.position.distance_to(p) > 1.2) and hostages.all(func(h): return h.node.position.distance_to(p) > 0.9): e.position = free_pos(p); e._home = e.position; e.path = []; n += 1; break
		for i in e.route.size(): # the whole way counts, not only its ends
			var a := e.position if i == 0 else Vector3(e.route[i - 1][0], 0, e.route[i - 1][1]); var way := find_path(a, Vector3(e.route[i][0], 0, e.route[i][1])); var hit := way.is_empty(); var last := a
			for p in way:
				var k := maxi(1, int(last.distance_to(p) / 1.5)); for j in k: if bad.call(last.lerp(p, float(j + 1) / k)): hit = true; break
				last = p
				if hit: break
			if hit: e.route = []; e.path = []; n += 1; break
	return n

## Boxes do not fit round and turned things. Where they stand out, legs still meet the box, bullets and eyes the true shape (tools/shot.py)
const LEGS := 1024           ## boxes only for walking
const TRUE_WALL := 256       ## true shapes of walls, trunks ...
const TRUE_SOFT := 512       ## ... and of furniture, crates, sandbags
var _loose_i: Array = []
var _loose := {}             ## boxes that count only for legs, by their place in the list
func _true_shapes() -> void:
	var f: String = GameAssets.dir + GameAssets.level_name + "_shot.json"; _loose = {}; if not FileAccess.file_exists(f): return
	var J: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(f)); for i in J.loose: _loose[GameAssets.level.solids[int(i)]] = true
	_loose_i = J.loose
	for k in {"wall": TRUE_WALL, "soft": TRUE_SOFT}:
		if int(J[k].size) == 0: continue
		var v := Marshalls.base64_to_raw(J[k].d).decompress(int(J[k].size), FileAccess.COMPRESSION_GZIP).to_vector3_array(); var o := 0; var body := StaticBody3D.new(); body.collision_layer = TRUE_WALL if k == "wall" else TRUE_SOFT; body.collision_mask = 0
		for n in J[k].n: var cs := CollisionShape3D.new(); var s := ConcavePolygonShape3D.new(); s.backface_collision = true; s.set_faces(v.slice(o, o + int(n) * 3)); o += int(n) * 3; cs.shape = s; body.add_child(cs)
		add_child(body)
## things put up later: legs meet their box, bullets what one sees
static func exact(n: Node3D) -> void:
	var b := StaticBody3D.new(); b.collision_layer = TRUE_WALL; b.collision_mask = 0; n.add_child(b)
	for q in n.find_children("*", "MeshInstance3D", true, false):
		var mi := q as MeshInstance3D; if mi.mesh == null: continue
		var t := Transform3D.IDENTITY; var k: Node = mi
		while k != n and k is Node3D: t = (k as Node3D).transform * t; k = k.get_parent()
		var c := CollisionShape3D.new(); var s := mi.mesh.create_trimesh_shape(); if s == null: continue
		s.backface_collision = true; c.shape = s; c.transform = t; b.add_child(c)
func _build_solids() -> void:
	_true_shapes()
	var groups := {"wall": 1, "soft": 2, "glass": 16}
	var bodies := {}; var legs := StaticBody3D.new(); legs.collision_layer = LEGS; legs.collision_mask = 0; add_child(legs)
	for k in groups: var b := StaticBody3D.new(); b.collision_layer = groups[k]; b.collision_mask = 0; add_child(b); bodies[k] = b
	var gs: Array = GameAssets.level.get("grid", [104, 110]); _astar.region = Rect2i(0, 0, int(gs[0]), int(gs[1])); _astar.cell_size = Vector2(0.25, 0.25); _astar.diagonal_mode = AStarGrid2D.DIAGONAL_MODE_ONLY_IF_NO_OBSTACLES; _astar.update()
	if GameAssets.level.has("height"): GameAssets.level.solids = GameAssets.level.solids.filter(func(s): return s[6] != "wall" or s[4] > 0.2 or s[1] < 0.0) # a doorstep: nobody shall get caught on it
	if GameAssets.level.has("blocked"): _big_field(); return
	for s in GameAssets.level.solids:
		var cs := CollisionShape3D.new(); var bx := BoxShape3D.new(); bx.size = Vector3(s[3] - s[0], s[4] - s[1], s[5] - s[2]); cs.shape = bx; cs.position = Vector3(s[0] + s[3], s[1] + s[4], s[2] + s[5]) * 0.5; (legs if _loose.has(s) else bodies[s[6]]).add_child(cs)
		var base := GameAssets.ground(cs.position) # the south block lies high up
		if s[1] - base < 1.2 and s[4] - base > 0.15:
			var r := 0.24
			for x in range(int(ceil((s[0] - r + 3.0) / 0.25)), int(floor((s[3] + r + 3.0) / 0.25)) + 1):
				for z in range(int(ceil((GameAssets.fold(s[2] - r)) / 0.25)), int(floor((GameAssets.fold(s[5] + r)) / 0.25)) + 1):
					if _astar.is_in_bounds(x, z): _astar.set_point_solid(Vector2i(x, z))
	if GameAssets.level.has("height"): # terrain: too steep is impassable, the surface stops sight and bullets
		var H: Dictionary = GameAssets.level.height; var rows := int(H.nz)
		if GameAssets.gap > 0.0: var cut := int(GameAssets.gap_z - H.z0) + 1; _terrain(0, cut, 0.0); _terrain(cut, rows - cut, GameAssets.gap) # two blocks, the valley between them
		else: _terrain(0, rows, 0.0)
		var zc := GameAssets.gap_z
		for x in int(gs[0]):
			for z in int(gs[1]): if x < 4 or z < 4 or x > int(gs[0]) - 5 or z > int(gs[1]) - 5 or GameAssets.gap > 0.0 and z * 0.25 >= zc - 0.5 and z * 0.25 <= zc + 1.5 or steep(Vector3(x * 0.25 - 3.0, 0, GameAssets.unfold(z * 0.25))): _astar.set_point_solid(Vector2i(x, z))
		return
	var f := StaticBody3D.new(); f.collision_layer = 1; add_child(f); var c := CollisionShape3D.new(); var fb := BoxShape3D.new(); fb.size = Vector3(200, 1, 200); c.shape = fb; c.position.y = -0.5; f.add_child(c)

const GND := 64
## the large map: walking cells come ready made, boxes are gathered in tiles of 20 m
func _big_field() -> void:
	_astar.jumping_enabled = false
	for r in GameAssets.level.blocked: _astar.fill_solid_region(Rect2i(int(r[0]), int(r[1]), int(r[2]), int(r[3])))
	var groups := {"wall": 1, "soft": 2, "glass": 16}; var tiles := {}
	for s in GameAssets.level.solids:
		var c := Vector3(s[0] + s[3], s[1] + s[4], s[2] + s[5]) * 0.5; var lay: int = LEGS if _loose.has(s) else groups[s[6]]; var k := [int(c.x / 20.0), int(c.z / 20.0), lay]
		if not tiles.has(k): var b := StaticBody3D.new(); b.collision_layer = lay; b.collision_mask = 0; tiles[k] = b
		var cs := CollisionShape3D.new(); var bx := BoxShape3D.new(); bx.size = Vector3(s[3] - s[0], s[4] - s[1], s[5] - s[2]); cs.shape = bx; cs.position = c; tiles[k].add_child(cs)
	for k in tiles: add_child(tiles[k])
	_terrain(0, int(GameAssets.level.height.nz), 0.0)
	var n := _astar.region.size / 2; _wide = AStarGrid2D.new(); _wide.region = Rect2i(Vector2i.ZERO, n); _wide.diagonal_mode = AStarGrid2D.DIAGONAL_MODE_ONLY_IF_NO_OBSTACLES; _wide.default_compute_heuristic = AStarGrid2D.HEURISTIC_OCTILE; _wide.default_estimate_heuristic = AStarGrid2D.HEURISTIC_OCTILE; _wide.update()
	for z in n.y: for x in n.x: var q := Vector2i(x, z) * 2; if int(_astar.is_point_solid(q)) + int(_astar.is_point_solid(q + Vector2i(1, 0))) + int(_astar.is_point_solid(q + Vector2i(0, 1))) + int(_astar.is_point_solid(q + Vector2i(1, 1))) > 2: _wide.set_point_solid(Vector2i(x, z))
## long ways over the large map: first roughly, then piece by piece
var _wide: AStarGrid2D = null
func _far_ids(ia: Vector2i, ib: Vector2i) -> Array[Vector2i]:
	var a := ia / 2; var b := ib / 2; _wide.set_point_solid(a, false); _wide.set_point_solid(b, false); var w := _wide.get_id_path(a, b, true); var out: Array[Vector2i] = []; var at := ia; var i := 24
	while i < w.size() + 24:
		var to := ib if i >= w.size() - 8 else _free_cell(w[i] * 2); var leg := _astar.get_id_path(at, to, true); if leg.is_empty(): break
		if not out.is_empty(): leg.remove_at(0)
		out.append_array(leg); at = out[-1] if not out.is_empty() else at; if to == ib: break
		i += 24
	return out
func _free_cell(q: Vector2i) -> Vector2i:
	for o in [Vector2i(0, 0), Vector2i(1, 0), Vector2i(0, 1), Vector2i(1, 1)]: if not _astar.is_point_solid(q + o): return q + o
	return q
## out in the open: ground with hills, the long rifle counts with wind and drop
func field() -> bool: return snipe != null or war != null
func wind(p: Vector3) -> Vector3: return snipe.wind(p) if snipe else war.wind(p) if war else Vector3.ZERO
## the ground for sight and bullets: rows of the baked heights, moved south by dz
func _terrain(first: int, rows: int, dz: float) -> void:
	var H: Dictionary = GameAssets.level.height; var n := int(H.nx); var hs := HeightMapShape3D.new(); hs.map_width = n; hs.map_depth = rows; hs.map_data = GameAssets._h.slice(first * n, (first + rows) * n)
	var tb := StaticBody3D.new(); tb.collision_layer = GND; tb.collision_mask = 0; add_child(tb); var tc := CollisionShape3D.new(); tc.shape = hs; tb.add_child(tc); tb.position = Vector3(H.x0 + (n - 1) * 0.5, 0, H.z0 + first + (rows - 1) * 0.5 + dz)
## one on each side of the valley
static func across(a: Vector3, b: Vector3) -> bool:
	if GameAssets.gap == 0.0: return false
	var mid := GameAssets.gap_z + GameAssets.gap * 0.5; return (a.z < mid) != (b.z < mid)
static func steep(p: Vector3) -> bool:
	var a := GameAssets.ground(p + Vector3(0.4, 0, 0)) - GameAssets.ground(p - Vector3(0.4, 0, 0)); var b := GameAssets.ground(p + Vector3(0, 0, 0.4)) - GameAssets.ground(p - Vector3(0, 0, 0.4)); return Vector2(a, b).length() > 0.76
static func on_ground(p: Vector3) -> Vector3: return Vector3(p.x, GameAssets.ground(p), p.z)

func free_pos(p: Vector3) -> Vector3: return on_ground(_free_pos(p))
func _free_pos(p: Vector3) -> Vector3:
	var i := _free(p); return p if walkable(p) else _at(i)
## the place of a cell of the walking grid
static func _at(c: Vector2i) -> Vector3: return Vector3(c.x * 0.25 - 3.0, 0, GameAssets.unfold(c.y * 0.25))

## mind: locked doors count as walls, for those who have no key
func find_path(a: Vector3, b: Vector3, mind := false) -> PackedVector3Array:
	var ia := _free(a); var ib := _free(b); var out := PackedVector3Array(); var shut: Array[Vector2i] = []
	if mind:
		for d in doors:
			if d.is_open() or not d.barred(): continue
			var al := Vector3(1, 0, 0) if d.axis == "x" else Vector3(0, 0, 1)
			for k in range(-3, 4):
				for n in [-0.12, 0.12]: var c := _cell(d.mid + al * k * 0.25 + d.normal * n); if not c in [ia, ib] and _astar.is_in_boundsv(c) and not _astar.is_point_solid(c): _astar.set_point_solid(c); shut.append(c)
	for p in (_far_ids(ia, ib) if _wide and Vector2(ia - ib).length() > 64.0 else _astar.get_id_path(ia, ib, true)): out.append(_at(p))
	for c in shut: _astar.set_point_solid(c, false)
	# drop points in straight lines
	var s := PackedVector3Array()
	for i in out.size():
		if i == 0 or i == out.size() - 1 or not (out[i] - out[i - 1]).is_equal_approx(out[i + 1] - out[i]): s.append(out[i])
	for i in s.size(): s[i].y = GameAssets.ground(s[i])
	return s

func _free(p: Vector3) -> Vector2i:
	var i := _cell(p).clamp(Vector2i.ZERO, _astar.region.size - Vector2i.ONE)
	if not _astar.is_point_solid(i): return i
	for r in range(1, 9):
		for x in range(-r, r + 1):
			for y in range(-r, r + 1):
				var q := i + Vector2i(x, y)
				if maxi(absi(x), absi(y)) == r and _astar.is_in_boundsv(q) and not _astar.is_point_solid(q) and room_at(_at(q)) == room_at(p): return q
	return i

# ---------- queries ----------
## everybody on our side except the officer, the fallen included
func friends() -> Array: return team.mates + war.men.men if war and war.men else team.mates
func officers() -> Array: return [player] + friends().filter(func(m): return m.alive())
func ray(a: Vector3, b: Vector3, mask: int) -> Dictionary:
	if mask & 1: mask |= TRUE_WALL
	if mask & 2: mask |= TRUE_SOFT
	return get_world_3d().direct_space_state.intersect_ray(PhysicsRayQueryParameters3D.create(a, b, mask))
func clear(a: Vector3, b: Vector3) -> bool: return ray(a, b, 1 | 2 | 8 | GND).is_empty()
func muffled(p: Vector3) -> bool: return player != null and player.cam != null and not clear(player.cam.global_position, p + Vector3(0, 1.2 if p.y < 0.3 else 0.0, 0))
func room_at(p: Vector3) -> String: return GameAssets.room_at(p)
func floor_at(p: Vector3) -> String:
	var r := room_at(p); if field() and GameAssets.in_grass(p): return "grass"
	if war and r == "aussen": return war.floor_at(p)
	return "ground" if r == "aussen" else GameAssets.level.rooms[r].get("floor", "wood")
func door_near(p: Vector3, d: float) -> Door:
	for q in doors: if Vector2(q.mid.x - p.x, q.mid.z - p.z).length() < d: return q
	return null
func people() -> Array:
	var l := []
	for e in enemies: if e.st != Enemy.S.DEAD: l.append(e)
	for x in hostages: if not x.dead: l.append(x.node)
	return l
## everything that does not move takes the light of its place anew
func relight() -> void:
	for d in doors: d.relight()
	for x in hostages: x.node.set_light(GameAssets.light_at(x.node.position + Vector3(0, 0.8, 0)) * 1.15)
	for o in objs: GameAssets.set_probe(o.node, GameAssets.light_at(o.node.position + Vector3(0, 0.3, 0)))
	for q in props.guns: GameAssets.set_probe(q.node, GameAssets.light_at(q.pos + Vector3(0, 0.4, 0)))
func alone(e: Enemy) -> bool:
	for o in enemies: if o != e and o.active() and o.position.distance_to(e.position) < 7.0 and room_at(o.position) == room_at(e.position): return false
	return true

# ---------- events ----------
func noise(p: Vector3, loud: float, gun := false) -> void:
	if loud < 0.8: return
	if war and gun: loud *= 2.4
	for e in enemies: if not e.asleep: e.hear(p, loud, gun)

# ---------- tactics ----------
var scout: Enemy = null      ## the one who goes to look
var pusher: Enemy = null     ## the one who advances
var _slot := -1
func take_scout(e: Enemy) -> bool:
	if snipe and alarm_on: return true
	if scout and is_instance_valid(scout) and scout != e and scout.st == Enemy.S.SUSPECT: return false
	scout = e; return true
func leave_scout(e: Enemy) -> void: if scout == e: scout = null
func take_push(e: Enemy) -> bool:
	if pusher and is_instance_valid(pusher) and pusher != e and pusher.st == Enemy.S.FIGHT and pusher.tac == "push": return false
	pusher = e; return true
func leave_push(e: Enemy) -> void: if pusher == e: pusher = null
## at most two shoot at the player at the same time, and two more at his men; the others wait or move
var _tok := {}               ## who: when he last used his turn
func token(e: Enemy, ask := false) -> bool:
	if e.foe.position.distance_to(e.position) < 3.5 and e.sees: return true # whoever is this close defends himself
	if e.wait_tok > 0.0: return false
	if _tok.has(e) and time - float(_tok[e]) < 0.7: _tok[e] = time; return true
	var n := 0
	for o in _tok: if is_instance_valid(o) and o != e and time - float(_tok[o]) < 0.7 and o.active() and (o.foe == player) == (e.foe == player): n += 1
	if n >= int(D.tokens): return false
	if not ask: _tok[e] = time
	return true
func drop_token(e: Enemy) -> void: if _tok.has(e) and e.wait_tok <= 0.0: _tok[e] = time - 0.35; e.wait_tok = randf_range(0.8, 1.4) # a short pause before the next one begins
var flanker: Enemy = null    ## the one who goes round
var _flank_cd := 0.0
func can_flank(e: Enemy) -> bool:
	if time < _flank_cd or flanker and is_instance_valid(flanker) and flanker != e and flanker.st == Enemy.S.FIGHT and flanker.tac == "flank": return false
	return enemies.any(func(o): return o != e and o.st == Enemy.S.FIGHT and o.weapon and o.stun <= 0.0 and o.tac != "flee" and o.last_seen.distance_to(e.last_seen) < 9.0)
func take_flank(e: Enemy) -> bool:
	if not can_flank(e): return false
	flanker = e; return true
func leave_flank(e: Enemy) -> void: if flanker == e: flanker = null; _flank_cd = time + 8.0
## somebody is on his way round: keep the officer's head down
func flank_on(e: Enemy) -> bool: return flanker != null and is_instance_valid(flanker) and flanker != e and flanker.st == Enemy.S.FIGHT and flanker.tac == "flank" and flanker.last_seen.distance_to(e.last_seen) < 12.0
## a round fired by his side: who has it close to his head ducks
func _suppress(o: Vector3, d: Vector3, lim: float, hit: Enemy) -> void:
	var R: float = T.ai.pin_r
	for e in enemies:
		if e == hit or e.asleep or not e.active(): continue
		var h := e.position + Vector3(0, 1.2, 0); var k := clampf((h - o).dot(d), 0.0, lim); if k < 1.5: continue
		var x := (o + d * k).distance_to(h); if x < R: e.near_miss(x)
## one cover search per frame at most, they cost many rays
func cover_slot() -> bool:
	var f := Engine.get_physics_frames(); if f == _slot: return false
	_slot = f; return true
func _cell(p: Vector3) -> Vector2i: return Vector2i(roundi((p.x + 3.0) / 0.25), roundi(GameAssets.fold(p.z) / 0.25))
func walkable(p: Vector3) -> bool: var c := _cell(p); return _astar.is_in_boundsv(c) and not _astar.is_point_solid(c)
## from where the officer will appear: himself if there is a line, else the door on his way in
func threat_point(from: Vector3, seen: Vector3) -> Vector3:
	if across(from, seen) or clear(from + Vector3(0, 1.5, 0), seen + Vector3(0, 1.5, 0)): return seen + Vector3(0, 1.55, 0)
	for q in find_path(from, seen):
		var d := door_near(q, 0.45)
		if d: return d.mid + d.normal * signf((from - d.mid).dot(d.normal)) * 0.2 + Vector3(0, 1.55, 0)
	return seen + Vector3(0, 1.55, 0)
func cover_for(e: Person, threat: Vector3, radius: float, around := Vector3.INF) -> Dictionary:
	var best := {}; var bs := 99.0; var mid := e.position if around == Vector3.INF else around; var room := room_at(mid); var c0 := _cell(mid); var n := int(radius / 0.25)
	var tested := 0
	for i in 90:
		var c := c0 + Vector2i(randi_range(-n, n), randi_range(-n, n)) if i > 0 else c0
		if not _astar.is_in_boundsv(c) or _astar.is_point_solid(c): continue
		var p := on_ground(_at(c)); var dt := Vector2(p.x - threat.x, p.z - threat.z).length(); var de := p.distance_to(mid)
		var s := de + (4.0 - dt) * 1.5 * float(dt < 4.0) + (0.0 if room_at(p) == room else 2.5)
		if s >= bs or door_near(p, 0.7) or enemies.any(func(o): return o != e and o.active() and (o.position.distance_to(p) < 1.0 or (o.cover != Vector3.INF and o.cover.distance_to(p) < 1.0))): continue
		if clear(threat, p + Vector3(0, 1.2, 0)) or clear(threat, p + Vector3(0, 0.6, 0)): continue
		var pk := Vector3.INF
		if clear(threat, p + Vector3(0, 1.6, 0)): pk = p # fires over the top
		else:
			var a := Vector3(p.x - threat.x, 0, p.z - threat.z).normalized(); var sd := Vector3(-a.z, 0, a.x)
			for q in [sd * 0.75, -sd * 0.75, sd * 1.1, -sd * 1.1]: if walkable(p + q) and clear(threat, p + q + Vector3(0, 1.55, 0)): pk = p + q; break
		if pk == Vector3.INF: s += 3.0; if s >= bs: continue
		tested += 1
		if tested > 6 and not best.is_empty(): break
		if around == Vector3.INF: var w := find_path(e.position, p); if w.size() < 1 or w[-1].distance_to(p) > 0.4: continue
		bs = s; best = {"at": p, "peek": pk}
	return best
func on_hold(_e: Enemy) -> void:
	if hud and not hud.told.has("hold"): hud.told.hold = true; sub("Er zögert. Halte auf ihn und ruf ihn an.")

func call_out(src: Enemy) -> void:
	if war: war.call_out(src); return
	for e in enemies:
		if e != src and e.active() and e.st not in [Enemy.S.FIGHT, Enemy.S.HOLD] and e.position.distance_to(src.position) < 9.0: e.hear(src.last_seen, 17.0); e.dug = true

func alarm() -> void:
	if alarm_on or over: return
	alarm_on = true; Sfx.loop("tension", -9.0 if war == null else -80.0)
	if war: war.on_alarm(); return
	if snipe: snipe.on_alarm(); return
	if city: city.on_alarm(); return
	if op: op._call("alarm2" if op.i <= 0 else ""); return
	hq("alarm" if burn_risk() else ("flee" if vip_risk() else "alarm2"))

func shout(p: Player) -> void:
	for e in enemies:
		if not e.active(): continue
		var d: Vector3 = e.eye() - p.head()
		if d.length() < T.shout_range and (clear(p.head(), e.eye()) or (d.length() < 4.0 and room_at(e.position) == room_at(p.position))):
			e.shouted_at(p.position, p.aim_dir().angle_to(d) < 0.3)
	noise(p.position, 8.0)

func on_give_up(e: Enemy) -> void:
	if not hud.told.has("cuff"): hud.told.cuff = true; sub("Er gibt auf. Geh hin und fessle ihn.")
func on_down(e: Enemy) -> void:
	if snipe: snipe.on_down(e)
	elif war: war.on_down(e)
	elif city: city.on_down(e)
	elif op: op.on_down(e)
	elif e.vip: hq("vipdead"); finish(false, "Die Zielperson ist tot. Wir brauchten sie lebend.")
	elif not e.lawful: hq("bad")
	for o in enemies: # seeing a friend go down shakes them
		if o != e and o.active() and o.position.distance_to(e.position) < 9.0 and clear(o.eye(), e.position + Vector3(0, 0.6, 0)): o.courage = maxf(0.0, o.courage - 0.12)
	_blood(e.position + e.fwd() * 0.2)

const HQ := {"op_start": "Das wird ein langer Einsatz. Ein Schritt nach dem anderen.", "op_power": "Such den Schaltschrank und stell den Strom wieder an.", "op_power_ok": "Der Strom ist wieder da. Weiter.", "op_cut": "Schalte den Strom ab, dann sehen sie nichts mehr.", "op_card": "Die Stahltüren sind verriegelt. Such die Schlüsselkarte.", "op_card_ok": "Karte gefunden. Damit kommst du durch die Stahltüren.",
	"op_hack": "Starte die Übertragung und halte den Raum.", "op_hack_ok": "Wir haben die Daten. Weiter.", "op_hold": "Sie kommen! Halte die Stellung.", "op_hold_ok": "Angriff abgewehrt. Gut gemacht.", "op_escort": "Bring die Leute zum Ausgang. Bleib dicht bei ihnen.", "op_escort_ok": "Sie sind in Sicherheit. Gute Arbeit.", "op_exit": "Alles erledigt. Zieh dich zum Ausgang zurück.",
	"op_code": "Ohne den Code geht die Bombe nicht aus. Such den Koffer.", "op_code_ok": "Code erhalten. Jetzt zur Bombe.", "op_bombs": "Es gibt noch eine zweite Bombe!", "op_choice": "Du schaffst nur eins von beiden. Entscheide dich.", "op_hosts": "Finde die Geiseln und sichere sie.", "op_capture": "Schnapp dir den Anführer. Lebend!", "op_evidence": "Sichere jetzt die Beweise.", "op_clear": "Räume den Rest des Gebäudes.",
	"op_lost": "Zu spät. Weiter mit dem nächsten Ziel.", "op_dead": "Die Person ist tot. Wir brechen ab.", "op_lock": "Achtung, sie haben die Türen verriegelt.", "op_cells": "Die Türen sind entriegelt. Hol die Geiseln raus.", "op_jammer": "Ein Störsender blockiert den Funk. Schalte ihn aus.", "op_jammer_ok": "Funk ist wieder klar. Weiter.", "op_loud": "Sie haben dich gehört. Jetzt wird es schwerer.",
	"op_quiet": "Noch weiß niemand, dass du da bist. Bleib leise.", "op_meet": "Geh zum Treffpunkt. Dort wartet unser Mann.", "op_time": "Beeile dich, die Zeit läuft ab!",
	"war_start": "Angriff beginnt. Durch den Wald, dann auf den Graben.", "war_wood": "Der Vorposten ist gefallen. Weiter zum Waldrand.", "war_trench": "Vor euch liegt der Graben. Achtung, Maschinengewehre.", "war_trench_ok": "Graben genommen. Gute Arbeit. Weiter zur Stadt.", "war_edge_ok": "Der Stadtrand gehört uns. Rückt auf die Hauptstraße vor.", "war_street_ok": "Die Hauptstraße ist frei. Nehmt den Marktplatz.", "war_done": "Die Stadt ist genommen. Der Auftrag ist erfüllt.",
	"war_lost": "Der Angriff ist gescheitert. Rückzug.", "war_sniper": "Vorsicht, feindlicher Scharfschütze. Sucht Deckung.", "war_counter": "Sie greifen an! Haltet die Stellung.", "war_target": "Ziel zerstört.", "war_back": "Der Feind zieht sich zurück.", "art_ok": "Koordinaten empfangen. Feuer kommt.", "art_fire": "Geschütze feuern. Einschlag in wenigen Sekunden.", "art_last": "Das war die letzte Salve.", "art_wait": "Batterie lädt nach. Bitte warten.", "art_no": "Keine Munition mehr für euch.", "art_near": "Zu nah an euren Leuten. Ziel abgelehnt.", "art_smoke": "Nebel kommt.",
	"start": "Zugriff frei. Rein durch den Hintereingang.", "start_two": "Zugriff frei. Achtung, es sind zwei Häuser.", "start2": "Zugriff frei. Beide Tore sind offen.", "alarm": "Sie sind gewarnt! Sie vernichten die Beweise.", "alarm2": "Sie wissen, dass du da bist. Beeil dich!",
	"bad": "Der war unbewaffnet! Das hat ein Nachspiel.", "burnt": "Die Beweise sind vernichtet.", "done": "Objekt gesichert. Gute Arbeit.", "bomb": "Der Zünder läuft. Finde die Bombe!", "vip": "Die Zielperson brauchen wir lebend.",
	"flee": "Die Zielperson will fliehen. Schnell!", "city": "Das Viertel gehört dir. Nimm dir ein Haus nach dem anderen vor.", "city_job": "Auftrag erledigt. Such dir das nächste Ziel.", "city_lost": "Dieses Ziel ist verloren. Weiter mit dem nächsten.", "city_calm": "Es wird ruhiger. Sie suchen nicht mehr nach dir.", "city_alarm": "Sie haben dich bemerkt. Jetzt sind alle gewarnt.", "city_out": "Wir holen dich raus. Gute Arbeit.", "city_bomb": "Da tickt etwas. Der Zünder läuft!", "late": "Achtung, Verstärkung rückt an!", "cut": "Der Strom ist ausgefallen. Pass auf dich auf.", "gone": "Die Zielperson ist entkommen.", "vipdead": "Verdammt, die Zielperson ist tot.",
	"ack_dead0": "Verstanden, ein Verdächtiger tot.", "ack_dead1": "Verstanden. Weiter vorrücken.", "ack_safe": "Verstanden. Sanitäter stehen bereit.", "ack_hdead": "Verstanden. Bring die anderen lebend raus.", "sn_start": "Nähere dich der Stellung. Bleib unentdeckt.", "sn_pos": "Stellung bezogen. Schieß, sobald du ihn sicher erkennst.", "sn_kill": "Treffer bestätigt. Zieh dich zurück.", "sn_seen": "Du bist entdeckt! Das Ziel haut ab.", "sn_car": "Er geht zum Wagen. Letzte Chance.", "sn_done": "Gute Arbeit. Du wirst abgeholt.", "sn_civ": "Das war ein Unbeteiligter. Wir brechen ab.", "start3": "Zugriff frei. Du bist im Gebäude.", "dark": "Der Strom ist aus. Nutze die Nachtsicht.", "guns": "Objekt gesichert. Sichere noch die Waffen.", "rest": "Objekt gesichert. Melde noch alle Toten und Geiseln."}
func hq(k: String) -> void: sub("Zentrale: " + HQ[k]); Sfx.ui("v/hq_" + k, -3.0)

func sub(t: String) -> void:
	if hud: hud.say(t)

## a fallen or cuffed comrade this one has not noticed yet
func body_seen(by: Enemy) -> Enemy:
	if snipe and by.info.has("civ"): return null
	for e in enemies:
		if e.done() and not e.has_meta("found") and e.position.distance_to(by.position) < 8.0 and by.fwd().angle_to(e.position - by.position) < 1.0 and clear(by.eye(), e.position + Vector3(0, 0.35, 0)): e.set_meta("found", true); return e
	return null

func bullet(o: Vector3, d: Vector3, src: Person, dmg := -1.0, wild := false) -> void:
	var from := src as Enemy
	var h := ray(o, o + d * 160.0, 1 | 2 | 8 | GND | (32 if from else 0)); var lim: float = 160.0 if h.is_empty() else (h.position - o).length()
	var mate: Mate = null
	for m in friends(): if m != src: var mt: float = m.hit_by(o, d); if mt > 0.0 and mt < lim: lim = mt; mate = m
	if from == null and not field() or wild: props.shoot_lamps(o, d, lim)
	if wild: # fired without looking: his own people are in the way too
		for e in enemies:
			if e == src or e.vip or e.done(): continue
			var q := e.hit_test(o, d); if not q.is_empty() and q.t > 0.0 and q.t < lim: _puff(o + d * q.t, Color(0.25, 0.02, 0.02)); e.by_own = true; e.damage(0.7, q.part, d); e.by_own = false; return
	if from:
		if mate: _puff(o + d * lim, Color(0.2, 0.05, 0.05)); mate.shot_at(d, from.gunk.hit); return
		if op and not op.wards.is_empty(): var w := op.ward_in(o, d, lim); if not w.is_empty() and w.t > 0.0: _puff(o + d * w.t, Color(0.2, 0.05, 0.05)); op.ward_hit(w.x); return
		if not h.is_empty() and h.collider == player: player.shot_at(d, from.gunk.hit); return
		_impact(h, d); var miss := (player.head() - o).cross(d).length(); var past := lim > (player.head() - o).dot(d) - 1.5 and (player.head() - o).dot(d) > 0.0
		if war:
			if past and miss < 3.0: player.near_miss(miss, o)
		elif miss < 0.8 and lim > o.distance_to(player.head()): Sfx.ui("impact", -10.0, 1.6)
		return
	var dm: float = player.W[player.cur].damage if src == null else dmg
	var b := _body(o, d, lim, 160.0); lim = b.lim; var best: Enemy = b.e; var part: String = b.part
	if snipe == null: _suppress(o, d, lim, best)
	if not b.host.is_empty(): _kill_hostage(b.host, "Du hast eine Geisel getroffen." if src == null else "Eine Geisel wurde getroffen."); return
	if best:
		_puff(o + d * lim, Color(0.25, 0.02, 0.02)); best.damage(dm, part, d); if src == null: hud.hit = 1.0
		elif best.st == Enemy.S.DEAD:
			if war: war.men.kills += 1
			(src as Mate).say("down" if war == null else "kill0", 1, "Verdächtiger am Boden." if war == null else "Ziel ausgeschaltet.")
	elif mate: if src == null: mate.shot_at(d, 1.0, true)
	else:
		_impact(h, d); if snipe and src == null and not h.is_empty(): snipe.missed(h.position)

## who is in the way of a straight piece of a bullet's path, nearer than lim: {lim, e, part, host}
func _body(o: Vector3, d: Vector3, lim: float, reach: float) -> Dictionary:
	var best: Enemy = null; var part := ""
	for e in enemies:
		if e.asleep or reach < 20.0 and e.position.distance_squared_to(o) > (reach + 2.5) * (reach + 2.5): continue
		var q := e.hit_test(o, d, reach)
		if not q.is_empty() and q.t > 0.0 and q.t < lim: lim = q.t; best = e; part = q.part
	for x in hostages:
		if x.dead: continue
		var n: Person = x.node; var cp := Geometry3D.get_closest_points_between_segments(o, o + d * lim, n.bone("hips"), n.head_pos())
		if cp[0].distance_to(cp[1]) < 0.17: return {"lim": (cp[0] - o).dot(d), "e": null, "part": "", "host": x}
	return {"lim": lim, "e": best, "part": part, "host": {}}

# ---------- the long rifle: bullets that take their time ----------
var flights: Array = []
## o: the eye, aim: where the cross points. dry: only report what it would have met (dev)
func launch(o: Vector3, aim: Vector3, w: Dictionary, elev: float, dry := false) -> Dictionary:
	var f := {"b": Ballistic.new(w, o, Ballistic.tilt(aim, Ballistic.zero(w) + elev * 0.001)), "o": o, "aim": aim, "w": w, "pts": PackedVector3Array([o]), "dry": dry, "done": false, "hit": null, "part": "", "at": o, "t": 0.0, "v": 0.0}
	flights.append(f)
	if war and not dry: _suppress(o, aim, 400.0, null)
	if not dry and snipe and not w.suppressed: # the report crosses the valley as fast as sound does
		for e in enemies: if across(o, e.position): get_tree().create_timer(o.distance_to(e.position) / 340.0, false).timeout.connect(_report_heard.bind(e, o))
	return f
func _report_heard(e: Enemy, from: Vector3) -> void:
	if not over and is_instance_valid(e): e.hear(from, 10000.0, true)

## one physics step of a bullet; true when it has come to rest
func _advance(f: Dictionary, dt: float) -> bool:
	var b: Ballistic = f.b; var left := dt
	while left > 0.00001:
		var h := minf(Ballistic.STEP, left); left -= h; var a := b.p; b.step(h, wind(a)); var seg := b.p - a; var ln := seg.length(); var d := seg / ln
		var hit := ray(a, b.p, 1 | 2 | 8 | GND); var lim := ln if hit.is_empty() else a.distance_to(hit.position)
		if b.p.y < GameAssets.land(b.p): # the land outside the two blocks has no collision
			var lo := 0.0; var hi := 1.0
			for i in 8:
				var m := (lo + hi) * 0.5; var q := a + seg * m
				if q.y < GameAssets.land(q): hi = m
				else: lo = m
			if hi * ln < lim: lim = hi * ln; hit = {"position": a + d * lim, "normal": Vector3.UP, "collider": null}
		if not f.dry and snipe: props.shoot_lamps(a, d, lim)
		var back := a - d * 0.3; var bd := _body(back, d, lim + 0.3, ln + 0.3) # overlap, nothing slips between two pieces
		if bd.e or not bd.host.is_empty():
			var at: Vector3 = back + d * bd.lim; f.done = true; f.hit = bd.e; f.part = bd.part; f.at = at; f.pts.append(at); f.t = b.t; f.v = b.v.length()
			if f.dry: return true
			_trace(f.pts); _thud(at)
			if not bd.host.is_empty(): _kill_hostage(bd.host, "Du hast eine Geisel getroffen."); return true
			var e: Enemy = bd.e; _puff(at, Color(0.25, 0.02, 0.02), clampf(f.o.distance_to(at) * 0.003, 0.3, 1.1)); if snipe and e == snipe.mark: snipe.hit_range = f.o.distance_to(at)
			e.damage(float(f.w.damage) * maxf(0.45, pow(b.v.length() / b.v0, 2.0)), bd.part, d); hud.hit = 1.0; return true
		if not hit.is_empty():
			var at: Vector3 = hit.position; f.done = true; f.at = at; f.pts.append(at); f.t = b.t
			if f.dry: return true
			_trace(f.pts); _dust(at, hit.normal, f.o.distance_to(at)); if hit.collider != null: _impact(hit, d, false)
			_thud(at); if snipe: snipe.missed(at, f.pts); _spot(f)
			return true
		f.pts.append(b.p)
		if b.t > 3.5 or b.p.y < -80.0:
			f.done = true; f.at = b.p; f.t = b.t
			if not f.dry: _trace(f.pts); if snipe: _spot(f)
			return true
	return false

## the spotter: where did the shot pass the man, the mark first
func _spot(f: Dictionary) -> void:
	var u := Vector3(f.aim.x, 0, f.aim.z).normalized(); var right := u.cross(Vector3.UP); var pts: PackedVector3Array = f.pts
	var best := Vector2.INF; var marked := false
	for e in enemies:
		if not e.active() or e.info.has("civ"): continue
		for tg in [e.bone("chest"), e.head_pos()]:
			var along: float = (tg - f.o).dot(u); if along < 5.0: continue
			var x := Vector3.INF
			for i in range(1, pts.size()):
				var s1: float = (pts[i] - f.o).dot(u)
				if s1 >= along: var s0: float = (pts[i - 1] - f.o).dot(u); x = pts[i - 1].lerp(pts[i], clampf((along - s0) / maxf(s1 - s0, 0.001), 0.0, 1.0)); break
			if x == Vector3.INF: # stopped short: where it would have been at his distance
				var q := Ballistic.new(f.w); q.p = f.b.p; q.v = f.b.v
				while (q.p - f.o).dot(u) < along and q.t < 2.0: q.step(Ballistic.STEP, wind(q.p))
				x = q.p
			var off := Vector2((x - tg).dot(right), x.y - tg.y)
			if off.length() > 4.0: continue
			if e == snipe.mark:
				if not marked or off.length() < best.length(): best = off; marked = true
			elif not marked and off.length() < best.length(): best = off
	if best == Vector2.INF: return
	var t := PackedStringArray(); var m := func(v: float) -> String: return ("%.1f m " % absf(v)).replace(".", ",")
	if absf(best.x) >= 0.05: t.append(m.call(best.x) + ("rechts" if best.x > 0 else "links"))
	if absf(best.y) >= 0.05: t.append(m.call(best.y) + ("zu hoch" if best.y > 0 else "zu tief"))
	f.say = "Daneben: " + ("ganz knapp." if t.is_empty() else ", ".join(t) + ".")
	get_tree().create_timer(0.5, false).timeout.connect(sub.bind(f.say))

## the arrival, faint and late from far away
func _thud(at: Vector3) -> void:
	var d := player.position.distance_to(at)
	if d < 45.0: Sfx.at("impact", at, 0.0, randf_range(0.85, 1.2))
	else: get_tree().create_timer(d / 343.0, false).timeout.connect(Sfx.ui.bind("impact", -22.0, 0.7))

## a puff of dirt large enough to be read through the glass from the other side; it drifts with the wind there.
## Dark earth with a pale cloud above it shows against a lit yard as well as against the night
func _dust(p: Vector3, n: Vector3, dist: float) -> void:
	var s := clampf(dist * 0.0065, 0.6, 3.0); var w := wind(p)
	if _dt == null: _dt = GradientTexture2D.new(); var gr := Gradient.new(); gr.set_color(0, Color.WHITE); gr.set_color(1, Color(1, 1, 1, 0)); gr.add_point(0.55, Color(1, 1, 1, 0.92)); _dt.gradient = gr; _dt.fill = GradientTexture2D.FILL_RADIAL; _dt.fill_from = Vector2(0.5, 0.5); _dt.fill_to = Vector2(1.0, 0.5); _dt.width = 64; _dt.height = 64
	for i in 2: # 0 the earth thrown up, 1 the cloud that hangs on
		var q := MeshInstance3D.new(); var qm := QuadMesh.new(); qm.size = Vector2(0.8 if i == 0 else 1.0, 1.0); q.mesh = qm; q.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		var m := StandardMaterial3D.new(); m.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED; m.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA; m.billboard_mode = BaseMaterial3D.BILLBOARD_ENABLED; m.billboard_keep_scale = true; m.albedo_texture = _dt; m.disable_fog = true; m.render_priority = i
		m.albedo_color = Color(0.20, 0.14, 0.09, 1.0) if i == 0 else (Color(0.72, 0.62, 0.46, 0.6) if GameAssets.gold else Color(0.42, 0.42, 0.40, 0.6)); q.material_override = m; add_child(q)
		var from := p + n * 0.15 + Vector3(0, s * (0.15 + 0.45 * i), 0); q.position = from; q.scale = Vector3.ONE * s * 0.45; var life := 1.2 + i * 1.0
		var t := create_tween().set_parallel(); t.tween_property(q, "scale", Vector3.ONE * s * (0.8 + i * 0.35), life).set_ease(Tween.EASE_OUT).set_trans(Tween.TRANS_QUART); t.tween_property(q, "position", from + w * life * 0.5 + Vector3(0, s * (0.15 + 0.3 * i), 0), life); t.tween_property(m, "albedo_color:a", 0.0, life).set_ease(Tween.EASE_IN); t.chain().tween_callback(q.queue_free)
static var _dt: GradientTexture2D

## the disturbed air along the last path, gone in a moment
func _trace(pts: PackedVector3Array) -> void:
	if pts.size() < 3: return
	var cp := player.cam.global_position; var im := ImmediateMesh.new(); var n := pts.size(); var first := 0
	while first < n - 2 and pts[first].distance_to(pts[0]) < 30.0: first += 1
	if n - first < 2: return
	im.surface_begin(Mesh.PRIMITIVE_TRIANGLE_STRIP)
	for i in range(first, n):
		var d := pts[mini(i + 1, n - 1)] - pts[maxi(i - 1, 0)]; var side := d.cross(cp - pts[i]).normalized() * cp.distance_to(pts[i]) * 0.00011
		var a := pow(float(i - first) / maxf(1.0, n - 1 - first), 2.0) * 0.75
		for s in [-1.0, 1.0]: im.surface_set_color(Color(0.85, 0.9, 1.0, a)); im.surface_add_vertex(pts[i] + side * s)
	im.surface_end()
	var q := MeshInstance3D.new(); q.mesh = im; q.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	var m := StandardMaterial3D.new(); m.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED; m.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA; m.cull_mode = BaseMaterial3D.CULL_DISABLED; m.vertex_color_use_as_albedo = true; m.disable_fog = true; q.material_override = m; add_child(q)
	var t := create_tween(); t.tween_property(m, "albedo_color:a", 0.0, 1.1).set_delay(0.25); t.tween_callback(q.queue_free)

## what is under the cross, out to 700 m; -1 = nothing
func range_to(o: Vector3, d: Vector3) -> float:
	var h := ray(o, o + d * 700.0, 1 | 2 | GND); var lim := 700.0 if h.is_empty() else o.distance_to(h.position)
	var s := 4.0
	while s < lim:
		if (o + d * s).y < GameAssets.land(o + d * s):
			var lo := s - 2.0; var hi := s
			for i in 8:
				var m := (lo + hi) * 0.5
				if (o + d * m).y < GameAssets.land(o + d * m): hi = m
				else: lo = m
			lim = hi; break
		s += 2.0
	for e in enemies:
		var q := e.hit_test(o, d, lim)
		if not q.is_empty() and q.t > 0.0 and q.t < lim: lim = q.t
	return lim if lim < 700.0 else -1.0

## two darts on wires: whoever is hit in reach goes down for a few seconds
func taser_shot(o: Vector3, d: Vector3, _by: Node3D) -> void:
	var h := ray(o, o + d * float(T.tase_range), 1 | 2 | 8 | GND); var lim: float = T.tase_range if h.is_empty() else (h.position - o).length(); var best: Enemy = null; var hit_h := false
	for e in enemies:
		var q := e.hit_test(o, d); if not q.is_empty() and q.t > 0.0 and q.t < lim: lim = q.t; best = e
	for x in hostages:
		if not x.dead: var cp := Geometry3D.get_closest_points_between_segments(o, o + d * lim, x.node.bone("hips"), x.node.head_pos()); if cp[0].distance_to(cp[1]) < 0.17: hit_h = true
	var end := o + d * lim; Sfx.at("taser", o + d * 0.4, 2.0, randf_range(0.97, 1.03), muffled(o)); noise(o, 5.0)
	if hit_h: sub("Das ist eine Geisel!")
	elif best: if best.tased() and _by == player: hud.hit = 1.0
	var right := d.cross(Vector3.UP).normalized() * 0.03
	for s in [-1.0, 1.0]: # the wires stay for a moment
		var a: Vector3 = o + d * 0.35 + right * s * 0.4 - Vector3(0, 0.08, 0); var b: Vector3 = end + right * s + Vector3(0, 0.05 * s, 0); var m := MeshInstance3D.new(); var bx := BoxMesh.new(); bx.size = Vector3(0.0022, 0.0022, a.distance_to(b)); m.mesh = bx; m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		var mt := StandardMaterial3D.new(); mt.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED; mt.albedo_color = Color(0.55, 0.6, 0.66); m.material_override = mt; add_child(m)
		if a.distance_to(b) > 0.05: m.look_at_from_position((a + b) * 0.5, b, Vector3.UP if absf(d.y) < 0.95 else Vector3.RIGHT)
		get_tree().create_timer(1.4 if best else 0.7).timeout.connect(m.queue_free)

func _impact(h: Dictionary, d: Vector3, loud := true) -> void:
	if h.is_empty(): return
	var m := _holes[_hi]; _hi = (_hi + 1) % _holes.size()
	m.visible = h.collider is StaticBody3D
	var n: Vector3 = h.normal; m.global_transform = Transform3D(Basis.looking_at(-n, Vector3.UP if absf(n.y) < 0.9 else Vector3.RIGHT), h.position + n * 0.004); m.scale = Vector3.ONE * randf_range(0.7, 1.2)
	if loud: Sfx.at("impact", h.position, 0.0, randf_range(0.85, 1.2)); _puff(h.position + n * 0.05, Color(0.5, 0.48, 0.44))

func _puff(p: Vector3, c: Color, size := 0.3) -> void:
	var q := MeshInstance3D.new(); var qm := QuadMesh.new(); qm.size = Vector2(size, size); q.mesh = qm; q.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	var m := StandardMaterial3D.new(); m.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED; m.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA; m.billboard_mode = BaseMaterial3D.BILLBOARD_ENABLED; m.billboard_keep_scale = true; m.albedo_texture = _soft(); m.albedo_color = Color(c, 0.5); q.material_override = m; add_child(q); q.position = p; q.scale = Vector3.ONE * 0.3
	var t := create_tween().set_parallel(); t.tween_property(q, "scale", Vector3.ONE * 1.3, 0.45).set_ease(Tween.EASE_OUT).set_trans(Tween.TRANS_CUBIC); t.tween_property(m, "albedo_color:a", 0.0, 0.45); t.chain().tween_callback(q.queue_free)

static var _st: GradientTexture2D
static func _soft() -> GradientTexture2D:
	if _st: return _st
	_st = GradientTexture2D.new(); var g := Gradient.new(); g.set_color(0, Color(1, 1, 1, 1)); g.set_color(1, Color(1, 1, 1, 0)); _st.gradient = g; _st.fill = GradientTexture2D.FILL_RADIAL; _st.fill_from = Vector2(0.5, 0.5); _st.fill_to = Vector2(1.0, 0.5); _st.width = 64; _st.height = 64; return _st

func _make_holes() -> void:
	var m := StandardMaterial3D.new(); m.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED; m.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA; m.albedo_texture = _soft(); m.albedo_color = Color(0.01, 0.01, 0.01, 0.95); m.cull_mode = BaseMaterial3D.CULL_DISABLED
	var qm := QuadMesh.new(); qm.size = Vector2(0.055, 0.055)
	for i in 48: var q := MeshInstance3D.new(); q.mesh = qm; q.material_override = m; q.visible = false; q.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; add_child(q); _holes.append(q)

func _blood(p: Vector3) -> void:
	var q := MeshInstance3D.new(); var qm := QuadMesh.new(); qm.size = Vector2(0.9, 0.8); q.mesh = qm; var m := StandardMaterial3D.new(); m.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA; m.albedo_texture = _soft(); m.albedo_color = Color(0.09, 0.005, 0.005, 0.9); m.roughness = 0.15; q.material_override = m; add_child(q); q.position = on_ground(p) + Vector3(0, 0.016, 0); if GameAssets.level.has("height"): var hx := GameAssets.ground(p + Vector3(0.3, 0, 0)) - GameAssets.ground(p - Vector3(0.3, 0, 0)); var hz := GameAssets.ground(p + Vector3(0, 0, 0.3)) - GameAssets.ground(p - Vector3(0, 0, 0.3)); q.rotation = Vector3(atan(-hz / 0.6), 0, atan(hx / 0.6)); q.position.y += 0.03; q.rotation = Vector3(-PI / 2, randf() * TAU, 0); q.scale = Vector3.ONE * 0.1; create_tween().tween_property(q, "scale", Vector3.ONE, 7.0).set_ease(Tween.EASE_OUT)

## an explosion to look at: fire for a moment, earth thrown up, dust that hangs, and a burnt hole that follows the ground
static var _dust_tex: Texture2D
static var _bm := {}
var _craters: Array = []
func _bmat(k: String) -> StandardMaterial3D:
	if _bm.has(k): return _bm[k]
	var m := StandardMaterial3D.new(); m.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA; m.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED; m.vertex_color_use_as_albedo = true; _bm[k] = m
	match k:
		"dust": m.billboard_mode = BaseMaterial3D.BILLBOARD_PARTICLES; m.albedo_texture = load("res://assets/textures/gas_a.png")
		"fire": m.billboard_mode = BaseMaterial3D.BILLBOARD_PARTICLES; m.albedo_texture = load("res://assets/textures/gas_a.png"); m.blend_mode = BaseMaterial3D.BLEND_MODE_ADD
		"clod": m.transparency = BaseMaterial3D.TRANSPARENCY_DISABLED
		"hole": m.albedo_texture = load("res://assets/textures/crater_a.png") if ResourceLoader.exists("res://assets/textures/crater_a.png") else _soft(); m.vertex_color_use_as_albedo = false; m.render_priority = 1
	return m
func _plume(p: Vector3, mat: String, n: int, life: float, size: float, v: Vector2, col: Color, grav: float, spread := 40.0, grow := true) -> void:
	var q := GPUParticles3D.new(); q.amount = n; q.lifetime = life; q.one_shot = true; q.explosiveness = 0.92; q.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; q.visibility_aabb = AABB(Vector3(-20, -4, -20), Vector3(40, 30, 40))
	var m := ParticleProcessMaterial.new(); m.direction = Vector3.UP; m.spread = spread; m.initial_velocity_min = v.x; m.initial_velocity_max = v.y; m.gravity = Vector3(0.4, grav, 0); m.damping_min = 1.0 if grow else 0.0; m.damping_max = 3.0 if grow else 0.0; m.scale_min = 0.6; m.scale_max = 1.25; m.angle_max = 360.0; m.emission_shape = ParticleProcessMaterial.EMISSION_SHAPE_SPHERE; m.emission_sphere_radius = size * 0.3
	var gr := Gradient.new(); gr.set_color(0, col); gr.set_color(1, Color(col.r, col.g, col.b, 0.0 if grow else 1.0)); var gt := GradientTexture1D.new(); gt.gradient = gr; m.color_ramp = gt
	if grow: var cu := Curve.new(); cu.max_value = 1.0; cu.add_point(Vector2(0, 0.35)); cu.add_point(Vector2(0.25, 0.8)); cu.add_point(Vector2(1, 1)); var ct := CurveTexture.new(); ct.curve = cu; m.scale_curve = ct
	q.process_material = m
	if mat == "clod": var b := BoxMesh.new(); b.size = Vector3(1, 0.7, 0.8) * size; q.draw_pass_1 = b; b.material = _bmat(mat)
	else: var d := QuadMesh.new(); d.size = Vector2(size, size); d.material = _bmat(mat); q.draw_pass_1 = d
	add_child(q); q.global_position = p; q.emitting = true; get_tree().create_timer(life + 0.3).timeout.connect(q.queue_free)
func fx_blast(p: Vector3, k: float) -> void:
	var l := GameAssets.light_at(p + Vector3(0, 1, 0)); var u := Color(l.x, l.y, l.z) * 0.55; var dust := Color(u.r * 0.62, u.g * 0.54, u.b * 0.46, 0.95); var up := p + Vector3(0, 0.3, 0)
	_plume(up, "fire", 6, 0.22, 4.2 * k, Vector2(2, 7) * k, Color(1.6, 0.8, 0.3, 0.9), 0.0, 80.0)
	_plume(up, "dust", 20, 4.2, 6.5 * k, Vector2(3, 17) * k, dust, -0.5, 26.0); _plume(up, "dust", 10, 6.0, 7.0 * k, Vector2(1, 4) * k, Color(dust.r * 1.3, dust.g * 1.3, dust.b * 1.3, 0.35), 0.15, 85.0)
	_plume(up, "clod", 26, 1.7, 0.11 * k + 0.02, Vector2(6, 17) * sqrt(k), Color(u.r * 0.22, u.g * 0.18, u.b * 0.14, 1), -13.0, 38.0, false)
	if p.y - GameAssets.ground(p) < 0.6: _crater(p, 3.4 * k)
func _crater(p: Vector3, r: float) -> void:
	var st := SurfaceTool.new(); st.begin(Mesh.PRIMITIVE_TRIANGLES); var n := 7; var a := randf() * TAU
	for z in n: for x in n: var o := Vector2(x / (n - 1.0) * 2.0 - 1.0, z / (n - 1.0) * 2.0 - 1.0) * r; var w := p + Vector3(o.x, 0, o.y); var c := (o / r).rotated(a) * 0.72; st.set_uv(c * 0.5 + Vector2(0.5, 0.5)); st.set_normal(Vector3.UP); st.add_vertex(Vector3(o.x, GameAssets.ground(w) + 0.035 - p.y, o.y))
	for z in n - 1: for x in n - 1: var i := z * n + x; for q in [i, i + 1, i + n, i + 1, i + n + 1, i + n]: st.add_index(q)
	var m := MeshInstance3D.new(); m.mesh = st.commit(); var mt: StandardMaterial3D = _bmat("hole").duplicate(); var l := GameAssets.light_at(p + Vector3(0, 0.5, 0)) * 1.1; mt.albedo_color = Color(l.x, l.y, l.z, 0.95).clamp(); m.material_override = mt; m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; add_child(m); m.global_position = p
	_craters.append(m); if _craters.size() > 24: _craters.pop_front().queue_free()

func muzzle_flash(p: Vector3) -> void:
	var o := _flashes[_light_i % 3]; _light_i += 1; o.global_position = p; o.light_color = Color(1, 0.72, 0.4); o.omni_range = 7.0; o.light_energy = 1.1
	var q := MeshInstance3D.new(); var qm := QuadMesh.new(); qm.size = Vector2(0.32, 0.32); q.mesh = qm; q.material_override = flash_mat(); add_child(q); q.position = p; q.rotation.z = randf() * TAU; get_tree().create_timer(0.05).timeout.connect(q.queue_free)

func throw_bang(p: Vector3, v: Vector3, kind := "bang", fired := false, mine := true) -> RigidBody3D:
	var file := kind if ResourceLoader.exists("res://assets/models/%s.glb" % kind) else "bang"; var b := RigidBody3D.new(); b.collision_layer = 0; b.collision_mask = 1 | 2 | 8 | 16 | GND | TRUE_WALL | TRUE_SOFT; b.mass = 0.3; b.continuous_cd = true; var c := CollisionShape3D.new(); var s := SphereShape3D.new(); s.radius = 0.04; c.shape = s; b.add_child(c)
	var m: Node3D = (load("res://assets/models/%s.glb" % file) as PackedScene).instantiate(); GameAssets.dress(m); GameAssets.set_probe(m, Vector3.ONE * 0.1 if war == null else GameAssets.light_at(p)); b.add_child(m); var pm := PhysicsMaterial.new(); pm.bounce = 0.35; pm.friction = 0.7; b.physics_material_override = pm
	for n in ["pin", "lever"]: var q := m.find_child(n, true, false); if q: q.visible = false
	add_child(b); b.global_position = p; b.linear_velocity = v; b.angular_velocity = Vector3(7, 3, 5); b.angular_damp = 1.0; b.contact_monitor = true; b.max_contacts_reported = 1; b.body_entered.connect(func(_x): Sfx.at("bounce", b.global_position, 0.0, randf_range(0.9, 1.1)))
	b.set_meta("mine", mine)
	if not fired: get_tree().create_timer(T.bang_fuse if kind != "granate" else T.war.fuse, false).timeout.connect(func(): _gone_off(b, kind)); return b
	b.angular_velocity = Vector3.ZERO; b.set_meta("n", 0) # from the launcher: goes off just after it has hit something
	b.body_entered.connect(func(_x): if b.get_meta("n") == 0: b.set_meta("n", 1); b.linear_velocity *= 0.25; get_tree().create_timer(0.25).timeout.connect(func(): _gone_off(b, kind)))
	var wr: WeakRef = weakref(b); get_tree().create_timer(4.0).timeout.connect(func(): var q: RigidBody3D = wr.get_ref(); if q and q.get_meta("n") == 0: _gone_off(q, kind))
	return b

func _gone_off(b: RigidBody3D, kind: String) -> void:
	if not is_instance_valid(b): return
	if kind in ["granate", "round_40"]: var by: bool = b.get_meta("mine", false); var at := b.global_position; b.queue_free(); war.blast(at, "frag", by); return
	if kind == "bang": _bang(b.global_position); b.queue_free(); return
	if war: b.contact_monitor = false; props.smoke(b.global_position); return
	b.contact_monitor = false; props.gas(b.global_position); noise(b.global_position, 9.0); for m in team.alive(): m.mask_up()
	if not team.alive().is_empty(): team.alive()[0].say("gas", 1, "Gas! Masken auf!")
func _bang(p: Vector3) -> void:
	p.y = maxf(p.y, 0.15); Sfx.at("bang", p, 14.0, 1.0, muffled(p + Vector3(0, 0.3, 0)))
	var o := _flashes[0]; o.global_position = p + Vector3(0, 0.6, 0); o.light_color = Color(1, 1, 1); o.light_energy = 30.0; o.omni_range = 14.0
	for e in enemies:
		var d := e.eye().distance_to(p)
		if d < T.bang_radius and (clear(p + Vector3(0, 0.2, 0), e.eye()) or clear(p + Vector3(0, 0.2, 0), e.position + Vector3(0, 0.8, 0))): e.flashed(T.stun_time * clampf(1.3 - d / 9.0, 0.5, 1.0))
	var pd := player.head() - p
	if pd.length() < T.bang_radius + 2.0 and clear(p + Vector3(0, 0.2, 0), player.head()):
		var f := player.aim_dir().angle_to(-pd); player.flash = maxf(player.flash, clampf(1.25 - pd.length() / 11.0, 0.3, 1.0) * (1.0 if f < 1.0 else 0.45)); Sfx.ui("ring", linear_to_db(player.flash) - 6.0)
	noise(p, 26.0, true); alarm()

static var daytime := 0 ## 0 as the mission says, 1 night, 2 evening sun
static func is_gold(m: Dictionary) -> bool: return m.has("war") or daytime == 2 or (daytime == 0 and m.get("time", "") == "gold")
## dry: the evening missions and the big buildings one never leaves. What is not seen is not heard
static func rainy() -> bool: return not GameAssets.gold and not GameAssets.level_name in GameAssets.DRY
## rain and room hum for where the camera is; at the start a dry mission cuts what is left of the menu rain
func _air(start := false) -> void:
	var out := cam_room == "aussen"
	Sfx.loop("rain", (-8.0 if out else -24.0) if rainy() else -80.0, start and not rainy()); Sfx.loop("room", -40.0 if out else -16.0)
func _make_rain() -> void:
	_rain = GPUParticles3D.new(); _rain.amount = 700; _rain.lifetime = 0.7; _rain.preprocess = 0.7; _rain.visibility_aabb = AABB(Vector3(-9, -8, -9), Vector3(18, 12, 18)); _rain.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; _rain.emitting = rainy()
	var pm := ParticleProcessMaterial.new(); pm.emission_shape = ParticleProcessMaterial.EMISSION_SHAPE_BOX; pm.emission_box_extents = Vector3(8, 0.5, 5); pm.direction = Vector3(-0.1, -1, 0); pm.spread = 1.0; pm.initial_velocity_min = 10.0; pm.initial_velocity_max = 13.0; pm.gravity = Vector3(0, -4, 0); _rain.process_material = pm
	var q := QuadMesh.new(); q.size = Vector2(0.006, 0.26); _rain.draw_pass_1 = q; var m := StandardMaterial3D.new(); m.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED; m.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA; m.billboard_mode = BaseMaterial3D.BILLBOARD_FIXED_Y; m.albedo_color = Color(0.55, 0.65, 0.8, 0.22); m.distance_fade_mode = BaseMaterial3D.DISTANCE_FADE_PIXEL_ALPHA; m.distance_fade_min_distance = 1.2; m.distance_fade_max_distance = 3.0; q.material = m; add_child(_rain)

func _kill_hostage(x: Dictionary, why: String) -> void:
	x.dead = true; x.node.pose = "dead"; _blood(x.node.position); sub(why); hostage_t = T.hostage_time * 0.5

# ---------- frame ----------
func _physics_process(dt: float) -> void:
	time += dt; voice_t -= dt; shout_cd = maxf(0, shout_cd - dt)
	for o in _flashes: o.light_energy = move_toward(o.light_energy, 0.0, dt * (45.0 if o.light_energy > 5.0 else 60.0))
	if over: 
		for x in hostages: x.node.apply(dt)
		return
	_mission_t += dt
	for f in flights.duplicate(): if _advance(f, dt): flights.erase(f)
	if over: return
	_visibility(); _find_use(dt); if not mission.has("raw"): _clocks(dt); _goals(dt)
	if not _settled and _mission_t > 0.05: _settled = true; if snipe == null: _settle()
	if grace > 0.0 and (_mission_t > (30.0 if waiting() else 5.0) or alarm_on): grace = 0.0
	if snipe: snipe.tick(dt)
	elif war: war.tick(dt); art.tick(dt)
	elif city: city.tick(dt)
	elif op: op.tick(dt)
	else: twist.tick(dt)
	for x in hostages: if x.node.visible: x.node.apply(dt)
	_thunder -= dt
	if _thunder <= 0.0 and rainy(): _thunder = randf_range(18, 40); Sfx.ui("thunder", -10.0 if cam_room == "aussen" else -17.0, randf_range(0.8, 1.1))
	# lighting for moving people, a few per frame
	for i in enemies.size():
		if (Engine.get_physics_frames() + i) % 5 == 0 and enemies[i].visible: enemies[i].set_light(GameAssets.light_at(enemies[i].position + Vector3(0, 0.9, 0)) * 1.15)

func _visibility() -> void:
	var cp := player.cam.global_position; var r := room_at(cp)
	if player.peek: r = player.peek.other(room_at(player.position))
	if r != cam_room: cam_room = r; rooms_dirty = true; _air(); _rain.emitting = r == "aussen" and rainy()
	if r == "aussen" and rainy(): _rain.global_position = cp + Vector3(0, 4.5, 0) - Basis(Vector3.UP, player.yaw).z * 3.0; _rain.global_position.z = maxf(_rain.global_position.z, 21.5 if snipe == null and not GameAssets.level.has("open") else 0.0); _rain.visible = snipe == null or player.ads_k < 0.9
	else: _rain.visible = false
	_fr += 1; if GameAssets.level.has("open") and _fr % 20 == 0: rooms_dirty = true # the walk along the houses
	if rooms_dirty:
		rooms_dirty = false; shown = {cam_room: true}; var fr := [cam_room]
		for depth in 3:
			var nx := []
			for d in doors:
				if d.see_through():
					for k in fr:
						if k == d.a and not shown.has(d.b): shown[d.b] = true; nx.append(d.b)
						elif k == d.b and not shown.has(d.a): shown[d.a] = true; nx.append(d.a)
			for l in GameAssets.level.get("links", []): # panes and wide openings
				for q in [[l[0], l[1]], [l[1], l[0]]]: if fr.has(q[0]) and not shown.has(q[1]) and q[0] != "aussen": shown[q[1]] = true; nx.append(q[1])
			fr = nx
		if GameAssets.level.has("open") and shown.has("aussen"): _through_glass(cp)
		for n in villa.get_children(): if n is Node3D and GameAssets.level.rooms.has(String(n.name)): n.visible = shown.has(String(n.name))
		if GameAssets.level.has("open"): for n in villa.get_children(): if String(n.name).begins_with("feld"): n.visible = shown.has("aussen")
		if villa.has_node("aussen"): villa.get_node("aussen").visible = shown.has("aussen")
	if war and _fr % 6: return
	for e in enemies: e.visible = not e.asleep and (shown.has(room_at(e.position)) or e.info.has("perch") or door_near(e.position, 0.8) != null)
	for m in friends(): m.visible = shown.has(room_at(m.position)) or door_near(m.position, 0.8) != null
	for x in hostages: x.node.visible = shown.has(room_at(x.node.position))

## from the street one sees into the rooms with a pane or a gate, but only from near
var _fr := 0
func _through_glass(cp: Vector3) -> void:
	for k in GameAssets.level.get("front", []):
		var r: Array = GameAssets.level.rooms[k].rect
		if Vector2(cp.x - clampf(cp.x, r[0], r[2]), cp.z - clampf(cp.z, r[1], r[3])).length() < 26.0: shown[k] = true

func _find_use(dt: float) -> void:
	var pick := [{}, 99.0]; # an array, because lambdas copy plain variables
	var best := {}; var bs := 0.62; var h := player.cam.global_position; var f := player.aim_dir(); door_use = null
	var test := func(p: Vector3, reach: float, d: Dictionary):
		var v := p - h
		if Vector2(v.x, v.z).length() > reach: return
		var a := Vector2(f.x, f.z).normalized().dot(Vector2(v.x, v.z).normalized())
		if (a > bs or Vector2(v.x, v.z).length() < 0.75 and a > -0.2) and v.length() < pick[1] and clear(h, p): pick[0] = d; pick[1] = v.length()
	for e in enemies:
		if (e.st == Enemy.S.GIVEUP or (e.stun > 0.0 and e.active())) and not e.done(): test.call(e.bone("chest"), 1.6, {"k": "cuff", "t": "FESSELN", "o": e, "d": 1.1})
	for x in hostages: if not x.safe and not x.dead: test.call(x.node.bone("chest"), 1.6, {"k": "free", "t": "GEISEL SICHERN", "o": x, "d": 1.2})
	for o in objs:
		if o.st != "open": continue
		if op: var u := op.use_of(o); if not u.is_empty(): test.call(op.touch(o), 1.8, u)
		if op == null: test.call(o.pos + Vector3(0, 0.25, 0), 1.8, {"k": "obj", "t": "BEWEISE SICHERN" if o.type == "evidence" else "ENTSCHÄRFEN", "o": o, "d": 1.4 if o.type == "evidence" else 3.5})
	if pick[0].is_empty() and city: for q in city.uses(): pick[0] = q
	if war: for q in war.uses(): if pick[0].is_empty(): pick[0] = q
	if war and pick[0].is_empty(): pick[0] = player.take_use()
	if pick[0].is_empty() and war == null: for q in props.loose(): test.call(q.pos + Vector3(0, 0.12, 0), 1.7, {"k": "gun", "t": "WAFFE SICHERN", "o": q, "d": 0.6})
	if pick[0].is_empty() and war == null: # one that slid under something: he feels for it
		for q in props.loose(): if Vector2(q.pos.x - player.position.x, q.pos.z - player.position.z).length() < 1.5 and room_at(q.pos) == room_at(player.position): pick[0] = {"k": "gun", "t": "WAFFE SICHERN", "o": q, "d": 0.9}
	if pick[0].is_empty(): # nothing to do by hand: is there somebody to report?
		for q in unreported(): test.call(q.pos + Vector3(0, 0.45, 0), 2.3, {"k": "rep", "t": "MELDEN", "o": q.who, "d": 0.5, "kind": q.kind})
	best = pick[0]
	for d in doors:
		var v := d.mid + Vector3(0, 1.0, 0) - h; var l := Vector2(v.x, v.z).length()
		if l < 1.65 and (l < 0.5 or Vector2(f.x, f.z).normalized().dot(Vector2(v.x, v.z).normalized()) > 0.35): door_use = d
	if player.peek: best = {}; door_use = player.peek
	team_door = door_use
	if team_door == null and not team.alive().is_empty():
		var ba := 1.0
		for d in doors:
			var v := d.mid + Vector3(0, 1.1, 0) - h; if v.length() > 8.0: continue
			var fl := Vector3(v.x, 0, v.z); var a := Vector3(f.x, 0, f.z).angle_to(fl) / atan(0.6 / maxf(0.5, fl.length())) # across the width of the door
			if absf(f.y) < 0.6 and a < ba and (room_at(player.position) in [d.a, d.b]) and clear(h, h + v * maxf(0.0, 1.0 - 0.35 / v.length())): ba = a; team_door = d
	if best.is_empty() or (not use.is_empty() and (use.k != best.k or not is_same(use.o, best.o))): use_t = 0.0
	use = best
	if use_held and not use.is_empty() and use.k != "none":
		use_t += dt / float(use.d)
		if use_t >= 1.0: use_t = 0.0; use_held = false; _do_use()
	else: use_t = 0.0

## the dead and the hostages headquarters does not know about yet
var _told := []
func _known(o) -> bool: return _told.any(func(q): return is_same(q, o))
func unreported() -> Array:
	var l := []
	if field(): return l
	for e in enemies: if e.st == Enemy.S.DEAD and not _known(e): l.append({"who": e, "kind": "dead", "pos": e.position})
	for x in hostages: if (x.dead or x.safe) and not _known(x): l.append({"who": x, "kind": "hdead" if x.dead else "safe", "pos": x.node.position})
	return l
const REP := {"dead0": "Zentrale, ein Verdächtiger ausgeschaltet.", "dead1": "Zentrale, Verdächtiger tot.", "safe": "Zentrale, Geisel lebt und ist gesichert.", "hdead": "Zentrale, eine Geisel ist tot."}
## by the officer himself, or by one of the colleagues
func report(o, kind: String, m: Mate = null) -> void:
	_told.append(o); var i := str(randi() % 2) if kind == "dead" else ""; voice_t = 4.5
	if m: m.say("rep_" + kind + i, 1, REP[kind + i])
	else: Sfx.ui("v/rep_" + kind + i, -3.0); sub(REP[kind + i]); noise(player.position, 3.0)
	await get_tree().create_timer(2.5).timeout
	if not over: hq("ack_" + kind + i)

func free_hostage(x: Dictionary) -> void:
	x.safe = true; x.node.look_yaw = 0.35; voice_t = 2.0; Sfx.at("v/host%d_thanks" % x.v, x.node.head_pos(), 2.0)

func _do_use() -> void:
	match use.k:
		"refill": city.refill()
		"supply", "flag", "blow": war.on_use(use)
		"rep": report(use.o, use.kind)
		"take": player.take_gun(use.o)
		"gun": props.secure(use.o); sub("Waffe gesichert."); if voice_t <= 0.0: Sfx.ui("v/cop_gun", -6.0); voice_t = 1.2
		"cuff":
			use.o.cuff(); voice_t = 1.5
			sub("Zielperson festgenommen." if use.o.vip else "Verdächtiger gefesselt."); Sfx.ui("v/cop_vip" if use.o.vip else "v/cop_cuffed", -5.0)
		"free": free_hostage(use.o); sub("%s gesichert." % use.o.name)
		"obj":
			use.o.st = "safe"; Sfx.ui("switch", -4.0)
			if op and use.o.type != "evidence" and use.o.type != "bomb": op.on_use(use.o)
			elif use.o.type == "evidence": use.o.node.visible = false; sub("Beweise gesichert."); Sfx.ui("v/cop_ev", -5.0); _next_evidence()
			else: sub("Bombe entschärft."); Sfx.ui("v/cop_bomb", -5.0)

func door_action(a: String) -> void:
	var d := door_use
	if d == null or over: return
	match a:
		"open":
			if d.barred() and not d.is_open():
				if op and op.items.has(d.lock): d.lock = ""; Sfx.ui("granted", -2.0)
				else: Sfx.ui("denied", -4.0); sub("Verriegelt. Du brauchst die Schlüsselkarte oder eine Türladung."); return
			d.set_open(not d.is_open()); noise(d.mid, 2.6)
		"charge": _set_charge(d)
		"ram":
			if not d.is_open() and d.steel: Sfx.at("ram", d.mid + Vector3.UP, 0.0, 0.7); noise(d.mid, 11.0); sub("Stahltür. Hier hilft nur die Karte oder eine Türladung.")
			elif not d.is_open(): d.set_open(true, true); noise(d.mid, 11.0); player._kick += Vector2(0, -0.03)
				
## a charge on the door: three seconds, then it is open and whoever stands behind it is dazed
func _set_charge(d: Door) -> void:
	if d.is_open() or d.armed or player.charges <= 0: return
	player.charges -= 1; d.armed = true; var s := signf((player.position - d.mid).dot(d.normal)); if s == 0.0: s = 1.0
	var n: Node3D = (load("res://assets/models/prop_charge.glb") as PackedScene).instantiate(); GameAssets.dress(n); add_child(n); n.position = d.mid + d.normal * s * 0.045 + Vector3(0, 1.0, 0); n.rotation.y = atan2(d.normal.x * s, d.normal.z * s); GameAssets.set_probe(n, GameAssets.light_at(d.mid + d.normal * s * 0.5 + Vector3.UP))
	sub("Ladung sitzt! Zurück!"); Sfx.ui("v/cop_charge", -4.0); voice_t = 1.4
	for m in team.alive(): if m.position.distance_to(d.mid) < 3.0: m.say("charge", 1); break
	for k in 3: Sfx.at("charge_beep", d.mid + Vector3.UP, 0.0, 1.0 + 0.15 * k); await get_tree().create_timer(1.0, false).timeout; if over: return
	n.queue_free(); d.armed = false; d.lock = ""; if not d.is_open(): d.set_open(true, true)
	Sfx.at("breach", d.mid + Vector3.UP, 12.0); var o := _flashes[0]; o.global_position = d.mid + Vector3(0, 1.1, 0); o.light_color = Color(1, 0.8, 0.5); o.light_energy = 22.0; o.omni_range = 9.0
	for k in 7: _puff(d.mid + Vector3(randf_range(-0.4, 0.4), randf_range(0.3, 1.9), randf_range(-0.4, 0.4)), Color(0.4, 0.37, 0.33))
	for e in enemies: # the blast goes on into the room
		var v := e.position - d.mid; var l := v.length(); if l < 6.0 and v.dot(d.normal) * s < 0.3 and room_at(e.position) in [d.a, d.b]: e.flashed(T.stun_time * clampf(1.25 - l / 8.0, 0.4, 1.0))
	var pd := player.position.distance_to(d.mid); if pd < 1.9: player.shot_at((player.position - d.mid).normalized(), 0.8)
	if pd < 5.0: player._kick += Vector2(randf_range(-0.03, 0.03), 0.05); player.flash = maxf(player.flash, 0.35)
	noise(d.mid, 34.0, true); alarm(); rooms_dirty = true

func set_peek(on: bool) -> void:
	if on and door_use and door_use.amount < 0.02 and player.hp > 0: player.peek = door_use; player.peek_yaw = 0.0; player.ads = false
	else: player.peek = null

func _open(type: String) -> Array: return objs.filter(func(o): return o.type == type and o.st == "open")
func _next_evidence() -> void:
	if city: return
	var l := _open("evidence"); if not l.is_empty(): evidence_pos = l[0].pos

func _clocks(dt: float) -> void:
	_help_t -= dt
	if _help_t <= 0.0 and voice_t <= 0.0:
		_help_t = 3.0
		for x in hostages:
			if not x.safe and not x.dead and props.density(x.node.head_pos()) > 0.2: Sfx.at("cough%d" % (3 if x.v == 0 else 1), x.node.head_pos(), 0.0); x.node.flinch = 1.0; voice_t = 0.3; _help_t = 1.8; break
			elif not x.safe and not x.dead and x.node.position.distance_to(player.position) < 8.0 and room_at(x.node.position) == room_at(player.position): Sfx.at("v/host%d_help" % x.v, x.node.head_pos(), 0.0); _help_t = 13.0; voice_t = 2.0; break
	if city or war: return
	for o in _open("bomb") if op == null else []:
		bomb_t -= dt; _beep -= dt
		if _beep <= 0.0: _beep = clampf(bomb_t / 120.0, 0.25, 1.0); Sfx.at("beep", o.pos + Vector3(0, 0.2, 0), 0.0, 1.0, muffled(o.pos))
		if bomb_t <= 0.0: player.flash = 1.0; Sfx.ui("bang", 6.0, 0.6); finish(false, "Die Bombe ist explodiert."); return
	if not alarm_on: return
	if burn_risk() and enemies.any(func(e): return e.info.get("burner", false) and e.active() and e.stun <= 0.0):
		evidence_t -= dt
		if evidence_t <= 0.0:
			var o: Dictionary = _open("evidence").filter(_live)[0]; o.st = "burnt"; o.node.visible = false; evidence_t = T.evidence_time * 0.6; _next_evidence(); hq("burnt")
	if vip_risk():
		escape_t -= dt
		if escape_t <= 0.0 and op: hq("gone"); for e in enemies: if e.vip and e.active() and op.now_vip(e): op.vip_left(e); return
		if escape_t <= 0.0: hq("gone"); finish(false, "Die Zielperson ist entkommen."); return
	hostage_t -= dt
	if hostage_t <= 0.0:
		for e in enemies:
			if e.info.has("holds") and e.active() and e.stun <= 0.0 and _held(e):
				var x: Dictionary = hostages[int(e.info.holds)]; Sfx.shot("ak", e.position, 6.0, 1.0, true); _kill_hostage(x, "Du warst zu langsam. Eine Geisel wurde getötet."); return

func _held(e: Enemy) -> bool: var x: Dictionary = hostages[int(e.info.holds)]; return not x.safe and not x.dead and (op == null or op.now_host(x))
## in a mission of several steps the clocks run only for what the present step is about
func _live(o: Dictionary) -> bool: return op == null or op.now_obj(o)
func hostage_risk() -> bool:
	for e in enemies: if e.info.has("holds") and e.active() and _held(e): return true
	return false
func burn_risk() -> bool: return _open("evidence").any(_live) and enemies.any(func(e): return e.info.get("burner", false) and e.active())
func vip_risk() -> bool: return op != null and enemies.any(func(e): return e.vip and e.active() and op.now_vip(e)) or mission.goals.has("capture") and enemies.any(func(e): return e.vip and e.active())

## [text, state, done, failed]
func goal_list() -> Array:
	var l := []
	if snipe: return snipe.goal_list()
	if war: return war.goal_list()
	if city: return city.goal_list()
	if op: return op.goal_list()
	for g in mission.goals:
		match g:
			"hostages": var s := hostages.filter(func(x): return x.safe).size(); l.append(["Geiseln sichern", "%d/%d" % [s, hostages.size()], s == hostages.size(), hostages.any(func(x): return x.dead) and hostages.all(func(x): return x.dead or x.safe)])
			"evidence":
				var a := objs.filter(func(o): return o.type == "evidence"); var s := a.filter(func(o): return o.st == "safe").size(); var b := a.filter(func(o): return o.st == "burnt").size()
				l.append(["Beweise sichern", "%d/%d" % [s, a.size()], s == a.size(), b > 0 and s + b == a.size()])
			"bomb": var ok := _open("bomb").is_empty(); l.append(["Bombe entschärfen", "", ok, false])
			"capture": var ok := enemies.any(func(e): return e.vip and e.st == Enemy.S.CUFFED); l.append(["Zielperson fassen", "", ok, false])
			"clear": var n := enemies.filter(func(e): return e.done()).size(); l.append(["Objekt klären", "%d/%d" % [n, enemies.size()], n == enemies.size(), false])
	return l

func _goals(dt: float) -> void:
	if field(): return
	if city:
		if _end_t > 0.0: _end_t -= dt; if _end_t <= 0.0: finish(true, "")
		return
	if op.over_ if op else goal_list().all(func(q): return q[2] or q[3]):
		if not goals_met:
			goals_met = true
			if op and mission.stages[-1].goals.any(func(q): return q.t in ["reach", "escort"]): end_mission(); return # they are out
			if not unreported().is_empty(): hq("rest")
			elif not props.loose().is_empty(): hq("guns")
		if _end_t < 0.0 and unreported().is_empty() and props.loose().is_empty() and voice_t <= 0.0: end_mission()
	if _end_t > 0.0:
		_end_t -= dt
		if _end_t <= 0.0:
			if op and op.state.count("lost") * 2 > op.state.size(): finish(false, "Zu viele Ziele sind verloren.")
			elif op: finish(true, "")
			elif hostages.any(func(x): return x.dead): finish(false, "Eine Geisel ist tot.")
			else: finish(true, "")

var goals_met := false
func end_mission() -> void: if goals_met and _end_t < 0.0: _end_t = 3.0; hq("done")

func finish(won: bool, why: String) -> void:
	if over: return
	over = true; player.fire_held = false; Sfx.loop("mask_breath", -80.0); Sfx.loop("tension", -80.0)
	var ar := 0; var kl := 0; var bad := 0
	for e in enemies:
		if e.st == Enemy.S.CUFFED: ar += 1
		elif e.st == Enemy.S.DEAD: if e.lawful: kl += 1 
		else: pass
		if e.st == Enemy.S.DEAD and not e.lawful: bad += 1
	var n := enemies.size(); var p := {}; var gl := op.all_goals() if op else goal_list(); var got := 0.0
	for q in gl:
		if q[2]: got += 1.0
		elif "/" in q[1]: got += float(q[1].get_slice("/", 0)) / maxf(1.0, float(q[1].get_slice("/", 1)))
	var met := n if mission.goals.has("clear") else maxi(1, ar + kl + bad)
	p.goals = roundi(35.0 * got / gl.size()); p.arrests = roundi(30.0 * (ar + kl * 0.4) / met); p.self = roundi(10.0 * (player.armor / float(T.player.armor) * 0.5 + clampf(player.hp / 100.0, 0, 1) * 0.5)); p.quiet = 0 if alarm_on else 10; p.bad = -20 * bad
	var lost := team.mates.filter(func(q): return not q.alive()).size(); p.team = -8 * lost - 4 * friendly
	var left_open := unreported().size(); var all := _told.size() + left_open; p.report = roundi(10.0 * _told.size() / maxf(1.0, all)) if all > 0 else 10
	var gn := props.guns.size(); var gs := props.guns.filter(func(q): return q.safe).size(); p.guns = roundi(5.0 * gs / gn) if gn > 0 else 5
	if snipe: p.guns = 0; p.goals = roundi(40.0 * got / gl.size()); snipe.score(p)
	if city: city.score(p)
	if war: war.score(p)
	if op: op.score(p); p.bad -= 15 * hostages.filter(func(x): return x.dead).size()
	var tot: int = clampi(p.guns + p.team + p.report + p.goals + p.arrests + p.self + p.quiet + p.bad, 0, 100)
	var grade := 6 if not won else (1 if tot >= 88 else 2 if tot >= 74 else 3 if tot >= 60 else 4 if tot >= 45 else 5)
	var rep := {"won": won, "why": why, "points": p, "total": tot, "grade": grade, "arrests": ar, "kills": kl + bad, "bad": bad, "enemies": n, "shots": shots, "time": _mission_t, "alarm": alarm_on, "goals": gl, "reported": _told.size(), "to_report": all, "mates": team.mates.size(), "lost": lost, "guns": gn, "guns_safe": gs}
	if snipe: snipe.brief(rep)
	if city: city.brief(rep)
	if war: war.brief(rep)
	if op: op.brief(rep)
	hud.visible = false if won else hud.visible
	await get_tree().create_timer(1.0 if won else 2.4).timeout
	ended.emit(rep)
