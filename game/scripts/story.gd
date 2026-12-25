class_name Story
extends RefCounted
## What the game remembers between the locations and between the runs: the day, what has happened
## and where to go on from. It is saved every time the player comes to another place.

const FILE := "user://story.cfg"
const FIRST_SCENE := "res://scenes/act1_studio_air.tscn"

## 1 is Thursday, the day of show 847.
static var day := 1
## What has happened: a name and true, or what the player has chosen.
static var known := {}

static var _scene := FIRST_SCENE
static var _entrance := ""


static func begin() -> void:
	day = 1
	known = {}
	Gloom.stress = 1


static func can_go_on() -> bool:
	return FileAccess.file_exists(FILE)


## The player has come to a place: the next run begins here.
static func arrive(scene: String, entrance: String) -> void:
	_scene = scene
	_entrance = entrance
	var file := ConfigFile.new()
	file.set_value("story", "day", day)
	file.set_value("story", "known", known)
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
	Gloom.stress = file.get_value("story", "stress", 1)
	_scene = file.get_value("story", "scene", FIRST_SCENE)
	_entrance = file.get_value("story", "entrance", "")
	# A place that is not in this version of the game any more.
	if not ResourceLoader.exists(_scene):
		_scene = FIRST_SCENE
		_entrance = ""


static func go_on(tree: SceneTree) -> void:
	Passage.go(tree, _scene, _entrance)


## The story is over: the next run begins from the beginning.
static func forget() -> void:
	begin()
	if can_go_on():
		DirAccess.remove_absolute(FILE)
