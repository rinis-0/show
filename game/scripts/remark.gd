class_name Remark
extends Interactable
## An object the hero comments on with a short thought. The lines are taken in turn
## from a JSON file: {"key": ["...", "..."]}. A name in braces is something from Story.

signal remark_requested(text: String)

@export_file("*.json") var text_file := ""
@export var key := "":
	set(value):
		# Something new is said from its first line.
		if value != key:
			_next = 0
		key = value

var _next := 0


func interact() -> void:
	super()
	var data = JSON.parse_string(FileAccess.get_file_as_string(text_file))
	if not data is Dictionary or not data.get(key) is Array or data[key].is_empty():
		push_error("No remark \"%s\" in %s" % [key, text_file])
		return
	var lines: Array = data[key]
	var line: String = lines[_next % lines.size()]
	# Before the signal: whoever hears it may change the key.
	_next += 1
	remark_requested.emit(line.format(Story.known))
