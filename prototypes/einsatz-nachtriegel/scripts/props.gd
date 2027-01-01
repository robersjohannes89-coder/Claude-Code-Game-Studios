# PROTOTYPE - NOT FOR PRODUCTION
class_name Props
extends Node3D
## Things in the rooms that change: lamps that can be shot out, weapons lying about, clouds of tear gas.

var g: Game
var lamp_on: Array = []      ## one bool per fitting
var guns: Array = []         ## {node, kind, pos, safe, t}
var clouds: Array = []       ## {pos, t, k, quads}
var shot_lamps := 0
var _broken: Array[int] = [] ## no switch brings these back
var _said_dark := false

func setup(gm: Game, m: Dictionary) -> void:
	g = gm; var l: Array = GameAssets.level.get("lamps", [])
	for i in l.size(): lamp_on.append(m.get("out", 0) is not String)
	if m.get("out", 0) is not String: for i in mini(int(m.get("out", 0)), l.size()): var k := randi() % l.size(); lamp_on[k] = false; _broken.append(k)
	GameAssets.light_lamps(lamp_on)

# ---------- lamps ----------
## does this shot go through a lamp?
func shoot_lamps(o: Vector3, d: Vector3, lim: float) -> void:
	var l: Array = GameAssets.level.get("lamps", []); var best := -1; var bt := lim + 0.1; var at := Vector3.ZERO
	for i in lamp_on.size():
		if not lamp_on[i]: continue
		var a := Vector3(l[i].a[0], l[i].a[1], l[i].a[2]); var b := Vector3(l[i].b[0], l[i].b[1], l[i].b[2]); var h = AABB(a, b - a).grow(0.05).intersects_segment(o, o + d * bt)
		if h != null and (h - o).length() < bt: best = i; bt = (h - o).length(); at = h
	if best >= 0: break_lamp(best, at)

func break_lamp(i: int, at: Vector3) -> void:
	var was := g.enemies.map(func(e): return GameAssets.lit(e.position)); lamp_on[i] = false; _broken.append(i); shot_lamps += 1; GameAssets.light_lamps(lamp_on)
	Sfx.at("glass", at, 5.0, randf_range(0.92, 1.08), g.muffled(at)); g.muzzle_flash(at); for k in 3: g._puff(at + Vector3(randf_range(-0.2, 0.2), -0.05, randf_range(-0.2, 0.2)), Color(1.0, 0.75, 0.4))
	g.relight(); g.noise(Vector3(at.x, 0, at.z), 7.0)
	for k in was.size(): if was[k] > 0.45 and GameAssets.lit(g.enemies[k].position) < 0.4: g.enemies[k].blackout()
	if not _said_dark and GameAssets.lit(g.player.position) < 0.4 and not g.team.alive().is_empty(): _said_dark = true; g.team.alive()[0].say("dark", 1, "Licht ist aus. Nachtsicht an.")

# ---------- weapons ----------
func add_gun(n: Node3D, kind: String, at: Vector3) -> void: guns.append({"node": n, "kind": kind, "pos": at, "safe": false, "t": g.time})
## a spare one that nobody holds yet
func lay(kind: String, at: Vector3) -> void:
	var n: Node3D = GameAssets.gun(kind); GameAssets.dress(n); add_child(n); var big := n.find_child("magbig", true, false) as Node3D; if big: big.visible = false
	n.position = at + Vector3(0, 0.03, 0); n.rotation = Vector3(0, randf() * TAU, PI * 0.5); GameAssets.set_probe(n, GameAssets.light_at(at + Vector3(0, 0.4, 0))); add_gun(n, kind, at); guns[-1].t = -9.0
## in the field nobody collects guns: they stay where they are, for the player to take
func loose() -> Array: return [] if g.war else guns.filter(func(q): return not q.safe)
func secure(q: Dictionary) -> void:
	q.safe = true; q.node.visible = false; Sfx.at("gun_safe", q.pos + Vector3(0, 0.6, 0), 0.0)
## the nearest one he could reach
func gun_for(e: Enemy, reach: float) -> Dictionary:
	var best := {}; var bd := reach
	for q in guns:
		if q.safe or q.has("own") or g.time - q.t < 0.8: continue # what the player laid down carries his fittings
		var d: float = q.pos.distance_to(e.position); if d >= bd: continue
		var w := g.find_path(e.position, q.pos); if w.is_empty() or w[-1].distance_to(q.pos) > 0.8: continue
		best = q; bd = d
	return best
func take(q: Dictionary) -> Node3D: guns.erase(q); return q.node

# ---------- tear gas ----------
static var _tex: Texture2D
## a white screen nobody sees through; it does no harm
func smoke(at: Vector3, r := 5.5, life := 34.0) -> void: gas(at); var c: Dictionary = clouds[-1]; c.harmless = true; c.R = r; c.life = life; c.pos.y = GameAssets.ground(at); var o := Vector3(at.x, 0, at.z); for q in c.quads: q[1] = c.pos + (q[1] - o) * Vector3(r / float(Game.T.gas.radius), 1.5, r / float(Game.T.gas.radius)); q[2] *= 1.8
func gas(at: Vector3) -> void:
	var c := {"pos": Vector3(at.x, 0, at.z), "t": 0.0, "k": 0.0, "quads": []}; clouds.append(c); Sfx.at("hiss", at + Vector3(0, 0.1, 0), 4.0); if _tex == null: _tex = load("res://assets/textures/gas_a.png")
	for i in 16:
		var a := i * 2.4 + randf() * 0.5; var r := sqrt((i + 0.5) / 16.0) * float(Game.T.gas.radius) * 0.86; var d := Vector3(cos(a), 0, sin(a)); var o: Vector3 = c.pos + Vector3(0, 0.9, 0); var h := g.ray(o, o + d * (r + 0.5), 1 | 8)
		if not h.is_empty(): r = maxf(0.0, (h.position - o).length() - 0.5)
		var q := MeshInstance3D.new(); var qm := QuadMesh.new(); qm.size = Vector2(1, 1); q.mesh = qm; q.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; var m := StandardMaterial3D.new(); m.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED; m.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA; m.billboard_mode = BaseMaterial3D.BILLBOARD_ENABLED; m.billboard_keep_scale = true; m.albedo_texture = _tex; m.distance_fade_mode = BaseMaterial3D.DISTANCE_FADE_PIXEL_ALPHA; m.distance_fade_min_distance = 0.1; m.distance_fade_max_distance = 1.1; m.albedo_color = Color(0, 0, 0, 0); q.material_override = m; add_child(q); q.position = c.pos
		c.quads.append([q, c.pos + d * r + Vector3(0, randf_range(0.5, 1.55), 0), randf_range(1.9, 2.9), randf() * TAU])
func radius(c: Dictionary) -> float: return minf(float(c.get("R", Game.T.gas.radius)), 0.7 + c.t * (1.0 if not c.has("R") else 2.6))
## 0 = clean air, 1 = in the thick of it
func density(p: Vector3) -> float:
	var best := 0.0
	for c in clouds:
		if c.has("harmless"): continue
		var r := radius(c); var d := Vector2(p.x - c.pos.x, p.z - c.pos.z).length(); if d > r: continue
		var v: float = c.k * smoothstep(r, r * 0.55, d); if v > best and g.clear(c.pos + Vector3(0, 1.3, 0), p): best = v
	return best
## metres of gas between two points
func fog(a: Vector3, b: Vector3) -> float:
	var s := 0.0
	for c in clouds:
		if c.k < 0.3: continue
		var r := radius(c) * 0.9; var A := Vector2(a.x - c.pos.x, a.z - c.pos.z); var B := Vector2(b.x - c.pos.x, b.z - c.pos.z); var q := Geometry2D.get_closest_point_to_segment(Vector2.ZERO, A, B); var h := r * r - q.length_squared()
		if h > 0.0: var u := (B - A).normalized(); var w := sqrt(h); s += maxf(0.0, minf(w, (B - q).dot(u)) + minf(w, (q - A).dot(u))) * c.k
	return s

func _physics_process(dt: float) -> void:
	if g == null or clouds.is_empty(): return
	for c in clouds:
		var life: float = c.get("life", Game.T.gas.time); c.t += dt; c.k = clampf(c.t / 1.6, 0.0, 1.0) * clampf((life - c.t) / 5.0, 0.0, 1.0); var e: float = clampf(radius(c) / float(c.get("R", Game.T.gas.radius)), 0.0, 1.0); var fresh: bool = Engine.get_physics_frames() % 12 == 0
		for q in c.quads:
			var n: MeshInstance3D = q[0]; q[3] += dt * 0.25; n.position = c.pos.lerp(q[1], e) + Vector3(sin(q[3]) * 0.16, 0.12 * sin(q[3] * 0.7), cos(q[3] * 0.8) * 0.16); n.scale = Vector3.ONE * q[2] * (0.35 + 0.75 * e)
			if fresh or c.t < 0.2: var l := (GameAssets.light_at(n.position) * 1.1 + Vector3.ONE * (0.012 + (0.05 if g.player.torch_on and not g.player.nv else 0.0) + (0.07 if g.player.nv else 0.0))).limit_length(1.4); (n.material_override as StandardMaterial3D).albedo_color = Color(l.x, l.y, l.z * 0.96).linear_to_srgb(); 
			(n.material_override as StandardMaterial3D).albedo_color.a = 0.5 * c.k
	for c in clouds.filter(func(x): return x.t >= float(x.get("life", Game.T.gas.time))): for q in c.quads: q[0].queue_free(); clouds.erase(c)
