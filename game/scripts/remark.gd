class_name Remark
extends Interactable
## An object the hero comments on with a short thought. The lines are taken in turn
## from a JSON file: {"key": ["...", "..."]}.

signal remark_requested(text: String)

@export_file("*.json") var text_file := ""
@export var key := ""

var _next := 0


func interact() -> void:
	super()
	var data = JSON.parse_string(FileAccess.get_file_as_string(text_file))
	if not data is Dictionary or not data.get(key) is Array or data[key].is_empty():
		push_error("No remark \"%s\" in %s" % [key, text_file])
		return
	var lines: Array = data[key]
	remark_requested.emit(lines[_next % lines.size()])
	_next += 1
