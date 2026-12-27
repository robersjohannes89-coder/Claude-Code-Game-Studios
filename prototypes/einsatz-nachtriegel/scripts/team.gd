# PROTOTYPE - NOT FOR PRODUCTION
class_name Team
extends Node
## Leads the colleagues: follow in file, stack at doors, take the corners of a room, clear a room on order.

var mates: Array[Mate] = []
var order := "follow"        ## follow, hold
var phase := ""              ## while clearing a room: stack, open, enter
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
		m.init_mate(i, Game.me.free_pos(at + b * Vector3([-0.9, 0.9, 0.0][i], 0, [0.9, 1.1, 2.0][i])), yaw); m.set_light(GameAssets.light_at(m.position + Vector3.UP) * 1.15)
	_last_room = Game.me.room_at(at); _crumbs = [at + b * Vector3(0, 0, 3.0), at + b * Vector3(0, 0, 1.5), at]

func alive() -> Array: return mates.filter(func(m): return m.alive())

func _physics_process(dt: float) -> void:
	var g := Game.me
	if g == null or g.over or mates.is_empty(): return
	say_t -= dt; _shout_t -= dt; var p := g.player
	if _crumbs[-1].distance_to(p.position) > 0.4: _crumbs.append(p.position); if _crumbs.size() > 40: _crumbs.remove_at(0)
	var r := g.room_at(p.position)
	if r != _last_room: _entry = g.door_near(p.position, 1.4); _last_room = r; _still = 0.0; posted = false
	_still = _still + dt if not p.moving() else 0.0
	for i in mates.size():
		if (Engine.get_physics_frames() + i * 2) % 6 == 0 and mates[i].visible: mates[i].set_light(GameAssets.light_at(mates[i].position + Vector3(0, 0.9, 0)) * 1.15)
	if phase != "": _clearing(dt)
	elif order == "follow" and Engine.get_physics_frames() % 6 == 0: _follow(r)

# ---------- orders ----------
func toggle() -> void:
	if alive().is_empty(): return
	var a: Mate = alive()[0]
	if phase != "": phase = ""; order = "follow"; a.say("ok", 2, "Verstanden."); return
	if order == "follow": 
		order = "hold"; _hold = {}
		for m in alive(): _hold[m] = m.position; m.face = m.rotation.y
	else: order = "follow"
	if order == "hold": a.say("hold", 1, "Ich halte die Position.")
	else: a.say("ok", 2, "Verstanden.")

## go and clear the room behind this door
func clear_room(d: Door) -> void:
	var l := alive(); if l.is_empty() or d == null: return
	var g := Game.me; var from := g.room_at(g.player.position)
	if from != d.a and from != d.b: from = g.room_at(l[0].position)
	_door = d; _room = d.other(from) if from in [d.a, d.b] else d.b; phase = "stack"; _t = 0.0; _quiet = 0.0; posted = false
	var s := signf((g.player.position - d.mid).dot(d.normal)); if from == d.a or from == d.b: s = _side_of(d, from)
	_stack(d, s, l); l[0].say("ok", 2, "Verstanden.")

func _side_of(d: Door, room: String) -> float: return 1.0 if Game.me.room_at(d.mid + d.normal * 0.5) == room else -1.0

func _stack(d: Door, s: float, l: Array) -> void:
	var g := Game.me; var al := Vector3(-d.normal.z, 0, d.normal.x); var taken := [g.player.position]; _spots = {}
	for m in l:
		var best := Vector3.INF; var bs := 99.0
		for k in [0.85, -0.85, 1.5, -1.5, 2.15, -2.15]:
			var q: Vector3 = d.mid + d.normal * s * 0.5 + al * k
			if not g.walkable(q) or taken.any(func(o): return o.distance_to(q) < 0.6): continue
			if not _reach(m, q, 2.5): continue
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
				var v: float = -a + b; if v < bs: bs = v; best = q
		if best == Vector3.INF: best = g.free_pos(d.mid + d.normal * s * (1.0 + 0.8 * i))
		taken.append(best); _spots[m] = best; m.face = atan2(-(mid.x - best.x), -(mid.z - best.z))

func _clearing(dt: float) -> void:
	_t += dt; var g := Game.me; var l := alive()
	if l.is_empty(): phase = ""; return
	match phase:
		"stack":
			if l.all(func(m): return not _spots.has(m) or m.position.distance_to(_spots[m]) < 0.6) and _t > 0.8 or _t > 4.5:
				phase = "open"; _t = 0.0
				if not _door.is_open(): _door.set_open(true); g.noise(_door.mid, 2.6)
				# after an alarm they are waiting for us: a flashbang goes first
				if g.alarm_on and g.player.position.distance_to(_door.mid) > 1.2 and not _tased.has(_door.id): _tased[_door.id] = true; var s := _side_of(_door, _room); g.get_tree().create_timer(0.7).timeout.connect(func(): if not g.over: g.throw_bang(_door.mid - _door.normal * s * 0.25 + Vector3(0, 1.3, 0), _door.normal * s * 5.0 + Vector3(0, 0.6, 0)))
		"open":
			if _t > (2.4 if g.alarm_on else 0.75): phase = "enter"; _t = 0.0; _corners(_room, _door, l); l[0].say("go", 1, "Wir gehen rein!" if g.alarm_on else "")
		"enter":
			var busy := l.any(func(m): return m.job != null or m.thr != null and m.thr.st != Enemy.S.GIVEUP) or g.enemies.any(func(e): return e.st == Enemy.S.GIVEUP and g.room_at(e.position) == _room)
			_quiet = 0.0 if busy else _quiet + dt
			if _quiet > 1.8 and l.all(func(m): return m.position.distance_to(_spots.get(m, m.position)) < 0.8) or _quiet > 5.0 or _t > 45.0:
				phase = ""; order = "follow"; l[-1].say("clear", 2, "Raum gesichert.")

# ---------- following ----------
func _follow(r: String) -> void:
	var g := Game.me; var p := g.player; var l := alive(); posted = false
	if l.is_empty(): return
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
		var want := 1.35 + 1.05 * i; var at := _crumbs[0]; var last := p.position
		for k in range(_crumbs.size() - 1, -1, -1):
			want -= _crumbs[k].distance_to(last); last = _crumbs[k]
			if want <= 0.0: at = _crumbs[k]; break
		_spots[l[i]] = at; var turn: float = [0.45, -0.6, PI][i] if i < l.size() - 1 or l.size() == 1 else PI # the last one watches the rear
		l[i].face = p.yaw + turn

func place(m: Mate) -> Vector3:
	if phase == "" and order == "hold": return _hold.get(m, m.position)
	return _spots.get(m, m.position)

func pace_for(m: Mate, d: float) -> float:
	if phase == "enter": return 2.9
	if phase != "": return 2.6
	var p := Game.me.player; var v := Vector2(p.velocity.x, p.velocity.z).length()
	return clampf(maxf(v * 1.06, 2.0) + (d - 1.0) * 0.9, 1.6 if p.crouched else 2.2, 2.6 if p.crouched and d < 3.0 else 5.4)

# ---------- talk ----------
func spotted(m: Mate, e: Enemy) -> void:
	if _known.has(e) or e.st in [Enemy.S.GIVEUP, Enemy.S.CUFFED, Enemy.S.DEAD]: return
	_known[e] = true
	if e.st in [Enemy.S.IDLE, Enemy.S.SUSPECT]: m.say("see", 1, "Da vorne steht einer.", -8.0)
	elif e.st == Enemy.S.FIGHT: m.say("contact", 1, "Kontakt!", 2.0)

## one of them talks at a time
func shout(m: Mate, e: Enemy) -> void:
	if _shout_t > 0.0 or Game.me.shout_cd > 0.4 or e.position.distance_to(m.position) > 9.0: return
	_shout_t = 2.3; say_t = 1.5; var k := randi() % 3; Sfx.at("v/mate%d_shout%d" % [m.idx, k], m.head(), 3.0); Game.me.sub(m.call_name + ": " + ["Polizei! Waffe runter!", "Hände hoch! Sofort!", "Auf den Boden!"][k])
	e.shouted_at(m.position, true, 0.55); Game.me.noise(m.position, 8.0)

func may_tase(e: Enemy) -> bool:
	if _tased.has(e): return false
	_tased[e] = true; return true

func next_cuff(m: Mate) -> Enemy:
	var g := Game.me; var best: Enemy = null; var bd := 9.0 if order == "follow" or phase != "" else 4.0
	if mates.any(func(o): return o.alive() and o.thr != null and o.thr.st == Enemy.S.FIGHT and o.thr.stun <= 0.0): return null # first the danger, then the cuffs
	for e in g.enemies:
		if not (e.st == Enemy.S.GIVEUP and e.pose == "kneel_up" or e.stun > 1.5 and e.active()) or mates.any(func(o): return o.job == e): continue
		if g.use_held and g.use.get("o") is Enemy and g.use.o == e: continue
		var d := e.position.distance_to(m.position); var r := g.room_at(e.position)
		if d < bd and (r == g.room_at(m.position) or r == g.room_at(g.player.position) or g.clear(m.head(), e.eye())): best = e; bd = d
	return best

func lost(m: Mate) -> void:
	for o in alive(): o.say("man", 1, "Kollege verletzt!", 3.0); return
	Game.me.sub(m.call_name + " ist verletzt.")

func status() -> String: return {"stack": "stellt sich auf", "open": "öffnet die Tür", "enter": "sichert den Raum"}.get(phase, "hält Position" if order == "hold" else "folgt dir")
