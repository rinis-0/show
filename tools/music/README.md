# Music

Needs Python with `numpy` and `soundfile`.

```bash
python studio_theme.py ../../game/assets/music/studio_theme.ogg
python show_music.py ../../game/assets/music
```

`studio_theme.py` is the sad theme of the studio. It is heard only when no show is on.
`show_music.py` makes the music of the show, one piece for every part of it (`game/assets/music/show`).
Each piece begins with a cue from `game/assets/music/broadcast` and goes on in its key and tempo
(D minor, 140 beats per minute), then loops. When the length of a cue changes, copy the printed `loop_offset`
to the `.import` file of the piece.

| Piece | Cue at the start | Where |
|-------|------------------|-------|
| opening | 01_on_air | the opening, the first jokes |
| host | 02_host | the name of the show |
| news | 03_desk, 04_news | city news |
| quiz | 07_segment | two truths and a lie |
| fair | 09_interview | the report, then quieter from the monitor |
| pigeons | 11_return | the sore subject |
| finale | 12_finale | farewell and credits, does not loop |

`cafe_radio.py` composes what the radio in the cafe plays. It uses the instruments of `show_music.py`:

```bash
python cafe_radio.py ../../game/assets/music
```

`cafe_radio.ogg` is a loop, keep `loop=true` in its import settings.

`tv_tunes.py` composes what the TV set in the cafe plays: `tv_notes.ogg` under the paid notes of channel 86
and `tv_fishing.ogg` for the programme about fishing. It is run in the same way, both are loops.

`home_tape.py` composes the cassette in the flat of the host, a slow waltz. It is run in the same way, `home_tape.ogg` is a loop.
