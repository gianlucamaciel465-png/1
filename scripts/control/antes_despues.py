#!/usr/bin/env python3
"""Recorte a 1080 de la misma franja en dos versiones (arriba la vieja, abajo la nueva), en varios cuadros.
Uso: antes_despues.py VIEJA.mp4 NUEVA.mp4 SALIDA.jpg Y0 Y1 c1,c2,…"""
import sys, subprocess, numpy as np
from PIL import Image, ImageDraw
va, nu, out, y0, y1, cs = sys.argv[1], sys.argv[2], sys.argv[3], int(sys.argv[4]), int(sys.argv[5]), [int(v) for v in sys.argv[6].split(",")]
W, H = 1080, 1920
def fr(p, c):
    r = subprocess.run(["ffmpeg", "-v", "error", "-i", p, "-vf", f"select=eq(n\\,{c})", "-vframes", "1", "-f", "rawvideo",
                        "-pix_fmt", "rgb24", "-"], capture_output=True).stdout
    return Image.fromarray(np.frombuffer(r, np.uint8).reshape(H, W, 3)).crop((0, y0, W, y1))
h = y1 - y0
hoja = Image.new("RGB", (W * len(cs) // 2, (2 * h + 30) // 2 + 4), (40, 40, 40))
for i, c in enumerate(cs):
    a, b = fr(va, c), fr(nu, c)
    col = Image.new("RGB", (W, 2 * h + 30), (40, 40, 40)); col.paste(a, (0, 0)); col.paste(b, (0, h + 30))
    d = ImageDraw.Draw(col); d.text((8, h + 8), f"c{c}  arriba: vieja · abajo: nueva", fill=(255, 255, 0))
    hoja.paste(col.resize((W // 2, (2 * h + 30) // 2)), (i * W // 2, 0))
hoja.save(out, quality=88)
