class_name ScriptSheet
extends Interactable
## A sheet of paper with text from a JSON file: {"title": "...", "lines": ["...", "..."]}.
## A name in braces is something from Story.

signal read_requested(title: String, text: String)

@export_file("*.json") var text_file := ""


func interact() -> void:
	super()
	var data = JSON.parse_string(FileAccess.get_file_as_string(text_file))
	if not data is Dictionary or not data.has("title") or not data.has("lines"):
		push_error("Bad or missing sheet text: " + text_file)
		return
	# Whoever has skipped the journal has written down one cassette.
	var known := {"pieces": 1}.merged(Story.known, true)
	read_requested.emit(data["title"], "\n\n".join(PackedStringArray(data["lines"])).format(known))
