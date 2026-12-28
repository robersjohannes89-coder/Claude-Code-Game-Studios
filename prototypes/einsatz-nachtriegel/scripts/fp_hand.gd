# PROTOTYPE - NOT FOR PRODUCTION
class_name FpHand
extends Node3D
## One of the player's own hands: a wrist that is placed from outside and fingers that ease from pose to pose.
static var POSES := {}
var skel: Skeleton3D
var meshes: Array = []
var _q := {}                 ## bone -> current rotation out of rest
var _rest := {}
var _side := "R"
static func poses() -> Dictionary:
	if POSES.is_empty(): POSES = JSON.parse_string(FileAccess.get_file_as_string("res://data/hand_poses.json"))
	return POSES
## where the wrist is when the hand holds, in this pose, a thing that lies at t (x right, y along the grip or magazine, z back)
static func at(nm: String, t: Transform3D) -> Transform3D:
	var a: Array = poses()._prop[nm]; return t * Transform3D(Vector3(a[0], a[1], a[2]), Vector3(a[3], a[4], a[5]), Vector3(a[6], a[7], a[8]), Vector3(a[9], a[10], a[11])).affine_inverse()
func setup(side: String) -> void:
	poses(); _side = side
	var m: Node3D = (load("res://assets/models/hand_%s.glb" % side) as PackedScene).instantiate(); GameAssets.dress(m); add_child(m)
	skel = m.find_children("*", "Skeleton3D", true, false)[0]
	for i in skel.get_bone_count(): var n := skel.get_bone_name(i); if n.begins_with("f") and n.length() == 3: _q[i] = Quaternion.IDENTITY; _rest[i] = skel.get_bone_rest(i).basis.get_rotation_quaternion()
## the forearm runs towards the elbow, which stays beside the body however the hand is turned
func elbow(at: Vector3, dt: float) -> void:
	if _fore < 0: _fore = skel.find_bone("forearm"); _frest = skel.get_bone_rest(_fore).basis.get_rotation_quaternion()
	var d := (skel.global_transform.affine_inverse() * at - skel.get_bone_global_rest(_fore).origin).normalized(); var a := minf(Vector3.BACK.angle_to(d), 1.0); var ax := Vector3.BACK.cross(d)
	var q := Quaternion(ax.normalized(), a) if ax.length() > 0.001 else Quaternion.IDENTITY; _fq = _fq.slerp(q, 1.0 - exp(-dt * 25.0)); skel.set_bone_pose_rotation(_fore, _fq * _frest); skel.set_bone_pose_scale(_fore, Vector3(1.0, 1.0, 1.9)) # long enough that its end is never in view
var _fore := -1
var _frest: Quaternion
var _fq := Quaternion.IDENTITY
func pose(nm: String, dt: float) -> void:
	var p: Dictionary = POSES.get(nm, POSES.open); var k := 1.0 - exp(-dt * (30.0 if nm.begins_with("trigger") else 17.0))
	var m := 1.0 if POSES._side.get(nm, _side) == _side else -1.0 # made for the other hand: mirrored
	for i in _q:
		var a: Array = p.get(skel.get_bone_name(i), [0, 0, 0]); _q[i] = (_q[i] as Quaternion).slerp(Quaternion.from_euler(Vector3(a[0], a[1] * m, a[2] * m) * PI / 180.0), k)
		skel.set_bone_pose_rotation(i, _rest[i] * _q[i])
