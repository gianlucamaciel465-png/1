# Hoja de cortes: el cuadro anterior y el posterior de cada corte, más el primero y el último, numerados.
# Uso: python3 scripts/jornada/control/hoja_cortes.py VIDEO.mp4 SALIDA.jpg c1,c2,…   (c = primer cuadro del plano nuevo)
import sys, subprocess, json
import numpy as np
from PIL import Image, ImageDraw
v, out, cortes = sys.argv[1], sys.argv[2], [int(c) for c in sys.argv[3].split(",") if c]
n = int(subprocess.run(["ffprobe", "-v", "error", "-count_frames", "-select_streams", "v:0", "-show_entries",
                        "stream=nb_read_frames", "-of", "csv=p=0", v], capture_output=True, text=True).stdout.strip())
pedidos = sorted({0, n - 1} | {c - 1 for c in cortes} | set(cortes))
sel = "+".join(f"eq(n\\,{c})" for c in pedidos)
w, h = 270, 480
b = subprocess.run(["ffmpeg", "-v", "error", "-i", v, "-vf", f"select='{sel}',scale={w}:{h}:flags=area", "-vsync", "0",
                    "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True).stdout
k = len(b) // (w * h * 3)
assert k == len(pedidos), (k, len(pedidos))
cols = 8
hoja = Image.new("RGB", (w * cols, (h + 4) * ((k + cols - 1) // cols)), (40, 40, 40))
for i, c in enumerate(pedidos):
    im = Image.frombytes("RGB", (w, h), b[i * w * h * 3:(i + 1) * w * h * 3])
    d = ImageDraw.Draw(im)
    tag = f"c{c} · {c / 30:.2f}s" + ("  ←" if c + 1 in cortes else ("  →" if c in cortes else ""))
    d.rectangle([0, 0, w, 18], fill=(0, 0, 0)); d.text((4, 3), tag, fill=(255, 255, 0))
    hoja.paste(im, ((i % cols) * w, (i // cols) * (h + 4)))
hoja.save(out, quality=88)
print(json.dumps(dict(cuadros=n, pedidos=pedidos)))
