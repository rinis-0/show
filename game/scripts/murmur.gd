class_name Murmur
extends AudioStreamPlayer
## The voice of whoever speaks, without words: one quiet syllable after another while the letters come.
## Everybody has a voice of their own height. Stage directions in brackets are silent.

const HEIGHTS := {
	"Лера": 1.75, "Нина": 1.6, "Официантка": 1.45, "Рябинка": 1.4, "Витя": 1.1, "Монтажер": 0.98,
	"Палыч": 0.8, "Старик": 0.72,
}
const VOWELS := "аеиоуыэюя"
## Not every vowel is heard: at least so many seconds between two syllables.
const GAP := 0.13

var _line := ""
var _at := 0
var _height := 1.0
var _silence := 0.0


## Who speaks is the name before the line. Without a name it is the host.
func begin(line: String) -> void:
	var who := OnAir.speaker_of(line)
	_height = HEIGHTS.get(who, 1.0)
	_line = "" if line.begins_with("(") else line.to_lower()
	_at = who.length()
	_silence = GAP


func hush() -> void:
	_line = ""


## So many letters are on the screen now.
func reach(letters: int, delta: float) -> void:
	_silence += delta
	while _at < mini(letters, _line.length()):
		if VOWELS.contains(_line[_at]) and _silence >= GAP:
			_silence = 0.0
			pitch_scale = _height * randf_range(0.93, 1.07)
			play()
		_at += 1
