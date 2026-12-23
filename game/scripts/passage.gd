class_name Passage
extends Interactable
## A door to another location. The screen goes black, then the other scene begins at one of its entrances.

## Where the player has come in. Empty means that the scene begins from the beginning.
static var entrance := ""
## The locations the player has been to stay in memory: coming back is quick.
static var _known := {}

@export_file("*.tscn") var leads_to := ""
## The name of the entrance there.
@export var arrive_at := ""
@export var ui: InteractionUI

const FADE := 0.5

var _leaving := false


func interact() -> void:
	if _leaving:
		return
	_leaving = true
	super()
	await ui.fade(true, FADE)
	go(get_tree(), leads_to, arrive_at)


## The old scene leaves right after its frame signal. Otherwise what still waits for that signal,
## for example an unfinished line, would wake up once more outside of the tree and hang.
static func go(tree: SceneTree, scene: String, arrive: String) -> void:
	await tree.process_frame
	entrance = arrive
	remember(scene)
	tree.change_scene_to_packed.call_deferred(_known[scene])


static func remember(scene: String) -> void:
	if not _known.has(scene):
		_known[scene] = load(scene)
