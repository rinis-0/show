extends "res://scripts/act1_studio_air.gd"
## The first year of the show, as an old tape brings it back: show 127, a postcard, and an old man
## who has come with the guests. The same studio, but the ceiling is dry.

const REMARKS := "res://dialogue/act1_memory_remarks.json"
const PRESENT := "res://scenes/act1_friday.tscn"
## The people on the photo of the crew: where they stand.
const PHOTO_VIEW := Vector3(3.2, 1.44, -4.9)
const PHOTO_AIM := Vector3(3.25, 1.19, -8.3)
const PHOTO_TIME := 5.0

@onready var _objects: Node3D = $Screen/World/Objects
@onready var _old_man: Person = $Screen/World/OldMan
@onready var _conversation: Conversation = $Screen/World/Conversation
@onready var _reading: Conversation = $Screen/World/Reading
@onready var _chair: Marker3D = $Screen/World/GuestSeat
@onready var _to_chair: Array[Node] = $Screen/World/WayToChair.get_children()
@onready var _photo: CanvasLayer = $Photo


func _ready() -> void:
	Passage.remember(scene_file_path)
	WarmUp.draw.call_deferred($Screen/World)
	_take_years_away()
	for thing: String in ["Palych", "Operator", "Kettle", "Bucket", "Mirror", "Cassettes"]:
		(_objects.get_node(thing) as Remark).text_file = REMARKS
	_ui.hide()
	_ui.put_errands_away()
	_player.can_move = false
	_player.sit(_seat)
	_menu.can_skip = true
	# The tape was written from a real broadcast: the number of the channel is in the corner.
	_on_air.start(true)
	_broadcast_ui.fade(false, 1.2)
	_broadcast_ui.warm_up()
	_broadcast.play()


## The room is new: no prop under the ceiling, no bucket, no peeled paint.
func _take_years_away() -> void:
	($Gloom as Gloom).stay_clean()
	_room_sounds.missing = ["Bucket"]
	var model: Node3D = $Screen/World/Location/Model
	var wear: Node3D = model.get_node("Wear")
	_on_air.behind_camera.erase(wear)
	wear.hide()
	(model.get_node("WearSolid") as StaticBody3D).collision_layer = 0
	(_objects.get_node("Bucket") as Remark).prompt = "Посмотреть на потолок"


## The guests come in while the screen is dark.
func _on_broadcast_finished(_said: Array[String]) -> void:
	_broadcast_ui.fade(true, 0.8)
	await get_tree().create_timer(1.4, false).timeout
	_music.end_show()
	_music.come_forward(3.0)
	_player.stand(_beside_seat)
	_player.look_at_point(_old_man.global_position)
	_player.look_through_own_eyes()
	_room_sounds.begin()
	_old_man.show()
	_enable("OldMan", true)
	_enable("Postcard", true)
	_objects.get_node("Postcard").show()
	_broadcast_ui.fade(false, 1.2)
	_ui.show()
	_player.can_move = true
	_say("guests")


func _on_old_man_used() -> void:
	_enable("OldMan", false)
	_music.stay_under_speech(1.0)
	_conversation.play("prompter")


## He goes around the desk and sits down in the chair of the host.
func _on_conversation_finished(_part: String) -> void:
	var points: Array[Vector3] = []
	for point: Marker3D in _to_chair:
		points.append(point.global_position)
	var first: Vector3 = points.pop_front()
	_old_man.walk_to(first, points)
	await _old_man.arrived
	_old_man.turn_to(_chair.global_position + Vector3.BACK * 3.0)
	await get_tree().create_timer(0.6, false).timeout
	await _old_man.sit_down(_chair.global_position)
	_old_man.listener = _player.get_node("Head")
	_enable("Prompter", true)


func _on_prompter_used() -> void:
	_enable("Prompter", false)
	_reading.play("on_glass")


func _on_talk_part_started(part: String) -> void:
	if part == "notes":
		_objects.get_node("Clipping").show()
		_enable("Clipping", true)


func _on_reading_finished(_part: String) -> void:
	_player.can_move = false
	_ui.hide()
	await _take_photo()
	_leave()


## Everybody stands still for the crew photo. Nobody makes anything of it.
func _take_photo() -> void:
	_broadcast_ui.fade(true, 0.5)
	await get_tree().create_timer(0.7, false).timeout
	_music.leave(2.0)
	await _old_man.stand_up(0.05)
	_old_man.listener = _on_air.camera
	_put(_old_man, $Screen/World/PhotoPlaces/OldMan)
	var editor: Person = $Screen/World/PhotoEditor
	editor.show()
	editor.listener = _on_air.camera
	_put(editor, $Screen/World/PhotoPlaces/Editor)
	_on_air.start(true)
	_broadcast_ui.show_on_air(false)
	_on_air.host.show()
	_on_air.host.place(_on_air.to_local($Screen/World/PhotoPlaces/Host.global_position))
	_on_air.camera.cut(_on_air.to_local(PHOTO_VIEW), _on_air.to_local(PHOTO_AIM), 34.0)
	await get_tree().create_timer(1.0, false).timeout
	await RenderingServer.frame_post_draw
	var picture := ($Screen/World as SubViewport).get_texture().get_image()
	(_photo.get_node("Paper/Picture") as TextureRect).texture = ImageTexture.create_from_image(picture)
	_photo.show()
	$Shutter.play()
	_broadcast_ui.fade(false, 0.05)
	var flash: ColorRect = _photo.get_node("Flash")
	create_tween().tween_property(flash, "color:a", 0.0, 1.6).set_ease(Tween.EASE_OUT).set_trans(Tween.TRANS_QUAD)
	await get_tree().create_timer(PHOTO_TIME, false).timeout


func _put(person: Person, place: Marker3D) -> void:
	person.global_position = place.global_position + Vector3.UP * person.standing_height
	person.turn_to(PHOTO_VIEW)
	person.rotation.y = place.global_rotation.y


## The picture falls apart, and the monitor is needed for work.
func _leave() -> void:
	var dark: ColorRect = _photo.get_node("Dark")
	await create_tween().tween_property(dark, "color:a", 1.0, 0.8).finished
	Story.known["remembered"] = true
	Passage.go(get_tree(), PRESENT, "Editing")


func _on_pause_menu_skip_requested() -> void:
	Story.known["remembered"] = true
	Passage.go(get_tree(), PRESENT, "Editing")


func _say(key: String) -> void:
	var thoughts: Remark = _objects.get_node("Thoughts")
	thoughts.key = key
	thoughts.interact()


func _enable(thing: String, yes: bool) -> void:
	_objects.get_node(thing + "/Reach").set_deferred("disabled", not yes)
