class_name Host
extends ModelParts
## The TV host as the audience sees him. The origin is at the base of the neck.

const STANDING_HEIGHT := 1.55
const SITTING_HEIGHT := 1.18

var talking := false

var _tilt := 0.0
var _time := 0.0
var _energy := 0.0

@onready var _head: Node3D = $Head


## Elbows on the desk, the script in both hands, the head a little to one side.
func sit() -> void:
	$Legs.hide()
	$Model/sleeve.hide()
	$Model/sleeve_001.hide()
	$StandingHands.hide()
	$DeskArms.show()
	create_tween().set_trans(Tween.TRANS_SINE).tween_property(self, "_tilt", 1.0, 2.0)


func _process(delta: float) -> void:
	_time += delta
	_energy = move_toward(_energy, 1.0 if talking else 0.0, delta * 4.0)
	# Small nods while talking, almost still while silent.
	_head.rotation_degrees = Vector3(
		sin(_time * 5.1) * 2.2 * _energy + sin(_time * 0.9) * 0.6 + _tilt * 1.5,
		sin(_time * 1.3) * 5.0 * _energy + _tilt * 7.0,
		sin(_time * 2.3) * 1.6 * _energy - _tilt * 9.0)
	_head.scale.y = 1.0 + absf(sin(_time * 11.0)) * 0.025 * _energy
