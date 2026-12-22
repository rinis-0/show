class_name AnswerCards
extends HBoxContainer
## The cards with answers, on air and in a talk. The cursor is moved by the owner.

const NOTHING := -1
## A card that nobody points at lies in the shade.
const DIM := Color(0.8, 0.77, 0.73)
## The other cards go away first, the chosen one is still seen pressed.
const LEAVE := 0.1

@export var style: StyleBox
@export var style_active: StyleBox
@export var feel: SoftPress

var _leaving: Tween

@onready var _cards: Array[Node] = get_children()


func appear() -> void:
	if _leaving:
		_leaving.kill()
	show()
	for card: Control in _cards:
		card.modulate = DIM
		feel.pop(card)


## Returns the number of the card under the cursor, or NOTHING.
func point_at(place: Vector2) -> int:
	var found := NOTHING
	for i in _cards.size():
		var card: Control = _cards[i]
		var active := card.visible and card.get_global_rect().has_point(place)
		card.add_theme_stylebox_override("panel", style_active if active else style)
		card.modulate = Color.WHITE if active else DIM
		feel.lift(card, active)
		if active:
			found = i
	return found


## The answer is taken at once. This is only how the cards leave the screen.
func leave(chosen: int, then: Callable) -> void:
	_leaving = create_tween().set_parallel()
	for i in _cards.size():
		_leaving.tween_property(_cards[i], "modulate:a", 0.0, LEAVE).set_delay(LEAVE if i == chosen else 0.0)
	_leaving.chain().tween_callback(then)
	if chosen != NOTHING:
		feel.tap(_cards[chosen])
