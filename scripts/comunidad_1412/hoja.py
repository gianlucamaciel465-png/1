# Uso: python3 hoja.py VIDEO.mp4 SALIDA.jpg COLUMNAS c1,c2,...  (cuadros por número, a 540 px, con el tiempo en rojo; para Roma)
# hoja de control: cuadros elegidos (por número) a 540 px con el tiempo escrito, en grilla
import sys, subprocess, numpy as np
from PIL import Image, ImageDraw, ImageFont
src, out, cols = sys.argv[1], sys.argv[2], int(sys.argv[3]); frames = [int(x) for x in sys.argv[4].split(",")]
sel = "+".join(f"eq(n\\,{n})" for n in frames)
p = subprocess.run(["ffmpeg", "-v", "error", "-i", src, "-vf", f"select='{sel}',scale=540:960", "-vsync", "0",
                    "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True, check=True)
a = np.frombuffer(p.stdout, np.uint8).reshape(-1, 960, 540, 3)
ft = ImageFont.truetype("/usr/share/fonts/opentype/inter/InterDisplay-Bold.otf", 30)
rows = (len(a) + cols - 1) // cols
hoja = Image.new("RGB", (540 * cols, 960 * rows), (40, 40, 40))
for i, (fr, n) in enumerate(zip(a, frames)):
    im = Image.fromarray(fr); d = ImageDraw.Draw(im)
    d.rectangle((0, 0, 250, 44), fill=(255, 0, 0)); d.text((8, 4), f"{n/30:.2f} s · c{n}", font=ft, fill=(255, 255, 255))
    hoja.paste(im, ((i % cols) * 540, (i // cols) * 960))
hoja.save(out, quality=88); print(out, len(a))
