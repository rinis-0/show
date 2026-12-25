class_name TapeEditor
extends Person
## The tape editor: works at the monitors in the corner of the studio and hands over the cassettes.

## Sits at the desk: the hands that hold on to a marker lie on it with the palms down.
var at_desk := false


func _palm_to(arm: int, side: float) -> Vector3:
	return Vector3(-0.25 * side, -1.0, 0.0) if at_desk else super(arm, side)


## Looks at the work in front of him, now at one monitor and now at the other.
func _look_down() -> Basis:
	if not at_desk:
		return super()
	return Basis(Vector3.UP, 0.22 * smoothstep(-0.3, 0.3, sin(_time * 0.45)) - 0.11) * Basis(Vector3.RIGHT, 0.12)
