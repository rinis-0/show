class_name RequestForm
extends PaperForm
## A form of the administration. Any answer is accepted. The words are in a data file:
## {"name of a form": {"title": "...", "text": "...", "stamp": "...", "fields": [...]}}
## A field has a "label" and either "values" or "from" and "to". A name in braces is something from Story.

const HINT := "[A] [D] выбрать      [E] поставить      [Esc] закрыть"

@export_file("*.json") var text_file := ""

var _forms: Dictionary


func _ready() -> void:
	super()
	_forms = JSON.parse_string(FileAccess.get_file_as_string(text_file))
	for row in %Fields.get_children():
		_add_wheel(row.get_node("Wheel"))


func show_form(form_name: String, known := {}) -> void:
	var form: Dictionary = _forms[form_name]
	%Title.text = form["title"]
	%Text.text = (form["text"] as String).format(known)
	%Accepted.text = form["stamp"]
	_fields = []
	for field: Dictionary in form["fields"]:
		var values: Array = field["values"] if field.has("values") else range(int(field["from"]), int(field["to"]) + 1)
		_fields.append({"values": values, "start": int(field["start"]), "hint": HINT})
	for i in %Fields.get_child_count():
		var row: Control = %Fields.get_child(i)
		row.visible = i < _fields.size()
		if row.visible:
			row.get_node("Label").text = form["fields"][i]["label"]
	open()
