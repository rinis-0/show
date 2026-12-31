extends Node3D
## A small deck at the control desk and a pocket puzzle game for the camera operator.
## Only the local player's audio is loaded. It never goes into a game export.

const PLAY_DB := 0.0
const TAPE := "user://booth.ogg"
const INK := Color("22311f")
const LCD := Color("aec777")
const CASE := Color("34312d")
const POSITION := Vector3(7.044, 0.804, -6.31)

var deck := AudioStreamPlayer3D.new()
var _key: MeshInstance3D
var _lamp: MeshInstance3D
var _click := AudioStreamPlayer3D.new()
var _game: Node3D
var _image := Image.create_empty(40, 48, false, Image.FORMAT_RGB8)
var _screen := ImageTexture.new()
var _tick := 0.0
var _step := 0
var _button: MeshInstance3D


func _ready() -> void:
	set_process(false)
	position = POSITION
	rotation.y = PI / 2.0
	_box(self, Vector3.ZERO, Vector3(0.275, 0.158, 0.119), CASE)
	_box(self, Vector3(0, 0, 0.061), Vector3(0.265, 0.146, 0.006), Color("a99b80"))
	for i in 12:
		_box(self, Vector3(-0.077, 0.055 - i * 0.01, 0.065), Vector3(0.085, 0.005, 0.003), CASE)
	_box(self, Vector3(0.05, 0, 0.066), Vector3(0.134, 0.118, 0.009), Color("191819"))
	_box(self, Vector3(0.05, 0.008, 0.072), Vector3(0.108, 0.048, 0.003), Color("74624f"))
	for side in [-1, 1]:
		_box(self, Vector3(0.05 + side * 0.031, 0.008, 0.075), Vector3(0.018, 0.018, 0.004), CASE)
	for i in 5:
		var key := _box(self, Vector3(0.112 - i * 0.028, 0.089, 0.02), Vector3(0.024, 0.032, 0.056),
				Color("c94c28") if i == 1 else CASE)
		if i == 1:
			_key = key
	_lamp = _box(self, Vector3(0.094, 0.046, 0.075), Vector3(0.013, 0.005, 0.005), Color("ff8720"), true)
	_lamp.hide()
	_click.stream = preload("res://assets/sounds/tv_button.ogg")
	_click.volume_db = -7.0
	_click.unit_size = 1.8
	add_child(_click)
	deck.name = "BoothSpeaker"
	deck.bus = &"Music"
	deck.unit_size = 3.3
	deck.max_distance = 15.0
	deck.max_db = -0.5
	deck.volume_db = PLAY_DB
	deck.attenuation_filter_cutoff_hz = 6800.0
	add_child(deck)
	if FileAccess.file_exists(TAPE):
		deck.stream = AudioStreamOggVorbis.load_from_file(TAPE)


func press_play() -> void:
	_key.position.y -= 0.011
	_click.play()
	if deck.stream:
		_lamp.show()
		deck.play()
		deck.finished.connect(_lamp.hide, CONNECT_ONE_SHOT)


func handheld(operator: Node3D) -> void:
	_game = Node3D.new()
	operator.add_child(_game)
	_game.name = "PocketGame"
	_game.position = Vector3(-0.15, 1.01, 0.13)
	var lift := create_tween().set_trans(Tween.TRANS_SINE).set_ease(Tween.EASE_IN_OUT)
	lift.tween_property(_game, "position", Vector3(0, 1.23, 0.295), 0.66)
	_game.rotation.x = 0.78
	_box(_game, Vector3.ZERO, Vector3(0.16, 0.19, 0.034), Color("c49941"))
	_box(_game, Vector3(0, 0.027, -0.018), Vector3(0.114, 0.126, 0.008), CASE)
	_image.fill(LCD)
	_screen.set_image(_image)
	var display := MeshInstance3D.new()
	var glass := QuadMesh.new()
	glass.size = Vector2(0.091, 0.109)
	display.mesh = glass
	display.position = Vector3(0, 0.028, -0.024)
	display.rotation.y = PI
	_game.add_child(display)
	var material := StandardMaterial3D.new()
	display.material_override = material
	material.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	material.albedo_texture = _screen
	material.texture_filter = BaseMaterial3D.TEXTURE_FILTER_NEAREST
	_box(_game, Vector3(0.043, -0.065, -0.022), Vector3(0.044, 0.014, 0.011), CASE)
	_box(_game, Vector3(0.043, -0.065, -0.022), Vector3(0.014, 0.044, 0.011), CASE)
	_button = _box(_game, Vector3(-0.045, -0.06, -0.023), Vector3(0.025, 0.025, 0.015), Color("b8281b"))
	_redraw()
	set_process(true)


## A pair of stones tumbles into a gap, then the filled rows clear.
func _process(delta: float) -> void:
	_tick += delta
	if _tick < 0.28:
		return
	_tick -= 0.28
	_step = (_step + 1) % 12
	_button.position.z = -0.019 if _step in [2, 5, 8] else -0.023
	_game.rotation.z = 0.028 * sin(_step * 1.5)
	_redraw()


func _redraw() -> void:
	_image.fill(LCD)
	for x in 8:
		var height: int = [4, 3, 5, 2, 2, 0, 4, 3][x]
		for y in height:
			_image.fill_rect(Rect2i(1 + x * 5, 44 - y * 5, 4, 4), INK)
	var column := mini(5, 2 + (_step >> 1))
	if _step < 10:
		var top := mini(39, 1 + _step * 5)
		for y in 2:
			_image.fill_rect(Rect2i(1 + column * 5, top + y * 5, 4, 4), INK)
	else:
		_image.fill_rect(Rect2i(0, 39, 40, 9), LCD)
	_screen.update(_image)


func _box(parent: Node3D, at: Vector3, size_: Vector3, color: Color, lit := false) -> MeshInstance3D:
	var part := MeshInstance3D.new()
	var box := BoxMesh.new()
	box.size = size_
	part.mesh = box
	var material := StandardMaterial3D.new()
	material.albedo_color = color
	if lit:
		material.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	part.material_override = material
	part.position = at
	parent.add_child(part)
	return part
