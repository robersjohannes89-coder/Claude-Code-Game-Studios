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
var _forced := true           ## a phone, or --touch: stays on touch whatever is pressed
var help := false             ## the key overview (F1)
var _age := 0.0               ## seconds of this mission, for the F1 note
## keyboard and mouse, names as printed on a German keyboard; two columns: [key, what it does]
const KEYS := [[["W A S D", "Laufen"], ["Maus", "Umsehen"], ["Umschalt", "Rennen / im Fernrohr: Luft anhalten"], ["C oder Strg", "Ducken"], ["Y oder Z", "Hinlegen (Scharfschütze, Krieg)"], ["Linke Maustaste", "Schießen"], ["Rechte Maustaste", "Zielen an / aus"], ["R", "Nachladen"], ["Mausrad", "Waffe wechseln / im Fernrohr: Zoom"], ["Q", "Waffe wechseln"], ["1  2  3", "Erste Waffe, zweite Waffe, Pistole"], ["G", "Blendgranate / Handgranate"], ["4", "Taser / Laserzielgerät"], ["5", "Tränengas / Nebelgranate"]],
	[["E (halten)", "Benutzen, Tür öffnen"], ["V (halten)", "Unter der Tür spähen"], ["B", "Rammen / Messen / Spreng oder Rauch"], ["L", "Messen (Fernrohr)"], ["K", "Tür sprengen"], ["Bild auf / ab", "Höhe am Turm"], ["F", "Anrufen"], ["H, dann 1–0", "Teambefehle"], ["J", "Raum sichern"], ["T  N  M", "Lampe, Nachtsicht, Maske"], ["X", "Abfahren / Einsatz beenden"], ["Tab", "Nächstes Ziel (offene Welt)"], ["Esc", "Pause"], ["F11 oder Alt+Enter", "Vollbild"], ["F1", "Diese Übersicht"]]]
var btn := {}                ## name -> {c, r, icon, show, label}
var fingers := {}            ## index -> role
var stick0 := Vector2.ZERO
var stick := Vector2.ZERO
var F: Font
var FM: Font
var paused := false
signal pause_pressed

var _ms: ShaderMaterial      ## with the blur of near misses; it copies the picture, so it is only there while bullets pass
var _mp: ShaderMaterial
const INK := Color(0.93, 0.95, 0.96)
const DIM := Color(0.93, 0.95, 0.96, 0.55)
const WARN := Color(0.95, 0.36, 0.26)
const AMB := Color(0.98, 0.76, 0.42)

func setup(gm: Game) -> void:
	g = gm; layer = 5; F = load("res://assets/fonts/BarlowCondensed-SemiBold.ttf"); FM = load("res://assets/fonts/BarlowCondensed-Medium.ttf")
	fx = ColorRect.new(); fx.set_anchors_preset(Control.PRESET_FULL_RECT); fx.mouse_filter = Control.MOUSE_FILTER_IGNORE
	var m := ShaderMaterial.new(); var s := Shader.new()
	s.code = "shader_type canvas_item; uniform float hurt=0.0; uniform float hurt_dir=0.0; uniform float low=0.0; uniform float flash=0.0; uniform float peek=0.0; uniform float nv=0.0; uniform float mask=0.0; uniform float tears=0.0; uniform float asp=2.2;\nfloat h(vec2 p){return fract(sin(dot(p,vec2(12.9898,78.233)))*43758.5453);}\nvoid fragment(){ vec2 p=UV*2.0-1.0; float v=smoothstep(0.75,1.75,length(p*vec2(1.0,0.95))); float n=h(floor(FRAGCOORD.xy/2.0)+floor(TIME*24.0)*7.13); vec3 c=vec3(0.0); float a=v*0.55; a=max(a,0.0)+ (n-0.5)*0.035; c=mix(c,vec3(1.0),step(0.5,n)*0.0);\n vec2 d=vec2(sin(hurt_dir),-cos(hurt_dir)); float side=smoothstep(0.35,1.2,dot(p,d)); float r=clamp(hurt*side*0.75+low*v*0.8+hurt*v*0.3,0.0,0.85); c=mix(c,vec3(0.42,0.01,0.01),r/max(a+r,0.001)); a=clamp(a+r,0.0,1.0);\n if(peek>0.5){ float e=abs(p.y+0.02)-0.40+0.02*sin(p.x*9.0); float k=smoothstep(-0.05,0.03,e); c=mix(c,vec3(0.006,0.005,0.004),k); a=max(a,k); a=max(a,smoothstep(0.78,1.0,abs(p.x)));}\n if(nv>0.5){ float e=smoothstep(0.92,1.22,length(p*vec2(asp*0.62,1.0))*0.86); float g=(n-0.5)*0.16; c=mix(vec3(step(0.0,g)*0.35,step(0.0,g)*0.7,step(0.0,g)*0.4),vec3(0.0),e); a=max(abs(g),e); }\n if(tears>0.01){ float w=sin(p.x*5.0+TIME*1.7)*0.5+sin(p.y*7.0-TIME*2.3+p.x*3.0)*0.5; float k=clamp(tears*(0.42+0.22*w+0.5*length(p)*0.6),0.0,0.94); c=mix(c,vec3(0.34,0.31,0.27)+w*0.05,k/max(a+k,0.001)); a=clamp(a+k,0.0,1.0); a=max(a,tears*smoothstep(0.62+0.3*sin(TIME*3.1),1.0,abs(p.y))); }\n if(mask>0.01){ vec2 q=vec2(abs(p.x)*asp,p.y+(1.0-mask)*2.4); float e=length(max(abs(q-vec2(asp*0.47,-0.02))-vec2(asp*0.47-0.52,0.40),0.0))-0.50; float br=smoothstep(0.0,0.05,e); float nose=1.0-smoothstep(0.0,0.05,length((vec2(abs(p.x)*asp,p.y-1.12))*vec2(1.0,0.8))-0.30); float k=max(br,nose); float fog=smoothstep(-0.30,0.0,e)*0.16; c=mix(c,vec3(0.012,0.013,0.013)+0.03*smoothstep(0.06,0.0,abs(e-0.03)),max(k,fog)); a=max(max(a,k),fog); }\n float f=clamp(flash*1.25,0.0,1.0); COLOR=vec4(mix(c,vec3(1.0,0.99,0.96),f),max(a,f)); }"
	m.shader = s; if g.war: _ms = ShaderMaterial.new(); _ms.shader = Shader.new(); _ms.shader.code = _with_supp(s.code); _mp = m
	fx.material = m; add_child(fx)
	speed = ColorRect.new(); speed.set_anchors_preset(Control.PRESET_FULL_RECT); speed.mouse_filter = Control.MOUSE_FILTER_IGNORE; speed.visible = false; var bm := ShaderMaterial.new(); bm.shader = load("res://shaders/blur.gdshader"); speed.material = bm; add_child(speed); move_child(speed, 0)
	draw = Control.new(); draw.set_anchors_preset(Control.PRESET_FULL_RECT); draw.mouse_filter = Control.MOUSE_FILTER_IGNORE; draw.draw.connect(_paint); add_child(draw)
	_forced = OS.has_feature("mobile") or OS.get_cmdline_user_args().has("--touch"); touch = _forced # a laptop with a touch screen starts with the mouse
	if not touch: Input.mouse_mode = Input.MOUSE_MODE_CAPTURED

## war only: bullets close by darken the edge of the picture and blur it a little
static func _with_supp(code: String) -> String:
	code = code.replace("uniform float asp=2.2;", "uniform float asp=2.2; uniform float supp=0.0; uniform sampler2D screen: hint_screen_texture, filter_linear_mipmap;")
	return code.replace("float f=clamp(flash*1.25,0.0,1.0);", "if(supp>0.01){ float l=length(p*vec2(1.0,0.95)); float edge=smoothstep(0.30,1.15,l); float bk=supp*edge; vec2 o=vec2(1.0/asp,1.0)*0.006*bk; vec3 b=vec3(0.0); for(int i=0;i<8;i++){ float an=float(i)*0.7854; b+=textureLod(screen,SCREEN_UV+vec2(cos(an),sin(an))*o*(i%2==0?1.0:0.5),1.3*bk).rgb; } b*=0.125*(1.0-0.45*bk); float ba=clamp(bk*1.6,0.0,1.0); a=clamp(a,0.0,1.0); float at=a+ba*(1.0-a); c=(c*a+b*ba*(1.0-a))/max(at,0.001); a=at; float d=clamp(supp*(smoothstep(0.55,1.45,l)*0.75+0.06),0.0,1.0); c=mix(c,vec3(0.0),d/max(a+d,0.001)); a=clamp(a+d*(1.0-a),0.0,1.0); }\n float f=clamp(flash*1.25,0.0,1.0);")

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
	if g.war: _war_layout(s, e)
	if g.officers().size() > 1 and not (g.war and p.long_gun() and p.ads_k > 0.8): btn["team"] = {"c": Vector2(s.position.x + 78, e.y - 404), "r": 40.0, "i": "team", "on": menu_t > 0.0, "l": "TEAM"}
	if not Loadout.has_nv(): btn.erase("nv")
	if not Loadout.has_mask(): btn.erase("mask")
	var x := s.get_center().x; var y := e.y - 132.0
	if menu_t > 0.0 and btn.has("team"):
		var j := 0
		for i in g.team.menu().size():
			var q: Array = g.team.menu()[i]; var nd: bool = q[0] in ["bang", "side", "clear"] and g.team_door == null and not (q[0] == "clear" and g.team.phase == "ready"); var bx := Rect2(s.position.x + 150 + (j % 2) * 252, e.y - 500 + (j / 2) * 66, 244, 58); j += 1
			btn["m_" + q[0]] = {"c": bx.get_center(), "r": 0.0, "i": "", "box": bx, "t": g.team.label(i), "off": nd, "on": q[0] == g.team.order and g.team.phase == "" or q[0] == "less" and g.team.less or q[0] == "quiet" and g.team.quiet or q[0] == "supp" and g.team.supp_t > 0.0 or q[0] == "flank" and g.team.phase in ["flank", "ready"]}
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
	if touch and not _forced and ev is InputEventKey and ev.pressed and not ev.echo: release_all(); touch = false; Input.mouse_mode = Input.MOUSE_MODE_CAPTURED # a PC whose screen was touched: back to the keys
	if ev is InputEventScreenTouch:
		if not touch: g.player.fire_held = false; Input.mouse_mode = Input.MOUSE_MODE_VISIBLE
		touch = true
		if ev.pressed: _down(ev.index, ev.position)
		else: _up(ev.index)
	elif ev is InputEventScreenDrag:
		var r: String = fingers.get(ev.index, "")
		if r == "stick": stick = (ev.position - stick0).limit_length(88.0) / 88.0; g.player.move_in = stick if stick.length() > 0.14 else Vector2.ZERO
		elif r in ["look", "fire", "ads", "d_peek", "run"]: g.player.look(ev.relative)
	elif touch or ev.device == InputEvent.DEVICE_ID_EMULATION: return # a finger also arrives as a click
	elif ev is InputEventMouseMotion and Input.mouse_mode == Input.MOUSE_MODE_CAPTURED: g.player.look(ev.relative * 0.6)
	elif ev is InputEventKey and ev.physical_keycode in [KEY_PAGEUP, KEY_PAGEDOWN]:
		if ev.pressed and (g.snipe or g.war and g.player.long_gun()): g.player.elev_by(1 if ev.physical_keycode == KEY_PAGEUP else -1)
	elif ev is InputEventMouseButton:
		if ev.pressed and ev.button_index in [MOUSE_BUTTON_WHEEL_UP, MOUSE_BUTTON_WHEEL_DOWN]:
			var p := g.player
			if not (p.ads and p.W[p.cur].zoom > 1.0): p.act("swap")
			elif g.snipe or g.war and p.long_gun(): p.zoom_by(1 if ev.button_index == MOUSE_BUTTON_WHEEL_UP else -1)
		if ev.button_index == MOUSE_BUTTON_LEFT: g.player.fire_held = ev.pressed
		elif ev.button_index == MOUSE_BUTTON_RIGHT and ev.pressed: g.player.act("ads")
	elif ev is InputEventKey and not ev.echo:
		var k: Key = ev.physical_keycode
		if k == KEY_E:
			g.use_held = ev.pressed
			if ev.pressed and g.use.is_empty(): g.door_action("open")
		elif k == KEY_V: g.set_peek(ev.pressed)
		elif ev.pressed and menu_t > 0.0 and k >= KEY_0 and k <= KEY_9: pick_order(g.team.menu()[wrapi(k - KEY_1, 0, 10)][0])
		elif ev.pressed and g.war and _war_key(k): pass
		elif ev.pressed:
			match k:
				KEY_R: g.player.act("reload")
				KEY_F: g.player.act("shout")
				KEY_C, KEY_CTRL: g.player.act("crouch")
				KEY_Z, KEY_Y: if g.snipe: g.player.act("prone")
				KEY_1, KEY_2, KEY_3: _weapon(k - KEY_1)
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
				KEY_F1: help = not help
				KEY_ESCAPE:
					get_viewport().set_input_as_handled() # else the same press would close the pause page again
					if help: help = false
					else: pause_pressed.emit()

## keys 1 to 3: the first weapon, the second (on a raid that is the pistol), the pistol
func _weapon(n: int) -> void:
	var p := g.player; var w: String = ["rifle", "smg" if p.slots.has("smg") else "pistol", "pistol"][n]
	if p.hp > 0.0 and p.cur != w: p._draw(w)

var _held := 0.0
var _next_tick := 0.0
var menu_t := 0.0            ## the team menu closes by itself
func toggle_menu() -> void: menu_t = 0.0 if menu_t > 0.0 or (g.officers().size() < 2) else 9.0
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
				"art_kind": g.player.act("art_kind"); fingers[i] = ""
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
	fingers.clear(); stick = Vector2.ZERO; g.player.move_in = Vector2.ZERO; g.player.fire_held = false; g.player.hold_b = false; g.player.run_key = false; g.use_held = false; g.set_peek(false); help = false

func _process(dt: float) -> void:
	if g == null or g.player == null: return
	sub_t -= dt; menu_t -= dt; hit = move_toward(hit, 0.0, dt * 5.0)
	if g.war: fx.material = _ms if g.player.supp > 0.02 else _mp
	var p := g.player; var m := fx.material as ShaderMaterial
	m.set_shader_parameter("hurt", p.hurt); m.set_shader_parameter("hurt_dir", p.hurt_dir); m.set_shader_parameter("low", (1.0 if p.hp <= 0 else 0.7 + 0.3 * sin(g.time * 5.0)) if p.hp < 60 else 0.0); m.set_shader_parameter("flash", p.flash); m.set_shader_parameter("peek", 1.0 if p.peek else 0.0)
	m.set_shader_parameter("nv", 1.0 if p.nv and p.hp > 0 else 0.0); _mk = move_toward(_mk, 1.0 if p.masked else 0.0, dt * 4.0); m.set_shader_parameter("mask", _mk); m.set_shader_parameter("tears", p.choke); var vs := draw.get_viewport_rect().size; m.set_shader_parameter("asp", vs.x / vs.y)
	_rush(dt)
	if g.war: m.set_shader_parameter("supp", p.supp if p.hp > 0 else 0.0)
	if g.over: return
	_age += dt
	if not touch and (g.snipe or g.war and p.long_gun()): p.hold_b = Input.is_physical_key_pressed(KEY_SHIFT) and p.ads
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
	if g.war and p.range_m >= 0.0 and p.measuring <= 0.0: txt(x + Vector2(0, 56), "eingestellt", 23, AMB, HORIZONTAL_ALIGNMENT_LEFT, FM) # the turret set itself
	if p.solution != "" and Sniper.computer and g.war == null: txt(c + Vector2(0, r * 0.71), p.solution, 23, AMB, HORIZONTAL_ALIGNMENT_CENTER, FM)
	if p.breath < 0.99: draw.draw_line(c + Vector2(-90, r * 0.8), c + Vector2(90, r * 0.8), Color(0, 0, 0, 0.5), 8.0); draw.draw_line(c + Vector2(-90, r * 0.8), c + Vector2(-90 + 180 * p.breath, r * 0.8), WARN if p._spent > 0.0 else Color(0.75, 0.95, 0.8, 0.8), 5.0)
	if not Sniper.computer and g.war == null: # the range card from his notebook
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
	if p.hp <= 0:
		if g.war and p.bleed > 0.0 and not g.over: _paint_down(c)
		if help and not touch: _paint_help(c)
		return
	# aim
	var des := g.war != null and p.cur == "des"
	if des and p.peek == null: _reticle(c)
	elif p.peek == null:
		var w: Dictionary = p.W[p.cur]
		if w.zoom > 1.0 and p.ads_k > 0.9: _scope(c, w.zoom)
		elif p.ads_k > 0.85:
			if w.optic_id == "holo": draw.draw_arc(c, 27.0, 0, TAU, 48, Color(1, 0.22, 0.12, 0.85), 2.4, true); for a in 4: var d := Vector2.from_angle(a * PI / 2); draw.draw_line(c + d * 27, c + d * 34, Color(1, 0.22, 0.12, 0.85), 2.4, true)
			if w.optic_id != "iron": draw.draw_circle(c, 5.0, Color(1, 0.15, 0.08, 0.25)); draw.draw_circle(c, 2.4, Color(1, 0.25, 0.15))
		elif w.laser_on and p.reload_t <= 0.0 and not p.sprinting: draw.draw_circle(c, 7.0, Color(1, 0.1, 0.05, 0.22)); draw.draw_circle(c, 2.8, Color(1, 0.2, 0.12))
		elif p.ads_k < 0.4: draw.draw_circle(c, 2.6, Color(0, 0, 0, 0.35)); draw.draw_circle(c, 1.7, Color(1, 1, 1, 0.7))
		if hit > 0.0: for a in 4: var d := Vector2.from_angle(PI / 4 + a * PI / 2); draw.draw_line(c + d * 9, c + d * 17, Color(1, 1, 1, hit), 2.0, true)
	if g.war: _paint_war(c, s)
	elif g.snipe: _paint_snipe(c, s); _anemometer(s)
	elif g.op: _marker(g.op.aim_point(), c, s)
	elif g.city: _marker(g.city.aim_point(), c, s); _map(Vector2(s.position.x + 356, s.position.y + 8))
	# goals
	var y := s.position.y + 24.0
	if g.op: txt(Vector2(s.position.x, y), g.op.title(), 23, AMB); y += 30.0
	if g.war: txt(Vector2(s.position.x, y), g.war.title(), 23, AMB); y += 30.0
	var goals: Array = g.goal_list(); var col2 := 190.0 # the state stands behind the longest line
	if g.war: for q in goals: col2 = maxf(col2, F.get_string_size(q[0], HORIZONTAL_ALIGNMENT_LEFT, -1, 23).x + 38.0)
	for q in goals:
		var col := Color(0.6, 0.85, 0.65, 0.9) if q[2] else (WARN if q[3] else INK)
		var o := Vector2(s.position.x, y)
		draw.draw_rect(Rect2(o + Vector2(0, -13), Vector2(13, 13)), Color(col, 0.9), q[2], -1.0 if q[2] else 2.0)
		txt(o + Vector2(24, 0), q[0], 23, col); txt(o + Vector2(col2, 0), q[1], 23, Color(col, 0.75), HORIZONTAL_ALIGNMENT_LEFT, FM); y += 30.0
	var open := 0 if g.war else g.unreported().size(); var ln := 0 if g.snipe or g.war else g.props.loose().filter(func(q): return q.pos.distance_to(p.position) < 18.0).size() if g.city else g.props.loose().size()
	if ln > 0: txt(Vector2(s.position.x + 24, y), "Waffen offen: %d" % ln, 23, AMB); y += 30.0
	if open > 0: txt(Vector2(s.position.x + 24, y), "Noch zu melden: %d" % open, 23, AMB)
	# the team
	if not g.team.mates.is_empty():
		if open > 0: y += 30.0
		if not g.team.alive().is_empty(): txt(Vector2(s.position.x, y), "Team " + g.team.status(), 21, DIM, HORIZONTAL_ALIGNMENT_LEFT, FM); y += 26.0
		if g.war: var n: int = g.war.men.alive().size(); var hu: int = g.war.men.men.filter(func(m): return m.bleed > 0.0).size(); txt(Vector2(s.position.x, y), "Zug %d Mann" % n + (", %d verwundet" % hu if hu else ""), 21, DIM if hu == 0 else AMB, HORIZONTAL_ALIGNMENT_LEFT, FM); y += 26.0
		for m in g.team.mates: if not m.alive() or m.hp < 100.0: txt(Vector2(s.position.x, y), m.call_name + (" verwundet" if m.bleed > 0.0 else " ausgefallen" if not m.alive() else " verletzt"), 21, WARN, HORIZONTAL_ALIGNMENT_LEFT, FM); y += 26.0
	# clocks
	if g.snipe: _snipe_clock(c, s)
	elif g.city:
		if g.alarm_on: txt(Vector2(c.x, s.position.y + 26), "ALARM", 26, WARN if fmod(g.time, 1.0) < 0.6 else Color(WARN, 0.5), HORIZONTAL_ALIGNMENT_CENTER)
		var yy := s.position.y + 56.0
		for j in g.city.clocks(): txt(Vector2(c.x, yy), "%s: %s %s" % [j.name, {"bomb": "Bombe", "evidence": "Beweise", "hostages": "Geiseln", "capture": "Flucht"}[j.type], _clock(j.t)], 25, WARN if j.t < 40.0 else INK, HORIZONTAL_ALIGNMENT_CENTER); yy += 28.0
	elif g.alarm_on and g.war == null:
		var x := c.x; txt(Vector2(x, s.position.y + 26), "ALARM", 26, WARN if fmod(g.time, 1.0) < 0.6 else Color(WARN, 0.5), HORIZONTAL_ALIGNMENT_CENTER)
		var t := []
		if g.burn_risk(): t.append("Beweise " + _clock(g.evidence_t))
		if g.vip_risk(): t.append("Flucht " + _clock(g.escape_t))
		if g.hostage_risk(): t.append("Geiseln " + _clock(g.hostage_t))
		txt(Vector2(x, s.position.y + 56), "     ".join(t), 25, INK, HORIZONTAL_ALIGNMENT_CENTER)
	if g.op: var yy := s.position.y + (86.0 if g.alarm_on else 34.0); for q in g.op.clocks(): txt(Vector2(c.x, yy), "%s %s" % [q[0], _clock(q[1])], 30, WARN if q[1] < 40.0 else AMB, HORIZONTAL_ALIGNMENT_CENTER); yy += 32.0
	if g.war: var yy := s.position.y + 72.0; for q in g.war.clocks(): txt(Vector2(c.x, yy), "%s %s" % [q[0], _clock(q[1])], 30, WARN if q[1] < 40.0 else AMB, HORIZONTAL_ALIGNMENT_CENTER); yy += 32.0
	if g.war and g.art.eta >= 0.0 and not des: txt(Vector2(c.x, s.position.y + 72.0 + 32.0 * g.war.clocks().size()), "Einschlag in %d s" % ceili(g.art.eta), 23, AMB, HORIZONTAL_ALIGNMENT_CENTER)
	if g.op == null and g.city == null and g.war == null and not g._open("bomb").is_empty(): txt(Vector2(c.x, s.position.y + (86 if g.alarm_on else 34)), "Bombe " + _clock(g.bomb_t), 32, WARN if g.bomb_t < 60 else AMB, HORIZONTAL_ALIGNMENT_CENTER)
	# weapon state, top right, beside pause
	var gx := s.end.x - 84.0
	if des: txt(Vector2(gx, s.position.y + 38), "Laserzielgerät", 28, AMB, HORIZONTAL_ALIGNMENT_RIGHT)
	else:
		var gn := p.gun(); var low: bool = gn.n <= p.W[p.cur].mag * 0.25
		var nw := F.get_string_size(str(gn.n), HORIZONTAL_ALIGNMENT_LEFT, -1, 48).x
		txt(Vector2(gx, s.position.y + 42), str(gn.n), 48, WARN if low else INK, HORIZONTAL_ALIGNMENT_RIGHT)
		for i in gn.mags: draw.draw_rect(Rect2(gx - nw - 24 - i * 13, s.position.y + 14, 8, 26), Color(INK, 0.8))
	for i in int(Game.T.player.armor if g.war == null else Game.T.war.armor):
		var o := Vector2(gx - 22 - i * 30, s.position.y + 58); var pts := PackedVector2Array([o, o + Vector2(22, 0), o + Vector2(22, 15), o + Vector2(11, 25), o + Vector2(0, 15)])
		var rim := pts.duplicate(); rim.append(o); draw.draw_polyline(rim, Color(0, 0, 0, 0.5), 5.0, true)
		if i < p.armor: draw.draw_colored_polygon(pts, Color(0.62, 0.74, 0.82, 0.95))
		else: pts.append(o); draw.draw_polyline(pts, Color(INK, 0.35), 2.0, true)
	if p.hp < 100: txt(Vector2(gx, s.position.y + 108), "VERWUNDET", 22, WARN, HORIZONTAL_ALIGNMENT_RIGHT)
	if p.mag_hint > 0.0: txt(Vector2(gx, s.position.y + 134), "+1 Magazin" + ("" if p.mag_slot == p.cur else " " + Loadout.FULL[p.held[p.mag_slot].gun]), 24, Color(AMB, minf(1.0, p.mag_hint * 2.0)), HORIZONTAL_ALIGNMENT_RIGHT)
	if des: pass
	elif p.reload_t > 0: txt(c + Vector2(0, 70), "Magazinwechsel", 22, DIM, HORIZONTAL_ALIGNMENT_CENTER)
	elif p.gun().n == 0: txt(c + Vector2(0, 70), "Leer" if p.gun().mags == 0 else "Nachladen", 24, WARN, HORIZONTAL_ALIGNMENT_CENTER)
	if sub_t > 0.0:
		var a := clampf(sub_t * 2.0, 0, 1); var w := F.get_string_size(subs, HORIZONTAL_ALIGNMENT_LEFT, -1, 27).x; var yy := s.end.y - 24.0
		draw.draw_rect(Rect2(c.x - w * 0.5 - 14, yy - 28, w + 28, 38), Color(0, 0, 0, 0.45 * a)); txt(Vector2(c.x, yy), subs, 27, Color(INK, a), HORIZONTAL_ALIGNMENT_CENTER, FM)
	if btn.has("art_kind"): _kind_switch(btn.art_kind)
	if touch: _paint_touch()
	else: _paint_keys(c, s)

## with keyboard and mouse: what the touch buttons would offer, with its key (same conditions as _layout)
func _paint_keys(c: Vector2, s: Rect2) -> void:
	var p := g.player
	if menu_t > 0.0: for i in g.team.menu().size(): txt(Vector2(s.position.x, s.end.y - 310 + i * 30), "%d  %s" % [(i + 1) % 10, g.team.label(i)], 24, INK)
	var h := []
	if btn.has("use"): h.append(("" if g.use.k == "none" else "E halten: ") + String(g.use.t))
	if btn.has("d_open"): h.append("E " + ("schließen" if g.door_use.is_open() else "öffnen"))
	if btn.has("d_peek"): h.append("V halten: spähen")
	if btn.has("d_ram"): h.append("B rammen")
	if btn.has("d_charge"): h.append("K sprengen (%d)" % p.charges)
	if not h.is_empty(): txt(c + Vector2(0, 120), "   ".join(h), 24, INK, HORIZONTAL_ALIGNMENT_CENTER)
	if btn.has("end"): txt(c + Vector2(0, 152), "X  " + ("Abfahren" if g.city else "Einsatz beenden"), 24, AMB, HORIZONTAL_ALIGNMENT_CENTER)
	if not g.use.is_empty() and g.use_t > 0: draw.draw_arc(c, 30, -PI / 2, -PI / 2 + TAU * g.use_t, 40, AMB, 5, true)
	var line := []
	for q in [["measure", "B Messen"], ["breath", "Umschalt Luft anhalten"], ["zoom_in", "Mausrad Zoom"], ["elev_up", "Bild auf/ab Höhe"], ["art_kind", "B Spreng/Rauch"], ["bang", "G " + ("Granate" if g.war else "Blendgranate")], ["gas", "5 " + ("Nebel" if g.war else "Tränengas")], ["des", "4 Laser"], ["taser", "4 Taser"], ["torch", "T Lampe"], ["nv", "N Nachtsicht"], ["mask", "M Maske"], ["prone", "Y Aufstehen" if p.prone else "Y Hinlegen"], ["team", "H Team"]]:
		if btn.has(q[0]): var b: Dictionary = btn[q[0]]; line.append([q[1] + (" " + String(b.n) if b.has("n") and q[0] != "des" else ""), b.get("off", false)])
	if g.city: line.append(["Tab nächstes Ziel", false])
	var x := s.end.x
	for i in range(line.size() - 1, -1, -1): txt(Vector2(x, s.end.y + 8), line[i][0], 20, Color(INK, 0.28) if line[i][1] else DIM, HORIZONTAL_ALIGNMENT_RIGHT, FM); x -= FM.get_string_size(line[i][0], HORIZONTAL_ALIGNMENT_LEFT, -1, 20).x + 22.0
	if _age < 12.0: txt(Vector2(s.end.x, s.end.y - 22), "F1 Tastenbelegung", 23, Color(AMB, clampf(12.0 - _age, 0.0, 1.0)), HORIZONTAL_ALIGNMENT_RIGHT)
	if help: _paint_help(c)

## F1: all keys, two columns on a dark panel
func _paint_help(c: Vector2) -> void:
	var box := Rect2(c - Vector2(580, 300), Vector2(1160, 600))
	draw.draw_rect(box, Color(0.02, 0.03, 0.04, 0.92)); draw.draw_rect(box, Color(INK, 0.28), false, 2.0)
	txt(box.position + Vector2(36, 56), "Tastenbelegung", 40, AMB); txt(Vector2(box.end.x - 36, box.position.y + 52), "F1 oder Esc schließt", 22, DIM, HORIZONTAL_ALIGNMENT_RIGHT, FM)
	for i in 2:
		var y := box.position.y + 106.0; var x := box.position.x + 36.0 + i * 570.0
		for q in KEYS[i]: txt(Vector2(x, y), q[0], 23, AMB); txt(Vector2(x + 190, y), q[1], 23, INK, HORIZONTAL_ALIGNMENT_LEFT, FM); y += 33.0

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
		if k == "art_kind": continue # drawn on its own, with or without fingers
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
		for q in [["zoom_in", "%d×" % int(g.player.W.rifle.zoom)], ["elev_up", "Höhe " + _num(g.player.elev)]]: if btn.has(q[0]): txt(Vector2(btn[q[0]].c.x - 81, btn[q[0]].c.y + 8), q[1], 22, INK, HORIZONTAL_ALIGNMENT_CENTER)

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
		"des": # a laser box on three legs, with its beam
			P.call([[-0.78, -0.62], [0.16, -0.62], [0.16, -0.06], [-0.78, -0.06]]); P.call([[0.16, -0.5], [0.34, -0.5], [0.34, -0.18], [0.16, -0.18]])
			for q in [-0.78, -0.3, 0.2]: L.call([[-0.3, -0.06], [q, 0.92]])
			for q in [0.48, 0.74, 1.0]: draw.draw_line(c + Vector2(q, -0.34) * r, c + Vector2(q + 0.14, -0.34) * r, col, w, true)
		"frag": # hand grenade: body, fuse, spoon and ring
			draw.draw_circle(c + Vector2(-0.04, 0.3) * r, r * 0.6, col); P.call([[-0.24, -0.55], [0.18, -0.55], [0.18, -0.22], [-0.24, -0.22]]); L.call([[0.18, -0.52], [0.56, -0.36], [0.66, 0.18]]); draw.draw_arc(c + Vector2(-0.48, -0.6) * r, r * 0.22, 0, TAU, 20, col, w * 0.8, true)
		"shell": # coming down nose first
			P.call([[0, 1.0], [0.3, 0.6], [0.34, -0.18], [-0.34, -0.18], [-0.3, 0.6]]); P.call([[-0.16, -0.18], [0.16, -0.18], [0.5, -0.56], [-0.5, -0.56]])
			for q in [[-0.4, -1.0, -0.72], [0.0, -1.15, -0.72], [0.4, -1.0, -0.72]]: draw.draw_line(c + Vector2(q[0], q[1]) * r, c + Vector2(q[0], q[2]) * r, col, w, true)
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

# ---------- war ----------
## the buttons of the field instead of those of a police raid
func _war_layout(s: Rect2, e: Vector2) -> void:
	var p := g.player; var a: Artillery = g.art
	for k in ["shout", "taser", "torch", "nv", "mask", "gas", "bang"]: btn.erase(k)
	var left: int = a.he if a.kind == "he" else a.smoke
	btn["prone"] = {"c": Vector2(e.x - 58, e.y - 306), "r": 40.0, "i": "prone", "on": p.prone}
	btn["bang"] = {"c": Vector2(e.x - 212, e.y - 308), "r": 40.0, "i": "frag", "n": str(p.frags), "off": p.frags == 0}
	btn["swap"] = {"c": Vector2(e.x - 58, e.y - 424), "r": 36.0, "i": "swap"}
	var at: int = p.slots.find(p.cur)
	if p.cur != "des" and at >= 0: btn.swap["l"] = Loadout.SHORT[p.held[p.slots[(at + 1) % 3]].gun]
	btn["des"] = {"c": Vector2(e.x - 168, e.y - 414), "r": 42.0, "i": "des", "on": p.cur == "des", "n": str(left), "off": left == 0}
	btn["gas"] = {"c": Vector2(e.x - 280, e.y - 412), "r": 36.0, "i": "gas", "n": str(p.smokes), "off": p.smokes == 0}
	if p.cur == "des":
		btn.erase("reload")
		var bx := Rect2(e.x - 300, e.y - 536, 270, 56); btn["art_kind"] = {"c": bx.get_center(), "r": 0.0, "i": "", "box": bx}
	# the long rifle at the eye: like on a precision mission, but the turret sets itself
	if p.long_gun() and p.ads_k > 0.8:
		for k in ["swap", "run", "fire2", "des", "bang", "gas"]: btn.erase(k)
		var top: float = s.position.y + 172.0
		btn["zoom_out"] = {"c": Vector2(e.x - 220, top), "r": 38.0, "i": "minus"}; btn["zoom_in"] = {"c": Vector2(e.x - 58, top), "r": 38.0, "i": "plus"}
		btn["measure"] = {"c": Vector2(s.position.x + 286, s.position.y + 270), "r": 48.0, "i": "range", "l": "MESSEN", "on": p.measuring > 0.0}
		btn["breath"] = {"c": Vector2(s.position.x + 96, s.position.y + 270), "r": 56.0, "i": "breath", "on": p.hold_b, "l": "LUFT ANHALTEN", "p": p.breath if p.breath < 1.0 else 0.0}
	elif p.hold_b and not fingers.values().has("breath"): p.hold_b = false

## keys that mean something else in the field; true = dealt with
func _war_key(k: Key) -> bool:
	var p := g.player
	match k:
		KEY_4: p.act("des")
		KEY_Z, KEY_Y: p.act("prone")
		KEY_B, KEY_L:
			if p.cur == "des": p.act("art_kind")
			elif p.long_gun(): p.measure()
			else: return false
		KEY_F, KEY_T, KEY_N, KEY_M: pass
		_: return false
	return true

## HE or smoke, and how many calls are left of each
func _kind_switch(q: Dictionary) -> void:
	var a: Artillery = g.art; var bx: Rect2 = q.box; var w := bx.size.x * 0.5
	draw.draw_rect(bx, Color(0.03, 0.045, 0.06, 0.72))
	for i in 2:
		var on: bool = a.kind == ["he", "smoke"][i]; var n: int = [a.he, a.smoke][i]; var r := Rect2(bx.position + Vector2(i * w, 0), Vector2(w, bx.size.y))
		if on: draw.draw_rect(r, Color(AMB, 0.26)); draw.draw_rect(r.grow(-1.0), AMB, false, 2.0)
		txt(r.get_center() + Vector2(0, 8), "%s %d" % [["SPRENG", "RAUCH"][i], n], 24, Color(AMB if on else INK, 0.4 if n == 0 else 0.95), HORIZONTAL_ALIGNMENT_CENTER)
	draw.draw_rect(bx, Color(INK, 0.3), false, 2.0)

## the glass of the laser designator: ring, ticks, a thin cross, and what the battery says
func _reticle(c: Vector2) -> void:
	var a: Artillery = g.art; var col := Color(AMB, 0.92); var shade := Color(0, 0, 0, 0.5)
	for q in [[shade, 3.6], [col, 1.6]]:
		draw.draw_arc(c, 62.0, 0, TAU, 72, q[0], q[1], true)
		for i in 24: var d := Vector2.from_angle(i * TAU / 24.0); draw.draw_line(c + d * 62.0, c + d * (50.0 if i % 6 == 0 else 57.0), q[0], q[1], true)
		for i in 4: var d := Vector2.from_angle(i * PI / 2); draw.draw_line(c + d * 9.0, c + d * 46.0, q[0], q[1] * 0.7, true); draw.draw_line(c + d * 62.0, c + d * 92.0, q[0], q[1], true)
	draw.draw_circle(c, 2.0, col)
	draw.draw_arc(c, 73.0, 0, TAU, 72, Color(0, 0, 0, 0.35), 8.0, true)
	var lock := clampf(a.lock, 0.0, 1.0)
	if lock > 0.0: draw.draw_arc(c, 73.0, -PI / 2, -PI / 2 + TAU * lock, 72, col, 6.0, true)
	var t := "Laser halten"; var tc := INK
	if a.state == "fire": t = "Einschlag in %d s" % ceili(a.eta) if a.eta >= 0.0 else "Feuer liegt"; tc = AMB
	elif a.state == "wait" or a.cool > 0.0: t = "Bereit in " + _clock(ceilf(a.cool)); tc = DIM
	elif (a.he if a.kind == "he" else a.smoke) <= 0: t = "Keine Aufträge mehr"; tc = WARN
	elif a.too_near: t = "Zu nah an eigenen Leuten"; tc = WARN
	elif a.dist < 0.0: t = "Zu weit"; tc = WARN
	elif lock >= 1.0: t = "Ziel erfasst"; tc = AMB
	txt(c + Vector2(0, 120), "– m" if a.dist < 0.0 else "%d m" % a.dist, 26, AMB, HORIZONTAL_ALIGNMENT_CENTER, FM)
	txt(c + Vector2(0, 152), t, 27, tc, HORIZONTAL_ALIGNMENT_CENTER)

## direction on the screen of a place in the world (up = ahead)
func _toward(at: Vector3) -> float:
	var p := g.player; return -PI / 2 - angle_difference(p.yaw, atan2(-(at.x - p.position.x), -(at.z - p.position.z)))

## lying wounded: how long he has, and how far the medic still is
func _paint_down(c: Vector2) -> void:
	var p := g.player; var d: float = g.war.men.medic_dist(); var k: float = p.bleed / float(Game.T.war.player_bleed); var col := WARN if k < 0.35 else AMB
	txt(c + Vector2(0, -120), "SCHWER VERWUNDET", 44, WARN, HORIZONTAL_ALIGNMENT_CENTER)
	txt(c + Vector2(0, -76), "Der Sanitäter versorgt dich" if d < 2.0 else "Sanitäter noch %d m entfernt" % d if d < 900.0 else "Warte auf einen Sanitäter", 30, INK, HORIZONTAL_ALIGNMENT_CENTER, FM)
	draw.draw_rect(Rect2(c.x - 180, c.y - 50, 360, 10), Color(0, 0, 0, 0.55)); draw.draw_rect(Rect2(c.x - 180, c.y - 50, 360 * k, 10), col)
## our own men wear a small mark, or one shoots them; whoever lies wounded shows a warning ring, a medic a green cross
func _friends() -> void:
	var p := g.player; var cam := p.cam; if p.ads_k > 0.8 and p.W[p.cur].zoom > 1.0: return
	for m in g.friends():
		var hurt_: bool = not m.alive() and m.bleed > 0.0; var d: float = m.position.distance_to(p.position); if not m.alive() and not hurt_ or d > (60.0 if hurt_ else 45.0): continue
		var at: Vector3 = m.position + Vector3(0, 0.9 if hurt_ else 1.55 if m.pose in ["low", "tend"] else 2.1, 0); if cam.is_position_behind(at): continue
		var q := cam.unproject_position(at); if not draw.get_rect().has_point(q): continue
		var a := clampf(1.2 - d / 60.0, 0.25, 0.9); var k := 5.0
		if hurt_: draw.draw_circle(q, 13.0, Color(0.02, 0.03, 0.04, a * 0.6)); draw.draw_arc(q, 13.0, 0.0, TAU, 24, Color(WARN, a), 2.5, true); draw.draw_line(q - Vector2(0, 7), q + Vector2(0, 2), Color(INK, a), 3.5); draw.draw_circle(q + Vector2(0, 6), 2.0, Color(INK, a))
		elif m is Ally and m.medic: k = 6.0; draw.draw_circle(q, k + 5.0, Color(0.02, 0.03, 0.04, a * 0.6)); draw.draw_line(q - Vector2(k, 0), q + Vector2(k, 0), Color(0.55, 0.95, 0.62, a), 4.0); draw.draw_line(q - Vector2(0, k), q + Vector2(0, k), Color(0.55, 0.95, 0.62, a), 4.0)
		elif g.clear(cam.global_position, m.head()): draw.draw_colored_polygon(PackedVector2Array([q + Vector2(-k, -k), q + Vector2(k, -k), q + Vector2(0, k * 0.6)]), Color(0.45, 0.72, 1.0, a))

func _paint_war(c: Vector2, s: Rect2) -> void:
	var p := g.player; var aim: Array = g.war.aim_point(); _friends()
	if p.hp < 100.0 and g.war.men.medic_dist() < 900.0: var w: float = 0.0; for m in g.war.men.medics(): if is_same(m.patient, p): w = maxf(w, m.work); txt(c + Vector2(0, 190), "Sanitäter versorgt dich: halt still" if w > 0.0 else "Sanitäter kommt zu dir", 26, Color(0.6, 0.95, 0.66), HORIZONTAL_ALIGNMENT_CENTER, FM)
	_marker([] if p.cur == "des" else aim, c, s); _compass(c, s, aim)
	# a sniper takes aim at you: an arc towards him, from amber to red, then the shot
	for q in g.war.glints:
		var k := clampf(q.k, 0.0, 1.0); var an := _toward(q.pos); var beat := 0.5 + 0.5 * sin(g.time * (9.0 + 9.0 * k)); var col := AMB.lerp(WARN, k)
		draw.draw_arc(c, 168.0, an - 0.22, an + 0.22, 20, Color(0, 0, 0, 0.45), 15.0 + 6.0 * k, true)
		draw.draw_arc(c, 168.0, an - 0.20, an + 0.20, 20, Color(col, 0.65 + 0.35 * beat), 8.0 + 6.0 * k + 3.0 * beat * k, true)
	if not g.war.glints.is_empty(): txt(c + Vector2(0, -200), "SCHARFSCHÜTZE", 28, AMB.lerp(WARN, g.war.glints.map(func(q): return q.k).max()), HORIZONTAL_ALIGNMENT_CENTER)
	# grenades and shells close by
	for q in g.war.dangers:
		var an := _toward(q.pos); var d := Vector2.from_angle(an); var n := d.orthogonal(); var at := c + d * 236.0
		var beat := sin(TAU * 3.5 * log(maxf(q.t, 0.0) + 0.4)) > -0.25 # quicker and quicker
		var col := Color(WARN, 1.0 if beat else 0.3)
		draw.draw_circle(at, 30.0, Color(0.08, 0.01, 0.01, 0.6)); draw.draw_arc(at, 30.0, 0, TAU, 40, col, 2.5, true)
		_icon("shell" if q.k == "art" else "frag", at, 19.0, col)
		draw.draw_colored_polygon(PackedVector2Array([at + d * 52.0, at + d * 35.0 + n * 12.0, at + d * 35.0 - n * 12.0]), col)
		txt(at + Vector2(0, 52), "%d m" % Sniper.flat(p.position, q.pos), 22, WARN, HORIZONTAL_ALIGNMENT_CENTER)

## a small strip: where north is, and the way to the goal
func _compass(c: Vector2, s: Rect2, aim: Array) -> void:
	var p := g.player; var head := -rad_to_deg(p.yaw); const HALF := 150.0; const SPAN := 75.0; var y := s.position.y + 4.0
	draw.draw_rect(Rect2(c.x - HALF - 8, y, HALF * 2 + 16, 30), Color(0.02, 0.03, 0.04, 0.42))
	for i in 24:
		var d := wrapf(i * 15.0 - head, -180.0, 180.0)
		if absf(d) > SPAN: continue
		var x := c.x + d / SPAN * HALF; var a := 0.75 * clampf((SPAN - absf(d)) / 20.0, 0.25, 1.0)
		if i % 6 == 0: txt(Vector2(x, y + 22), ["N", "O", "S", "W"][i / 6], 21, Color(AMB if i == 0 else INK, a), HORIZONTAL_ALIGNMENT_CENTER)
		else: draw.draw_line(Vector2(x, y + 10), Vector2(x, y + 20), Color(INK, a * 0.55), 1.5)
	draw.draw_line(Vector2(c.x, y + 25), Vector2(c.x, y + 32), INK, 2.0)
	if aim.is_empty(): return
	var to: Vector3 = aim[0] - p.position; var d := clampf(wrapf(rad_to_deg(atan2(to.x, -to.z)) - head, -180.0, 180.0), -SPAN, SPAN); var o := Vector2(c.x + d / SPAN * HALF, y + 32)
	draw.draw_colored_polygon(PackedVector2Array([o + Vector2(0, -5), o + Vector2(6, 2), o + Vector2(0, 9), o + Vector2(-6, 2)]), AMB)
