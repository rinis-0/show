extends StaticBody3D


func _ready() -> void:
	var player: AnimationPlayer = $Model/AnimationPlayer
	player.get_animation("idle").loop_mode = Animation.LOOP_LINEAR
	player.play("idle")
	player.advance(0.0)
