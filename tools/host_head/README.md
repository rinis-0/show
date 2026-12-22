# Host head

Low-poly head of the host, made from the pictures of the team: `reference.png` gives the hair and the ears,
`storyboard_1.png` (panels 1 to 4 of the storyboard) gives the face.
Needs Python with `numpy` and `pillow`.

```bash
python texture.py reference.png storyboard_1.png ../../game/assets/host_head
python mesh.py ../../game/assets/host_head/host_head.glb
```

`texture.py` turns the heads upright, removes the TV lines and the colored light, and saves the front view with the mouth closed, open and wide open.
`mesh.py` builds the face, the ears and the hair. The texture is projected from the front, so the head
looks best from the front and up to about 45 degrees from the side. To repaint the face, edit the PNG.
