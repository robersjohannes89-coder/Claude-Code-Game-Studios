# PROTOTYPE - NOT FOR PRODUCTION
class_name Twist
extends Node
## What goes wrong during a mission: more of them arrive, the power fails.

var g: Game
var late := {}               ## {t: seconds after the alarm, n: how many, at: [[x, z], ..]}
var cut := -1.0              ## seconds until the power fails

func setup(gm: Game, m: Dictionary) -> void:
	g = gm; var w: Dictionary = m.get("twist", {}); late = w.get("late", {}).duplicate(true); cut = w.get("cut", -1.0)
	if GameAssets.gold: cut = -1.0

func tick(dt: float) -> void:
	if cut > 0.0: cut -= dt; if cut <= 0.0: dark(g)
	if not late.is_empty() and g.alarm_on and not g.goals_met:
		late.t -= dt
		if late.t <= 0.0: var w := late; late = {}; if wave(g, w.at, int(w.n)) > 0: g.hq("late")

## armed men come in from the farthest of these places nobody can see right now
static func wave(g: Game, spots: Array, n: int) -> int:
	var p := g.player; var best := Vector3.INF; var bd := 14.0
	for s in spots:
		var v := Vector3(s[0], 0, s[1]); var d := v.distance_to(p.position) + randf() * 12.0
		if v.distance_to(p.position) > 14.0 and not g.clear(p.head(), v + Vector3(0, 1.6, 0)) and d > bd: bd = d; best = v
	if best == Vector3.INF: return 0
	for i in n:
		var e := Enemy.new(); g.add_child(e); var at := g.free_pos(best + Vector3(randf_range(-1.4, 1.4), 0, randf_range(-1.4, 1.4)))
		if g.find_path(at, p.position).is_empty(): at = g.free_pos(best)
		e.init_enemy({"kind": ["shooter", "guard", "hothead", "breaker"][randi() % 4], "weapon": ["ak", "mp", "kompakt", "shotgun"][randi() % 4], "pos": [at.x, at.z, 0], "late": true}); g.enemies.append(e)
		e.set_light(GameAssets.light_at(at + Vector3(0, 0.9, 0)) * 1.15); if i == 0 and not GameAssets.gold and e.lamp == null: e._lamp()
		send(e, p.position + Vector3(randf_range(-3, 3), 0, randf_range(-3, 3)))
	return n

## he goes to look at this place, quickly
static func send(e: Enemy, at: Vector3) -> void:
	at = Game.me.free_pos(at); e.st = Enemy.S.SUSPECT; e.last_seen = at; e.meter = maxf(e.meter, 0.36); e._heard_t = 14.0; e.dug = false; e.react = 0.0; e.wait_t = 0.0; e.goal = at; e._route_to(at)

static func dark(g: Game, tell := true) -> void:
	var p := g.props; for i in p.lamp_on.size(): p.lamp_on[i] = false
	GameAssets.light_lamps(p.lamp_on); g.relight(); Sfx.ui("switch", 2.0, 0.6); var n := 0
	if tell: g.hq("cut")
	for e in g.enemies:
		if not e.active() or e.weapon == null or e.stun > 0.0: continue
		n += 1
		if n % 3 == 1 and e.lamp == null: e._lamp()
		if e.st == Enemy.S.IDLE: e.st = Enemy.S.SUSPECT; e.meter = 0.4; e._heard_t = 5.0; e.react = 1.5; e.last_seen = e.position + e.fwd() * 3.0
		if n == 1: e.say("who", 3, 3.0, true)
	if not g.team.alive().is_empty(): g.team.alive()[0].say("dark", 1, "Licht ist aus. Nachtsicht an.")
