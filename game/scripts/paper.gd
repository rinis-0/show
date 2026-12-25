class_name Paper
extends Interactable
## A document that may be useful one day. Its text is in dialogue/papers.json. The player can read it
## and can keep a copy, see InteractionUI. The copies are in the folder of the host at home.

signal paper_requested(paper: String)

@export var paper := ""


func interact() -> void:
	super()
	paper_requested.emit(paper)
