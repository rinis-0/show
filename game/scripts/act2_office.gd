extends DayPlace
## The administration on the days of the story. On the evening of the last Friday the way out ends here:
## it creaks above the passage, it is dark, and then he sees what has fallen.

const AFTER := "Fallen"
const FELL := "beam_fell"
## Seconds of silence between the noise and the picture.
const SILENCE := 1.7

@onready var _beam: Node3D = $Screen/World/Beam


func _ready() -> void:
	var fell := Story.known.has(FELL) and Story.day == 23
	_beam.visible = fell
	for shape: CollisionShape3D in _beam.find_children("*", "CollisionShape3D", true, false):
		shape.disabled = not fell
	super()


func _on_asked(what: String) -> void:
	if what == "leave":
		_fall()


## Nothing is shown of it: a creak, the dark, a dull thud.
func _fall() -> void:
	_player.can_move = false
	($Creak as AudioStreamPlayer).play()
	await get_tree().create_timer(1.5, false).timeout
	await _ui.fade(true, 0.5)
	($Thud as AudioStreamPlayer).play()
	Story.known[FELL] = true
	await get_tree().create_timer(SILENCE, false).timeout
	Passage.go(get_tree(), scene_file_path, AFTER)
