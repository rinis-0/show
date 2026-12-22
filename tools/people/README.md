# People of the cafe

Low-poly models of Nina and of the waitress, made from the two reference pictures of the team
(1402 x 1122 and 1159 x 1358). Needs Python with `numpy` and `pillow`.

```bash
python people.py nina.png waitress.png ../../game/assets/people
```

Both pictures are seen from the front, so the picture itself is the texture of the face and of the hair.
To change a face or the hair, move the pixel coordinates in `NINA` and `WAITRESS` at the top of the file.
The mouth is saved closed, open and wide open, for talking. The arms and the legs are in `nina.tscn` and `waitress.tscn`.
