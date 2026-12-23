class_name Motion
extends RefCounted
## Movements of people, made by an animator: walking, standing, talking, sitting down.
## tools/motion turns them into rows of numbers for our bodies, see the README there.

## Where the parts of the body begin in a row. A limb is a point, a direction of the joint and a turn.
const HIPS := 0
const CHEST := 7
const ARMS := 11
const LEGS := 31
const LIMB := 10
## The ankle over the floor in the movements.
const ANKLE := 0.08

## The files that are read already.
static var _ready_ones := {}

var _clips := {}


## The movements from a file. People with the same file share them.
static func of(file: String) -> Motion:
	if not _ready_ones.has(file):
		_ready_ones[file] = Motion.new(file)
	return _ready_ones[file]


func _init(file: String) -> void:
	_clips = JSON.parse_string(FileAccess.get_file_as_string(file))
	for clip: Dictionary in _clips.values():
		var rows: Array[PackedFloat32Array] = []
		for row: Array in clip["poses"]:
			rows.append(PackedFloat32Array(row))
		clip["poses"] = rows


## A moment of a movement that goes round and round, by the clock of the person.
func passing(clip: String, time: float) -> PackedFloat32Array:
	return moment(clip, fposmod(time / float(_clips[clip]["seconds"]), 1.0))


## A moment of a movement, from 0 to 1.
func moment(clip: String, part: float) -> PackedFloat32Array:
	var data: Dictionary = _clips[clip]
	var rows: Array = data["poses"]
	var ends: bool = data["ends"]
	var at := part * (rows.size() - 1 if ends else rows.size())
	var first := mini(int(at), rows.size() - 1)
	var next := mini(first + 1, rows.size() - 1) if ends else (first + 1) % rows.size()
	return blend(rows[first], rows[next], at - floorf(at))


static func blend(one: PackedFloat32Array, two: PackedFloat32Array, part: float) -> PackedFloat32Array:
	if part <= 0.0:
		return one
	if part >= 1.0:
		return two
	var row := one.duplicate()
	for i in row.size():
		row[i] = lerpf(row[i], two[i], part)
	return row


## How far a person goes in two steps, meters.
func stride() -> float:
	return _clips["walk"]["stride"]


static func point(row: PackedFloat32Array, at: int) -> Vector3:
	return Vector3(row[at], row[at + 1], row[at + 2])


static func turn(row: PackedFloat32Array, at: int) -> Basis:
	return Basis(Quaternion(row[at], row[at + 1], row[at + 2], row[at + 3]).normalized())
