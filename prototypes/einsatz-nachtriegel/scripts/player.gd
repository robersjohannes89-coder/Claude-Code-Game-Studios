# PROTOTYPE - NOT FOR PRODUCTION
class_name Player
extends CharacterBody3D
## First-person officer: movement, weapons in hand, torch, flashbangs, door peeking.

var cam: Camera3D
var rig: Node3D
var torch: SpotLight3D
var torch_on := true
var crouched := false
var ads := false
var ads_k := 0.0
var prone := false
var drift := Vector2.ZERO     ## the aim wanders with breath and stance: yaw, pitch
var breath := 1.0
var hold_b := false
var puff := 0.0              ## out of breath after a run
var armor := 3
var hp := 100.0
var bangs := 3
var charges := 2             ## for doors
var gases := 0
var frags := 0               ## in the field: hand grenades and smoke
var smokes := 0
var supp := 0.0              ## bullets close to his head: 0 calm .. 1 cannot aim
var slots: Array = ["rifle", "pistol", "taser"]
var nv := false              ## goggles down
var masked := false
var mask_t := 0.0           ## hands are busy with the mask
var choke := 0.0             ## 0..1, eyes and lungs full of gas
var _cough := 0.0
var yaw := 0.0
var pitch := 0.0
var move_in := Vector2.ZERO
var fire_held := false
var cur := "rifle"
var guns := {}
var W := {}                  ## numbers of the chosen weapons, see Loadout.stats
var held := {}               ## slot -> what is in it, see Loadout.held_of; changes when a gun is taken in the field
var mag_hint := 0.0          ## seconds the "+1 Magazin" note still shows
var mag_slot := ""
var _told_ammo := 0
var _take := {}              ## a gun on its way into the hands, put there half way through the switch
var reload_t := 0.0
var fire_t := 0.0
var switch_t := 0.0
var flash := 0.0             ## white-out 0..1
var hurt := 0.0
var hurt_dir := 0.0
var peek: Door = null
var peek_yaw := 0.0
var _shape: CapsuleShape3D
var _cs: CollisionShape3D
var _eye := 1.64
var _bob := 0.0
var _step := 0.0
var _rec := Vector3.ZERO     ## recoil spring: pitch, yaw, back
var _recv := Vector3.ZERO
var _kick := Vector2.ZERO
var _sway := Vector2.ZERO
var _block := 0.0
var _near := 5.0
var _pp := Vector3.ZERO       ## body position one physics step ago, for smooth frames in between
var _pc := Vector3.ZERO
var sprinting := false
var _run_k := 0.0
var run_key := false
var _fired := false
var _models := {}
var _hands := {}            ## R, L: FpHand
var _rigs := {}             ## slot -> GunRig
var _skin := {}             ## slot or hand -> its meshes
var brass: Brass
var reload_len := 1.0
var _mflash: MeshInstance3D
var _ml: OmniLight3D
var C: Dictionary

func setup(p: Array) -> void:
	C = Game.T.player; armor = int(C.armor); hp = C.hp; var gk: Array = Loadout.GAS[Loadout.kit.gren]; bangs = gk[0]; gases = gk[1]; charges = 2
	if GameAssets.gold: torch_on = false
	if Game.me.snipe or Loadout.sniper: torch_on = false; bangs = 0; gases = 0
	if Loadout.war: torch_on = false; bangs = 0; gases = 0; frags = int(Game.T.war.frags); smokes = int(Game.T.war.smokes); armor = int(Game.T.war.armor); slots = ["rifle", "smg", "pistol", "des"]
	for g in slots: if not g in ["taser", "des"]: held[g] = Loadout.held_of(g)
	for g in slots: W[g] = Loadout.stats(g, _of(g)); guns[g] = {"n": int(W[g].mag), "mags": int(W[g].mags) - 1}
	for g in ["taser"]: if not guns.has(g): guns[g] = {"n": 0, "mags": 0} # the display asks for it
	collision_layer = 32; collision_mask = 1 | 2 | 4 | 16 | Game.LEGS
	_cs = CollisionShape3D.new(); _shape = CapsuleShape3D.new(); _shape.radius = 0.26; _shape.height = 1.75; _cs.shape = _shape; _cs.position.y = 0.875; add_child(_cs)
	position = Vector3(p[0], 0.02 + GameAssets.ground(Vector3(p[0], 0, p[1])), p[1]); yaw = deg_to_rad(p[2]); _pp = position; _pc = position
	cam = Camera3D.new(); cam.near = 0.03; cam.far = 900.0 if Loadout.sniper else 420.0 if Loadout.war else (85.0 if GameAssets.level.has("open") else 60.0 if GameAssets.level.get("yard", true) else 170.0); cam.fov = 72.0; cam.cull_mask = 0xFFFFF; cam.top_level = true; add_child(cam); cam.current = true
	torch = GameAssets.make_torch(); cam.add_child(torch); torch.position = Vector3(0.08, -0.08, -0.25)
	rig = Node3D.new(); cam.add_child(rig)
	for g in slots: _make(g)
	if Loadout.war: Sfx.warm(["smg"].map(func(k): return W[k].sound + ("_s" if W[k].suppressed else "")))
	for q in ["R", "L"]: var h := FpHand.new(); rig.add_child(h); h.setup(q); _hands[q] = h; _skin[q] = h.find_children("*", "MeshInstance3D", true, false)
	brass = Brass.new(); Game.me.add_child(brass)
	for q in ["R", "L"]: _in_hand(_hands[q])
	_mflash = MeshInstance3D.new(); var qm := QuadMesh.new(); qm.size = Vector2(0.24, 0.24); _mflash.mesh = qm; _mflash.material_override = Game.flash_mat(); _mflash.layers = 2; _mflash.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; rig.add_child(_mflash); _mflash.visible = false
	_ml = OmniLight3D.new(); _ml.light_color = Color(1, 0.75, 0.42); _ml.omni_range = 9.0; _ml.light_energy = 0.0; cam.add_child(_ml); _ml.position = Vector3(0, 0, -0.7)
	_select("rifle"); set_zoom(1)

## the model of one slot with its moving parts, new or in place of another
func _make(g: String) -> void:
	if _models.has(g): rig.remove_child(_models[g]); _models[g].queue_free()
	var n := Node3D.new(); rig.add_child(n); _models[g] = n; n.add_child(Loadout.build(g, false, _of(g)))
	_rigs[g] = GunRig.new(n, String(W[g].model), W[g], g); _skin[g] = n.find_children("*", "MeshInstance3D", true, false); _in_hand(n)
## drawn with the hands, over the world
func _in_hand(root: Node) -> void:
	for n in root.find_children("*", "MeshInstance3D", true, false):
		var mi := n as MeshInstance3D; mi.layers = 2; mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; mi.extra_cull_margin = 2.0
func _of(g: String) -> Dictionary: return Loadout.with_held(g, held[g]) if held.has(g) else {}

static func _v(a: Array) -> Vector3: return Vector3(a[0], a[1], a[2])
static func _hand(pos: Vector3, fingers: Vector3, back: Vector3) -> Transform3D:
	var z := -fingers.normalized(); var y := (back - z * back.dot(z)).normalized()
	return Transform3D(Basis(y.cross(z), y, z), pos)

func head() -> Vector3: return position + Vector3(0, _eye - 0.06, 0)
func aim_dir() -> Vector3: return Basis.from_euler(Vector3(pitch + drift.y, yaw + drift.x, 0)) * Vector3.FORWARD
func moving() -> bool: return Vector2(velocity.x, velocity.z).length() > 1.0
func gun() -> Dictionary: return guns[cur]
func kit_is(k: String) -> bool: return held.has(cur) and held[cur].gun == k
func alive() -> bool: return hp > 0.0
func laser() -> bool: return W[cur].laser_on

func _select(g: String) -> void:
	cur = g; for k in _models: _models[k].visible = k == g
	_rigs[g].drawn(); _rigs[g].left = guns[g].n

func look(d: Vector2) -> void:
	var k: float = C.look * Game.sens * (lerpf(1.0, C.ads_look * (W[cur].fov / 54.0 if W[cur].zoom > 1.0 else 1.0), ads_k))
	if peek: peek_yaw = clampf(peek_yaw - d.x * k, -0.9, 0.9); return
	yaw -= d.x * k; pitch = clampf(pitch - d.y * k, -1.35, 1.35); _sway = (_sway + d * 0.00045).limit_length(0.05)

func act(a: String) -> void:
	if hp <= 0.0 or Game.me.over: return
	match a:
		"reload":
			var g := gun()
			if reload_t <= 0.0 and switch_t <= 0.0 and g.mags > 0 and g.n < int(W[cur].mag): var miss := maxi(1, int(W[cur].mag) - g.n); reload_len = float(W[cur].reload) * _rigs[cur].share(miss); reload_t = reload_len; ads = false; _rigs[cur].left = g.n; _rigs[cur].reload(miss)
		"swap" when Loadout.war: _draw(_back if cur == "des" else slots[(slots.find(cur) + 1) % 3])
		"des": if slots.has("des"): _draw(_back if cur == "des" else "des")
		"art_kind": if Game.me.art: Game.me.art.switch_kind()
		"swap": _draw(_back if cur == "taser" else ("pistol" if cur == "rifle" else "rifle"))
		"taser": if slots.has("taser"): _draw(_back if cur == "taser" else "taser")
		"team": Game.me.hud.toggle_menu()
		"run": run_key = true; ads = false; crouched = false; prone = false
		"ads": if reload_t <= 0.0: ads = not ads
		"crouch": crouched = prone or not crouched; prone = false
		"prone": prone = not prone; crouched = prone; ads = ads and not prone
		"torch": torch_on = not torch_on; Sfx.ui("dry", -14.0); if torch_on and nv: set_nv(false)
		"nv": if Loadout.has_nv() and mask_t <= 0.0: set_nv(not nv)
		"mask": if Loadout.has_mask() and mask_t <= 0.0 and reload_t <= 0.0: mask_t = 0.95; ads = false; Sfx.ui("mask_on", -4.0)
		"gas": _throw_gas()
		"bang": _throw()
		"shout": _shout()

var _next := ""
var _back := "rifle"
func _draw(g: String) -> void:
	if switch_t > 0.0 or peek: return
	if not cur in ["taser", "des"]: _back = cur
	_next = g; reload_t = 0.0; _rigs[cur].stop(); switch_t = 0.5; ads = false; Sfx.ui("switch", -6.0)

func _shout() -> void:
	if Game.me.shout_cd > 0.0: return
	Game.me.shout_cd = 1.3; var k: int = [1, 2, 4, 5].pick_random() if Loadout.war else randi() % 6; Sfx.ui("v/cop_shout%d" % k, 1.0); Game.me.sub(["Polizei! Hände hoch!", "Waffe fallen lassen!", "Auf den Boden, sofort!", "Hände hoch! Polizei!", "Keine Bewegung!", "Lass die Waffe fallen! Letzte Warnung!"][k])
	Game.me.shout(self)

func set_nv(on: bool) -> void:
	nv = on; GameAssets.night_vision(on); Sfx.ui("nv_on" if on else "dry", -8.0); if on: torch_on = false
func _throw_gas() -> void:
	if Loadout.war:
		if smokes > 0 and not peek: smokes -= 1; Sfx.ui("pin", -4.0); Game.me.throw_bang(cam.global_position + aim_dir() * 0.35, (aim_dir() + Vector3(0, 0.3, 0)) * 12.0 + velocity * 0.5, "gascan")
		return
	if gases <= 0 or peek or mask_t > 0.0: return
	gases -= 1; Sfx.ui("pin", -4.0); var d := aim_dir(); Game.me.throw_bang(cam.global_position + d * 0.35, (d + Vector3(0, 0.22, 0)) * 9.0 + velocity * 0.5, "gascan")
	if Loadout.has_mask() and not masked: act("mask")

## mask on or off, and what the gas does without one
func _air(dt: float) -> void:
	if mask_t > 0.0:
		var b := mask_t; mask_t -= dt
		if b > 0.4 and mask_t <= 0.4: masked = not masked; Sfx.loop("mask_breath", -13.0 if masked else -80.0)
	var x := 0.0 if masked or Game.me.props.clouds.is_empty() else Game.me.props.density(head())
	choke = move_toward(choke, 1.0 if x > 0.2 else 0.0, dt * (1.3 if x > 0.2 else 0.2))
	if choke > 0.15:
		_cough -= dt
		if _cough <= 0.0: _cough = randf_range(1.0, 1.9) / maxf(0.4, choke); Sfx.ui("cough%d" % (randi() % 3), linear_to_db(choke) - 1.0); _kick += Vector2(randf_range(-0.05, 0.05), -0.06) * choke; Game.me.noise(position, 6.0)
		if choke > 0.45: ads = false

func _throw() -> void:
	if Loadout.war:
		if frags > 0 and not peek: frags -= 1; Sfx.ui("pin", -4.0); Game.me.throw_bang(cam.global_position + aim_dir() * 0.35, (aim_dir() + Vector3(0, 0.3, 0)) * 14.0 + velocity * 0.5, "granate")
		return
	if bangs <= 0 or peek: return
	bangs -= 1; Sfx.ui("pin", -4.0)
	var d := aim_dir(); Game.me.throw_bang(cam.global_position + d * 0.35, (d + Vector3(0, 0.22, 0)) * 9.0 + velocity * 0.5)

func shot_at(dir: Vector3, mul := 1.0) -> void:
	## a bullet found us
	if hp <= 0.0 or Game.me.over: return
	hurt = 1.0; var l := Basis(Vector3.UP, -yaw) * -dir; hurt_dir = atan2(l.x, -l.z)
	_kick += Vector2(randf_range(-0.05, 0.05), 0.05); Input.vibrate_handheld(120)
	var W: Dictionary = Game.T.war; var f: bool = Game.me.war != null
	if armor > 0 and Game.rng.randf() < float(W.torso_share if f else C.torso_share): armor -= 1; Sfx.ui("armor", 0.0)
	else: hp -= (W.wound if f else C.hit_damage) * mul; Sfx.ui("hit", 2.0)
	if hp <= 0.0: _hit_hard("Du wurdest getroffen.")

## In the field a medic can still save him, if one is left: he lies there and waits. Otherwise this is the end
var bleed := 0.0
func _hit_hard(why: String) -> void:
	var w := Game.me.war; fire_held = false; ads = false; run_key = false; hold_b = false
	if w == null or not w.men.may_save(): Game.me.finish(false, why); return
	hp = 0.0; bleed = float(Game.T.war.player_bleed); w.men.saves -= 1; w.men.rescue_t = 10.0; w.men.to_him(); Game.me.sub("Du bist schwer verwundet. Bleib liegen, der Sanitäter kommt."); var l: Array = Game.me.team.alive(); if not l.is_empty(): w.men.talk(l[0], "mate%d_medic0" % l[0].idx, "Sanitäter!")
func stand_up(k: float) -> void:
	hp = k; bleed = 0.0; armor = maxi(armor, 2); supp = 0.0; hurt = 0.0; crouched = true; prone = false; Game.me.grace = maxf(Game.me.grace, 1.5)
func _lie(dt: float) -> void:
	var w := Game.me.war; var d: float = w.men.medic_dist(); if d > 2.0: bleed -= dt
	if bleed <= 0.0: Game.me.finish(false, "Der Sanitäter kam zu spät."); return
	if w.men.medics().is_empty(): Game.me.finish(false, "Kein Sanitäter konnte dich erreichen.")
## a bullet has passed close by
## the lamp on the laser: red while he searches, green once they have the place
func lamp(k: float) -> void:
	if _lamp_ == null:
		_lamp_ = StandardMaterial3D.new(); _lamp_.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
		for n in get_tree().root.find_children("led", "MeshInstance3D", true, false): n.material_override = _lamp_
	_lamp_.albedo_color = Color(0.1, 2.2, 0.3) if k >= 1.0 else Color(2.4, 0.15, 0.08) if k > 0.0 else Color(0.12, 0.02, 0.02)
var _lamp_: StandardMaterial3D = null
func near_miss(d: float, from: Vector3) -> void:
	supp = minf(1.0, supp + 0.20 * (1.0 - d / 3.0)); if d < 1.6: Sfx.ui("crack%d" % (randi() % 4), -7.0 - d * 3.0, randf_range(0.94, 1.06)); _kick += Vector2(randf_range(-0.012, 0.012), randf_range(-0.004, 0.012)) * (1.0 - d / 1.6)
	elif randf() < 0.5: Sfx.ui("whizz%d" % (randi() % 3), -15.0, randf_range(0.9, 1.1))
## the pressure wave of something that went off: k 0..1
func shake(k: float) -> void:
	_kick += Vector2(randf_range(-0.05, 0.05), randf_range(-0.02, 0.06)) * k; _recv += Vector3(randf_range(-1, 1), randf_range(-1, 1), 1.0) * k * 2.0; supp = minf(1.0, supp + k * 0.6); if k > 0.35: Input.vibrate_handheld(int(160 * k))
func blast_hit(k: float, dir: Vector3) -> void:
	if hp <= 0.0 or Game.me.over: return
	hurt = 1.0; var l := Basis(Vector3.UP, -yaw) * -dir; hurt_dir = atan2(l.x, -l.z); var dmg := k * 150.0
	while armor > 0 and dmg > 25.0: armor -= 1; dmg -= 30.0
	hp -= maxf(0.0, dmg); Sfx.ui("hit", 2.0); if hp <= 0.0: _hit_hard("Eine Explosion hat dich erwischt.")

func _physics_process(dt: float) -> void:
	if Game.me == null: return
	supp = maxf(0.0, supp - dt * 0.38); if hp <= 0.0 and bleed > 0.0 and not Game.me.over: _lie(dt)
	var alive := hp > 0.0 and not Game.me.over
	_eye = lerpf(_eye, (0.42 if prone else (C.eye_crouch if crouched else C.eye)) if hp > 0.0 else 0.25, 1.0 - exp(-dt * (9.0 if hp > 0.0 else 3.0)))
	_shape.height = _eye + 0.12; _cs.position.y = _shape.height * 0.5
	var v: float = C.crouch if crouched else C.walk
	if prone: v = 0.95
	v *= W[cur].move * (1.0 - 0.4 * choke) * (0.97 if Loadout.kit.head == "both" else 1.0)
	if ads: v *= C.ads_move
	var mv := move_in.limit_length(1.0) if alive and peek == null else Vector2.ZERO
	# only while the sprint button (or Shift) is held, and only forwards
	sprinting = run_key and mv.length() > 0.5 and mv.y < -0.4 and not ads and not crouched and not fire_held and reload_t <= 0.0
	if sprinting: v = C.sprint * W[cur].move; mv = mv.normalized()
	var w := Basis(Vector3.UP, yaw) * Vector3(mv.x, 0, mv.y) * v * Game.pace
	velocity = velocity.lerp(Vector3(w.x, 0, w.z), 1.0 - exp(-dt * float(C.accel))); velocity.y = -2.0
	var was := position; move_and_slide()
	if Game.me.war: _terrain_step(was, dt)
	elif Game.me.snipe:
		position.x = clampf(position.x, -1.8, 79.8); var south := GameAssets.gap_z + GameAssets.gap + 1.5 if GameAssets.gap > 0.0 else 1.2; position.z = clampf(position.z, south, GameAssets.gap + 108.8); var to := Game.on_ground(position)
		if to.y > was.y + 0.004 and Game.steep(to): to = Game.on_ground(Vector3(to.x, 0, was.z)); if Game.steep(to) and to.y > was.y: to = Game.on_ground(Vector3(was.x, 0, position.z)); if Game.steep(to) and to.y > was.y: to = Game.on_ground(was)
		position = to; puff = move_toward(puff, 1.0 if sprinting else 0.0, dt * (0.22 if sprinting else 0.12))
	else: position.y = maxf(position.y, 0.0)
	for q in Game.me.people(): # nobody stands inside anybody
		var away := Vector3(position.x - q.position.x, 0, position.z - q.position.z)
		if away.length() < 0.5: move_and_collide((away.normalized() if away.length() > 0.01 else Vector3.RIGHT) * (0.5 - away.length()))
	_pp = _pc; _pc = position
	if _pp.distance_to(_pc) > 1.0: _pp = _pc
	var sp := Vector2(velocity.x, velocity.z).length()
	if sp > 0.3:
		_bob += dt * (3.4 + sp * 1.9); _step -= dt * sp
		if _step <= 0.0:
			_step = 0.72 if not crouched else 0.6; var loud := sp / float(C.walk) * ((0.5 if prone else 0.35) if crouched else 1.0)
			var fl := Game.me.floor_at(position)
			Sfx.ui("step_%s%d" % [fl, randi() % 4], linear_to_db(clampf(loud, 0.08, 1.0)) - 10.0, randf_range(0.94, 1.05))
			Game.me.noise(position, loud * loud * (4.2 if fl != "carpet" else 2.2))
	if measuring > 0.0: measuring -= dt; if measuring <= 0.0 and alive: _measured()
	mag_hint = maxf(0.0, mag_hint - dt)
	if alive and Game.me.war: _search()
	if alive: _air(dt); _guns(dt)
	else: fire_held = false

## hills, trenches: up only where it is not too steep, down always
func _terrain_step(was: Vector3, dt: float) -> void:
	var to := Game.on_ground(position)
	if to.y > was.y + 0.004 and Game.steep(to): # slides along the slope instead of stopping
		var st := Vector3(position.x - was.x, 0, position.z - was.z); to = Game.on_ground(was); if Game.steep(to): st *= 0.7
		for k in [0.5, -0.5, 1.0, -1.0, 1.45, -1.45]: var q := Game.on_ground(was + st.rotated(Vector3.UP, k) * 0.8); if q.y <= was.y + 0.004 or not Game.steep(q): to = q; break
	if to.y < was.y - 0.25: to.y = maxf(to.y, was.y - dt * 4.5) # drops into the trench instead of standing in it at once
	position = to; puff = move_toward(puff, 1.0 if sprinting else 0.0, dt * (0.16 if sprinting else 0.14))

## what the moving parts have to say: sounds, jolts, spent cases, an empty magazine that falls
func _parts(r: GunRig) -> void:
	var h: String = W[cur].hands
	for e in r.ev:
		match e:
			"s:out": Sfx.ui(h + "_out", -4.0, randf_range(0.96, 1.04))
			"s:in": Sfx.ui(h + "_in", -4.0, randf_range(0.96, 1.04))
			"s:bolt": Sfx.ui(W[cur].get("bolt", "bolt") if r.busy() else h + "_bolt", -4.0, randf_range(0.96, 1.04))
			"s:shell": Sfx.ui("shell", -5.0, randf_range(0.94, 1.06)); gun().n = mini(gun().n + 1, int(W[cur].mag))
			"s:pump": Sfx.ui("pump", -5.0)
			"jolt": _recv += Vector3(0.7, randf_range(-0.25, 0.25), 0.7)
			"case":
				var t := rig.global_transform; var o := t * r.port(); var v := t.basis * (r.throw() * Vector3(randf_range(0.85, 1.2), randf_range(0.8, 1.25), randf_range(0.6, 1.5))) + velocity
				brass.spit(r.case_kind(), Transform3D(t.basis, o), v)
			"s:rev_open", "s:rev_eject", "s:rev_load", "s:rev_close", "s:gl_open", "s:gl_in", "s:gl_close": Sfx.ui(e.substr(2), -4.0, randf_range(0.96, 1.04))
			"s:cock": Sfx.ui("dry", -8.0, 0.9)
			"drop": if r.mag: brass.drop(r.mag, rig.global_transform * r.mag.transform, velocity + rig.global_transform.basis * Vector3(randf_range(-0.2, 0.0), -0.7, 0.1))

func _guns(dt: float) -> void:
	fire_t -= dt; if Game.me.art: Game.me.art.lase(cur == "des" and switch_t <= 0.0 and fire_held and peek == null, dt)
	if switch_t > 0.0:
		var b := switch_t; switch_t -= dt
		if b > 0.25 and switch_t <= 0.25:
			if not _take.is_empty(): _put_in()
			_select(_next)
		return
	if reload_t > 0.0:
		reload_t -= dt
		if reload_t <= 0.0: var g := gun(); var extra := 1 if g.n > 0 and _rigs[cur].chambers() else 0; g.mags -= 1; g.n = int(W[cur].mag) + extra; _rigs[cur].done(g.n) # the round in the chamber stays there
		return
	if not fire_held: _fired = false; return
	if cur == "des": return
	if fire_t > 0.0 or peek or _block > 0.6 or mask_t > 0.0: return
	if not W[cur].auto and _fired: return
	_fired = true
	var g := gun(); var t: Dictionary = W[cur]
	if g.n <= 0: Sfx.ui("dry", 0.0); fire_t = 0.35; act("reload"); return
	g.n -= 1; fire_t = 60.0 / t.rpm; _rigs[cur].left = g.n + 1; _rigs[cur].fire()
	if cur == "taser": _recv += Vector3(0.5, 0, 0.8); Input.vibrate_handheld(40); Game.me.taser_shot(cam.global_position, (aim_dir() + Vector3(randfn(0, 0.004), randfn(0, 0.004), 0)).normalized(), self); return
	Game.me.grace = 0.0; Sfx.shot(t.sound + ("_s" if t.suppressed else ""), Vector3.INF, 0.0, randf_range(0.97, 1.03) * float(t.get("pitch", 1.0)))
	if Loadout.sniper and cur == "rifle":
		if Game.me.snipe: Game.me.snipe.fired(t.suppressed)
	Input.vibrate_handheld(18)
	var sp: float = lerpf(t.spread_hip * (1.5 if moving() else 1.0), t.spread_ads, ads_k) + choke * 0.06
	_recv += Vector3(1.6, randf_range(-0.5, 0.5), 1.9) * (float(t.recoil) / 0.017 if cur in ["rifle", "smg"] else 1.5) * lerpf(1.0, 0.55, ads_k)
	var held := (0.08 if prone else (0.3 if crouched else 0.6)) if long_gun() else (0.75 if crouched else 1.0) # lying behind the long rifle one sees the strike
	_kick += Vector2(randf_range(-0.35, 0.35), 1.0) * t.recoil * held
	_mflash.visible = true; _mflash.rotation.z = randf() * TAU; _mflash.scale = Vector3.ONE * randf_range(0.7, 1.2) * (0.3 if t.suppressed else 1.0); _ml.light_energy = 0.8 if t.suppressed else 5.0
	Game.me.shots += 1; if Game.me.war: Game.me.war.fired(t.suppressed)
	var hush: bool = Game.me.field() and t.suppressed; Game.me.team.hot = 2.5; Game.me.noise(position, minf(t.noise, 8.0) if hush else float(t.noise), not hush)
	if t.model == "werfer" and Game.me.war: Game.me.throw_bang(cam.global_position + aim_dir() * 0.4, (aim_dir() + Vector3(randfn(0, sp), randfn(0, sp) + 0.05, randfn(0, sp))).normalized() * 34.0, "round_40", true); return # in the field: high explosive
	if t.model == "werfer": # 40 mm: what is in the shell follows the choice of grenades
		var gas: bool = Loadout.kit.gren != "bang"; Game.me.throw_bang(cam.global_position + aim_dir() * 0.4, (aim_dir() + Vector3(randfn(0, sp), randfn(0, sp) + 0.05, randfn(0, sp))).normalized() * 34.0, "gascan" if gas else "bang", true)
		if gas and Loadout.has_mask() and not masked: act("mask")
		return
	for i in int(t.pellets):
		var dir := (aim_dir() + Vector3(randfn(0, sp), randfn(0, sp), randfn(0, sp)) * 0.6).normalized()
		if long_gun(): Game.me.launch(cam.global_position, dir, t, elev)
		else: Game.me.bullet(cam.global_position, dir, null)

# ---------- the long rifle: turret, zoom, range ----------
var elev := 0.0              ## turret, mil above the 100 m zero
var zoom_i := 1              ## step of the variable scope
var range_m := -1.0          ## last measurement, held until the next one
var range_new := false       ## true once a measurement has been taken
var solution := ""           ## what the ballistic computer makes of it
var measuring := 0.0
func long_held() -> bool: return cur == "rifle" and W.rifle.has("v0")
func long_gun() -> bool: return Game.me.field() and long_held()
func set_zoom(i: int) -> void:
	if not W.rifle.has("steps"): return
	var l: Array = W.rifle.steps; zoom_i = clampi(i, 0, l.size() - 1); W.rifle.zoom = float(l[zoom_i]); W.rifle.fov = 83.0 / float(l[zoom_i])
func zoom_by(n: int) -> void:
	var was := zoom_i; set_zoom(zoom_i + n); if was != zoom_i: Sfx.ui("dry", -16.0, 1.6)
func set_elev(v: float) -> void:
	var was := elev; elev = clampf(snappedf(v, 0.1), 0.0, 15.0); if absf(was - elev) > 0.01: Sfx.ui("dry", -18.0, 2.2)
func elev_by(n: int) -> void: set_elev(elev + n * 0.1)
func measure() -> void:
	if measuring > 0.0 or not long_gun(): return
	measuring = 0.6; Sfx.ui("beep", -20.0, 1.5)
func _measured() -> void:
	var o := cam.global_position; var d := aim_dir(); var r := Game.me.range_to(o, d); range_new = true; solution = ""
	range_m = -1.0 if r < 0.0 else roundf(r + randf_range(-1.0, 1.0)); Sfx.ui("beep", -18.0, 2.0)
	if Game.me.war and range_m > 0.0: elev = clampf(snappedf(Ballistic.solve(W.rifle, o, o + d * range_m, func(_q): return Vector3.ZERO).elev, 0.1), 0.0, 15.0); return # this scope sets itself
	if range_m < 0.0 or not Sniper.computer: return
	# it only knows the wind where he lies, so it is only roughly right
	var w := Game.me.wind(position); var s := Ballistic.solve(W.rifle, o, o + d * range_m, func(_q): return w)
	var side := "" if absf(s.hold) < 0.05 else (" rechts" if s.hold > 0 else " links")
	solution = ("nötig: Höhe %.1f · Wind ~%.1f%s" % [clampf(s.elev, 0.0, 15.0), absf(s.hold), side]).replace(".", ",")

## how far the aim wanders at rest (rad), before breath and pulse
func sway_amp() -> float:
	var S: Dictionary = Game.T.sniper; var a: float = S.sway_prone if prone else (S.sway_crouch if crouched else S.sway_stand)
	if long_held():
		var pod: bool = held.rifle.grip == "bipod"
		if prone and not pod: a *= 1.35
		if crouched and not prone and pod: a *= 0.55
		a *= float(W.rifle.get("sway", 1.0))
	return a

## the crosshair is never quite still: stance, bipod, pulse and a held breath decide how much
var _spent := 0.0
func _wander(dt: float) -> void:
	if not Game.me.field(): return
	var S: Dictionary = Game.T.sniper; var a := sway_amp() * ads_k * (1.0 if long_held() else 0.3); var t := Game.me.time
	if moving(): a *= 2.2
	a *= 1.0 + puff * 1.6; if long_held(): a += supp * 0.0025 * ads_k
	else: a += supp * 0.012 * ads_k
	var can := hold_b and ads_k > 0.8 and breath > 0.0 and _spent <= 0.0; _spent -= dt
	if can:
		if breath >= 1.0: Sfx.ui("breath_in", -9.0)
		breath -= dt / float(S.breath); a *= float(S.sway_hold)
		if breath <= 0.0: _spent = 2.6; Sfx.ui("breath_out", -6.0)
	else: breath = minf(1.0, breath + dt * 0.3)
	if _spent > 0.0: a *= 1.7
	drift = drift.lerp(Vector2(sin(t * 0.93) * 0.6 + sin(t * 2.1 + 1.0) * 0.25, sin(t * 1.55) * 0.75 + sin(t * 3.7) * 0.12) * a, 1.0 - exp(-dt * 5.0))

func _process(dt: float) -> void:
	if cam == null: return
	ads_k = move_toward(ads_k, 1.0 if ads and _block < 0.4 and switch_t <= 0.0 else 0.0, dt * float(W[cur].ads_t))
	flash = move_toward(flash, 0.0, dt * (0.12 if flash > 0.6 else 0.3)); hurt = move_toward(hurt, 0.0, dt * 0.8); _sway = _sway.lerp(Vector2.ZERO, 1.0 - exp(-dt * 9.0))
	var k := _kick * (1.0 - exp(-dt * 16.0)); _kick -= k; pitch = clampf(pitch + k.y, -1.35, 1.35); yaw += k.x * 0.4
	# recoil spring (long frames would make it swing itself up)
	var rdt := minf(dt, 0.04); _recv += (-_rec * 260.0 - _recv * 24.0) * rdt; _rec += _recv * rdt
	var e := ads_k * ads_k * (3.0 - 2.0 * ads_k)
	_wander(dt)
	var bobk := clampf(Vector2(velocity.x, velocity.z).length() / 2.7, 0.0, 1.0)
	var alt := Vector3(sin(_bob * 0.5) * 0.010, absf(cos(_bob * 0.5)) * 0.012, 0) * bobk
	if peek:
		var side := signf((position - peek.mid).dot(peek.normal)); var o := peek.mid - peek.normal * side * 0.09 + Vector3(0, 0.05, 0)
		cam.global_position = o; var f := -peek.normal * side; cam.rotation = Vector3(0.10, atan2(-f.x, -f.z) + peek_yaw, 0); cam.fov = 82.0; rig.visible = false; torch.visible = false; return
	var scoped: bool = W[cur].zoom > 1.0 and ads_k > 0.9
	rig.visible = hp > 0.0 and not scoped; torch.visible = torch_on
	_run_k = move_toward(_run_k, 1.0 if sprinting else 0.0, dt * 5.0)
	cam.global_position = _pp.lerp(_pc, Engine.get_physics_interpolation_fraction()) + Vector3(0, _eye, 0) + Basis(Vector3.UP, yaw) * alt * (1.0 - e * 0.7)
	cam.rotation = Vector3(pitch + drift.y + _rec.x * 0.02, yaw + drift.x, sin(_bob * 0.5) * 0.003 * bobk + sin(Game.me.time * 2.2) * 0.035 * choke + (0.0 if hp > 0.0 else 0.6))
	# through the glass nothing is close: depth stays exact at 450 m. But what stands right in front of the barrel has to be seen
	var far_in: bool = scoped and Game.me.field() and long_gun(); if far_in: for q in [Vector3.ZERO, Vector3(0, -0.06, 0), Vector3(0.06, 0, 0), Vector3(-0.06, 0, 0)]: var a: Vector3 = cam.global_transform * q; if not Game.me.ray(a, a + aim_dir() * 1.5, 1 | 2 | 8 | Game.GND).is_empty(): far_in = false; break
	cam.near = 1.2 if far_in else 0.03
	cam.fov = lerpf(72.0, W[cur].fov if scoped or W[cur].zoom == 1.0 else 48.0, e)
	# push the weapon back from walls
	var hit := Game.me.ray(cam.global_position, cam.global_position + aim_dir() * 0.72, 1 | 2 | 4 | 8)
	_block = lerpf(_block, 0.0 if hit.is_empty() else 1.0 - (hit.position - cam.global_position).length() / 0.72, 1.0 - exp(-dt * 10.0))
	var hip := _v(W[cur].hip)
	var sight: Vector3 = W[cur].sight
	var p := hip.lerp(sight, e) + Vector3(-_sway.x, _sway.y, 0) * lerpf(0.5, 0.12, e) + Vector3(sin(_bob * 0.5) * 0.008, -absf(cos(_bob * 0.5)) * 0.009, 0) * bobk * (1.0 - e * 0.85) + Vector3(0, 0, _rec.z * 0.16)
	var r := Vector3(_rec.x * 0.20 * (1.0 - e * 0.75) + _sway.y * 0.8, _rec.y * 0.1 - _sway.x * 1.2 + (0.03 * (1.0 - e)), -_sway.x * 1.5)
	p += Vector3(0.01, -0.05, 0.17) * _block; r.x += _block * 0.75
	p += Vector3(-0.01, -0.035, 0.03) * _run_k; r += Vector3(-0.12, 0.42, 0.10) * _run_k
	p.y += sin(Game.me.time * 1.3) * 0.0015 * (1.0 - e * 0.6)
	if mask_t > 0.0: var s := sin(PI * mask_t / 0.95); p.y -= 0.26 * s; r.x -= 0.5 * s
	if switch_t > 0.0: var s := 1.0 - absf(switch_t - 0.25) / 0.25; p.y -= 0.24 * s; r.x -= 0.7 * s
	var gr: GunRig = _rigs[cur]; gr.tick(dt, fire_held and switch_t <= 0.0, ads, 1.0 - reload_t / reload_len if reload_t > 0.0 else -1.0); _parts(gr); var hd := gr.hold(); p += hd[0]; r += hd[1]
	rig.position = p; rig.rotation = r
	# the lamp is dimmed on near surfaces, the way eyes adapt
	var near := Game.me.ray(cam.global_position, cam.global_position + aim_dir() * 9.0, 1 | 2 | 8 | Game.GND)
	_near = lerpf(_near, 9.0 if near.is_empty() else (near.position - cam.global_position).length(), 1.0 - exp(-dt * 7.0)); torch.light_energy = lerpf(0.75, 8.5, clampf(_near / 9.0, 0.0, 1.0))
	for q in ["R", "L"]: _hands[q].transform = gr.hands[q][0]; _hands[q].pose(gr.hands[q][1], dt); _hands[q].elbow(cam.global_transform * Vector3(0.30 if q == "R" else -0.30, -0.34, 0.22), dt)
	_mflash.position = W[cur].tip
	_mflash.visible = _ml.light_energy > (0.3 if W[cur].suppressed else 2.5); _ml.light_energy = move_toward(_ml.light_energy, 0.0, dt * 90.0)
	var l := GameAssets.light_at(cam.global_position - Vector3(0, 0.3, 0)) * 0.75 + Vector3.ONE * (0.016 + (0.02 if torch_on else 0.0) + _ml.light_energy * 0.12)
	var sv := GameAssets.sun_at(cam.global_position)
	for q in [cur, "R", "L"]: for m in _skin[q]: m.set_instance_shader_parameter("probe", l); m.set_instance_shader_parameter("sunv", sv)

# ---------- the field: what the fallen leave behind ----------
func _full(g: String) -> int: return int(W[g].mags) - 1
## walking past a gun he takes its ammunition, once
func _search() -> void:
	for q in Game.me.props.guns: if _at_hand(q.pos, 1.4) and Game.me.time - q.t > 0.6: take_ammo(q)
func _at_hand(p: Vector3, reach: float) -> bool: return Vector2(p.x - position.x, p.z - position.z).length() < reach and absf(p.y - position.y) < 1.5
## one magazine: for the same weapon if he carries it, else for the one that is shortest of them
func take_ammo(q: Dictionary) -> bool:
	if q.has("own") or q.safe or int(q.get("ammo", 1)) <= 0: return false
	var key := Loadout.key_of(q.kind); var best := ""; var bd := 0
	for g in held:
		var d: int = _full(g) - int(guns[g].mags)
		if d <= 0: continue
		if held[g].gun == key: best = g; break
		if d > bd: best = g; bd = d
	if best == "": return false
	guns[best].mags += 1; q.ammo = 0; Sfx.ui("gun_safe", -9.0, 1.2); _told_ammo += 1
	if _told_ammo <= 2: Game.me.sub("Magazin vom Gefallenen genommen: %s." % Loadout.FULL[held[best].gun])
	else: mag_hint = 1.5; mag_slot = best
	return true
func _busy_hands() -> bool: return hp <= 0.0 or Game.me.over or reload_t > 0.0 or switch_t > 0.0 or mask_t > 0.0 or peek != null
## the use button for a gun on the ground: the one he looks at, or the one at his feet
func take_use() -> Dictionary:
	if _busy_hands() or ads or fire_held: return {} # not in the way of a fight
	var best := {}; var bs := 0.5; var h := cam.global_position; var f := aim_dir()
	for q in Game.me.props.guns:
		if q.safe or not _at_hand(q.pos, 1.7) or Game.me.time - q.t < 0.6: continue
		var v: Vector3 = q.pos + Vector3(0, 0.12, 0) - h; var near := Vector2(v.x, v.z).length() < 0.9
		var a := Vector2(f.x, f.z).normalized().dot(Vector2(v.x, v.z).normalized()) + (0.4 if near else 0.0)
		if a > bs and (near or Game.me.clear(h, q.pos + Vector3(0, 0.25, 0))): best = q; bs = a
	if best.is_empty(): return {}
	return {"k": "take", "t": "AUFNEHMEN: " + Loadout.FULL[_found(best).gun], "o": best, "d": 0.7}
## what this gun would be in his hands: his own comes back as he left it, a stranger's is bare
func _found(q: Dictionary) -> Dictionary:
	if q.has("own"): return q.own
	var key := Loadout.key_of(q.kind)
	return {"gun": key, "optic": "x15" if Loadout.is_long(key) else "iron", "muzzle": "none", "grip": "none", "laser": "none", "mag": "std"} # a marksman's rifle keeps its glass
## swap what lies there for what he carries in its place
func take_gun(q: Dictionary) -> bool:
	if Game.me.war == null or _busy_hands() or not Game.me.props.guns.any(func(x): return is_same(x, q)): return false
	var h := _found(q); var w: Dictionary = Loadout.data()[h.gun]
	var g: String = "pistol" if w.slot == "pistol" else "rifle" if Loadout.is_long(h.gun) else cur if cur in ["rifle", "smg"] else "smg"
	var full := int(w.big if h.mag == "big" else w.mag); var at: Vector3 = q.pos
	var n: int = q.n if q.has("own") else clampi(roundi(full * Game.rng.randf_range(0.4, 1.0)), 1, full)
	var mags: int = q.mags if q.has("own") else mini(1 if int(q.get("ammo", 1)) <= 0 else Game.rng.randi_range(1, 2), int(w.mags) - 1)
	Game.me.props.take(q).queue_free()
	Game.me.props.lay(Loadout.lay_kind(held[g].gun), at) # the old one lies where this one lay
	var old: Dictionary = Game.me.props.guns[-1]; old.own = held[g].duplicate(); old.n = guns[g].n; old.mags = guns[g].mags; old.t = Game.me.time
	_take = {"slot": g, "held": h.duplicate(), "n": n, "mags": mags}
	if not cur in ["taser", "des"]: _back = cur
	_next = g; _rigs[cur].stop(); switch_t = 0.5; ads = false; fire_held = false; Sfx.ui("switch", -6.0); Sfx.ui("gun_safe", -8.0, 0.85)
	return true
## half way through the switch, with the hands down
func _put_in() -> void:
	var g: String = _take.slot; held[g] = _take.held; W[g] = Loadout.stats(g, _of(g)); guns[g] = {"n": _take.n, "mags": _take.mags}; _take = {}
	_make(g); _rigs[g].left = guns[g].n; _rigs[g].bolt = _rigs[g]._rest()
	if g == "rifle": elev = 0.0; range_m = -1.0; range_new = false; solution = ""; zoom_i = 1; set_zoom(1)
	Sfx.warm([W[g].sound + ("_s" if W[g].suppressed else "")])
