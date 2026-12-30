# PROTOTYPE - NOT FOR PRODUCTION
class_name Door
extends Node3D
## One swinging door. Quiet to open by hand, loud and sudden with the ram.

var id := ""
var a := ""                  ## room on one side
var b := ""                  ## room on the other
var axis := "x"
var c := 0.0
var mid := Vector3.ZERO
var normal := Vector3.ZERO   ## positive side of the wall
var open_sign := 1.0
var amount := 0.0            ## 0 shut .. 1 open
var target := 0.0
var rate := 1.7
var base := 0.0
var lock := ""               ## what opens it: card. Empty: not locked
var steel := false           ## the ram does nothing to it
var armed := false           ## a charge sits on it
var _leaf: Node3D
var _block: StaticBody3D
var _sight: AnimatableBody3D

func setup(d: Dictionary) -> void:
	steel = d.id in Game.me.mission.get("steel", []); id = d.id; a = d.a; b = d.b; axis = d.axis; c = d.c
	var along := Vector3(1, 0, 0) if axis == "x" else Vector3(0, 0, 1)
	normal = Vector3(0, 0, 1) if axis == "x" else Vector3(1, 0, 0)
	mid = Vector3(d.s, 0, d.c) if axis == "x" else Vector3(d.c, 0, d.s)
	position = mid + along * 0.47 * d.hinge + Vector3(0, 0.014, 0)
	var dir: Vector3 = -along * float(d.hinge)
	base = atan2(-dir.z, dir.x)
	open_sign = signf((normal * d.swing).dot(Vector3(dir.z, 0, -dir.x)))
	_leaf = (load("res://assets/models/%s.glb" % ("door_steel" if steel or GameAssets.level_name == "jva" and id.begins_with("c") else "door")) as PackedScene).instantiate(); GameAssets.dress(_leaf); add_child(_leaf)
	_block = StaticBody3D.new(); _block.collision_layer = 4; _block.collision_mask = 0; add_child(_block); _shape(_block, 0.10)
	_sight = AnimatableBody3D.new(); _sight.collision_layer = 8; _sight.collision_mask = 0; _sight.sync_to_physics = false; add_child(_sight); _shape(_sight, 0.05)
	rotation.y = base; relight()

## found open when the mission begins
func stand_open() -> void: amount = 1.0; target = 1.0; rotation.y = base + open_sign * deg_to_rad(98.0); _block.collision_layer = 0
func relight() -> void: GameAssets.set_probe(_leaf, (GameAssets.light_at(mid + normal * 0.6 + Vector3.UP) + GameAssets.light_at(mid - normal * 0.6 + Vector3.UP)) * 0.5)
func _shape(o: CollisionObject3D, t: float) -> void:
	var cs := CollisionShape3D.new(); var bx := BoxShape3D.new(); bx.size = Vector3(0.94, 2.06, t); cs.shape = bx; cs.position = Vector3(0.47, 1.03, 0); o.add_child(cs)

func barred() -> bool: return lock != ""
func is_open() -> bool: return target > 0.5
func see_through() -> bool: return amount > 0.04

func set_open(o: bool, fast := false) -> void:
	target = 1.0 if o else 0.0; rate = 9.0 if fast else 1.7
	var far := Game.me.muffled(mid + Vector3.UP) if Game.me else false
	if fast: Sfx.at("ram", mid + Vector3.UP, 6.0, 1.0, far)
	else: Sfx.at("door", mid + Vector3.UP, -7.0, randf_range(0.92, 1.08), far)

func other(room: String) -> String: return b if room == a else a

func _physics_process(dt: float) -> void:
	if is_equal_approx(amount, target): return
	amount = move_toward(amount, target, dt * rate)
	var e := amount * amount * (3.0 - 2.0 * amount) if rate < 5.0 else amount
	rotation.y = base + open_sign * e * deg_to_rad(98.0)
	_block.collision_layer = 0 if amount > 0.25 else 4
	Game.me.rooms_dirty = true
