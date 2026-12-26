class_name DayRules
extends Node
## What happens in a place on a day of the story. A place is used on many days, so its people and things
## have no script of their own: they follow the rules of a data file.
##
## {"things": {"Name": [rule, ...]}, "people": {"Name": [when, ...]}, "begin": [rule, ...]}
## Things are children of `objects`, people are children of `people`. The first rule that fits is the one that counts.
## A thing without a fitting rule stays what it was in the scene. A person without a fitting "when" is not here.
## A rule may have:
##   "when": ["day=5", "known", "!not_known", "paper:letter", "!paper:letter"], see Story.fits()
##   "prompt": what the player reads while looking at the thing
## and then, in this order, "think": a thought or several in turn, "talk": ["Conversation", "part"],
## "call": a part of the talk on the telephone, "tell": the same without dialing, "read": ["title", "text"]
## and a "thought" about it, "paper": a paper to read and keep,
## "sets": what is known after it, "do": something that only the scene knows, see `asked`,
## "go": {"scene", "entrance", "day", "card"}: the way to another place, see travel().
## With "off": true nothing can be done with the thing.
## The rules in "begin" are looked through when the player comes in, all that fit.
## "shows": {"Thing": [when, ...]} is for things that are not always here.
## "times": [{"when", "time": [hours, minutes], "lamps": {group: strength}, "outside": what is left of the view}]: the first
## that fits is what the place looks like.

## The rule wants something that only the scene can do.
signal asked(what: String)
## Something has been used and is over: what is known may be different now.
signal changed

const SCENES := "res://scenes/%s.tscn"
const SLOW_FADE := 1.4

@export_file("*.json") var file := ""
@export var objects: Node3D
@export var people: Node3D
## The conversations with people, by name.
@export var conversations: Node
@export var player: Player
@export var hud: InteractionUI
@export var ui: BroadcastUI
## The talk of the telephone, if there is one.
@export var phone_talk: Talk
@export var music: Music

var _rules := {}
## Name of a thing: the interactable that follows the rules, and the one from the scene.
var _things := {}
var _usual := {}
var _turns := {}
var _busy := false


func _ready() -> void:
	var data = JSON.parse_string(FileAccess.get_file_as_string(file))
	if not data is Dictionary:
		push_error("Bad or missing rules: " + file)
		return
	_rules = data
	for thing: String in _rules.get("things", {}):
		_take_over(thing)


## The player has come in. Call it when the scene is ready.
func begin() -> void:
	refresh()
	for rule: Dictionary in _rules.get("begin", []):
		if Story.fits(rule.get("when", [])):
			await _follow(rule, "begin")


## Shows everything as it is now.
func refresh() -> void:
	for thing: String in _things:
		var rule := _rule_of(thing)
		var today := follower(thing)
		var off: bool = rule.get("off", false)
		_enable(today, not rule.is_empty() and not off)
		if _usual.has(thing):
			_enable(_usual[thing], rule.is_empty())
		if rule.has("prompt"):
			today.prompt = rule["prompt"]
	for person: String in _rules.get("people", {}):
		if people and people.has_node(person):
			var here: bool = _rules["people"][person].any(func(when: Array) -> bool: return Story.fits(when))
			(people.get_node(person) as Node3D).visible = here
	for thing: String in _rules.get("shows", {}):
		var shown: bool = _rules["shows"][thing].any(func(when: Array) -> bool: return Story.fits(when))
		(objects.get_node(thing) as Node3D).visible = shown
	player.look_again()


## What the clocks and the lamps of a place show now, see "times".
static func find_time(rules_file: String) -> Dictionary:
	var data = JSON.parse_string(FileAccess.get_file_as_string(rules_file))
	if data is Dictionary:
		for time: Dictionary in data.get("times", []):
			if Story.fits(time.get("when", [])):
				return time
	return {}


## The interactable that follows the rules of this thing.
func follower(thing: String) -> Interactable:
	return _things[thing]


func think(text: String) -> void:
	hud.show_remark(text)


## The thing from the scene steps back while there is a rule for the same place.
func _take_over(thing: String) -> void:
	var usual: Interactable = objects.get_node_or_null(thing)
	if usual == null:
		push_error("No thing \"%s\" for the rules in %s" % [thing, file])
		return
	var today := usual
	# A plain interactable is there only for the rules.
	if usual.get_script() != Interactable:
		today = Interactable.new()
		today.name = thing + "Today"
		today.monitoring = false
		today.collision_layer = usual.collision_layer
		today.prompt = usual.prompt
		var reach: CollisionShape3D = usual.get_node("Reach").duplicate()
		today.add_child(reach)
		objects.add_child(today)
		today.global_transform = usual.global_transform
		_usual[thing] = usual
	_things[thing] = today
	today.interacted.connect(_on_used.bind(thing))


func _rule_of(thing: String) -> Dictionary:
	for rule: Dictionary in _rules["things"][thing]:
		if Story.fits(rule.get("when", [])):
			return rule
	return {}


func _enable(thing: Interactable, yes: bool) -> void:
	(thing.get_node("Reach") as CollisionShape3D).set_deferred("disabled", not yes)


func _on_used(thing: String) -> void:
	if _busy:
		return
	var rule := _rule_of(thing)
	if not rule.is_empty():
		await _follow(rule, thing)


func _follow(rule: Dictionary, thing: String) -> void:
	_busy = true
	if rule.has("think"):
		_think_in_turn(rule["think"], thing)
	if rule.has("talk"):
		await _talk(rule["talk"][0], rule["talk"][1])
	if rule.has("call"):
		await _call(rule["call"], true)
	if rule.has("tell"):
		await _call(rule["tell"], false)
	if rule.has("read"):
		hud.open_text(rule["read"][0], rule["read"][1])
		if rule.has("thought"):
			hud.reading_finished.connect(think.bind(rule["thought"]), CONNECT_ONE_SHOT)
	if rule.has("paper"):
		hud.open_paper(rule["paper"])
	Story.learn(rule.get("sets", []))
	Story.save()
	_busy = false
	if rule.has("go"):
		if rule.has("do"):
			asked.emit(rule["do"])
		travel(player, hud, rule["go"])
		return
	refresh()
	if rule.has("do"):
		asked.emit(rule["do"])
	changed.emit()


## {"scene", "entrance", "day", "card", "title", "sets", "door"}: a card with a few words stands for the time
## between two places. "door": false is for a way without a door, for example to sleep.
static func travel(player: Player, hud: InteractionUI, way: Dictionary) -> void:
	player.can_move = false
	if way.get("door", true):
		hud.open_door()
		Passage.came_through_door = true
	await hud.fade(true, Passage.FADE if way.get("door", true) else SLOW_FADE)
	if way.has("day"):
		Story.day = way["day"]
	Story.learn(way.get("sets", []))
	var scene: String = SCENES % way["scene"]
	if way.has("card"):
		Passage.came_through_door = false
		DayCard.show_before(hud.get_tree(), way["card"], scene, way.get("entrance", ""), way.get("title", ""))
	else:
		Passage.go(hud.get_tree(), scene, way.get("entrance", ""))


func _think_in_turn(thoughts: Variant, thing: String) -> void:
	if thoughts is String:
		hud.show_remark(thoughts)
		return
	var turn: int = _turns.get(thing, 0)
	hud.show_remark(thoughts[turn % thoughts.size()])
	_turns[thing] = turn + 1


func _talk(who: String, part: String) -> void:
	if music:
		music.stay_under_speech(1.0)
	var conversation: Conversation = conversations.get_node(who)
	conversation.play(part)
	await conversation.finished
	if music:
		music.come_forward()


## The receiver is up, somebody answers after the dialing. Or it is a talk with somebody across the room.
func _call(part: String, on_phone: bool) -> void:
	player.can_move = false
	hud.hide()
	if music:
		music.stay_under_speech(1.0)
	if on_phone:
		var dialing: AudioStreamPlayer = phone_talk.get_node("Dialing")
		dialing.play()
		await dialing.finished
	await phone_talk.play(part)
	if on_phone:
		(phone_talk.get_node("Put") as AudioStreamPlayer).play()
	if music:
		music.come_forward()
	hud.show()
	player.can_move = true
