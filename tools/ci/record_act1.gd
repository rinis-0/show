extends SceneTree
## Assisted capture of the real first act, not a simulated video.
## The script is copied into the Godot project only for the CI run.
## Story flags are never manufactured: the game must produce them.
## Camera repositioning and direct interaction calls replace free walking.

const FPS := 30
const OBJECTS := "Screen/World/Objects/"
const FIRST := "res://scenes/act1_studio_air.tscn"
const FRAMES_LIMIT := 30 * 1800

var _frames := 0
var _choice_frames := 0
var _choice_ui: Node
var _first_choice_saved := false
var _output := ""
var _scope := "act1"
var _last_step := "startup"


func _initialize() -> void:
	_output = OS.get_environment("SHOW_RECORD_DIR")
	_scope = OS.get_environment("SHOW_RECORD_SCOPE")
	process_frame.connect(_tick)
	_run.call_deferred()


func _tick() -> void:
	_frames += 1
	if _frames > FRAMES_LIMIT:
		_fail("Global game-time limit")
		return
	if not is_instance_valid(current_scene):
		return
	var choosing: Node = null
	for path in ["PrompterUI", "TalkUI"]:
		var panel = current_scene.get_node_or_null(path)
		if panel != null and panel.get("_choosing") == true:
			choosing = panel
			break
	if choosing == null:
		_choice_ui = null
		_choice_frames = 0
		return
	if choosing != _choice_ui:
		_choice_ui = choosing
		_choice_frames = 0
	_choice_frames += 1
	# Give the viewer time to read, and retry if the first input was not accepted.
	if _choice_frames != 30 and (_choice_frames < 90 or (_choice_frames - 90) % 30 != 0):
		return
	var cards: Array = choosing.get("_cards")
	var cursor: Control = choosing.get("_cursor")
	for card in cards:
		if not card.is_visible_in_tree():
			continue
		# Use the game's own hit-testing and input handler.
		choosing.call("_move_cursor", card.get_global_rect().get_center() - cursor.position)
		if _choice_frames == 30:
			if not _first_choice_saved and choosing.name == "PrompterUI" and _scene_is("act1_studio_air"):
				_first_choice_saved = true
				_capture("first-show-choice")
		else:
			_press("interact")
		break


func _press(action: String, pressed := true) -> void:
	var event := InputEventAction.new()
	event.action = action
	event.pressed = pressed
	event.strength = 1.0 if pressed else 0.0
	Input.parse_input_event(event)
	if pressed:
		# Input events and animations continue through the ordinary game loop.
		_release_next_frame(action)


func _release_next_frame(action: String) -> void:
	await process_frame
	_press(action, false)


func _sleep(seconds: float) -> void:
	await create_timer(seconds, false).timeout


func _wait_for(condition: Callable, label: String, seconds := 120.0) -> bool:
	for i in range(ceili(seconds * FPS)):
		if condition.call():
			return true
		await process_frame
	_fail(label)
	return false


func _scene_is(short_name: String) -> bool:
	return is_instance_valid(current_scene) and current_scene.scene_file_path.ends_with("/" + short_name + ".tscn")


func _scene(short_name: String) -> bool:
	return await _wait_for(func(): return _scene_is(short_name), "Scene " + short_name)


func _flag(key: String, seconds := 180.0) -> bool:
	return await _wait_for(func(): return Story.known.has(key), "Story flag " + key, seconds)


func _player() -> Player:
	return current_scene.get("_player") as Player


func _free() -> bool:
	return await _wait_for(func(): return is_instance_valid(current_scene) and is_instance_valid(_player()) and _player().can_move, "Player control")


func _step(label: String) -> void:
	_last_step = label
	print("CAPTURE STEP: ", label)


func _fail(label: String) -> void:
	printerr("CAPTURE FAILED at ", _last_step, ": ", label)
	quit(1)


func _capture(name: String) -> void:
	if _output.is_empty():
		return
	await RenderingServer.frame_post_draw
	var image := root.get_texture().get_image()
	if image != null and not image.is_empty():
		var error := image.save_png(_output.path_join(name + ".png"))
		if error != OK:
			printerr("Screenshot failed: ", name, " ", error)


func _stand() -> void:
	var player := _player()
	if player.get("_sitting") == true:
		player.stand_requested.emit()
		await _sleep(0.7)


## Assisted cut to a nearby viewpoint, then invoke the real Interactable.
## No pathfinding, collision/navigation test, scene skipping or flag injection.
func _use(path: String, offset := Vector3(0, 0, 1.25), floor_y := 0.0) -> bool:
	if not await _free():
		return false
	var scene := current_scene
	var object := scene.get_node_or_null(path) as Interactable
	if not is_instance_valid(object):
		_fail("Missing interactable " + path)
		return false
	var reach := object.get_node_or_null("Reach")
	if reach != null and reach.get("disabled") == true:
		_fail("Disabled interactable " + path)
		return false
	var player := _player()
	var hud := scene.get_node_or_null("InteractionUI") as InteractionUI
	if hud != null:
		await hud.fade(true, 0.22)
	var point := object.global_position
	player.global_position = Vector3(point.x + offset.x, floor_y, point.z + offset.z)
	player.velocity = Vector3.ZERO
	player.look_at_point(point)
	if hud != null:
		await hud.fade(false, 0.35)
	await _sleep(0.55)
	if not is_instance_valid(object) or current_scene != scene:
		_fail("Scene changed before " + path)
		return false
	print("CAPTURE INTERACT: ", path)
	object.interact()
	await _sleep(0.25)
	return true


func _object(name: String, offset := Vector3(0, 0, 1.25), floor_y := 0.0) -> bool:
	return await _use(OBJECTS + name, offset, floor_y)


func _run() -> void:
	seed(847)
	# Isolated user data on CI; start through the normal story initialization.
	Story.begin()
	Passage.entrance = ""
	Settings.recall()
	if change_scene_to_file(FIRST) != OK:
		_fail("Cannot load first show")
		return
	_step("Thursday: show 847")
	if not await _scene("act1_studio_air"):
		return
	await _sleep(5.0)
	await _capture("first-show")
	if not await _flag("show_847", 420.0):
		return
	if not await _free():
		return
	await _capture("after-first-show")
	if _scope == "show":
		print("CAPTURE COMPLETE: first show")
		quit(0)
		return

	_step("Thursday: tape delivery")
	await _stand()
	if not await _object("Recorder", Vector3(-0.9, 0, 0.6)):
		return
	if not await _flag("has_tape"):
		return
	await _sleep(2.0)
	if not await _object("Editor", Vector3(0, 0, -1.2)):
		return
	if not await _flag("tape_to_editor"):
		return
	await _sleep(2.0)
	if not await _object("Ledger", Vector3(0, 0, -1.0)):
		return
	var ledger = current_scene.get_node("LedgerView")
	if not await _wait_for(func(): return ledger.get_node("View").visible, "Ledger open"):
		return
	# Starts at 846, one cassette. Use the actual field controls.
	_press("move_forward")
	await _sleep(0.4)
	_press("interact")
	await _sleep(0.4)
	_press("interact")
	await _sleep(0.4)
	var hold := InputEventAction.new()
	hold.action = "interact"
	hold.pressed = true
	hold.strength = 1.0
	Input.parse_input_event(hold)
	await _sleep(1.6)
	_press("interact", false)
	if not await _flag("signed_journal"):
		return
	if not await _wait_for(func(): return not ledger.get_node("View").visible, "Ledger closed"):
		return
	await _sleep(1.0)
	if not await _object("TakeTape", Vector3(0, 0, -1.0)):
		return
	if not await _flag("has_ready_tape"):
		return
	await _sleep(1.5)
	if not await _object("CourierBox", Vector3(-1, 0, 0)):
		return
	if not await _flag("sent_847"):
		return
	await _sleep(2.0)
	if not await _object("Phone", Vector3(0, 0, 1.0)):
		return
	if not await _flag("table"):
		return
	if not await _free():
		return
	if not await _object("Exit", Vector3(-1.0, 0, 0)):
		return

	_step("Thursday: date")
	if not await _scene("act1_date"):
		return
	await _sleep(2.0)
	if not await _use("Screen/World/DateSeat", Vector3(1.1, 0, 0.0)):
		return
	if not await _flag("date_over", 420.0):
		return
	if not Story.known.has(Story.MISSING_ONCE):
		_fail("Cafe did not reach missing show")
		return
	await _capture("cafe-after-date")
	await _stand()
	if not await _object("Door", Vector3(0, 0, -1.2)):
		return

	_step("Thursday: apartment")
	if not await _scene("act1_home"):
		return
	await _sleep(2.0)
	if not await _object("Tv", Vector3(1.25, 0, 0.6)):
		return
	await _sleep(3.0)
	await _capture("thursday-apartment")
	# The call is optional for the player, included in this recording.
	var phone = current_scene.get_node(OBJECTS + "Phone")
	if not await _wait_for(func(): return phone.waiting, "Nina calls", 65.0):
		return
	if not await _object("Phone", Vector3(0, 0, -1.1)):
		return
	if not await _flag("nina_called"):
		return
	if not await _free():
		return
	if not await _object("Bed", Vector3(-1.15, 0, 0)):
		return
	if not await _wait_for(func(): return Story.day == 2, "Friday morning"):
		return
	if not await _free():
		return
	if not await _object("WayOut", Vector3(0, 0, -1.0)):
		return

	_step("Friday: editor and old cassette")
	if not await _scene("act1_friday"):
		return
	await _sleep(2.0)
	if not await _object("EditorTalk", Vector3(0, 0, -1.2)):
		return
	if not await _flag("asked_editor"):
		return
	if not await _free():
		return
	if not await _object("OldCassettes", Vector3(0, 0, -1.1)):
		return
	var shelf = current_scene.get_node("Screen/World/TapeShelf")
	if not await _wait_for(func(): return shelf.is_open, "Tape shelf open"):
		return
	while shelf.number != 127:
		shelf.call("_go", 1 if shelf.number < 127 else -1)
		await _sleep(0.18)
	_press("interact")
	if not await _flag("saw_tapes"):
		return
	if not await _free():
		return
	if not await _object("OldTape", Vector3(0, 0, -1.2)):
		return
	var tracking = current_scene.get_node("Screen/World/TapeTracking")
	if not await _wait_for(func(): return tracking.is_open, "Tape tracking open"):
		return
	# The same knob and clear-picture checks as in the actual game.
	for stage in range(3):
		await _sleep(0.95)
		for attempt in range(150):
			if not is_instance_valid(tracking) or tracking.get("_step") > stage:
				break
			var distance: float = tracking.get("_place") - tracking.get("_knob")
			tracking.call("_turn", clampf(distance, -0.07, 0.07))
			await _sleep(0.08)
		if not is_instance_valid(tracking):
			break
		if tracking.get("_step") <= stage:
			_fail("Tape tracking step " + str(stage))
			return

	_step("Flashback: show 127 and sponsor")
	if not await _scene("act1_memory"):
		return
	if not await _free():
		return
	await _capture("memory")
	if not await _object("OldMan", Vector3(0, 0, 1.2)):
		return
	if not await _wait_for(func(): return not current_scene.get_node(OBJECTS + "Prompter/Reach").get("disabled"), "Old man at prompter"):
		return
	if not await _free():
		return
	if not await _object("Prompter", Vector3(0, 0, 1.1)):
		return
	if not await _scene("act1_friday"):
		return
	if not await _flag("remembered"):
		return

	_step("Friday: show 848")
	if not await _object("EditorTalk", Vector3(0, 0, -1.2)):
		return
	if not await _flag("talked_after_tape"):
		return
	if not await _free():
		return
	if not await _object("Chair", Vector3(0.7, 0, 0.5), 0.14):
		return
	if not await _flag("recorded_848", 420.0):
		return
	if not await _free():
		return
	await _stand()
	if not await _object("Exit", Vector3(-1.0, 0, 0)):
		return

	_step("Friday: find the missing show")
	if not await _scene("act1_home"):
		return
	await _sleep(2.0)
	if not await _object("Tv", Vector3(1.25, 0, 0.6)):
		return
	var tuner = current_scene.get_node("Screen/World/TvTuner")
	if not await _wait_for(func(): return tuner.is_open, "TV tuner open"):
		return
	if not await _tune(tuner, 86):
		return
	if not await _flag("not_there", 60.0):
		return
	await _capture("friday-television")
	for channel in [2, 4, 31]:
		if not await _tune(tuner, channel):
			return
		await _sleep(2.0)
	if not await _flag("looked_everywhere", 60.0):
		return
	tuner.close()
	if not await _free():
		return
	if not await _object("Bed", Vector3(-1.15, 0, 0)):
		return
	if not await _scene("act2_home"):
		return
	if not Story.known.has("slept_friday") or not Story.known.has(Story.MISSING_TWICE):
		_fail("First act end-state incomplete")
		return
	await _sleep(2.0)
	await _capture("act1-end")
	print("CAPTURE COMPLETE: first act")
	quit(0)


func _tune(tuner: Node, channel: int) -> bool:
	for i in range(4):
		if tuner.get("channel") == channel:
			break
		tuner.call("_change_channel", 1)
		await _sleep(0.35)
	if tuner.get("channel") != channel:
		_fail("TV channel " + str(channel))
		return false
	var directions: Dictionary = tuner.get("directions")
	var target: float = directions[channel]
	for i in range(45):
		var difference: float = target - tuner.get("_direction")
		if absf(difference) < 0.5:
			break
		tuner.call("_turn", clampf(difference, -3.0, 3.0))
		await _sleep(0.07)
	return await _wait_for(func(): return tuner.get("_is_caught") == true, "Clear TV channel " + str(channel), 20.0)
