# Reporter

Low-poly model of the reporter, made from the reference picture of the team (1402 x 1122).
Needs Python with `numpy` and `pillow`. The flag of the microphone uses the Georgia font of macOS.

```bash
python head.py reference.png ../../game/assets/reporter
python body.py ../../game/assets/reporter
```

`head.py` builds the head in the pose of the picture, so the picture itself is the texture, and saves the
mouth closed, open and wide open. The face looks best in that pose: `reporter.gd` turns the head to it in a talk.
To change the hair or the face, move the pixel coordinates at the top of the file.
`body.py` builds the coat, the neck and the microphone. The arms, the legs and the hand are in `reporter.tscn`.
