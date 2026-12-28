# PROTOTYPE - NOT FOR PRODUCTION
class_name Sniper
extends Node
## A precision mission: get to a firing position unseen, recognise the right person, one shot, get out.

var g: Game
var spot := Vector3.ZERO
var spot_r := 4.0
var way_out := Vector3.ZERO
var car := Vector3.ZERO
var mark: Enemy
var reached := false
var killed := false
var seen := false            ## they knew before the target was down
var ever := false            ## they knew at any time
var chased := false          ## found on the way back
var out := false
var leaving := false
var depart := 480.0
var others := 0              ## anybody else who died
var rounds := 0              ## shots with the long rifle until the target was down
var guess := Vector3.ZERO    ## where they believe the shooter is
var _gone := -1.0
var _end := -1.0
var _hunt := 0.0
var _panic := false
var hit_range := 0.0         ## distance of the shot that brought the mark down
static var computer := true  ## ballistic computer in the scope, from the settings
static var _cards := {}
## [[metres, mil]]: the turret settings for this rifle, without wind
static func card(w: Dictionary) -> Array:
	var key := Vector2(Ballistic.speed(w), w.k)
	if not _cards.has(key): _cards[key] = [100, 200, 300, 400, 500].map(func(d): return [d, absf(snappedf(Ballistic.table(w, d).drop, 0.1))])
	return _cards[key]

# ---------- wind ----------
var force := Vector3.INF     ## dev: one wind everywhere
var _wdir := Vector3.RIGHT   ## across the line of fire, more or less
var _wbase := 3.0            ## m/s where he lies
var _wg := [8.0, 11.0, 0.0, 0.0] ## two periods and phases of the gusts
var _valley := [1.3, 0.0]    ## over the valley: factor, turn
var _there := 0.8            ## at the target
func _wind_setup(m: Dictionary) -> void:
	var r: Array = m.get("wind", [2, 5]); _wbase = randf_range(r[0], r[1])
	var line := Vector3(car.x - spot.x, 0, car.z - spot.z).normalized()
	_wdir = line.rotated(Vector3.UP, (PI * 0.5 + deg_to_rad(randf_range(-50.0, 50.0))) * (1.0 if randf() < 0.5 else -1.0))
	_wg = [randf_range(6.0, 9.0), randf_range(10.0, 14.0), randf() * TAU, randf() * TAU]
	_valley = [randf_range(1.2, 1.5), deg_to_rad(randf_range(-20.0, 20.0))]; _there = randf_range(0.6, 1.0)
## slow rise and fall: worth waiting for a lull
func gust() -> float:
	return 1.0 + 0.25 * clampf(sin(TAU * g.time / _wg[0] + _wg[2]) * 0.7 + sin(TAU * g.time / _wg[1] + _wg[3]) * 0.45, -1.0, 1.0)
func wind(p: Vector3) -> Vector3:
	if force != Vector3.INF: return force
	var mid := GameAssets.gap_z + GameAssets.gap * 0.5 if GameAssets.gap > 0.0 else (car.z + spot.z) * 0.5
	var k := 1.0; var turn := 0.0
	if p.z < mid:
		var u := smoothstep(car.z, mid, p.z); k = lerpf(_there, _valley[0], u); turn = lerpf(0.0, _valley[1], u)
	else:
		var u := smoothstep(mid, spot.z, p.z); k = lerpf(_valley[0], 1.0, u); turn = lerpf(_valley[1], 0.0, u)
	return _wdir.rotated(Vector3.UP, turn) * _wbase * gust() * k

# ---------- what the wind shows ----------
const SEGS := 10
var _flags: Array = []       ## {top, mesh, phase}
var _slant := 0.0
## a pole and a strip of orange cloth, to be read from the other side of the valley
func _flag(at: Vector3, h: float) -> void:
	var pole := MeshInstance3D.new(); var cy := CylinderMesh.new(); cy.top_radius = 0.035; cy.bottom_radius = 0.06; cy.height = h; cy.radial_segments = 5; cy.rings = 1; pole.mesh = cy; pole.position = at + Vector3(0, h * 0.5, 0)
	var top := at + Vector3(0, h, 0); var l := GameAssets.light_at(top); var lum := clampf(l.dot(Vector3(0.3, 0.6, 0.1)) * 1.5, 0.0, 0.5)
	var cloth := MeshInstance3D.new(); cloth.mesh = ImmediateMesh.new(); cloth.position = top
	for q in [[pole, Color(0.16, 0.17, 0.18) * (1.0 + lum * 3.0)], [cloth, Color(1.0, 0.40, 0.04) * ((0.85 if GameAssets.gold else 0.55) + lum)]]:
		var m := StandardMaterial3D.new(); m.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED; m.albedo_color = Color(q[1], 1.0); m.cull_mode = BaseMaterial3D.CULL_DISABLED; m.disable_fog = true
		var n: MeshInstance3D = q[0]; n.material_override = m; n.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; add_child(n)
	cloth.extra_cull_margin = 3.0; _flags.append({"top": top, "mesh": cloth.mesh, "phase": randf() * TAU})
## how far the cloth stands out from the pole (rad from straight down): about 11 degrees per m/s
static func lift(speed: float) -> float: return deg_to_rad(clampf(6.0 + speed * 11.0, 6.0, 87.0))
func _wave() -> void:
	for f in _flags:
		var w := wind(f.top); var v := w.length(); var a := lift(v); var h := Vector3(w.x, 0, w.z) / maxf(v, 0.01); var side := h.cross(Vector3.UP)
		var along := h * sin(a) + Vector3.DOWN * cos(a); var wide := Vector3.DOWN * sin(a) - h * cos(a); var im: ImmediateMesh = f.mesh; var at := Vector3.ZERO
		f.phase += 1.0 / 30.0 * (4.0 + v * 2.2)
		im.clear_surfaces(); im.surface_begin(Mesh.PRIMITIVE_TRIANGLE_STRIP)
		for i in SEGS + 1:
			var u := float(i) / SEGS; var flap := side * sin(f.phase - i * 0.95) * 0.11 * u * clampf(v / 3.0, 0.15, 1.6) + wide * sin(f.phase * 1.37 - i * 1.3) * 0.05 * u
			im.surface_add_vertex(at + flap); im.surface_add_vertex(at + flap + wide * (0.75 - 0.3 * u))
			at += along * 0.17
		im.surface_end()
## the rain leans with the wind where he is
func _rain_slant() -> void:
	if g._rain == null: return
	var w := wind(g.player.position); var pm := g._rain.process_material as ParticleProcessMaterial
	g._rain.transform_align = GPUParticles3D.TRANSFORM_ALIGN_Z_BILLBOARD_Y_TO_VELOCITY; (g._rain.draw_pass_1.surface_get_material(0) as StandardMaterial3D).billboard_mode = BaseMaterial3D.BILLBOARD_DISABLED
	pm.direction = Vector3(w.x, -11.0, w.z).normalized(); pm.gravity = Vector3(w.x * 0.4, -4.0, w.z * 0.4)

func setup(gm: Game, m: Dictionary) -> void:
	g = gm; spot = Game.on_ground(Vector3(m.spot[0], 0, m.spot[1])); spot_r = m.spot[2]; way_out = Game.on_ground(Vector3(m.start[0], 0, m.start[1])); car = Game.on_ground(Vector3(m.car[0], 0, m.car[1])); depart = m.depart
	for e in g.enemies: if e.info.has("mark"): mark = e
	_wind_setup(m)
	for q in m.get("flags", []): _flag(Vector3(q[0], GameAssets.land(Vector3(q[0], 0, q[1])), q[1]), q[2])

static func flat(a: Vector3, b: Vector3) -> float: return Vector2(a.x - b.x, a.z - b.z).length()

# ---------- being seen ----------
## 0 = part of the landscape, 1 = in plain view; light, stance and grass
func exposure() -> float:
	var p := g.player; var S: Dictionary = Game.T.sniper; var l := GameAssets.light_at(p.position + Vector3(0, 0.7, 0)); var lum := clampf(l.dot(Vector3(0.3, 0.6, 0.1)) * (0.6 if GameAssets.gold else 1.3), 0.24, 1.0)
	if p.torch_on: lum = 1.3
	var k := "prone" if p.prone else ("crouch" if p.crouched else "stand"); var x: float = lum * float(S[k]) * (1.0 if p.moving() else 0.75) * (1.5 if p.sprinting else 1.0)
	if GameAssets.in_grass(p.position): x *= float(S["grass_" + k])
	return x

func sight(e: Enemy, dist: float, ang: float) -> float:
	var p := g.player; var x := exposure()
	if e.lamp and e.lamp.visible and ang < 17.0 and dist < 20.0: x *= 1.0 + 1.6 * (1.0 - dist / 20.0)
	if dist < 2.5: x = maxf(x * 3.0, 0.35)
	var r: float = x * clampf(1.6 - dist / 24.0, 0.0, 1.5) * (1.0 if ang < 30.0 else 0.5) * (0.6 if e.info.has("civ") or e.vip else 1.0) * float(Game.T.detect_rate) * [0.75, 1.0, 1.35][Game.foes]
	return r if r > 0.12 or p.torch_on else 0.0

# ---------- events ----------
var silent := true          ## his last shot could not be heard down there
func fired(quiet: bool) -> void:
	silent = quiet
	if not killed: rounds += 1
	guess = g.player.position

## a round that hits the ground beside somebody is noticed: the first makes them wary, the second tells them
var near := 0
func missed(at: Vector3, pts := PackedVector3Array()) -> void:
	var cracked := func(e: Enemy) -> bool: # a bullet faster than sound cracks past his ear
		for i in range(1, pts.size()):
			if absf(pts[i].z - e.position.z) < 12.0 and Geometry3D.get_closest_point_to_segment(e.head_pos(), pts[i - 1], pts[i]).distance_to(e.head_pos()) < 2.5: return true
		return false
	var by := g.enemies.filter(func(e): return e.active() and (e.position.distance_to(at) < 6.0 or cracked.call(e)))
	if by.is_empty(): return
	near += 1
	for e in by:
		e.hear(at, 14.0, false)
		if near > 1 and e.cry <= 0.0 and not g.alarm_on: e.cry = 0.8

func on_down(e: Enemy) -> void:
	if e.info.has("civ"): g.hq("sn_civ"); g.finish(false, "Du hast einen Unbeteiligten getroffen."); return
	if e == mark:
		killed = true; _gone = -1.0; Sfx.ui("v/rep_mark", -3.0); g.voice_t = 4.0; g.sub("Zentrale, Zielperson ausgeschaltet."); guess = g.player.position
		get_tree().create_timer(2.7).timeout.connect(func(): if not g.over: g.hq("sn_kill"))
	else:
		others += 1
		if not g.alarm_on: Sfx.ui("v/rep_dead0", -4.0); g.voice_t = 3.0; g.sub("Zentrale, eine Wache ausgeschaltet.")
	# a silent hit: only who looks that way notices, goes to see, and calls out once he has found the body
	for o in g.enemies:
		var v := e.position - o.position
		if o != e and o.active() and v.length() < 16.0 and (not silent or o.fwd().angle_to(Vector3(v.x, 0, v.z)) < 0.9) and g.clear(o.eye(), e.position + Vector3(0, 0.7, 0)): o.hear(e.position, 17.0 if silent else 30.0, not silent)

func on_alarm() -> void:
	ever = true; _hunt = 1.0
	if guess == Vector3.ZERO: guess = g.player.position
	if not killed and not seen:
		seen = true; g.hq("sn_seen"); leaving = true
		if mark.active(): mark.go(car, 3.3)
	if not _panic:
		_panic = true
		for e in g.enemies: if e.info.has("civ") and e.active(): e.go(g.free_pos(e.position + Vector3(randf_range(-4, 4), 0, -3)), 3.0)

## men with lamps comb the ground around the place they suspect, never knowing it exactly
func _search() -> void:
	var l := g.enemies.filter(func(e): return not Game.across(e.position, guess) and e.st in [Enemy.S.IDLE, Enemy.S.SUSPECT] and not e.sees and not e.vip and not e.info.has("civ") and e.stun <= 0.0 and e.errand == Vector3.INF)
	l.sort_custom(func(a, b): return a.position.distance_to(guess) < b.position.distance_to(guess))
	for i in mini(3, l.size()):
		var e: Enemy = l[i]; var a := randf() * TAU; var at := g.free_pos(guess + Vector3(cos(a), 0, sin(a)) * randf_range(5.0, 15.0))
		e.st = Enemy.S.SUSPECT; e.last_seen = at; e.meter = maxf(e.meter, 0.36); e._heard_t = 14.0; e.dug = false; e.react = 0.0; e.wait_t = 0.0; e.goal = at; e._route_to(at)

func tick(dt: float) -> void:
	var p := g.player
	if Engine.get_physics_frames() % 2 == 0: _wave()
	_slant -= dt
	if _slant <= 0.0: _slant = 0.4; _rain_slant()
	for e in g.enemies: if e.sees and e.st == Enemy.S.FIGHT: guess = p.position; chased = true
	if not reached and flat(p.position, spot) < spot_r:
		reached = true
		if not killed: Sfx.ui("v/rep_pos", -3.0); g.voice_t = 3.0; g.sub("Zentrale, Stellung erreicht."); get_tree().create_timer(2.2).timeout.connect(func(): if not g.over and not killed: g.hq("sn_pos"))
	if not killed and mark.active():
		if not leaving:
			depart -= dt
			if depart <= 0.0: leaving = true; g.hq("sn_car"); mark.go(car, 1.3)
		elif mark.arrived:
			if _gone < 0.0: _gone = 5.0
			_gone -= dt
			if _gone <= 0.0: g.hq("gone"); g.finish(false, "Die Zielperson ist entkommen."); return
	elif not killed and mark.done(): killed = true
	if g.alarm_on: _hunt -= dt; if _hunt <= 0.0: _hunt = 12.0; _search()
	if killed and _end < 0.0 and flat(p.position, way_out) < 5.0: out = true; _end = 2.6; g.hq("sn_done")
	if _end > 0.0: _end -= dt; if _end <= 0.0: g.finish(true, "")

# ---------- read-outs ----------
func aim_point() -> Array:
	if killed: return [way_out, "Abholung"]
	if not reached: return [spot, "Stellung"]
	return []
func goal_list() -> Array:
	var p := g.player.position
	return [["Stellung erreichen", "" if reached else "%d m" % flat(p, spot), reached, killed and not reached], ["Ziel ausschalten", "", killed, false], ["Zurückziehen", "%d m" % flat(p, way_out) if killed and not out else "", out, false]]

func score(p: Dictionary) -> void:
	p.arrests = 0; p.team = 0; p.report = 0; p.bad = 0; p.quiet = 0 if seen else (15 if chased else 25)
	p.shot = clampi(25 - 10 * (rounds - 1), 0, 25) if killed else 0; p.only = 0 if ever and others > 0 else 10
func brief(r: Dictionary) -> void: r.merge({"sniper": true, "rounds": rounds, "others": others, "seen": seen, "chased": chased, "reached": reached, "range": hit_range})
