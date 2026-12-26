class_name DayPlace
extends FreeWalk
## A location on a day of the story: the same place as in the walk, but people are here and the rules of the day
## say what can be done, see DayRules.

## The walls have their light already. People and what they hold get it from this and from the lamps in PeopleLights.
@export var people_air := Color(0.62, 0.6, 0.56)
@export var people_air_energy := 0.55

const FOR_PLACE := 2

@onready var rules: DayRules = $Rules
@onready var _broadcast_ui: BroadcastUI = $BroadcastUI


## Before the place paints its walls and Gloom takes its air.
func _enter_tree() -> void:
	light_people($Screen/World/Place, people_air, people_air_energy)
	var now := DayRules.find_time($Rules.file)
	if now.has("lamps"):
		($Screen/World/Place as BakedPlace).lamps = now["lamps"]
	if now.has("outside"):
		darken_view($Screen/World/Place, now["outside"])


## The night behind the windows.
static func darken_view(place: BakedPlace, left: float) -> void:
	for view: MeshInstance3D in place.get_node("Outside").get_children():
		var pane: StandardMaterial3D = view.get_active_material(0).duplicate()
		pane.albedo_color *= Color(left * 0.8, left * 0.9, left * 1.3)
		view.material_override = pane


static func light_people(place: BakedPlace, color: Color, energy: float) -> void:
	place.layers = FOR_PLACE
	var air: WorldEnvironment = place.get_node("Environment")
	var lit: Environment = air.environment.duplicate()
	lit.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	lit.ambient_light_color = color
	lit.ambient_light_energy = energy
	air.environment = lit


func _ready() -> void:
	var now := DayRules.find_time($Rules.file)
	if now.has("time"):
		time = Vector2i(now["time"][0], now["time"][1])
	super()
	# Only the lines of a talk are shown by it here.
	_broadcast_ui.show_on_air(false)
	_broadcast_ui.show_hint("")
	_broadcast_ui.fade(false, 0.01)
	rules.asked.connect(_on_asked)
	rules.begin()


## What only this place knows.
func _on_asked(_what: String) -> void:
	pass
