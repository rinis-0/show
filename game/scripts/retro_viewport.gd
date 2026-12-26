class_name RetroViewport
extends SubViewportContainer
## Renders the 3D world on its own, so that the final look does not touch the UI outside of this node.
## The picture is as sharp as the window. Only on very large screens it is drawn smaller
## and scaled up softly, so that the game stays fast.

## From this height on, in pixels, half of the edge smoothing is enough.
const FINE_HEIGHT := 1400

## The 3D picture never gets lower than this, in pixels.
@export var least_height := 1000


func _ready() -> void:
	# Mouse events are passed on by hand below: the container drops them while the mouse is captured.
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	get_window().size_changed.connect(_update_scale)
	_update_scale()


func _update_scale() -> void:
	stretch_shrink = maxi(1, floori(get_viewport_rect().size.y / least_height))
	# Without smooth edges every seam shimmers when the player moves. Small pixels need less of it.
	var height := get_viewport_rect().size.y / stretch_shrink
	for child in get_children():
		if child is SubViewport:
			child.msaa_3d = Viewport.MSAA_2X if height >= FINE_HEIGHT else Viewport.MSAA_4X


func _input(event: InputEvent) -> void:
	if event is InputEventMouse:
		for child in get_children():
			if child is SubViewport:
				child.push_input(event, true)
