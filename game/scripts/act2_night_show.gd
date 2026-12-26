extends "res://scripts/act1_studio_air.gd"
## Show 855 as it goes on air at 03:40 on channel 17: the whole screen is the control TV set of the cable company.
## The host sees what the player has answered in the daytime.

const BACK := "res://scenes/act2_cable.tscn"
const ANSWERS := "answers_855"
const SAW := "saw_855"
## So much of it has to be seen, then Esc winds to the end.
const TO_SEE := 14.0
const HINT := "[Esc] досматривать не обязательно"

var _seen := 0.0


func _ready() -> void:
	Passage.remember(scene_file_path)
	WarmUp.draw.call_deferred($Screen/World)
	Broadcast.put_answers(Story.known.get(ANSWERS, []))
	for somebody: Node3D in [$Screen/World/Visit/Lera, $Screen/World/Palych]:
		somebody.hide()
	_ui.hide()
	_player.can_move = false
	_on_air.start(true)
	_broadcast_ui.fade(false, 1.2)
	_broadcast_ui.warm_up()
	await _broadcast.play_recording()
	_broadcast_ui.skipping = false
	_broadcast_ui.fade(true, 0.5)
	_music.leave(0.5)
	await get_tree().create_timer(0.8, false).timeout
	Story.known[SAW] = true
	Passage.go(get_tree(), BACK, "Duty")


func _process(delta: float) -> void:
	var could := _seen > TO_SEE
	if not could:
		_broadcast_ui.show_hint("")
	_seen += delta
	if _seen > TO_SEE and not could:
		_broadcast_ui.show_hint(HINT)


func _input(event: InputEvent) -> void:
	if event.is_action_pressed("ui_cancel"):
		get_viewport().set_input_as_handled()
		if _seen > TO_SEE:
			_broadcast_ui.skipping = true
			_broadcast_ui.show_hint("")
