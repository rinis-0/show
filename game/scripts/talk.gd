class_name Talk
extends Node
## A talk with answers of the player, from a data file:
## {"name of a part": {"lines": ["Who: ..."], "answers": [{"text": "...", "next": "part"}], "next": "part"}}
## "sets" of a part is remembered in Story. An answer with "when" is offered only if it fits, see Story.fits().
## A line may be {"when": [...], "line": "..."}, then it is said only if it fits.
## A part without answers goes on to "next". Without "next" the talk is over.
## The chosen answer is not repeated: the player has just read it.

## Somebody begins to say a line, and finishes it.
signal line_started(line: String)
signal line_spoken
signal part_started(part_name: String)

const SPEECH_HINT := "[E] дальше     [Esc] меню"
const CHOICE_HINT := "Мышь: выбрать ответ     Клик или [E]: сказать"
## A breath between the answer and the next line.
const BREATH := 0.35

@export_file("*.json") var talk_file := ""
@export var ui: BroadcastUI
@export var answers_ui: TalkUI

## People answer later than one expects.
var delay := 0.0

var _parts: Dictionary


func _ready() -> void:
	var data = JSON.parse_string(FileAccess.get_file_as_string(talk_file))
	if data is Dictionary:
		_parts = data
	else:
		push_error("Bad or missing talk: " + talk_file)
	ui.line_spoken.connect(line_spoken.emit)


func play(part_name: String) -> void:
	ui.show_hint(SPEECH_HINT)
	while _parts.has(part_name):
		var part: Dictionary = _parts[part_name]
		part_started.emit(part_name)
		for line: Variant in part.get("lines", []):
			if line is String:
				await _say(line)
			elif Story.fits(line["when"]):
				await _say(line["line"])
		Story.learn(part.get("sets", []))
		var next: String = part.get("next", "")
		var answers: Array = part.get("answers", []).filter(func(answer: Dictionary) -> bool: return Story.fits(answer.get("when", [])))
		if not answers.is_empty():
			ui.hide_line()
			ui.show_hint(CHOICE_HINT)
			var texts: Array[String] = []
			for answer: Dictionary in answers:
				texts.append(answer["text"])
			var chosen: Dictionary = answers[await answers_ui.choose(texts)]
			ui.show_hint(SPEECH_HINT)
			await ui.wait(BREATH + delay)
			next = chosen.get("next", "")
		part_name = next
	ui.hide_line()
	ui.show_hint("")


func _say(line: String) -> void:
	line_started.emit(line)
	await ui.speak(line)
