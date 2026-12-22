# Host head

Low-poly head of the host, made from the reference picture of the team.
Needs Python with `numpy` and `pillow`.

```bash
python texture.py reference.png ../../game/assets/host_head/host_head.png
python mesh.py ../../game/assets/host_head/host_head.glb
```

`texture.py` turns the head upright, removes the TV lines and the orange light, and saves a front view.
`mesh.py` builds the face, the ears and the hair. The texture is projected from the front, so the head
looks best from the front and up to about 45 degrees from the side. To repaint the face, edit the PNG.
