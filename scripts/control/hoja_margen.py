#!/usr/bin/env python3
"""Hoja al ancho de un teléfono (360 px) con rayas: roja en x 950 y celestes en y 250 y 1350 (zona de texto de la casa).
Uso: hoja_margen.py MASTER.mp4 SALIDA.jpg c1,c2,…   (cada cuadro rotulado con su número)"""
import sys, subprocess, numpy as np
from PIL import Image, ImageDraw
mp4, out, cs = sys.argv[1], sys.argv[2], [int(v) for v in sys.argv[3].split(",")]
W, H, E = 1080, 1920, 3
ims = []
for c in cs:
    r = subprocess.run(["ffmpeg", "-v", "error", "-i", mp4, "-vf", f"select=eq(n\\,{c})", "-vframes", "1", "-f", "rawvideo",
                        "-pix_fmt", "rgb24", "-"], capture_output=True).stdout
    im = Image.fromarray(np.frombuffer(r, np.uint8).reshape(H, W, 3)).resize((W // E, H // E), Image.LANCZOS)
    d = ImageDraw.Draw(im)
    d.line([(950 / E, 0), (950 / E, H / E)], fill=(255, 0, 0), width=1)
    for y in (250, 1350): d.line([(0, y / E), (W / E, y / E)], fill=(80, 200, 255), width=1)
    d.rectangle([0, 0, 44, 16], fill=(0, 0, 0)); d.text((4, 3), f"c{c}", fill=(255, 255, 0))
    ims.append(im)
cols = min(6, len(ims)); filas = (len(ims) + cols - 1) // cols
hoja = Image.new("RGB", (cols * (W // E + 6), filas * (H // E + 6)), (40, 40, 40))
for i, im in enumerate(ims): hoja.paste(im, ((i % cols) * (W // E + 6), (i // cols) * (H // E + 6)))
hoja.save(out, quality=88)
