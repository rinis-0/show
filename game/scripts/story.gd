class_name Story
extends RefCounted
## What the game remembers between the locations and between the runs: the day, what has happened
## and where to go on from. It is saved every time the player comes to another place.

const FILE := "user://story.cfg"
const FIRST_SCENE := "res://scenes/act1_studio_air.tscn"
const CONTRACT := "contract"
## The show was not on: in the cafe on Thursday, at home on Friday.
const MISSING_ONCE := "show_missing"
const MISSING_TWICE := "show_missing_twice"

## From this day on the places look this much worse. Nobody should be able to say on which day it began.
const LATER_STAGES := [[3, 0.6], [5, 0.7], [7, 0.8], [9, 0.95], [12, 1.1], [13, 1.25], [15, 1.4], [19, 1.5], [22, 1.6],
	[24, 1.7], [26, 1.75], [28, 1.8], [29, 1.9], [30, 2.1], [40, 1.0]]

## 1 is Thursday, the day of show 847.
static var day := 1
## What has happened: a name and true, or what the player has chosen.
static var known := {}
## The papers in the folder of the host, in the order they came. The contract has always been there.
static var papers: Array[String] = [CONTRACT]

static var _scene := FIRST_SCENE
static var _entrance := ""


static func begin() -> void:
	day = 1
	known = {}
	papers = [CONTRACT]
	Gloom.stress = 1


static func can_go_on() -> bool:
	return FileAccess.file_exists(FILE)


## The player has come to a place: the next run begins here.
static func arrive(scene: String, entrance: String) -> void:
	_scene = scene
	_entrance = entrance
	save()


## The place stays the same: the next run begins at its entrance.
static func save() -> void:
	var file := ConfigFile.new()
	file.set_value("story", "day", day)
	file.set_value("story", "known", known)
	file.set_value("story", "papers", papers)
	file.set_value("story", "stress", Gloom.stress)
	file.set_value("story", "scene", _scene)
	file.set_value("story", "entrance", _entrance)
	file.save(FILE)


## Reads the saved story, but does not go anywhere yet.
static func recall() -> void:
	var file := ConfigFile.new()
	if file.load(FILE) != OK:
		return
	day = file.get_value("story", "day", 1)
	known = file.get_value("story", "known", {})
	papers.assign(file.get_value("story", "papers", [CONTRACT]))
	Gloom.stress = file.get_value("story", "stress", 1)
	_scene = file.get_value("story", "scene", FIRST_SCENE)
	_entrance = file.get_value("story", "entrance", "")
	# A place that is not in this version of the game any more.
	if not ResourceLoader.exists(_scene):
		_scene = FIRST_SCENE
		_entrance = ""


static func go_on(tree: SceneTree) -> void:
	Passage.go(tree, _scene, _entrance)


## The player has kept a copy of a paper. The same paper is never kept twice.
static func keep(paper: String) -> void:
	if not papers.has(paper):
		papers.append(paper)
		save()


## Whether all of this is so: "known", "!not_known", "day=5", "day<9", "day>2", "paper:letter", "!paper:letter",
## or "table=anton" for what the player has chosen.
static func fits(when: Array) -> bool:
	return when.all(_is_so)


static func _is_so(what: String) -> bool:
	if what.begins_with("!"):
		return not _is_so(what.substr(1))
	if what.begins_with("paper:"):
		return papers.has(what.trim_prefix("paper:"))
	if what.begins_with("day<"):
		return day < what.trim_prefix("day<").to_int()
	if what.begins_with("day>"):
		return day > what.trim_prefix("day>").to_int()
	if what.contains("="):
		var asked := what.get_slice("=", 0)
		var is_it: Variant = day if asked == "day" else known.get(asked, "")
		return str(is_it) == what.get_slice("=", 1)
	return known.has(what)


static func learn(what: Array) -> void:
	for thing: String in what:
		known[thing] = true


## How much worse the places have got because of what has happened, in levels of Gloom.
## It is the same for every player and too little to be noticed at once.
static func stage() -> float:
	if known.has(MISSING_TWICE) and day > 2:
		var level := 0.6
		for step: Array in LATER_STAGES:
			if day >= step[0]:
				level = step[1]
		return level
	if known.has(MISSING_TWICE):
		return 0.6
	if known.has("recorded_848"):
		return 0.45
	return 0.3 if known.has(MISSING_ONCE) else 0.0


## The story is over: there is nothing to go on with.
static func erase() -> void:
	known = {}
	papers = [CONTRACT]
	if can_go_on():
		DirAccess.remove_absolute(FILE)
