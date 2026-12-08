"""Hojas de control de A1 «La bandera» sacadas del MP4 entregado (cuadros exactos, a 1080)."""
import sys, subprocess, numpy as np
from PIL import Image, ImageDraw
F, OUT = sys.argv[1], sys.argv[2]
raw = subprocess.run(["ffmpeg", "-v", "error", "-i", F, "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True).stdout
V = np.frombuffer(raw, np.uint8).reshape(-1, 1920, 1080, 3)

def hoja(nombre, cuadros, caja, cols, esc=1.0, aclarar=1.0):
    x0, y0, x1, y1 = caja
    w, h = int((x1 - x0) * esc), int((y1 - y0) * esc)
    rows = (len(cuadros) + cols - 1) // cols
    S = Image.new("RGB", (w * cols + 4 * (cols - 1), h * rows + 4 * (rows - 1)), (255, 0, 255))
    for i, k in enumerate(cuadros):
        c = V[k, y0:y1, x0:x1].astype(np.float32) * aclarar
        im = Image.fromarray(np.clip(c, 0, 255).astype(np.uint8))
        if esc != 1.0: im = im.resize((w, h), Image.LANCZOS)
        ImageDraw.Draw(im).text((4, 2), f"#{k} {k/30:.2f}s", fill=(255, 255, 0))
        S.paste(im, ((i % cols) * (w + 4), (i // cols) * (h + 4)))
    S.save(f"{OUT}/{nombre}.jpg", quality=88)

if __name__ == "__main__":
    # crédito y marca de agua arriba a la izquierda, un cuadro por fila y dos en las filas largas
    hoja("a1v02_credito", [10, 40, 100, 140, 180, 200, 260, 300, 330, 370, 420, 500, 560], (0, 200, 1080, 360), 2)
