class_name LedgerView
extends PaperForm
## The journal of the cassettes: the number of the show and how many cassettes there are.
## The number has to be right. Nobody ever checks how many.

const HOW_MANY := 1


func _ready() -> void:
	super()
	_fields = [
		{"values": range(843, 850), "start": 3, "right": 847, "wrong": "Не тот номер. Сегодня восемьсот сорок седьмой.",
			"hint": "[W] [S] номер выпуска      [E] поставить      [Esc] закрыть"},
		{"values": range(0, 10), "start": 1, "hint": "[W] [S] сколько кассет      [E] поставить      [Esc] закрыть"},
	]
	_add_wheel(%Number)
	_add_wheel(%Pieces)
