extends DayPlace
## The study of the old man, which the host has never seen. There is no riddle here: he may talk, sit, or go.

## How much of the light goes and comes back, and how fast.
const BREATH := 0.14
const SPEED := 0.5


func _ready() -> void:
	super()
	_ui.put_errands_away()


func _process(_delta: float) -> void:
	($Screen/World/Place as BakedPlace).dim("lamp", 1.0 - BREATH * (0.5 + 0.5 * sin(Time.get_ticks_msec() / 1000.0 * SPEED)))


func _on_asked(what: String) -> void:
	if what == "tv_off":
		($Screen/World/TvSet as TvSet).turn_off()
