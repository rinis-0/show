class_name DreamRoom
extends Node
## A dream about a riddle: a place that the host knows, without people. He takes two things and goes to the door.
## The right two together are the answer. Any others go back to their places, and after two mistakes he may wake up.
## The order does not matter. Nothing that he does here changes what he knows by day.
##
## {"room": {"begin", "hint": thoughts, "door": prompt, "few": thought, "pair": [name, name], "wrong": [voice or card, ...],
##  "things": {name: [prompt, thought]}, "solved": thought, "card": lines, "sets", "next", "awake": see DayRules.travel()}}
## "pairs" instead of "pair" when more than one is right. "astray": {"pair", "next"} is a wrong pair with a way of its own.
## "how" beside the rooms: what one does here in plain words. It is said again when the player stands still for long.

const MISTAKES := 2
const PUT_BACK := "Положить на место"
const WAKE_UP := "Проснуться"
const HINT_AFTER := 7.0
## Nothing has been taken for so long: another hint.
const STUCK_AFTER := 32.0
const CARD_TIME := 2.8
const SOLVED_TIME := 4.6
const TAKE_TIME := 0.45
## Where the two things are and how big. So near to the eyes they do not go through the walls.
const HANDS := [Vector3(-0.17, -0.136, -0.35), Vector3(0.17, -0.136, -0.35)]
const IN_HAND_SIZE := 0.113

@export_file("*.json") var file := ""
@export var room := ""
## Every child is an Interactable with the child Look.
@export var things: Node3D
@export var door: Interactable
@export var way_out: Interactable
@export var player: Player
@export var hud: InteractionUI
@export var card: Control

var _words := {}
## Thing: what is seen of it, on its place or in a hand.
var _looks: Dictionary[Interactable, Node3D] = {}
var _taken: Array[Interactable] = []
var _mistakes := 0
var _busy := false
var _how: Array = []
var _hints := 0
var _still := 0.0


func _ready() -> void:
	var data = JSON.parse_string(FileAccess.get_file_as_string(file))
	if not data is Dictionary or not data.has(room):
		push_error("No dream \"%s\" in %s" % [room, file])
		return
	_words = data[room]
	_how = data.get("how", [])
	for thing: Interactable in things.get_children():
		thing.prompt = _words["things"][thing.name][0]
		_looks[thing] = thing.get_node("Look")
		thing.interacted.connect(_on_thing_used.bind(thing))
	door.prompt = _words["door"]
	door.interacted.connect(_on_door_used)
	way_out.prompt = WAKE_UP
	way_out.interacted.connect(func() -> void: _leave(_words["awake"]))
	_enable(way_out, false)
	card.hide()
	_begin()


func _begin() -> void:
	await get_tree().create_timer(1.0, false).timeout
	hud.show_remark(_words["begin"])
	_still = STUCK_AFTER - HINT_AFTER


func _process(delta: float) -> void:
	if _busy or not player.can_move:
		return
	_still += delta
	if _still >= STUCK_AFTER:
		_give_hint()


## First how it works here, then what this room is about.
func _give_hint() -> void:
	_still = 0.0
	var hints := _how + [_words["hint"]]
	hud.show_remark(hints[_hints % hints.size()])
	if _hints == 0:
		# The second one comes sooner.
		_still = STUCK_AFTER * 0.6
	_hints += 1


func _on_thing_used(thing: Interactable) -> void:
	if _busy:
		return
	_still = 0.0
	if _taken.has(thing):
		_put_back(thing)
		return
	if _taken.size() == 2:
		_put_back(_taken[0])
	_taken.append(thing)
	thing.prompt = PUT_BACK
	hud.show_remark(_words["things"][thing.name][1])
	_carry()


## Both things go to their hands: the first one is on the left.
func _carry() -> void:
	var eyes: Camera3D = player.get_node("Head/Camera")
	for i in _taken.size():
		var look := _looks[_taken[i]]
		if look.has_meta("home"):
			look.create_tween().set_trans(Tween.TRANS_SINE).tween_property(look, "position", HANDS[i], TAKE_TIME)
			continue
		look.set_meta("home", look.transform)
		look.reparent(eyes)
		var size := _size_of(look)
		var there := Transform3D(Basis.from_euler(Vector3(0.5, 0.25 - 0.5 * i, 0.0)).scaled(Vector3.ONE * minf(IN_HAND_SIZE / size, 1.0)), HANDS[i])
		look.create_tween().set_trans(Tween.TRANS_SINE).set_ease(Tween.EASE_OUT).tween_property(look, "transform", there, TAKE_TIME)


func _put_back(thing: Interactable) -> void:
	_taken.erase(thing)
	var look := _looks[thing]
	look.reparent(thing)
	look.transform = look.get_meta("home")
	look.remove_meta("home")
	thing.prompt = _words["things"][thing.name][0]
	player.look_again()
	_carry()


func _on_door_used() -> void:
	if _busy:
		return
	if _taken.size() < 2:
		hud.show_remark(_words["few"])
		return
	_busy = true
	var names := _taken.map(func(thing: Interactable) -> String: return thing.name)
	if _words.get("pairs", [_words.get("pair", [])]).any(_are_taken.bind(names)):
		await _solve()
		return
	if _words.has("astray") and _are_taken(_words["astray"]["pair"], names):
		_leave(_words["astray"]["next"])
		return
	await _refuse(_words["wrong"][_mistakes % _words["wrong"].size()])
	for thing: Interactable in _taken.duplicate():
		_put_back(thing)
	_mistakes += 1
	_enable(way_out, _mistakes >= MISTAKES)
	_still = STUCK_AFTER - HINT_AFTER
	_busy = false


static func _are_taken(pair: Array, names: Array) -> bool:
	return pair.all(func(thing: String) -> bool: return names.has(thing))


func _solve() -> void:
	Story.learn(_words.get("sets", []))
	if _words.has("card"):
		await _show_card(_words["card"])
	if _words.has("solved"):
		hud.show_remark(_words["solved"])
		await get_tree().create_timer(SOLVED_TIME, false).timeout
	_leave(_words["next"])


## Somebody says it who is not here, or the television does.
func _refuse(how: Variant) -> void:
	if how is Array:
		await _show_card(how)
	else:
		hud.show_remark(how)
		await get_tree().create_timer(0.8, false).timeout


func _show_card(lines: Array) -> void:
	player.can_move = false
	(card.get_node("Picture/Tube/Lines") as Label).text = "\n".join(PackedStringArray(lines))
	card.modulate.a = 0.0
	card.show()
	await create_tween().tween_property(card, "modulate:a", 1.0, 0.5).finished
	await get_tree().create_timer(CARD_TIME, false).timeout
	await create_tween().tween_property(card, "modulate:a", 0.0, 0.5).finished
	card.hide()
	player.can_move = true


func _leave(way: Dictionary) -> void:
	_busy = true
	DayRules.travel(player, hud, {"door": false}.merged(way, true))


func _size_of(look: Node3D) -> float:
	var size := 0.01
	for part: MeshInstance3D in look.find_children("*", "MeshInstance3D", true, false):
		var box := part.get_aabb()
		size = maxf(size, (part.transform.basis * box.size).abs()[(part.transform.basis * box.size).abs().max_axis_index()])
	return size


func _enable(thing: Interactable, yes: bool) -> void:
	(thing.get_node("Reach") as CollisionShape3D).set_deferred("disabled", not yes)
