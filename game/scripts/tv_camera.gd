class_name TvCamera
extends Camera3D
## The studio camera of the show. It never flies between pictures: a cut, then a slow zoom.

## The text at the bottom covers a part of the picture, so everything is shown a little higher.
const TEXT_BAR := 0.115

var _aim := Vector3.ZERO
var _time := 0.0
var _zoom: Tween
var _target: Node3D
var _offset := Vector3.ZERO


## A new picture at once.
func cut(from: Vector3, at: Vector3, angle: float) -> void:
	if _zoom:
		_zoom.kill()
	_target = null
	position = from
	_aim = at
	fov = angle
	_process(0.0)


func zoom(angle: float, at: Vector3, time: float) -> void:
	if _zoom:
		_zoom.kill()
	_zoom = create_tween().set_parallel().set_trans(Tween.TRANS_SINE).set_ease(Tween.EASE_IN_OUT)
	_zoom.tween_property(self, "fov", angle, time)
	_zoom.tween_property(self, "_aim", at, time)


## Turns after somebody who walks.
func follow(target: Node3D, offset: Vector3) -> void:
	_target = target
	_offset = offset


func _process(delta: float) -> void:
	_time += delta
	if _target:
		var at := Vector3(_target.position.x, 0.0, _target.position.z) + _offset
		_aim = at if delta == 0.0 else _aim.lerp(at, 1.0 - exp(-5.0 * delta))
	# A tired operator holds the camera: the picture is never quite still.
	var drift := Vector3(sin(_time * 0.7), sin(_time * 0.9 + 1.0), 0.0) * 0.006
	look_at_from_position(position, _aim + drift)
	rotate_object_local(Vector3.RIGHT, -deg_to_rad(fov) * TEXT_BAR)
