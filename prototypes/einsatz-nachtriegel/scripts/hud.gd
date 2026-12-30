# PROTOTYPE - NOT FOR PRODUCTION
class_name Hud
extends CanvasLayer
## Screen: touch controls (every finger tracked by index), sparse read-outs, damage and flash overlays.

var g: Game
var draw: Control
var fx: ColorRect
static var blur := 1.0          ## strength of the motion blur when running, from the settings
var speed: ColorRect
var _yaw := 0.0
var _turn := 0.0
func _rush(dt: float) -> void:
	var p := g.player; var w := angle_difference(_yaw, p.yaw) / maxf(dt, 0.001); _yaw = p.yaw; _turn = lerpf(_turn, clampf(w, -5.0, 5.0), 1.0 - exp(-dt * 20.0))
	var k: float = p._run_k * blur * clampf(Vector2(p.velocity.x, p.velocity.z).length() / 4.0, 0.0, 1.2); speed.visible = k > 0.03 and p.peek == null and p.hp > 0.0
	if speed.visible: var m := speed.material as ShaderMaterial; m.set_shader_parameter("k", k); m.set_shader_parameter("turn", _turn * 0.012 * k)
var told := {}
var hit := 0.0
var subs := ""
var sub_t := 0.0
var touch := true
var btn := {}                ## name -> {c, r, icon, show, label}
var fingers := {}            ## index -> role
var stick0 := Vector2.ZERO
var stick := Vector2.ZERO
var F: Font
var FM: Font
var paused := false
signal pause_pressed

const INK := Color(0.93, 0.95, 0.96)
const DIM := Color(0.93, 0.95, 0.96, 0.55)
const WARN := Color(0.95, 0.36, 0.26)
const AMB := Color(0.98, 0.76, 0.42)

func setup(gm: Game) -> void:
	g = gm; layer = 5; F = load("res://assets/fonts/BarlowCondensed-SemiBold.ttf"); FM = load("res://assets/fonts/BarlowCondensed-Medium.ttf")
	fx = ColorRect.new(); fx.set_anchors_preset(Control.PRESET_FULL_RECT); fx.mouse_filter = Control.MOUSE_FILTER_IGNORE
	var m := ShaderMaterial.new(); var s := Shader.new()
	s.code = "shader_type canvas_item; uniform float hurt=0.0; uniform float hurt_dir=0.0; uniform float low=0.0; uniform float flash=0.0; uniform float peek=0.0; uniform float nv=0.0; uniform float mask=0.0; uniform float tears=0.0; uniform float asp=2.2;\nfloat h(vec2 p){return fract(sin(dot(p,vec2(12.9898,78.233)))*43758.5453);}\nvoid fragment(){ vec2 p=UV*2.0-1.0; float v=smoothstep(0.75,1.75,length(p*vec2(1.0,0.95))); float n=h(floor(FRAGCOORD.xy/2.0)+floor(TIME*24.0)*7.13); vec3 c=vec3(0.0); float a=v*0.55; a=max(a,0.0)+ (n-0.5)*0.035; c=mix(c,vec3(1.0),step(0.5,n)*0.0);\n vec2 d=vec2(sin(hurt_dir),-cos(hurt_dir)); float side=smoothstep(0.35,1.2,dot(p,d)); float r=clamp(hurt*side*0.75+low*v*0.8+hurt*v*0.3,0.0,0.85); c=mix(c,vec3(0.42,0.01,0.01),r/max(a+r,0.001)); a=clamp(a+r,0.0,1.0);\n if(peek>0.5){ float e=abs(p.y+0.02)-0.40+0.02*sin(p.x*9.0); float k=smoothstep(-0.05,0.03,e); c=mix(c,vec3(0.006,0.005,0.004),k); a=max(a,k); a=max(a,smoothstep(0.78,1.0,abs(p.x)));}\n if(nv>0.5){ float e=smoothstep(0.92,1.22,length(p*vec2(asp*0.62,1.0))*0.86); float g=(n-0.5)*0.16; c=mix(vec3(step(0.0,g)*0.35,step(0.0,g)*0.7,step(0.0,g)*0.4),vec3(0.0),e); a=max(abs(g),e); }\n if(tears>0.01){ float w=sin(p.x*5.0+TIME*1.7)*0.5+sin(p.y*7.0-TIME*2.3+p.x*3.0)*0.5; float k=clamp(tears*(0.42+0.22*w+0.5*length(p)*0.6),0.0,0.94); c=mix(c,vec3(0.34,0.31,0.27)+w*0.05,k/max(a+k,0.001)); a=clamp(a+k,0.0,1.0); a=max(a,tears*smoothstep(0.62+0.3*sin(TIME*3.1),1.0,abs(p.y))); }\n if(mask>0.01){ vec2 q=vec2(abs(p.x)*asp,p.y+(1.0-mask)*2.4); float e=length(max(abs(q-vec2(asp*0.47,-0.02))-vec2(asp*0.47-0.52,0.40),0.0))-0.50; float br=smoothstep(0.0,0.05,e); float nose=1.0-smoothstep(0.0,0.05,length((vec2(abs(p.x)*asp,p.y-1.12))*vec2(1.0,0.8))-0.30); float k=max(br,nose); float fog=smoothstep(-0.30,0.0,e)*0.16; c=mix(c,vec3(0.012,0.013,0.013)+0.03*smoothstep(0.06,0.0,abs(e-0.03)),max(k,fog)); a=max(max(a,k),fog); }\n float f=clamp(flash*1.25,0.0,1.0); COLOR=vec4(mix(c,vec3(1.0,0.99,0.96),f),max(a,f)); }"
	m.shader = s; fx.material = m; add_child(fx)
	speed = ColorRect.new(); speed.set_anchors_preset(Control.PRESET_FULL_RECT); speed.mouse_filter = Control.MOUSE_FILTER_IGNORE; speed.visible = false; var bm := ShaderMaterial.new(); bm.shader = load("res://shaders/blur.gdshader"); speed.material = bm; add_child(speed); move_child(speed, 0)
	draw = Control.new(); draw.set_anchors_preset(Control.PRESET_FULL_RECT); draw.mouse_filter = Control.MOUSE_FILTER_IGNORE; draw.draw.connect(_paint); add_child(draw)
	touch = DisplayServer.is_touchscreen_available() or OS.has_feature("mobile") or OS.get_cmdline_user_args().has("--touch")
	if not touch: Input.mouse_mode = Input.MOUSE_MODE_CAPTURED

func say(t: String) -> void: subs = t; sub_t = 2.4 + t.length() * 0.045

func _safe() -> Rect2:
	var sz := draw.get_viewport_rect().size; var m := 34.0
	if OS.has_feature("mobile"):
		var sa := DisplayServer.get_display_safe_area(); var ws := Vector2(DisplayServer.window_get_size()); var k := sz.x / ws.x
		return Rect2(maxf(m, sa.position.x * k + 10.0), 18.0, minf(sz.x - m, (sa.end.x) * k - 10.0) - maxf(m, sa.position.x * k + 10.0), sz.y - 36.0)
	return Rect2(m, 18, sz.x - m * 2, sz.y - 36)

func _layout() -> void:
	var s := _safe(); var e := s.end; var p := g.player; var d := g.door_use
	btn = {
		"fire": {"c": Vector2(e.x - 128, e.y - 176), "r": 52.0, "i": "fire"},
		"fire2": {"c": Vector2(s.position.x + 78, e.y - 284), "r": 46.0, "i": "fire"},
		"ads": {"c": Vector2(e.x - 280, e.y - 78), "r": 50.0, "i": "ads", "on": p.ads},
		"reload": {"c": Vector2(e.x - 292, e.y - 208), "r": 40.0, "i": "reload"},
		"shout": {"c": Vector2(e.x - 214, e.y - 306), "r": 46.0, "i": "shout"},
		"bang": {"c": Vector2(e.x - 58, e.y - 306), "r": 40.0, "i": "bang", "n": str(p.bangs), "off": p.bangs == 0},
		"swap": {"c": Vector2(e.x - 58, e.y - 408), "r": 36.0, "i": "swap"},
		"run": {"c": Vector2(e.x - 404, e.y - 164), "r": 44.0, "i": "run", "on": p.run_key},
		"crouch": {"c": Vector2(e.x - 400, e.y - 58), "r": 40.0, "i": "crouch", "on": p.crouched},
		"taser": {"c": Vector2(e.x - 262, e.y - 408), "r": 36.0, "i": "taser", "on": p.cur == "taser", "n": str(p.guns.taser.n), "off": p.guns.taser.n + p.guns.taser.mags == 0},
		"torch": {"c": Vector2(e.x - 158, e.y - 408), "r": 32.0, "i": "torch", "on": p.torch_on},
		"nv": {"c": Vector2(e.x - 158, e.y - 492), "r": 32.0, "i": "nv", "on": p.nv},
		"mask": {"c": Vector2(e.x - 256, e.y - 492), "r": 32.0, "i": "mask", "on": p.masked},
		"gas": {"c": Vector2(e.x - 58, e.y - 492), "r": 34.0, "i": "gas", "n": str(p.gases), "off": p.gases == 0},
		"pause": {"c": Vector2(e.x - 30, s.position.y + 32), "r": 28.0, "i": "pause"}}
	if g.snipe: # the long rifle has other needs than a house
		for k in ["bang", "fire2", "gas", "mask"]: btn.erase(k)
		btn["prone"] = {"c": Vector2(e.x - 58, e.y - 306), "r": 40.0, "i": "prone", "on": p.prone}
		if p.W[p.cur].zoom > 1.0 and p.ads_k > 0.8: btn["breath"] = {"c": Vector2(s.position.x + 96, s.position.y + 270), "r": 56.0, "i": "breath", "on": p.hold_b, "l": "LUFT ANHALTEN", "p": p.breath if p.breath < 1.0 else 0.0}
		elif p.hold_b and not fingers.values().has("breath"): p.hold_b = false
	if g.snipe and p.long_gun() and p.ads_k > 0.8: # in the glass: zoom, turret and rangefinder instead of the rest
		for k in ["shout", "swap", "taser", "torch", "nv", "run"]: btn.erase(k)
		var top: float = s.position.y + 172.0
		btn["zoom_out"] = {"c": Vector2(e.x - 220, top), "r": 38.0, "i": "minus"}; btn["zoom_in"] = {"c": Vector2(e.x - 58, top), "r": 38.0, "i": "plus"}
		btn["elev_down"] = {"c": Vector2(e.x - 220, top + 100), "r": 38.0, "i": "minus"}; btn["elev_up"] = {"c": Vector2(e.x - 58, top + 100), "r": 38.0, "i": "plus"}
		btn["measure"] = {"c": Vector2(s.position.x + 286, s.position.y + 270), "r": 48.0, "i": "range", "l": "MESSEN", "on": p.measuring > 0.0}
	if not g.team.alive().is_empty(): btn["team"] = {"c": Vector2(s.position.x + 78, e.y - 404), "r": 40.0, "i": "team", "on": menu_t > 0.0, "l": "TEAM"}
	if not Loadout.has_nv(): btn.erase("nv")
	if not Loadout.has_mask(): btn.erase("mask")
	var x := s.get_center().x; var y := e.y - 132.0
	if menu_t > 0.0 and btn.has("team"):
		for i in Team.MENU.size():
			var q: Array = Team.MENU[i]; var nd: bool = q[0] in ["bang", "side", "clear"] and g.team_door == null and not (q[0] == "clear" and g.team.phase == "ready"); var bx := Rect2(s.position.x + 150 + (i % 2) * 252, e.y - 500 + (i / 2) * 66, 244, 58)
			btn["m_" + q[0]] = {"c": bx.get_center(), "r": 0.0, "i": "", "box": bx, "t": g.team.label(i), "off": nd, "on": q[0] == g.team.order and g.team.phase == "" or q[0] == "less" and g.team.less or q[0] == "quiet" and g.team.quiet or q[0] == "flank" and g.team.phase in ["flank", "ready"]}
	if not g.use.is_empty(): btn["use"] = {"c": Vector2(x, y), "r": 50.0, "i": "shout" if g.use.k == "rep" else "press" if g.use.k in ["obj", "none"] else "hand", "l": g.use.t, "p": g.use_t}
	elif d and p.peek == null:
		btn["d_open"] = {"c": Vector2(x - 118, y), "r": 46.0, "i": "door", "l": "SCHLIESSEN" if d.is_open() else "ÖFFNEN"}
		if not d.is_open(): btn["d_peek"] = {"c": Vector2(x, y), "r": 46.0, "i": "eye", "l": "SPÄHEN"}; btn["d_ram"] = {"c": Vector2(x + 118, y), "r": 46.0, "i": "ram", "l": "RAMMEN"}
		if not d.is_open() and p.charges > 0 and not d.armed: btn["d_charge"] = {"c": Vector2(x + 236, y), "r": 46.0, "i": "charge", "l": "SPRENGEN", "n": str(p.charges)}
	elif p.peek: btn["d_peek"] = {"c": Vector2(x, y), "r": 46.0, "i": "eye", "l": "ZURÜCK", "on": true}

	if g.city and g._end_t < 0.0:
		if g.city.at_van(): btn["end"] = {"c": Vector2(x - 236, y), "r": 46.0, "i": "door", "l": "ABFAHREN"}
	elif g.goals_met and g._end_t < 0.0: btn["end"] = {"c": Vector2(x - 236, y), "r": 46.0, "i": "door", "l": "BEENDEN"}

# ---------- input ----------
func _input(ev: InputEvent) -> void:
	if g == null or paused or g.over: return
	if ev is InputEventScreenTouch:
		touch = true
		if ev.pressed: _down(ev.index, ev.position)
		else: _up(ev.index)
	elif ev is InputEventScreenDrag:
		var r: String = fingers.get(ev.index, "")
		if r == "stick": stick = (ev.position - stick0).limit_length(88.0) / 88.0; g.player.move_in = stick if stick.length() > 0.14 else Vector2.ZERO
		elif r in ["look", "fire", "ads", "d_peek", "run"]: g.player.look(ev.relative)
	elif touch: return
	elif ev is InputEventMouseMotion and Input.mouse_mode == Input.MOUSE_MODE_CAPTURED: g.player.look(ev.relative * 0.6)
	elif ev is InputEventKey and ev.physical_keycode in [KEY_PAGEUP, KEY_PAGEDOWN]:
		if ev.pressed and g.snipe: g.player.elev_by(1 if ev.physical_keycode == KEY_PAGEUP else -1)
	elif ev is InputEventMouseButton:
		if ev.pressed and g.snipe and g.player.ads and ev.button_index in [MOUSE_BUTTON_WHEEL_UP, MOUSE_BUTTON_WHEEL_DOWN]: g.player.zoom_by(1 if ev.button_index == MOUSE_BUTTON_WHEEL_UP else -1)
		if ev.button_index == MOUSE_BUTTON_LEFT: g.player.fire_held = ev.pressed
		elif ev.button_index == MOUSE_BUTTON_RIGHT and ev.pressed: g.player.act("ads")
	elif ev is InputEventKey and not ev.echo:
		var k: Key = ev.physical_keycode
		if k == KEY_E:
			g.use_held = ev.pressed
			if ev.pressed and g.use.is_empty(): g.door_action("open")
		elif k == KEY_V: g.set_peek(ev.pressed)
		elif ev.pressed and menu_t > 0.0 and k >= KEY_0 and k <= KEY_9: pick_order(Team.MENU[wrapi(k - KEY_1, 0, 10)][0])
		elif ev.pressed:
			match k:
				KEY_R: g.player.act("reload")
				KEY_F: g.player.act("shout")
				KEY_C, KEY_CTRL: g.player.act("crouch")
				KEY_Z: if g.snipe: g.player.act("prone")
				KEY_G: g.player.act("bang")
				KEY_Q: g.player.act("swap")
				KEY_T: g.player.act("torch")
				KEY_4: g.player.act("taser")
				KEY_5: g.player.act("gas")
				KEY_N: g.player.act("nv")
				KEY_M: g.player.act("mask")
				KEY_H: g.player.act("team")
				KEY_J: g.team.command("clear")
				KEY_X:
					if g.city: g.city.leave()
					else: g.end_mission()
				KEY_TAB: if g.city: g.city.next()
				KEY_B, KEY_L:
					if g.snipe: g.player.measure()
					else: g.door_action("ram")
				KEY_K: g.door_action("charge")
				KEY_ESCAPE: pause_pressed.emit()

var _held := 0.0
var _next_tick := 0.0
var menu_t := 0.0            ## the team menu closes by itself
func toggle_menu() -> void: menu_t = 0.0 if menu_t > 0.0 or g.team.alive().is_empty() else 9.0
func pick_order(k: String) -> void: menu_t = 0.0; g.team.command(k)

func _down(i: int, p: Vector2) -> void:
	var order := btn.keys(); order.reverse() # the menu lies on top
	for k in order:
		if btn[k].box.grow(3.0).has_point(p) if btn[k].has("box") else p.distance_to(btn[k].c) < btn[k].r * 1.18:
			fingers[i] = k
			if k.begins_with("m_"): pick_order(k.substr(2)); return
			match k:
				"fire", "fire2": g.player.fire_held = true; fingers[i] = "fire"
				"use": g.use_held = true
				"breath": g.player.hold_b = true
				"zoom_in": g.player.zoom_by(1)
				"zoom_out": g.player.zoom_by(-1)
				"elev_up", "elev_down": g.player.elev_by(1 if k == "elev_up" else -1); _held = 0.0; _next_tick = 0.45
				"measure": g.player.measure()
				"d_open": g.door_action("open")
				"d_ram": g.door_action("ram")
				"d_charge": g.door_action("charge")
				"d_peek": g.set_peek(true)
				"end":
					if g.city: g.city.leave()
					else: g.end_mission()
				"pause": pause_pressed.emit()
				_: g.player.act(k)
			return
	if g.city and Rect2(_safe().position + Vector2(356, 8), Vector2(84, 110) * MAP).has_point(p): fingers[i] = ""; g.city.next(); return
	if p.x < draw.get_viewport_rect().size.x * 0.42 and not fingers.values().has("stick"):
		fingers[i] = "stick"; stick0 = p; stick = Vector2.ZERO
	else: fingers[i] = "look"

func _up(i: int) -> void:
	var r: String = fingers.get(i, ""); fingers.erase(i)
	match r:
		"stick": stick = Vector2.ZERO; g.player.move_in = Vector2.ZERO
		"fire": g.player.fire_held = fingers.values().has("fire")
		"use": g.use_held = false
		"breath": g.player.hold_b = false
		"run": g.player.run_key = false
		"d_peek": g.set_peek(false)

func release_all() -> void:
	fingers.clear(); stick = Vector2.ZERO; g.player.move_in = Vector2.ZERO; g.player.fire_held = false; g.player.hold_b = false; g.player.run_key = false; g.use_held = false; g.set_peek(false)

func _process(dt: float) -> void:
	if g == null or g.player == null: return
	sub_t -= dt; menu_t -= dt; hit = move_toward(hit, 0.0, dt * 5.0)
	var p := g.player; var m := fx.material as ShaderMaterial
	m.set_shader_parameter("hurt", p.hurt); m.set_shader_parameter("hurt_dir", p.hurt_dir); m.set_shader_parameter("low", (1.0 if p.hp <= 0 else 0.7 + 0.3 * sin(g.time * 5.0)) if p.hp < 60 else 0.0); m.set_shader_parameter("flash", p.flash); m.set_shader_parameter("peek", 1.0 if p.peek else 0.0)
	m.set_shader_parameter("nv", 1.0 if p.nv and p.hp > 0 else 0.0); _mk = move_toward(_mk, 1.0 if p.masked else 0.0, dt * 4.0); m.set_shader_parameter("mask", _mk); m.set_shader_parameter("tears", p.choke); var vs := draw.get_viewport_rect().size; m.set_shader_parameter("asp", vs.x / vs.y)
	_rush(dt)
	if g.over: return
	if not touch and g.snipe: p.hold_b = Input.is_physical_key_pressed(KEY_SHIFT) and p.ads
	if not touch and not g.hold_input: p.run_key = Input.is_physical_key_pressed(KEY_SHIFT)
	if not touch and not g.hold_input: p.move_in = Vector2(float(Input.is_physical_key_pressed(KEY_D)) - float(Input.is_physical_key_pressed(KEY_A)), float(Input.is_physical_key_pressed(KEY_S)) - float(Input.is_physical_key_pressed(KEY_W))).limit_length(1.0)
	var turn := int(fingers.values().has("elev_up")) - int(fingers.values().has("elev_down"))
	if turn != 0: # held: it keeps clicking, faster after a while
		_held += dt
		if _held >= _next_tick: g.player.elev_by(turn); _next_tick += 0.12 if _held < 1.5 else 0.045
	_layout(); draw.queue_redraw()

# ---------- drawing ----------
func txt(pos: Vector2, t: String, sz: int, col := INK, al := HORIZONTAL_ALIGNMENT_LEFT, f: Font = null) -> void:
	if f == null: f = F
	var w := f.get_string_size(t, HORIZONTAL_ALIGNMENT_LEFT, -1, sz).x; var o := pos
	if al == HORIZONTAL_ALIGNMENT_CENTER: o.x -= w * 0.5
	elif al == HORIZONTAL_ALIGNMENT_RIGHT: o.x -= w
	draw.draw_string_outline(f, o, t, HORIZONTAL_ALIGNMENT_LEFT, -1, sz, 6, Color(0, 0, 0, 0.55 * col.a)); draw.draw_string(f, o, t, HORIZONTAL_ALIGNMENT_LEFT, -1, sz, col)

## the picture through a magnifying scope: black tube, thin cross with range marks
func _scope(c: Vector2, zoom: float) -> void:
	var r := c.y * 0.90; var bl := Color(0, 0, 0, 1); draw.draw_arc(c, r + 1500.0, 0, TAU, 96, bl, 3000.0); draw.draw_arc(c, r - 9.0, 0, TAU, 96, Color(0, 0, 0, 0.45), 20.0, true); draw.draw_arc(c, r - 26.0, 0, TAU, 96, Color(0, 0, 0, 0.18), 22.0, true)
	var k := Color(0, 0, 0, 0.85)
	if g.player.W[g.player.cur].has("steps"): _mil(c, r); return
	for a in 4: var d := Vector2.from_angle(a * PI / 2); draw.draw_line(c + d * r * 0.42, c + d * r, k, 7.0); draw.draw_line(c + d * 16, c + d * r * 0.42, k, 2.0, true)
	for i in range(1, 5): draw.draw_line(c + Vector2(-9, i * 8.0 * zoom), c + Vector2(9, i * 8.0 * zoom), k, 2.0, true)
	draw.draw_circle(c, 5.0, Color(1, 0.15, 0.08, 0.25)); draw.draw_circle(c, 2.4, Color(1, 0.25, 0.15))

## the long rifle's glass: a mil cross, true to scale at every zoom (1 mil = 1 m at 1000 m), and what he has dialled
func _mil(c: Vector2, r: float) -> void:
	var p := g.player; var w: Dictionary = p.W[p.cur]; var ppm := draw.get_viewport_rect().size.y * 0.5 / tan(deg_to_rad(float(w.fov)) * 0.5) * 0.001
	var dark := Color(0, 0, 0, 0.92); var halo := Color(0.62, 0.72, 0.62, 0.17); var end := maxf(12.0 * ppm, r * 0.5)
	var line := func(a: Vector2, b: Vector2): draw.draw_line(a, b, halo, 3.0); draw.draw_line(a, b, dark, 1.0)
	var digit := func(at: Vector2, n: int): draw.draw_string_outline(FM, at, str(n), HORIZONTAL_ALIGNMENT_CENTER, 24.0, 13, 3, halo); draw.draw_string(FM, at, str(n), HORIZONTAL_ALIGNMENT_CENTER, 24.0, 13, dark)
	for d in [Vector2.LEFT, Vector2.RIGHT, Vector2.UP, Vector2.DOWN]:
		line.call(c + d * 2.0, c + d * end); draw.draw_line(c + d * end, c + d * r, dark, 6.0)
	draw.draw_circle(c, 1.0, dark)
	var step := 0.5 if w.zoom >= 15.0 else 1.0
	if step * ppm < 4.0: step = 2.0
	var every := 2 if ppm * 2.0 >= 9.0 else 4
	for arm in [[Vector2.DOWN, 10.0], [Vector2.LEFT, 5.0], [Vector2.RIGHT, 5.0]]:
		var d: Vector2 = arm[0]; var n := d.orthogonal(); var m := step
		while m <= float(arm[1]) + 0.01:
			var whole := absf(m - roundf(m)) < 0.01; var num := whole and int(roundf(m)) % every == 0; var h := 6.0 if num else (4.0 if whole else 2.0); var at := c + d * m * ppm
			line.call(at - n * h, at + n * h)
			if num and d == Vector2.DOWN: digit.call(at + Vector2(-33.0 if int(m) % (every * 2) else 9.0, 4.0), int(roundf(m))) # left and right in turn
			elif num and ppm * every >= 14.0: digit.call(at + Vector2(-12.0, 20.0), int(roundf(m)))
			m += step
	var x := c + Vector2(r * 0.30, r * 0.50); var col := Color(0.75, 0.95, 0.8, 0.9)
	if not touch: txt(x, "%d×   Höhe %s" % [int(w.zoom), _num(p.elev)], 23, col, HORIZONTAL_ALIGNMENT_LEFT, FM)
	txt(x + Vector2(0, 28), "misst …" if p.measuring > 0.0 else ("Entf. – m" if p.range_m < 0.0 else "Entf. %d m" % p.range_m), 25, col, HORIZONTAL_ALIGNMENT_LEFT, FM)
	if p.solution != "" and Sniper.computer: txt(c + Vector2(0, r * 0.71), p.solution, 23, AMB, HORIZONTAL_ALIGNMENT_CENTER, FM)
	if p.breath < 0.99: draw.draw_line(c + Vector2(-90, r * 0.8), c + Vector2(90, r * 0.8), Color(0, 0, 0, 0.5), 8.0); draw.draw_line(c + Vector2(-90, r * 0.8), c + Vector2(-90 + 180 * p.breath, r * 0.8), WARN if p._spent > 0.0 else Color(0.75, 0.95, 0.8, 0.8), 5.0)
	if not Sniper.computer: # the range card from his notebook
		var o := Vector2(c.x - r - 116, c.y + 42); draw.draw_rect(Rect2(o + Vector2(-12, -24), Vector2(122, 170)), Color(0.05, 0.06, 0.07, 0.8)); txt(o, "Höhe (mil)", 20, AMB, HORIZONTAL_ALIGNMENT_LEFT, FM)
		var i := 1
		for q in Sniper.card(w): txt(o + Vector2(0, i * 27), "%d m" % q[0], 21, INK, HORIZONTAL_ALIGNMENT_LEFT, FM); txt(o + Vector2(98, i * 27), _num(q[1]), 21, INK, HORIZONTAL_ALIGNMENT_RIGHT, FM); i += 1

static func _num(v: float) -> String: return ("%.1f" % v).replace(".", ",")

## what his hand anemometer says: the wind where he is, seen from where he looks
func _anemometer(s: Rect2) -> void:
	var p := g.player; var w := g.snipe.wind(p.position); var f := Vector2(-sin(p.yaw), -cos(p.yaw)); var v := Vector2(w.x, w.z); var a := atan2(v.dot(Vector2(-f.y, f.x)), v.dot(f))
	var at := Vector2(s.end.x - 346, s.position.y + 92); var d := Vector2.UP.rotated(a); var n := d.orthogonal()
	draw.draw_circle(at, 30.0, Color(0.03, 0.045, 0.06, 0.55)); draw.draw_arc(at, 30.0, 0, TAU, 40, Color(INK, 0.3), 2.0, true)
	draw.draw_line(at - d * 19, at + d * 10, INK, 4.0, true); draw.draw_colored_polygon(PackedVector2Array([at + d * 23, at + d * 6 + n * 10, at + d * 6 - n * 10]), INK)
	txt(at + Vector2(0, 55), _num(w.length()) + " m/s", 24, INK, HORIZONTAL_ALIGNMENT_CENTER, FM)

func _paint() -> void:
	var s := _safe(); var p := g.player; var c := draw.get_viewport_rect().size * 0.5
	if p.hp <= 0: return
	# aim
	if p.peek == null:
		var w: Dictionary = p.W[p.cur]
		if w.zoom > 1.0 and p.ads_k > 0.9: _scope(c, w.zoom)
		elif p.ads_k > 0.85:
			if w.optic_id == "holo": draw.draw_arc(c, 27.0, 0, TAU, 48, Color(1, 0.22, 0.12, 0.85), 2.4, true); for a in 4: var d := Vector2.from_angle(a * PI / 2); draw.draw_line(c + d * 27, c + d * 34, Color(1, 0.22, 0.12, 0.85), 2.4, true)
			if w.optic_id != "iron": draw.draw_circle(c, 5.0, Color(1, 0.15, 0.08, 0.25)); draw.draw_circle(c, 2.4, Color(1, 0.25, 0.15))
		elif w.laser_on and p.reload_t <= 0.0 and not p.sprinting: draw.draw_circle(c, 7.0, Color(1, 0.1, 0.05, 0.22)); draw.draw_circle(c, 2.8, Color(1, 0.2, 0.12))
		elif p.ads_k < 0.4: draw.draw_circle(c, 2.6, Color(0, 0, 0, 0.35)); draw.draw_circle(c, 1.7, Color(1, 1, 1, 0.7))
		if hit > 0.0: for a in 4: var d := Vector2.from_angle(PI / 4 + a * PI / 2); draw.draw_line(c + d * 9, c + d * 17, Color(1, 1, 1, hit), 2.0, true)
	if g.snipe: _paint_snipe(c, s); _anemometer(s)
	elif g.op: _marker(g.op.aim_point(), c, s)
	elif g.city: _marker(g.city.aim_point(), c, s); _map(Vector2(s.position.x + 356, s.position.y + 8))
	# goals
	var y := s.position.y + 24.0
	if g.op: txt(Vector2(s.position.x, y), g.op.title(), 23, AMB); y += 30.0
	for q in g.goal_list():
		var col := Color(0.6, 0.85, 0.65, 0.9) if q[2] else (WARN if q[3] else INK)
		var o := Vector2(s.position.x, y)
		draw.draw_rect(Rect2(o + Vector2(0, -13), Vector2(13, 13)), Color(col, 0.9), q[2], -1.0 if q[2] else 2.0)
		txt(o + Vector2(24, 0), q[0], 23, col); txt(o + Vector2(190, 0), q[1], 23, Color(col, 0.75), HORIZONTAL_ALIGNMENT_LEFT, FM); y += 30.0
	var open := g.unreported().size(); var ln := 0 if g.snipe else g.props.loose().filter(func(q): return q.pos.distance_to(p.position) < 18.0).size() if g.city else g.props.loose().size()
	if ln > 0: txt(Vector2(s.position.x + 24, y), "Waffen offen: %d" % ln, 23, AMB); y += 30.0
	if open > 0: txt(Vector2(s.position.x + 24, y), "Noch zu melden: %d" % open, 23, AMB)
	# the team
	if not g.team.mates.is_empty():
		if open > 0: y += 30.0
		if not g.team.alive().is_empty(): txt(Vector2(s.position.x, y), "Team " + g.team.status(), 21, DIM, HORIZONTAL_ALIGNMENT_LEFT, FM); y += 26.0
		for m in g.team.mates: if not m.alive() or m.hp < 100.0: txt(Vector2(s.position.x, y), m.call_name + (" ausgefallen" if not m.alive() else " verletzt"), 21, WARN, HORIZONTAL_ALIGNMENT_LEFT, FM); y += 26.0
	# clocks
	if g.snipe: _snipe_clock(c, s)
	elif g.city:
		if g.alarm_on: txt(Vector2(c.x, s.position.y + 26), "ALARM", 26, WARN if fmod(g.time, 1.0) < 0.6 else Color(WARN, 0.5), HORIZONTAL_ALIGNMENT_CENTER)
		var yy := s.position.y + 56.0
		for j in g.city.clocks(): txt(Vector2(c.x, yy), "%s: %s %s" % [j.name, {"bomb": "Bombe", "evidence": "Beweise", "hostages": "Geiseln", "capture": "Flucht"}[j.type], _clock(j.t)], 25, WARN if j.t < 40.0 else INK, HORIZONTAL_ALIGNMENT_CENTER); yy += 28.0
	elif g.alarm_on:
		var x := c.x; txt(Vector2(x, s.position.y + 26), "ALARM", 26, WARN if fmod(g.time, 1.0) < 0.6 else Color(WARN, 0.5), HORIZONTAL_ALIGNMENT_CENTER)
		var t := []
		if g.burn_risk(): t.append("Beweise " + _clock(g.evidence_t))
		if g.vip_risk(): t.append("Flucht " + _clock(g.escape_t))
		if g.hostage_risk(): t.append("Geiseln " + _clock(g.hostage_t))
		txt(Vector2(x, s.position.y + 56), "     ".join(t), 25, INK, HORIZONTAL_ALIGNMENT_CENTER)
	if g.op: var yy := s.position.y + (86.0 if g.alarm_on else 34.0); for q in g.op.clocks(): txt(Vector2(c.x, yy), "%s %s" % [q[0], _clock(q[1])], 30, WARN if q[1] < 40.0 else AMB, HORIZONTAL_ALIGNMENT_CENTER); yy += 32.0
	if g.op == null and g.city == null and not g._open("bomb").is_empty(): txt(Vector2(c.x, s.position.y + (86 if g.alarm_on else 34)), "Bombe " + _clock(g.bomb_t), 32, WARN if g.bomb_t < 60 else AMB, HORIZONTAL_ALIGNMENT_CENTER)
	# weapon state, top right, beside pause
	var gx := s.end.x - 84.0; var gn := p.gun(); var low: bool = gn.n <= p.W[p.cur].mag * 0.25
	var nw := F.get_string_size(str(gn.n), HORIZONTAL_ALIGNMENT_LEFT, -1, 48).x
	txt(Vector2(gx, s.position.y + 42), str(gn.n), 48, WARN if low else INK, HORIZONTAL_ALIGNMENT_RIGHT)
	for i in gn.mags: draw.draw_rect(Rect2(gx - nw - 24 - i * 13, s.position.y + 14, 8, 26), Color(INK, 0.8))
	for i in int(Game.T.player.armor):
		var o := Vector2(gx - 22 - i * 30, s.position.y + 58); var pts := PackedVector2Array([o, o + Vector2(22, 0), o + Vector2(22, 15), o + Vector2(11, 25), o + Vector2(0, 15)])
		if i < p.armor: draw.draw_colored_polygon(pts, Color(0.62, 0.74, 0.82, 0.9))
		else: pts.append(o); draw.draw_polyline(pts, Color(INK, 0.35), 2.0, true)
	if p.hp < 100: txt(Vector2(gx, s.position.y + 108), "VERWUNDET", 22, WARN, HORIZONTAL_ALIGNMENT_RIGHT)
	if p.reload_t > 0: txt(c + Vector2(0, 70), "Magazinwechsel", 22, DIM, HORIZONTAL_ALIGNMENT_CENTER)
	elif gn.n == 0: txt(c + Vector2(0, 70), "Leer" if gn.mags == 0 else "Nachladen", 24, WARN, HORIZONTAL_ALIGNMENT_CENTER)
	if sub_t > 0.0:
		var a := clampf(sub_t * 2.0, 0, 1); var w := F.get_string_size(subs, HORIZONTAL_ALIGNMENT_LEFT, -1, 27).x; var yy := s.end.y - 24.0
		draw.draw_rect(Rect2(c.x - w * 0.5 - 14, yy - 28, w + 28, 38), Color(0, 0, 0, 0.45 * a)); txt(Vector2(c.x, yy), subs, 27, Color(INK, a), HORIZONTAL_ALIGNMENT_CENTER, FM)
	if touch: _paint_touch()
	else:
		if menu_t > 0.0: for i in Team.MENU.size(): txt(Vector2(s.position.x, s.end.y - 310 + i * 30), "%d  %s" % [(i + 1) % 10, g.team.label(i)], 24, INK)
		var h := ""
		if not g.use.is_empty(): h = "E halten: " + String(g.use.t).capitalize()
		elif g.door_use: h = "E öffnen/schließen   V spähen   B rammen   K sprengen"
		if h != "": txt(c + Vector2(0, 120), h, 24, INK, HORIZONTAL_ALIGNMENT_CENTER)
		if not g.use.is_empty() and g.use_t > 0: draw.draw_arc(c, 30, -PI / 2, -PI / 2 + TAU * g.use_t, 40, AMB, 5, true)

## the place to go to, with its distance
func _marker(a: Array, c: Vector2, s: Rect2) -> void:
	var p := g.player; var cam := p.cam
	if not a.is_empty() and p.ads_k < 0.5:
		var w: Vector3 = a[0] + Vector3(0, 1.2, 0); var l := cam.global_transform.affine_inverse() * w; var o := cam.unproject_position(w) if l.z < -0.2 else Vector2(-1.0 if l.x < 0 else 9999.0, c.y)
		o.x = clampf(o.x, s.position.x + 260, s.end.x - 470); o.y = clampf(o.y, s.position.y + 110, s.end.y - 260)
		draw.draw_polyline(PackedVector2Array([o + Vector2(0, -9), o + Vector2(9, 0), o + Vector2(0, 9), o + Vector2(-9, 0), o + Vector2(0, -9)]), AMB, 2.5, true); txt(o + Vector2(0, 34), "%s %d m" % [a[1], Sniper.flat(p.position, a[0])], 22, AMB, HORIZONTAL_ALIGNMENT_CENTER, FM)

## the quarter from above: houses, jobs, the van and where you look
const MAP := 1.62
var _houses: Array = []
func _map(o: Vector2) -> void:
	if _houses.is_empty(): for h in GameAssets.level.houses: _houses.append(Rect2((h[0] + 3.0) * MAP, h[1] * MAP, (h[2] - h[0]) * MAP, (h[3] - h[1]) * MAP))
	draw.draw_rect(Rect2(o, Vector2(84, 110) * MAP), Color(0.02, 0.03, 0.04, 0.62)); var at := func(v: Vector3) -> Vector2: return o + Vector2(v.x + 3.0, v.z) * MAP
	for h in _houses: draw.draw_rect(Rect2(o + h.position, h.size), Color(INK, 0.26))
	for i in g.city.jobs.size():
		var j: Dictionary = g.city.jobs[i]; var q: Vector2 = at.call(j.door); var col := Color(0.6, 0.85, 0.65) if j.st == "done" else (Color(WARN, 0.7) if j.st == "lost" else AMB)
		draw.draw_circle(q, 5.0 if i == g.city.pick and j.st == "open" else 3.4, col); if i == g.city.pick and j.st == "open": draw.draw_arc(q, 8.0, 0, TAU, 20, Color(AMB, 0.8), 1.6, true)
	var w: Vector2 = at.call(g.city.van); draw.draw_rect(Rect2(w - Vector2(3, 4), Vector2(6, 8)), Color(0.45, 0.7, 1.0))
	var me: Vector2 = at.call(g.player.position); var f := Vector2(-sin(g.player.yaw), -cos(g.player.yaw)); var r := f.orthogonal(); draw.draw_colored_polygon(PackedVector2Array([me + f * 8.0, me - f * 5.0 + r * 5.0, me - f * 5.0 - r * 5.0]), INK)

## where to go, how visible you are, and who is about to notice
func _paint_snipe(c: Vector2, s: Rect2) -> void:
	var n := g.snipe; var p := g.player; _marker(n.aim_point(), c, s)
	for e in g.enemies:
		if not e.active() or (e.meter < 0.12 and e.st != Enemy.S.FIGHT) or e.info.has("civ") and g.alarm_on: continue
		var f := Vector3(e.position.x - p.position.x, 0, e.position.z - p.position.z); var an := -PI / 2 - angle_difference(p.yaw, atan2(-f.x, -f.z)); var full := e.st == Enemy.S.FIGHT; var r := 168.0
		if not full and e.sees == false and e.meter < 0.3: continue
		var col := WARN if full or e.meter > 0.75 else (AMB if e.meter > 0.36 else Color(INK, 0.6)); draw.draw_arc(c, r, an - 0.17, an + 0.17, 14, Color(0, 0, 0, 0.45), 11.0, true); var k: float = 0.17 * (1.0 if full else clampf(e.meter, 0.12, 1.0)); draw.draw_arc(c, r, an - k, an + k, 14, col, 6.0, true)
func _snipe_clock(c: Vector2, s: Rect2) -> void:
	var n := g.snipe; var x := clampf(n.exposure() * 1.25, 0.0, 1.0); _vis = lerpf(_vis, x, 0.12); var o := Vector2(c.x, s.position.y + 26)
	var col := Color(0.62, 0.86, 0.68) if _vis < 0.14 else (AMB if _vis < 0.42 else WARN)
	if g.player.ads_k < 0.9:
		_icon("eye", o + Vector2(-104, -7), 17.0, Color(col, 0.95)); draw.draw_rect(Rect2(o.x - 74, o.y - 12, 170, 9), Color(0, 0, 0, 0.5)); draw.draw_rect(Rect2(o.x - 74, o.y - 12, 170 * maxf(0.04, _vis), 9), col)
		txt(Vector2(o.x + 10, o.y + 22), "Verborgen" if _vis < 0.14 else ("Schwer zu sehen" if _vis < 0.42 else "Gut zu sehen"), 21, Color(INK, 0.75), HORIZONTAL_ALIGNMENT_CENTER, FM)
	var t := ""; var tc := INK
	if n.killed: t = "Sie suchen dich" if g.alarm_on else ""; tc = WARN
	elif n.leaving: t = "Das Ziel flieht"; tc = WARN
	else: t = "Abfahrt " + _clock(n.depart); tc = WARN if n.depart < 60.0 else INK
	if t != "": txt(Vector2(c.x + 10, s.position.y + (82 if g.player.ads_k < 0.9 else 30)), t, 26, tc, HORIZONTAL_ALIGNMENT_CENTER)
var _vis := 0.5
var _mk := 0.0

static func clock(t: float) -> String: t = maxf(0, t); return "%d:%02d" % [int(t) / 60, int(t) % 60]
func _clock(t: float) -> String: t = maxf(0, t); return "%d:%02d" % [int(t) / 60, int(t) % 60]

func _paint_touch() -> void:
	var s := _safe(); var b0 := Vector2(s.position.x + 150, s.end.y - 142)
	var act := fingers.values().has("stick"); var b := stick0 if act else b0
	draw.draw_arc(b, 88, 0, TAU, 64, Color(INK, 0.30 if act else 0.18), 2.5, true); draw.draw_circle(b + stick * 88.0, 34, Color(INK, 0.32 if act else 0.14))
	for k in btn:
		var q: Dictionary = btn[k]; var dn: bool = fingers.values().has(k) or (k == "fire" and g.player.fire_held); var on: bool = q.get("on", false); var a := 0.30 if q.get("off", false) else 0.92
		var hotk: bool = k in ["use", "d_open", "d_peek", "d_ram"]
		if q.has("box"):
			draw.draw_rect(q.box, Color(0.03, 0.045, 0.06, 0.78)); if on: draw.draw_rect(q.box, Color(AMB, 0.22))
			draw.draw_rect(q.box, Color(AMB if on else INK, 0.7 if on else 0.28), false, 2.0); txt(q.c + Vector2(0, 8), q.t, 23, Color(INK, 0.38 if q.off else 0.95), HORIZONTAL_ALIGNMENT_CENTER); continue
		draw.draw_circle(q.c, q.r, Color(0.03, 0.045, 0.06, 0.55 if hotk else 0.36)); if dn or on: draw.draw_circle(q.c, q.r, Color(INK, 0.20))
		draw.draw_arc(q.c, q.r, 0, TAU, 56, Color(AMB if hotk else INK, 0.75 if hotk else (0.6 if on else 0.32)), 2.5, true)
		if q.get("p", 0.0) > 0.0: draw.draw_arc(q.c, q.r + 7, -PI / 2, -PI / 2 + TAU * q.p, 48, AMB, 7, true)
		_icon(q.i, q.c, q.r * 0.52, Color(INK, a))
		if q.has("l"): txt(q.c + Vector2(0, q.r + 24), q.l, 20, INK, HORIZONTAL_ALIGNMENT_CENTER)
		if q.has("n"): txt(q.c + Vector2(q.r * 0.72, q.r * 0.9), q.n, 22, Color(INK, a), HORIZONTAL_ALIGNMENT_CENTER)
	if btn.has("zoom_in"): # what the two pairs turn
		for q in [["zoom_in", "%d×" % int(g.player.W.rifle.zoom)], ["elev_up", "Höhe " + _num(g.player.elev)]]: txt(Vector2(btn[q[0]].c.x - 81, btn[q[0]].c.y + 8), q[1], 22, INK, HORIZONTAL_ALIGNMENT_CENTER)

func _icon(i: String, c: Vector2, r: float, col: Color) -> void:
	var w := maxf(2.5, r * 0.11); var L := func(a: Array, cl := false):
		var p := PackedVector2Array(); for q in a: p.append(c + Vector2(q[0], q[1]) * r)
		if cl: p.append(p[0])
		draw.draw_polyline(p, col, w, true)
	var P := func(a: Array):
		var p := PackedVector2Array(); for q in a: p.append(c + Vector2(q[0], q[1]) * r)
		draw.draw_colored_polygon(p, col)
	match i:
		"fire": P.call([[-0.28, 0.85], [-0.28, -0.25], [-0.16, -0.7], [0, -0.95], [0.16, -0.7], [0.28, -0.25], [0.28, 0.85]]); draw.draw_line(c + Vector2(-0.36, 0.55) * r, c + Vector2(0.36, 0.55) * r, Color(0, 0, 0, 0.55), w)
		"ads":
			draw.draw_arc(c, r * 0.72, 0, TAU, 40, col, w, true)
			for a in 4: var d := Vector2.from_angle(a * PI / 2); draw.draw_line(c + d * r * 0.45, c + d * r * 1.05, col, w, true)
			draw.draw_circle(c, w * 0.8, col)
		"reload": draw.draw_arc(c, r * 0.78, -PI * 0.35, PI * 1.25, 36, col, w, true); P.call([[0.12, -0.98], [0.78, -0.72], [0.22, -0.32]]); P.call([[-0.15, -0.38], [0.12, -0.38], [0.3, 0.38], [0.02, 0.42]])
		"shout":
			P.call([[-0.85, -0.22], [-0.42, -0.22], [0.12, -0.62], [0.12, 0.62], [-0.42, 0.22], [-0.85, 0.22]])
			for k in 2: draw.draw_arc(c + Vector2(0.15, 0) * r, r * (0.42 + k * 0.32), -0.75, 0.75, 16, col, w, true)
		"bang": P.call([[-0.34, -0.38], [0.34, -0.38], [0.34, 0.9], [-0.34, 0.9]]); P.call([[-0.18, -0.68], [0.18, -0.68], [0.18, -0.42], [-0.18, -0.42]]); L.call([[0.18, -0.62], [0.58, -0.5], [0.58, 0.2]]); draw.draw_arc(c + Vector2(-0.42, -0.72) * r, r * 0.2, 0, TAU, 20, col, w * 0.8, true)
		"swap": P.call([[-0.95, -0.55], [0.75, -0.55], [0.75, -0.25], [-0.28, -0.25], [-0.42, 0.18], [-0.72, 0.18], [-0.62, -0.25], [-0.95, -0.25]]); L.call([[-0.5, 0.68], [0.75, 0.68]]); L.call([[0.45, 0.42], [0.75, 0.68], [0.45, 0.94]])
		"taser": P.call([[0.18, -0.98], [-0.52, 0.14], [-0.06, 0.14], [-0.2, 0.98], [0.52, -0.2], [0.06, -0.2]])
		"team":
			for q in [[-0.52, 0.1, 0.8], [0.52, 0.1, 0.8], [0.0, 0.0, 1.0]]: var o := c + Vector2(q[0], q[1]) * r; draw.draw_circle(o - Vector2(0, 0.42) * r * q[2], r * 0.24 * q[2], col); draw.draw_arc(o + Vector2(0, 0.55) * r * q[2], r * 0.44 * q[2], PI, TAU, 20, col, w * 1.6, true)
		"crouch": L.call([[-0.62, -0.78], [0, -0.22], [0.62, -0.78]]); L.call([[-0.62, -0.2], [0, 0.36], [0.62, -0.2]]); L.call([[-0.8, 0.82], [0.8, 0.82]])
		"run": draw.draw_circle(c + Vector2(0.24, -0.78) * r, r * 0.2, col); L.call([[0.12, -0.5], [-0.12, 0.08], [0.3, 0.36], [0.16, 0.9]]); L.call([[-0.12, 0.08], [-0.36, 0.46], [-0.86, 0.5]]); L.call([[0.12, -0.42], [-0.42, -0.3], [-0.62, 0.06]]); L.call([[0.12, -0.42], [0.42, -0.06], [0.78, -0.2]])
		"prone": draw.draw_circle(c + Vector2(-0.72, 0.02) * r, r * 0.22, col); L.call([[-0.42, 0.22], [0.98, 0.42]]); L.call([[-0.36, 0.24], [-0.56, 0.62], [-0.95, 0.62]]); L.call([[-1.0, 0.86], [1.0, 0.86]])
		"breath": for q in [[-0.4, 0.75], [0.0, 1.0], [0.4, 0.75]]: L.call([[-q[1], q[0]], [q[1] * 0.55, q[0]]]); draw.draw_arc(c + Vector2(q[1] * 0.55, q[0] - 0.17) * r, r * 0.17, -PI * 0.9, PI * 0.5, 14, col, w, true)
		"torch":
			P.call([[-0.9, -0.2], [-0.1, -0.2], [0.18, -0.42], [0.18, 0.42], [-0.1, 0.2], [-0.9, 0.2]])
			for k in 3: var d := Vector2.from_angle((k - 1) * 0.45); draw.draw_line(c + Vector2(0.1, 0) * r + d * r * 0.38, c + Vector2(0.1, 0) * r + d * r * 0.85, col, w, true)
		"nv":
			for q in [-0.42, 0.42]: draw.draw_arc(c + Vector2(q, 0.12) * r, r * 0.36, 0, TAU, 28, col, w * 1.2, true); draw.draw_circle(c + Vector2(q, 0.12) * r, r * 0.13, col)
			L.call([[-0.42, -0.24], [-0.3, -0.72], [0.3, -0.72], [0.42, -0.24]])
		"mask":
			L.call([[-0.72, -0.62], [-0.82, 0.1], [-0.42, 0.66], [0.42, 0.66], [0.82, 0.1], [0.72, -0.62], [0.0, -0.86]], true)
			for q in [-0.34, 0.34]: draw.draw_circle(c + Vector2(q, -0.24) * r, r * 0.22, col)
			draw.draw_circle(c + Vector2(0, 0.42) * r, r * 0.2, col); draw.draw_arc(c + Vector2(0, 0.42) * r, r * 0.34, 0, TAU, 24, col, w * 0.8, true)
		"gas":
			P.call([[-0.3, 0.0], [0.3, 0.0], [0.3, 0.98], [-0.3, 0.98]]); P.call([[-0.16, -0.26], [0.16, -0.26], [0.16, -0.05], [-0.16, -0.05]])
			for q in [[-0.5, -0.5, 0.26], [0.0, -0.7, 0.34], [0.5, -0.46, 0.24]]: draw.draw_arc(c + Vector2(q[0], q[1]) * r, r * q[2], 0, TAU, 24, col, w * 0.9, true)
		"press": # a finger on something
			draw.draw_arc(c + Vector2(-0.1, -0.35) * r, r * 0.5, PI * 0.85, TAU + PI * 0.15, 24, col, w, true)
			P.call([[-0.27, -0.35], [-0.1, -0.52], [0.07, -0.35], [0.07, 0.12], [0.62, 0.26], [0.72, 0.5], [0.52, 0.98], [-0.2, 0.98], [-0.62, 0.42], [-0.5, 0.28], [-0.27, 0.42]])
		"plus": L.call([[-0.7, 0], [0.7, 0]]); L.call([[0, -0.7], [0, 0.7]])
		"minus": L.call([[-0.7, 0], [0.7, 0]])
		"range": L.call([[-0.95, -0.35], [-0.95, -0.75], [-0.55, -0.75]]); L.call([[0.95, -0.35], [0.95, -0.75], [0.55, -0.75]]); L.call([[-0.95, 0.35], [-0.95, 0.75], [-0.55, 0.75]]); L.call([[0.95, 0.35], [0.95, 0.75], [0.55, 0.75]]); draw.draw_arc(c, r * 0.3, 0, TAU, 20, col, w, true); draw.draw_circle(c, w * 0.8, col)
		"pause": for x in [-0.32, 0.32]: P.call([[x - 0.16, -0.6], [x + 0.16, -0.6], [x + 0.16, 0.6], [x - 0.16, 0.6]])
		"door": L.call([[-0.5, 0.85], [-0.5, -0.85], [0.5, -0.85], [0.5, 0.85]]); P.call([[-0.38, -0.72], [0.18, -0.48], [0.18, 0.98], [-0.38, 0.8]]); draw.draw_circle(c + Vector2(0.04, 0.2) * r, w * 0.7, Color(0, 0, 0, 0.7))
		"eye":
			var pts := PackedVector2Array(); for k in 25: var t := PI * k / 24.0; pts.append(c + Vector2(-cos(t), -sin(t) * 0.55) * r)
			for k in 25: var t := PI * k / 24.0; pts.append(c + Vector2(cos(t), sin(t) * 0.55) * r)
			draw.draw_polyline(pts, col, w, true); draw.draw_circle(c, r * 0.28, col)
		"charge": P.call([[-0.3, -0.75], [0.3, -0.75], [0.3, 0.75], [-0.3, 0.75]]); L.call([[0.3, -0.35], [0.62, -0.55], [0.78, -0.2], [1.0, -0.4]]); L.call([[-0.5, -0.2], [-0.85, -0.32]]); L.call([[-0.5, 0.15], [-0.9, 0.15]]); L.call([[-0.5, 0.5], [-0.85, 0.62]])
		"ram": P.call([[-0.95, -0.24], [0.25, -0.24], [0.25, -0.42], [0.5, -0.42], [0.5, 0.42], [0.25, 0.42], [0.25, 0.24], [-0.95, 0.24]]); L.call([[-0.6, -0.24], [-0.6, -0.55], [-0.2, -0.55], [-0.2, -0.24]]); L.call([[0.72, -0.5], [0.95, -0.72]]); L.call([[0.76, 0], [1.05, 0]]); L.call([[0.72, 0.5], [0.95, 0.72]])
		"hand": draw.draw_arc(c + Vector2(-0.36, 0.1) * r, r * 0.42, 0, TAU, 30, col, w * 1.3, true); draw.draw_arc(c + Vector2(0.36, 0.1) * r, r * 0.42, 0, TAU, 30, col, w * 1.3, true); L.call([[-0.36, -0.32], [-0.2, -0.62], [0.2, -0.62], [0.36, -0.32]])
