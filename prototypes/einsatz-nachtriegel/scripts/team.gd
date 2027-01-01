# PROTOTYPE - NOT FOR PRODUCTION
class_name Team
extends Node
## Leads the colleagues: follow in file, stack at doors, take the corners of a room, clear a room on order.

var mates: Array[Mate] = []
var order := "follow"        ## follow, hold, rear
var phase := ""              ## stack, open, enter (a room) / watch (an opened door) / flank, ready (another way in)
var posted := false          ## standing in the corners of the officer's room
var say_t := 0.0
var _crumbs: PackedVector3Array = []
var _spots := {}             ## place per mate
var _hold := {}
var _door: Door = null
var _room := ""
var _t := 0.0
var _still := 0.0
var _shout_t := 0.0
var _quiet := 0.0
var _last_room := ""
var _entry: Door = null
var _known := {}
var _tased := {}

func setup(n: int, at: Vector3, yaw: float) -> void:
	var b := Basis(Vector3.UP, yaw)
	for i in n:
		var m := Mate.new(); Game.me.add_child(m); mates.append(m)
		m.init_mate(i, _beside(at, b * Vector3([-0.9, 0.9, 0.0][i], 0, [0.9, 1.1, 2.0][i])), yaw); m.set_light(GameAssets.light_at(m.position + Vector3.UP) * 1.15)
	_last_room = Game.me.room_at(at); _crumbs = [at + b * Vector3(0, 0, 3.0), at + b * Vector3(0, 0, 1.5), at]

## a free place next to the officer, always in the same room
func _beside(at: Vector3, off: Vector3, ok := func(_p): return true) -> Vector3:
	var g := Game.me; var r := g.room_at(at)
	for k in [1.0, 0.8, 1.25, 0.6]: for a in [0, 25, -25, 50, -50, 80, -80, 115, -115, 150, 180]:
		var p := g.free_pos(at + (off * k).rotated(Vector3.UP, deg_to_rad(a))); var d := p.distance_to(at)
		if g.room_at(p) == r and d > 0.6 and d < 2.8 and ok.call(p) and mates.all(func(m): return m.position == Vector3.ZERO or m.position.distance_to(p) > 0.6) and g.find_path(at, p).size() > 0: return p
	return g.free_pos(at + off)

func alive() -> Array: return mates.filter(func(m): return m.alive())

func _physics_process(dt: float) -> void:
	var g := Game.me
	if g == null or g.over or mates.is_empty(): return
	say_t -= dt; _shout_t -= dt; supp_t -= dt; var p := g.player; hot = maxf(hot - dt, 0.5 if p.ads else 0.0)
	if target and (target.done() or target.st == Enemy.S.GIVEUP): target = null
	if _crumbs[-1].distance_to(p.position) > 0.4: _crumbs.append(p.position); if _crumbs.size() > 40: _crumbs.remove_at(0)
	var r := g.room_at(p.position)
	if r != _last_room: _entry = g.door_near(p.position, 1.4); _last_room = r; _still = 0.0; posted = false
	_still = _still + dt if not p.moving() else 0.0
	for i in mates.size():
		if (Engine.get_physics_frames() + i * 2) % 6 == 0 and mates[i].visible: mates[i].set_light(GameAssets.light_at(mates[i].position + Vector3(0, 0.9, 0)) * 1.15)
	if phase != "": _clearing(dt)
	elif g.waiting(): pass # they stay where they came in until he sets off
	elif order != "hold" and Engine.get_physics_frames() % 6 == 0: _follow(r)

# ---------- orders ----------
const MENU := [["kill", "Ziel ausschalten"], ["follow", "Folgen"], ["hold", "Warten"], ["flank", "Flankieren"], ["rear", "Rücken decken"], ["bang", "Tür: Blendgranate"], ["side", "Tür: seitlich öffnen"], ["clear", "Raum sichern"], ["less", "Auf Taser umstellen"], ["quiet", "Leise bleiben"]]
## the same menu, other words: in the field nobody needs a taser
const FIELD := [["kill", "Ziel ausschalten"], ["follow", "Folgen"], ["hold", "Warten"], ["supp", "Sperrfeuer legen"], ["medic", "Sanitäter rufen"], ["flank", "Flankieren"], ["rear", "Rücken decken"], ["clear", "Raum sichern"], ["bang", "Tür: Blendgranate"], ["quiet", "Leise bleiben"]]
func menu() -> Array: return FIELD if Game.me.war else MENU
var supp_t := 0.0            ## how long they still fire on the place he pointed at
var supp_at := Vector3.ZERO
func _keep_down() -> void:
	var g := Game.me; var p := g.player; var e := _aimed(); var o := p.cam.global_position; var h := g.ray(o, o + p.aim_dir() * 160.0, 1 | 2 | Game.GND)
	if e: supp_at = e.position
	elif h.is_empty() or o.distance_to(h.position) < 6.0: g.sub("Schau auf die Stellung, die unter Feuer liegen soll."); return
	else: supp_at = h.position - Vector3(0, 0.9, 0)
	supp_t = 14.0; Sfx.ui("v/cop_supp", -3.0); g.sub("Sperrfeuer auf die Stellung!"); for m in g.friends(): if m.alive(): m._look_s = randf() * 0.5; m._duck = 0.0
func label(i: int) -> String:
	var q: Array = menu()[i]; if Game.me.war and q[0] != "quiet": return q[1]
	return "Auf Schusswaffe umstellen" if q[0] == "less" and less else ("Nicht mehr leise" if q[0] == "quiet" and quiet else q[1])
var quiet := false           ## silencers on, slow steps, no calls as long as nobody knows about us
func hush() -> bool: return quiet and not Game.me.alarm_on
var less := false            ## taser first, the gun only when that is not enough

## where the officer shoots nobody of ours walks
static var clear_lane := true
var hot := 0.0               ## he aims or has just fired
func lane(q: Vector3) -> bool:
	var p := Game.me.player; var f := p.aim_dir(); f.y = 0.0; f = f.normalized(); var r := Vector3(q.x - p.position.x, 0, q.z - p.position.z); var al := r.dot(f)
	return al > 0.25 and al < 14.0 and (r - f * al).length() < 0.6 + 0.015 * al and Game.me.clear(p.head(), q + Vector3(0, 1.4, 0))

var target: Enemy = null     ## the man they were told to shoot
## whoever the officer looks at, else the nearest one in his view
func _aimed() -> Enemy:
	var g := Game.me; var p := g.player; var best: Enemy = null; var bs := 0.75
	for e in g.enemies:
		if e.done() or e.st == Enemy.S.GIVEUP or e.info.has("civ"): continue
		var v := e.bone("chest") - p.head(); var d := v.length(); if d > 45.0: continue
		var s := p.aim_dir().angle_to(v) + d * 0.002
		if s < bs and (g.clear(p.head(), e.eye()) or g.clear(p.head(), e.bone("chest")) or alive().any(func(m): return m.thr == e)): bs = s; best = e
	return best
func _kill(l: Array) -> void:
	var e := _aimed()
	if e == null: l[0].say("notgt", 1, "Ich habe kein Ziel."); return
	if e.vip: l[0].say("alive", 1, "Den brauchen wir lebend."); return
	target = e; phase = "kill"; _t = 0.0; _quiet = 0.0; _no_line = false; posted = false; _spots = {}; _lines(l); l[0].say("take", 2, ["Verstanden. Den nehme ich.", "Ziel erfasst."][randi() % 2])
## whoever cannot shoot the target from where he is steps to where he can, beside the officer and not in front of him
var _no_line := false        ## already told him that nobody can
func _lines(l: Array) -> void:
	var g := Game.me; var at := g.player.position; var taken := []; var old := _spots; _spots = {}
	for m in l:
		m.face = atan2(-(target.position.x - m.position.x), -(target.position.z - m.position.z))
		var free := func(q: Vector3) -> bool: # he sees him from there, and nobody of ours and no hostage is in the way
			var a := _v(q); var b := _v(target.position); if not ([at] + alive().filter(func(o): return o != m).map(func(o): return o.position)).all(func(o): return _v(o).distance_to(Geometry2D.get_closest_point_to_segment(_v(o), a, b)) > 0.55): return false
			var h := q + Vector3(0, 1.6, 0); var c: Vector3 = m.aim_point(target, h); return g.clear(h, c) and m._safe(h, c, 0.0 if q == m.position else 0.25)
		var was: Vector3 = old.get(m, m.position); _spots[m] = m.position
		if free.call(m.position): taken.append(m.position); continue
		if free.call(was): _spots[m] = was; taken.append(was); continue # no dithering between places
		var bs := 99.0
		for r in [0.9, 1.5, 2.2, 3.0, 4.0, 5.0]: for k in 16:
			var q := at + Vector3(r, 0, 0).rotated(Vector3.UP, TAU * k / 16.0)
			var v: float = m.position.distance_to(q); if v >= bs or not g.walkable(q) or lane(q) or taken.any(func(o): return o.distance_to(q) < 0.7) or not free.call(q) or not _reach(m, q, 3.0): continue
			bs = v; _spots[m] = q
		taken.append(_spots[m])

## one entry of the menu
func command(k: String) -> void:
	if k == "supp": _keep_down(); return
	if k == "medic": Game.me.war.men.call_medic(); return
	var l := alive(); if l.is_empty(): return
	var g := Game.me; var a: Mate = l[0]
	match k:
		"quiet": quiet = not quiet; if quiet: for m in l: m.silence()
		"less": less = not less; for m in l: m.hold_taser(less)
		"follow", "rear", "hold":
			phase = ""; target = null; posted = false; _spots = {}; order = k
			if k == "hold": _hold = {}; for m in l: _hold[m] = m.position; m.face = m.rotation.y
		"flank": _flank(l); return
		"kill": _kill(l); return
		_:
			if phase == "ready" and k == "clear": _t = 99.0; a.say("ok", 2, "Verstanden."); return
			if g.team_door == null: g.sub("Schau eine Tür an oder stell dich davor."); return
			clear_room(g.team_door, k); return
	match k:
		"quiet": a.say("quiet", 1, "Verstanden, wir bleiben leise.") if quiet else a.say("loud", 1, "Alles klar, normal weiter.")
		"less": a.say("tase", 1, "Taser bereit.") if less else a.say("guns", 1, "Schusswaffe bereit.")
		"hold": a.say("hold", 1, "Ich halte die Position.")
		"rear": a.say("rear", 1, "Ich decke deinen Rücken.")
		_: a.say("ok", 2, "Verstanden.")

## go and clear the room behind this door. how: clear = quietly, bang = flashbang first, side = only open it, standing beside it
func clear_room(d: Door, how := "clear") -> void:
	var l := alive(); if l.is_empty() or d == null: return
	if d.barred() and not d.is_open(): Game.me.sub("Die Tür ist verriegelt."); return
	var g := Game.me; var from := g.room_at(g.player.position)
	if from != d.a and from != d.b: from = g.room_at(l[0].position)
	_door = d; _how = how; _room = d.other(from) if from in [d.a, d.b] else d.b; phase = "stack"; _t = 0.0; _quiet = 0.0; posted = false; if order != "follow": order = "follow"
	var s := signf((g.player.position - d.mid).dot(d.normal)); if from == d.a or from == d.b: s = _side_of(d, from)
	_stack(d, s, l); l[0].say("ok", 2, "Verstanden.")
var _how := "clear"

## another way in than the officer's: wait there until he begins. Without one: to the side of the man they face
func _flank(l: Array) -> void:
	var g := Game.me; var p := g.player; var here := g.room_at(p.position); var foe: Enemy = null; var bd := 16.0
	for e in g.enemies:
		var d := e.position.distance_to(p.position)
		if e.active() and d < bd and (_known.has(e) or e.st == Enemy.S.FIGHT and g.alarm_on or g.clear(p.head(), e.eye())): bd = d; foe = e
	var room := ""; if foe: room = g.room_at(foe.position)
	elif g.team_door and here in [g.team_door.a, g.team_door.b]: room = g.team_door.other(here)
	if room == "": g.sub("Kein Ziel. Schau einen Gegner oder eine Tür an."); return
	var at := foe.position if foe else g.free_pos(_mid(room)); var mine := g.find_path(p.position, at); var bl := 45.0; var best: Door = null; var bs := 1.0
	if room != here and room != "aussen":
		for d in g.doors:
			if not room in [d.a, d.b] or d == g.team_door: continue
			var used := false
			for i in range(1, mine.size()): if Geometry2D.segment_intersects_segment(_v(mine[i - 1]), _v(mine[i]), _v(d.mid - Vector3(d.normal.z, 0, d.normal.x) * 0.6), _v(d.mid + Vector3(d.normal.z, 0, d.normal.x) * 0.6)) != null: used = true
			if used: continue
			var s := _side_of(d, d.other(room)); var o: Vector3 = d.mid + d.normal * s * 0.7; var w := g.find_path(l[0].position, o); if w.is_empty() or w[-1].distance_to(o) > 0.7: continue
			var n := 0.0; var bad := false
			for i in range(1, w.size()): n += w[i].distance_to(w[i - 1]); bad = bad or g.room_at((w[i] + w[i - 1]) * 0.5) == room
			if not bad and n < bl: bl = n; best = d; bs = s
	if best:
		_door = best; _room = room; _how = "clear"; phase = "flank"; _t = 0.0; _quiet = 0.0; posted = false; order = "follow"; _stack(best, bs, l, true); l[0].say("flank", 1, "Wir gehen außen rum."); return
	if foe == null or room != here and not g.clear(p.head(), foe.eye()): l[0].say("noway", 1, "Es gibt keinen zweiten Weg."); return
	var f := _v(p.position - foe.position).angle(); var taken := []; var got := {}
	for m in l:
		var b := Vector3.INF; var bv := 99.0
		for r in [3.0, 4.0, 5.0, 6.0]:
			for a in [0.9, 1.2, 1.5, 1.9, -0.9, -1.2, -1.5, -1.9]:
				var q: Vector3 = foe.position + Vector3(cos(f + a), 0, sin(f + a)) * r
				if not g.walkable(q) or taken.any(func(o): return o.distance_to(q) < 1.6) or not g.clear(q + Vector3.UP * 1.5, foe.eye()) or not _reach(m, q, 4.0): continue
				var v: float = m.position.distance_to(q) + absf(absf(a) - 1.4) * 2.0; if v < bv: bv = v; b = q
		if b != Vector3.INF: taken.append(b); got[m] = b; m.face = atan2(-(foe.position.x - b.x), -(foe.position.z - b.z))
	if got.is_empty(): l[0].say("noway", 1, "Es gibt keinen zweiten Weg."); return
	phase = ""; order = "hold"; _hold = {}
	for m in l: _hold[m] = got.get(m, m.position)
	l[0].say("flank2", 1, "Ich gehe zur Seite.")

func _v(p: Vector3) -> Vector2: return Vector2(p.x, p.z)
func _mid(room: String) -> Vector3: var r: Array = GameAssets.level.rooms[room].rect; return Vector3((r[0] + r[2]) * 0.5, 0, (r[1] + r[3]) * 0.5)

func _side_of(d: Door, room: String) -> float: return 1.0 if Game.me.room_at(d.mid + d.normal * 0.5) == room else -1.0

func _stack(d: Door, s: float, l: Array, far := false) -> void:
	var g := Game.me; var al := Vector3(-d.normal.z, 0, d.normal.x); var taken := [g.player.position]; _spots = {}
	for m in l:
		var best := Vector3.INF; var bs := 99.0
		for k in [0.85, -0.85, 1.5, -1.5, 2.15, -2.15]:
			var q: Vector3 = d.mid + d.normal * s * 0.5 + al * k
			if not g.walkable(q) or taken.any(func(o): return o.distance_to(q) < 0.6): continue
			if not far and not _reach(m, q, 2.5): continue
			var v: float = absf(k) * 1.2 + m.position.distance_to(q) * 0.4; if v < bs: bs = v; best = q
		if best == Vector3.INF: best = g.free_pos(d.mid + d.normal * s * (1.2 + 0.7 * taken.size()))
		taken.append(best); _spots[m] = best; m.face = atan2(-(d.mid.x - best.x) * 1.0 + d.normal.x * s, -(d.mid.z - best.z) + d.normal.z * s)

## no detours: a place that needs a long way round is none
func _reach(m: Mate, q: Vector3, extra: float) -> bool:
	var l := 0.0; var w := Game.me.find_path(m.position, q); if w.is_empty(): return false
	for i in range(1, w.size()): l += w[i].distance_to(w[i - 1])
	return w[-1].distance_to(q) < 0.4 and l < m.position.distance_to(q) * 1.6 + extra

## corners on the near side first: nobody runs through the middle of a room
func _corners(room: String, d: Door, l: Array) -> void:
	var g := Game.me; var r: Array = GameAssets.level.rooms[room].rect; var s := _side_of(d, room); var al := Vector3(-d.normal.z, 0, d.normal.x); var mid := Vector3((r[0] + r[2]) * 0.5, 0, (r[1] + r[3]) * 0.5)
	_spots = {}; var taken := []
	for i in l.size():
		var m: Mate = l[i]; var side := 1.0 if (m.position - d.mid).dot(al) < 0.0 else -1.0 # crosses to the other side, so both corners get covered
		if i == 1 and l.size() > 1 and _spots.size() == 1: side = -signf((_spots.values()[0] - d.mid).dot(al)); if side == 0.0: side = 1.0
		var best := Vector3.INF; var bs := 99.0
		for a in [3.0, 2.4, 1.8, 1.3]:
			for b in [0.7, 1.1, 1.7]:
				var q: Vector3 = d.mid + d.normal * s * (b if i < 2 else b + 1.0) + al * (side * a if i < 2 else (a - 2.0) * 0.6)
				if q.x < r[0] + 0.45 or q.x > r[2] - 0.45 or q.z < r[1] + 0.45 or q.z > r[3] - 0.45 or not g.walkable(q) or g.room_at(q) != room: continue
				if taken.any(func(o): return o.distance_to(q) < 1.0) or g.player.position.distance_to(q) < 0.9 or not g.clear(d.mid + d.normal * s * 0.4 + Vector3.UP * 1.5, q + Vector3.UP * 1.5): continue
				if not _reach(m, q, 3.0): continue
				var v: float = -a + b + (3.0 if lane(q) else 0.0); if v < bs: bs = v; best = q
		if best == Vector3.INF: best = g.free_pos(d.mid + d.normal * s * (1.0 + 0.8 * i))
		taken.append(best); _spots[m] = best; m.face = atan2(-(mid.x - best.x), -(mid.z - best.z))

func _open_up() -> void:
	phase = "open"; _t = 0.0; var g := Game.me
	if _door.barred() and not _door.is_open(): phase = ""; return
	if not _door.is_open(): _door.set_open(true); g.noise(_door.mid, 1.2 if quiet else 2.6)
	if _how == "bang": var s := _side_of(_door, _room); g.get_tree().create_timer(0.7).timeout.connect(func(): if not g.over and phase == "open": g.throw_bang(_door.mid - _door.normal * s * 0.25 + Vector3(0, 1.3, 0), _door.normal * s * 5.0 + Vector3(0, 0.6, 0)))

## a step back from the frame: each sees the far corner, nobody stands in the opening
func _angles(l: Array) -> void:
	var g := Game.me; var s := -_side_of(_door, _room); var al := Vector3(-_door.normal.z, 0, _door.normal.x); var n := 0
	for m in l:
		var k := signf((m.position - _door.mid).dot(al)); if n == 1 and l.size() > 1: k = -signf((_spots[l[0]] - _door.mid).dot(al))
		if k == 0.0: k = 1.0
		n += 1; if n > 2: m.face = _door_yaw(m.position) + PI; continue
		for q: Array in [[1.0, 1.05], [1.0, 0.95], [0.7, 0.95], [0.6, 0.85]]:
			var o: Vector3 = _door.mid + _door.normal * s * q[0] + al * k * q[1]; if g.walkable(o) and g.player.position.distance_to(o) > 0.7 and _reach(m, o, 2.5): _spots[m] = o; break
		m.face = _door_yaw(_spots[m])
func _door_yaw(p: Vector3) -> float: return atan2(-(_door.mid.x - p.x), -(_door.mid.z - p.z))

func _clearing(dt: float) -> void:
	_t += dt; var g := Game.me; var l := alive()
	if l.is_empty(): phase = ""; return
	match phase:
		"kill":
			if target == null or _t > 25.0: target = null; phase = ""; return
			_quiet += dt; if _quiet > 0.6: _quiet = 0.0; _lines(l)
			if not _no_line and _t > 4.0 and l.all(func(m): return (_t > 8.0 or m.position.distance_to(_spots.get(m, m.position)) < 0.5) and not (m.thr == target and m._safe(m.head(), m.aim_point(target, m.head())))): _no_line = true; g.sub(l[0].call_name + ": Keine freie Schussbahn.")
		"stack":
			if l.all(func(m): return not _spots.has(m) or m.position.distance_to(_spots[m]) < 0.6) and _t > 0.8 or _t > 4.5: _open_up()
		"open":
			if _t > (2.4 if _how == "bang" else 0.75):
				if _how == "side": phase = "watch"; _t = 0.0; _angles(l); l[0].say("open", 1, "Tür ist offen.")
				else: phase = "enter"; _t = 0.0; _corners(_room, _door, l); if not hush() or _how == "bang": l[0].say("go", 1, "Wir gehen rein!" if g.alarm_on or _how == "bang" else "")
		"watch": # beside the frame, looking in at an angle; they go in with the officer
			if g.room_at(g.player.position) == _room: phase = "enter"; _t = 0.0; _quiet = 0.0; _corners(_room, _door, l)
		"flank":
			if l.all(func(m): return m.position.distance_to(_spots.get(m, m.position)) < 0.7): phase = "ready"; _t = 0.0; l[0].say("set", 1, "Sind in Position.")
			elif _t > 40.0: phase = ""; order = "follow"
		"ready": # the officer starts it: by going in, by a shot, or by order
			if _t > 90.0 or g.room_at(g.player.position) == _room or g.enemies.any(func(e): return e.st in [Enemy.S.FIGHT, Enemy.S.HOLD] and g.room_at(e.position) == _room): _open_up()
		"enter":
			var busy := l.any(func(m): return m.job != null or m.thr != null and m.thr.st != Enemy.S.GIVEUP) or g.enemies.any(func(e): return e.st == Enemy.S.GIVEUP and g.room_at(e.position) == _room)
			_quiet = 0.0 if busy else _quiet + dt
			if _quiet > 1.8 and l.all(func(m): return m.position.distance_to(_spots.get(m, m.position)) < 0.8) or _quiet > 5.0 or _t > 45.0:
				phase = ""; order = "follow"; l[-1].say("clear", 2, "Raum gesichert.")

# ---------- following ----------
func _follow(r: String) -> void:
	var g := Game.me; var p := g.player; var l := alive(); posted = false
	if l.is_empty(): return
	if g.war and r == "aussen": _advance_line(l); return
	if order == "rear": # behind him, looking the way he came
		_spots = {}
		for i in l.size(): _spots[l[i]] = _behind(1.4 + 0.9 * i); l[i].face = p.yaw + PI + [0.0, 0.7, -0.7][i]
		return
	# the officer stands at a closed door: line up beside it
	var d: Door = null; for q in g.doors: if not q.is_open() and q.amount < 0.1 and Vector2(q.mid.x - p.position.x, q.mid.z - p.position.z).length() < 1.9 and (r == q.a or r == q.b): d = q
	if d and _still > 0.25: posted = true; _stack(d, _side_of(d, r), l); return
	# he has stopped inside a room: take the corners
	if r != "aussen" and _entry and r in [_entry.a, _entry.b] and _still > 1.0:
		var q: Array = GameAssets.level.rooms[r].rect
		if minf(q[2] - q[0], q[3] - q[1]) > 2.9: 
			posted = true
			if _spots.is_empty() or _still < 1.2: _corners(r, _entry, l)
			return
	_spots = {}
	for i in l.size(): # in file behind him, on ground he has already walked
		_spots[l[i]] = _behind(1.35 + 1.05 * i); var turn: float = [0.45, -0.6, PI][i] if i < l.size() - 1 or l.size() == 1 else PI # the last one watches the rear
		l[i].face = p.yaw + turn

## in the open they spread out beside and behind him; once he halts in a fight each looks for cover of his own
var _cov_t := 0.0
var _incov := false
func _advance_line(l: Array) -> void:
	var g := Game.me; var p := g.player; var hot_ := g.alarm_on and g.war.known_t < 14.0; _cov_t -= 0.1
	if hot_ and _still > 0.7:
		posted = true; if _cov_t > 0.0 and _incov: return
		_cov_t = 4.0; _incov = true; var th := Vector3.INF; var bd := 1e9
		for e in g.enemies: if e.st == Enemy.S.FIGHT and not e.asleep: var d := e.position.distance_to(p.position); if d < bd: bd = d; th = e.eye()
		if th == Vector3.INF: return
		for m in l:
			if _spots.has(m) and m.position.distance_to(_spots[m]) < 0.6 and m.position.distance_to(p.position) < 15.0 and not g.clear(th, m.position + Vector3(0, 0.6, 0)): continue
			var c := g.cover_for(m, th, 9.0); if not c.is_empty() and c.at.distance_to(p.position) < 16.0 and l.all(func(o): return o == m or _spots.get(o, Vector3.INF).distance_to(c.at) > 1.2): _spots[m] = c.at
		return
	if _incov and _still > 0.3 and hot_: return
	_incov = false; _cov_t = 0.0; var b := Basis(Vector3.UP, p.yaw)
	for i in l.size():
		var q: Vector3 = p.position + b * ([Vector3(-3.4, 0, 2.2), Vector3(3.4, 0, 2.6), Vector3(0.8, 0, 5.0)][l[i].idx] * (1.0 if not p.crouched else 0.75)); var f := g.free_pos(q)
		_spots[l[i]] = f if f.distance_to(q) < 1.5 and absf(f.y - p.position.y) < 1.8 and not Game.steep(f) else _behind(1.6 + 1.2 * i); l[i].face = p.yaw + [0.5, -0.6, 0.0][l[i].idx]

func _behind(want: float) -> Vector3:
	var last := Game.me.player.position
	for k in range(_crumbs.size() - 1, -1, -1):
		want -= _crumbs[k].distance_to(last); last = _crumbs[k]
		if want <= 0.0: return _crumbs[k]
	return _crumbs[0]

func place(m: Mate) -> Vector3:
	if phase == "" and order == "hold": return _hold.get(m, m.position)
	return _spots.get(m, m.position)

func pace_for(m: Mate, d: float) -> float:
	if phase == "enter": return 2.9
	if phase != "": return 2.6
	var p := Game.me.player; var v := Vector2(p.velocity.x, p.velocity.z).length()
	if order == "hold": return 2.4
	return clampf(maxf(v * 1.06, 2.0) + (d - 1.0) * 0.9, 1.6 if p.crouched else 2.2, 2.6 if p.crouched and d < 3.0 else 5.4)

# ---------- talk ----------
func spotted(m: Mate, e: Enemy) -> void:
	if _known.has(e) or e.st in [Enemy.S.GIVEUP, Enemy.S.CUFFED, Enemy.S.DEAD]: return
	_known[e] = true
	if Game.me.war:
		if m is Ally and m.position.distance_to(Game.me.player.position) > 30.0: return
		if e.info.get("role", "") in ["mg", "scharf"]: var s: bool = e.info.role == "scharf"; m.say("sniper0" if s else "mgun", 1, "Scharfschütze!" if s else "MG voraus!", 2.0)
		elif e.st == Enemy.S.FIGHT and randf() < 0.3: m.say("contact", 1, "Kontakt!", 2.0)
		return
	if e.st in [Enemy.S.IDLE, Enemy.S.SUSPECT]: m.say("see", 1, "Da vorne steht einer.", -8.0)
	elif e.st == Enemy.S.FIGHT: m.say("contact", 1, "Kontakt!", 2.0)

## one of them talks at a time
func shout(m: Mate, e: Enemy) -> void:
	if _shout_t > 0.0 or Game.me.shout_cd > 0.4 or e.position.distance_to(m.position) > 9.0: return
	if hush() and e.st in [Enemy.S.IDLE, Enemy.S.SUSPECT]: return
	_shout_t = 2.3; say_t = 1.5; var k := randi() % 3; Sfx.at("v/mate%d_shout%d" % [m.idx, k], m.head(), -5.0 if hush() else 3.0); Game.me.sub(m.call_name + ": " + ["Polizei! Waffe runter!", "Hände hoch! Sofort!", "Auf den Boden!"][k])
	e.shouted_at(m.position, true, 0.55); Game.me.noise(m.position, 3.0 if hush() else 8.0)

func may_tase(e: Enemy) -> bool:
	if _tased.has(e): return false
	_tased[e] = true; return true

func next_cuff(m: Mate) -> Enemy:
	var g := Game.me; var best: Enemy = null; var bd := 2.0 if phase in ["flank", "ready", "watch"] else (9.0 if order == "follow" or phase != "" else 4.0)
	if mates.any(func(o): return o.alive() and o.thr != null and o.thr.st == Enemy.S.FIGHT and o.thr.stun <= 0.0): return null # first the danger, then the cuffs
	for e in g.enemies:
		if not (e.st == Enemy.S.GIVEUP and e.pose == "kneel_up" or e.stun > 1.5 and e.active()) or mates.any(func(o): return o.job == e): continue
		if g.use_held and g.use.get("o") is Enemy and g.use.o == e: continue
		var d := e.position.distance_to(m.position); var r := g.room_at(e.position)
		if d < bd and (r == g.room_at(m.position) or r == g.room_at(g.player.position) or g.clear(m.head(), e.eye())): best = e; bd = d
	return best

func next_gun(m: Mate) -> Dictionary:
	var g := Game.me; var best := {}; var bd: float = Game.T.mates.gun_range; if phase in ["stack", "open", "flank", "ready", "watch"] or posted and phase != "": return best
	if mates.any(func(o): return o.alive() and o.thr != null and o.thr.st in [Enemy.S.FIGHT, Enemy.S.HOLD]): return best
	for q in g.props.loose():
		if g.time - q.t < 1.0 or mates.any(func(o): return is_same(o.pick, q)) or g.use_held and is_same(g.use.get("o"), q): continue
		var d: float = q.pos.distance_to(m.position); if d < bd and g.clear(m.head(), q.pos + Vector3(0, 0.3, 0)): best = q; bd = d
	return best

## hostages and bodies nobody has looked after yet
var _skip := {}
func skip(m: Mate, o) -> void: _skip[[m.idx, _id(o)]] = Game.me.time + 12.0
func _id(o) -> int: return o.get_instance_id() if o is Object else o.node.get_instance_id()
func open_task(t: Dictionary) -> bool: return not t.o.safe and not t.o.dead if t.k == "free" else not Game.me._known(t.o)
func next_task(m: Mate) -> Dictionary:
	var g := Game.me; var best := {}; var bd: float = Game.T.mates.look_range if order != "hold" or phase != "" else 4.0
	if g.snipe or phase in ["stack", "open", "flank", "ready", "watch"] or mates.any(func(o): return o.alive() and o.thr != null and o.thr.st in [Enemy.S.FIGHT, Enemy.S.HOLD]): return best
	var l := []
	for x in g.hostages: if not x.safe and not x.dead and not g.enemies.any(func(e): return e.active() and e.info.has("holds") and g.hostages[int(e.info.holds)].node == x.node): l.append({"k": "free", "o": x, "pos": x.node.position, "kind": ""})
	for q in g.unreported(): l.append({"k": "rep", "o": q.who, "pos": q.pos, "kind": q.kind})
	for q in l:
		if mates.any(func(o): return not o.task.is_empty() and _id(o.task.o) == _id(q.o)) or _skip.get([m.idx, _id(q.o)], 0.0) > g.time: continue
		if g.use_held and g.use.get("k", "") in ["rep", "free"] and _id(g.use.o) == _id(q.o): continue
		var d: float = q.pos.distance_to(m.position); if d < bd and g.clear(m.head(), q.pos + Vector3(0, 0.5, 0)): best = q; bd = d
	return best

var fallen := 0
## a man from the rear takes the place of one who fell
func join(m: Mate, at: Vector3) -> void:
	fallen += 1; var n := Mate.new(); Game.me.add_child(n); mates[mates.find(m)] = n; n.init_mate(m.idx, at, Game.me.player.yaw); n.set_light(GameAssets.light_at(at + Vector3.UP) * 1.15); _spots.erase(m)
	Game.me.sub("Verstärkung rückt auf: " + n.call_name + ".")
func lost(m: Mate) -> void:
	if Game.me.war: Game.me.sub(m.call_name + (" ist verwundet. Sanitäter!" if m.bleed > 0.0 else " ist gefallen.")); return
	for o in alive(): o.say("man", 1, "Kollege verletzt!", 3.0); return
	Game.me.sub(m.call_name + " ist verletzt.")

func status() -> String: return {"kill": "nimmt das Ziel", "stack": "stellt sich auf", "open": "öffnet die Tür", "enter": "sichert den Raum", "watch": "deckt die offene Tür", "flank": "geht außen rum", "ready": "wartet am zweiten Zugang"}.get(phase, {"hold": "wartet", "rear": "deckt deinen Rücken"}.get(order, "folgt dir")) + (" (Taser)" if less else "") + (", leise" if quiet else "")
