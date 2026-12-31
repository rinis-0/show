class_name Broadcast
extends Node3D
## The first show, step by step from a data file. The player sees the host through the studio
## camera and answers for him. While a report runs and after the show the picture is what
## the host himself sees.

## How the host dealt with the doubtful texts, in order: "read", "joke" or "snap".
signal finished(said: Array[String])
signal break_started
signal break_ended
signal beat_requested(beat: String)
signal music_requested(part: AudioStream)
## 0 is as usual, less is quieter.
signal music_level_requested(db: float)

## {"show": [step, ...], "after": {"start": [...], "read": [...], "joke": [...], "snap": [...], "end": [...]}}
## Without an after section the crew speak during free play instead.
## A step may have, in the order they happen: "music", "silence" instead of it, "title" over the picture, "view" of the
## camera, "photo" with its "place", "caption" and "sound" of the audience, "look_up" of the host,
## "line" (and "loud"), "seconds" of waiting, "choice", "report" with "backstage", "credits".
## In a recording the answers are heard as "aired", or as they were on the card. "aired" of a choice is
## what the host says before he answers. "report_rest" was on air while the host had his coffee.
@export_file("*.json") var script_file := ""
@export var ui: BroadcastUI
@export var prompter: PrompterUI
@export var on_air: OnAir
@export var fair: FairReport
## Lit while the camera is on.
@export var tally: Node3D
## Goes up to the eyes for a sip. All parts share one origin.
@export var mug: Array[Node3D] = []

const FIRST_LOOK := 42.0
const OPERATOR := 30.0
const RELAXED := 46.0
const OWN_EYES := 60.0
const MUSIC := {
	"opening": preload("res://assets/music/show/opening.ogg"),
	"news": preload("res://assets/music/show/news.ogg"),
	"quiz": preload("res://assets/music/show/quiz.ogg"),
	"fair": preload("res://assets/music/show/fair.ogg"),
	"pigeons": preload("res://assets/music/show/pigeons.ogg"),
	"finale": preload("res://assets/music/show/finale.ogg"),
}
## The music of the report from the monitor in the studio.
const FROM_MONITOR := -9.0
const NO_MUSIC := -60.0
const OFF_AIR := preload("res://assets/music/broadcast/06_off_air.wav")
const PHOTOS := "res://assets/photos/%s.png"
## Only these answers tell how the host copes.
const COPING: Array[String] = ["read", "joke", "snap"]
## The mug stands here, from its own origin, and comes to the mouth in the space of the camera.
const MUG := Vector3(-0.36, 0.05, 0.12)
const SIP := Vector3(0.035, -0.115, -0.21)
const HOLD := Vector3(0.115, -0.17, -0.29)

var _script: Dictionary
var _said: Array[String] = []
## Numbers of all answers, for the recording. They are kept when the player leaves the studio.
static var _answers: Array[int] = []
var _recorded := false
var _replayed := 0

@onready var _camera: Camera3D = $Camera
@onready var _seat := _camera.position


func _ready() -> void:
	var data = JSON.parse_string(FileAccess.get_file_as_string(script_file))
	if data is Dictionary:
		_script = data
	else:
		push_error("Bad or missing broadcast: " + script_file)


## The answers of the last show, to put them away for a recording that is seen much later.
static func answers() -> Array:
	return _answers.duplicate()


static func put_answers(answers_: Array) -> void:
	_answers.assign(answers_)


func play() -> void:
	_answers.clear()
	_frame_host("desk")
	ui.show_hint("")
	await _play_steps(_script.get("show", []))
	await _open_eyes()
	if _script.has("after"):
		await _after_show()
		_look(OWN_EYES, 0.0, 1.0)
		await _wait(1.0)
	ui.show_hint("")
	finished.emit(_said)


## The show as it went on air, with the answers of the player. Stops when the UI skips.
func play_recording() -> void:
	_recorded = true
	_replayed = 0
	_frame_host("desk")
	await _play_steps(_script.get("show", []))
	on_air.host.look_up(false)
	_recorded = false


## Keep room for the news photos on the left. Only the first show uses these lenses.
func _frame_host(view: String) -> void:
	on_air.show_desk(view)
	var camera := on_air.camera
	match view:
		"desk":
			camera.cut(OnAir.SEAT_VIEW, OnAir.SEAT + Vector3(-0.25, 0.028, 0), 11.6)
			camera.zoom(11.0, OnAir.SEAT + Vector3(-0.24, 0.035, 0), 8.0)
		"close":
			camera.cut(OnAir.SEAT_VIEW, OnAir.SEAT + Vector3(-0.01, 0.079, 0), 7.8)
		"wide":
			camera.cut(OnAir.SEAT_VIEW, OnAir.SEAT + Vector3(0, -0.07, 0), 14.8)
			camera.zoom(18.0, OnAir.SEAT + Vector3(0, -0.12, 0), 5.0)


func _play_steps(steps: Array) -> void:
	for step: Dictionary in steps:
		if ui.skipping:
			return
		await _play_step(step)


func _play_step(step: Dictionary) -> void:
	if step.has("music"):
		music_requested.emit(MUSIC[step["music"]])
	if step.has("silence"):
		music_level_requested.emit(NO_MUSIC if step["silence"] else 0.0)
	ui.show_title(step.get("title", ""))
	beat_requested.emit(step.get("beat", "news"))
	if step.has("view"):
		_frame_host(step["view"])
	if step.has("photo"):
		var photo: String = step["photo"]
		ui.show_photo(load(PHOTOS % photo) if photo != "" else null, step.get("place", ""))
	ui.show_caption(step.get("caption", ""))
	if step.has("sound"):
		on_air.sound(step["sound"])
	on_air.host.look_up(step.get("look_up", false))
	if step.has("line"):
		on_air.host.loud = step.get("loud", false)
		await on_air.say(step["line"])
		on_air.host.loud = false
	if step.has("seconds"):
		await ui.wait(step["seconds"])
	ui.hide_line()
	if step.has("choice"):
		await _ask(step["choice"])
	if step.has("report"):
		music_requested.emit(MUSIC["fair"])
		if _recorded:
			await _show_report(step["report"] + step.get("report_rest", []))
			on_air.start(true)
			_frame_host("desk")
		else:
			await _run_report(step["report"], step["backstage"])
	if step.has("credits"):
		await ui.roll_credits(step["credits"])
	if step.has("sound"):
		on_air.hush(step["sound"], 2.0)


func _ask(choice: Dictionary) -> void:
	if _recorded:
		await _repeat_answer(choice)
		return
	ui.under_prompter(true)
	var index: int
	if Story.day <= 2:
		index = await _improvise(choice)
	else:
		index = await prompter.choose(choice)
	ui.under_prompter(false)
	_answers.append(index)
	if index == PrompterUI.LATE:
		await _play_steps(choice.get("late", []))
		return
	var answer: Dictionary = choice["answers"][index]
	if COPING.has(answer["kind"]):
		_said.append(answer["kind"])
	await _deliver(answer)
	await _play_steps(answer.get("then", []))


func _improvise(choice: Dictionary) -> int:
	music_level_requested.emit(-5.0)
	var slow := create_tween().set_trans(Tween.TRANS_SINE).set_ease(Tween.EASE_IN_OUT)
	slow.tween_property(on_air, "pace", 0.13, 0.25)
	var index: int = await prompter.choose(choice)
	slow.kill()
	music_level_requested.emit(0.0)
	var resume := create_tween().set_trans(Tween.TRANS_SINE).set_ease(Tween.EASE_IN_OUT)
	await resume.tween_property(on_air, "pace", 1.0, 0.2).finished
	return index


func _repeat_answer(choice: Dictionary) -> void:
	# The show was skipped: nobody has answered.
	var index: int = _answers[_replayed] if _replayed < _answers.size() else choice.get("usual", 0)
	_replayed += 1
	# Older recordings of 847 may still point at the retired third reply.
	if index >= choice["answers"].size():
		index = choice.get("usual", 0)
	for line: String in choice.get("aired", []):
		await on_air.say(line)
	if index == PrompterUI.LATE:
		await ui.wait(1.0)
		ui.hide_line()
		await _play_steps(choice.get("late", []))
		return
	var answer: Dictionary = choice["answers"][index]
	await _deliver(answer)
	await _play_steps(answer.get("then", []))


func _deliver(answer: Dictionary) -> void:
	beat_requested.emit(answer.get("beat", "news"))
	await on_air.say(answer.get("aired", answer["text"]))
	ui.hide_line()


func _show_report(lines: Array) -> void:
	await fair.play(lines)
	fair.stop()


## The audience watches a recorded report, and the studio has a minute for itself.
func _run_report(lines: Array, backstage: Array) -> void:
	await _show_report(lines)
	music_level_requested.emit(FROM_MONITOR)
	_show_own_eyes()
	break_started.emit()
	_camera.fov = OWN_EYES
	# Leans back in the chair.
	_lean(Vector3(0.0, -0.05, -0.12), 4.5, 1.4)
	var home := mug[0].global_position + MUG
	for step: Dictionary in backstage:
		match step.get("do", ""):
			"sip":
				await _move_mug(home, _camera.global_transform * SIP, 0.0, -34.0, 0.75)
			"hold":
				await _move_mug(mug[0].global_transform * MUG, _camera.global_transform * HOLD, -34.0, -4.0, 0.42)
			"down":
				await _move_mug(mug[0].global_transform * MUG, home, -4.0, 0.0, 0.55)
			"look":
				create_tween().set_trans(Tween.TRANS_SINE).tween_property(_camera, "fov", RELAXED, 1.4)
			"sit_up":
				_lean(Vector3.ZERO, 3.0, 0.7)
		if step.has("line"):
			await on_air.say(step["line"])
		ui.hide_line()
		if step.has("seconds"):
			await ui.wait(step["seconds"])
	break_ended.emit()
	beat_requested.emit("welcome")
	# The professional smile is back at once.
	on_air.start()
	_frame_host("desk")
	tally.show()
	await ui.wait(0.8)


## The show is over: from here on the player looks out of the host again.
func _open_eyes() -> void:
	ui.fade(true, 0.25)
	await _wait(0.4)
	# The music breaks off.
	music_requested.emit(OFF_AIR)
	_show_own_eyes()
	on_air.sound("Hum")
	_lean(Vector3.ZERO, 0.0, 0.01)
	_camera.fov = FIRST_LOOK
	ui.fade(false, 0.9)
	await _wait(0.9)


func _show_own_eyes() -> void:
	on_air.stop()
	tally.hide()
	_camera.make_current()


## The operator looks up from the camera and says what he thinks.
func _after_show() -> void:
	var after: Dictionary = _script.get("after", {})
	_look(OPERATOR, 4.5, 1.6)
	await _wait(0.6)
	await _say(after.get("start", []))
	await _say(after.get(_said.back() if not _said.is_empty() else "read", []))
	await _say(after.get("end", []))
	await ui.wait(0.35)


func _say(lines: Array) -> void:
	for line: String in lines:
		await on_air.say(line)
	ui.hide_line()


## Moves the middle of the mug and tips it over to the eyes.
func _move_mug(from: Vector3, to: Vector3, tip_from: float, tip_to: float, time: float) -> void:
	var move := func(done: float) -> void:
		var turn := Basis(Vector3.RIGHT, deg_to_rad(lerpf(tip_from, tip_to, done)))
		var at := from.lerp(to, done) + Vector3.UP * sin(done * PI) * 0.04
		for part in mug:
			part.global_transform = Transform3D(turn, at - turn * MUG)
	await create_tween().set_trans(Tween.TRANS_SINE).set_ease(Tween.EASE_IN_OUT).tween_method(move, 0.0, 1.0, time).finished


func _look(fov: float, pitch: float, time: float) -> void:
	var tween := create_tween().set_parallel().set_trans(Tween.TRANS_SINE).set_ease(Tween.EASE_IN_OUT)
	tween.tween_property(_camera, "fov", fov, time)
	tween.tween_property(_camera, "rotation_degrees:x", pitch, time)


func _lean(by: Vector3, pitch: float, time: float) -> void:
	var tween := create_tween().set_parallel().set_trans(Tween.TRANS_SINE).set_ease(Tween.EASE_IN_OUT)
	tween.tween_property(_camera, "position", _seat + by, time)
	tween.tween_property(_camera, "rotation_degrees:x", pitch, time)


func _wait(seconds: float) -> void:
	await get_tree().create_timer(seconds, false).timeout
