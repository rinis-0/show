# Studio sounds

The canned sounds of the show: the hum of the empty studio, recorded applause and laughter.
Also `pour.ogg`: tea that is poured into a cup.
Everything is synthesized, there are no samples. Needs Python with `numpy` and `soundfile`.

```bash
python studio_sounds.py ../../game/assets/sounds
```

`hum.ogg` is a loop, keep `loop=true` in its import settings.

`cafe_sounds.py` makes the air of the cafe (a fridge, a far kitchen, cars) in the same way.
`cafe.ogg` is a loop too. It also makes `bell.ogg`, the bell over the door.

`interface_sounds.py` makes the sounds of the buttons (press, release, the tick of a slider) in the same way.

`home_sounds.py` makes the flat of the host: `home.ogg` (the evening air), `yard_morning.ogg`, `fridge.ogg`, `clock.ogg` and `drip.ogg` are loops,
`switch.ogg`, `tv_button.ogg` and `bed.ogg` are heard once.

`place_sounds.py` makes the air of the other places, one sound for each: `office.ogg` with `phone_far.ogg` (a telephone nobody answers),
`control_room.ogg`, `cable_fans.ogg`, `hospital.ogg` and `dream.ogg`. All of them are loops.
