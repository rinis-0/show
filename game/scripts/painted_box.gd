@tool
class_name PaintedBox
extends StyleBox
## A box from a painted picture that is sharper than the interface: `density` pixels are one unit.
## The corners and the edges keep their size, the middle is cut out of the picture and never stretched
## while the picture is big enough.

@export var picture: Texture2D
@export var density := 2.0
## Size of the corners, in units.
@export var corner := 12.0
## How far the picture goes over the box, for the shadow and the worn edge.
@export var beyond := Vector4.ZERO


func _draw(canvas: RID, rect: Rect2) -> void:
	if picture == null:
		return
	rect = rect.grow_individual(beyond.x, beyond.y, beyond.z, beyond.w)
	var xs := _cut(rect.position.x, rect.size.x, picture.get_width())
	var ys := _cut(rect.position.y, rect.size.y, picture.get_height())
	for x: Array in xs:
		for y: Array in ys:
			picture.draw_rect_region(canvas, Rect2(x[0], y[0], x[1], y[1]), Rect2(x[2], y[2], x[3], y[3]))


## Three parts: [where, how long, where in the picture, how long in the picture].
func _cut(start: float, length: float, pixels: float) -> Array:
	var side := minf(corner, length / 2.0)
	var middle := length - side * 2.0
	var inner := minf(middle * density, pixels - side * density * 2.0)
	return [
		[start, side, 0.0, side * density],
		[start + side, middle, (pixels - inner) / 2.0, inner],
		[start + length - side, side, pixels - side * density, side * density],
	]
