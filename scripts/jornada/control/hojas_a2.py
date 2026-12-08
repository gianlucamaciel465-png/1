"""Hojas de control de A2 sacadas del MP4 entregado (cuadros exactos por número, a 1080)."""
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

# fila 6 (303–325): zona de capital.com, todos los cuadros, a 1080 y aclarado ×2
hoja("a2v02_r6_capital_x2", list(range(303, 326)), (820, 880, 1080, 1030), 6, 1.0, 2.0)
# fila 6: franja de carteles, todos los cuadros, a 1080
hoja("a2v02_r6_carteles", list(range(303, 326)), (0, 860, 1080, 1100), 2)
# fila 7 (326–368): franja de carteles cada 3 cuadros, a 2/3
hoja("a2v02_r7_carteles", list(range(326, 369, 3)), (0, 880, 1080, 1360), 3, 0.667)
# fila 9 (471–589): carteles de arriba (LED) y zona de la marca de agua, cada 3 cuadros hasta el congelado + congelado
hoja("a2v02_r9_arriba", list(range(471, 562, 3)) + [562, 575, 589], (0, 0, 1080, 360), 2, 1.0)
# fila 9: solo la franja de carteles de arriba (y 0–130), cada 3 cuadros + congelado, a 1080
hoja("a2v02_r9_franja_arriba", list(range(471, 562, 3)) + [562, 575, 589], (0, 0, 1080, 130), 2, 1.0)
# fila 9: zona de la marca de agua (World Tennis aparecería ahí), mismos cuadros, a 1080
hoja("a2v02_r9_marca", list(range(471, 562, 6)) + [562, 575, 589], (560, 230, 1080, 380), 4, 1.0)
# fila 9 congelada con acercamiento: bordes de la banda sobre la leyenda «WHAT. A. WIN.», aclarado ×2
hoja("a2v02_r9_banda_x2", [562, 570, 580, 589], (150, 800, 1000, 1160), 2, 1.0, 2.0)
# hoja general: 16 cuadros a 360 px
hoja_t = [0.5, 2.5, 3.6, 5.2, 6.8, 9.0, 10.4, 11.5, 13.0, 14.8, 16.5, 18.9, 19.5, 20.5, 22.0, 23.2]
_ims = []
for t in hoja_t:
    k = int(t * 30); im = Image.fromarray(V[k]).resize((360, 640), Image.LANCZOS)
    ImageDraw.Draw(im).text((4, 4), f"{t:.1f}s", fill=(255, 255, 0)); _ims.append(im)
S = Image.new("RGB", (360 * 8, 640 * 2))
for i, im in enumerate(_ims): S.paste(im, ((i % 8) * 360, (i // 8) * 640))
S.save(f"{OUT}/davis_v02_hoja.jpg", quality=85)

def cambios(nombre, cuadros, caja, ref, bloque=60, umbral=30):
    """por cuadro y por bloque de 60 px de ancho: fracción de píxeles que cambian más de 30 niveles respecto del cuadro ref.
    Un cartel LED que rota da una fracción alta y sostenida en sus bloques; un jugador que pasa, una mancha corta."""
    x0, y0, x1, y1 = caja
    R = V[ref, y0:y1, x0:x1].astype(np.int16)
    filas = []
    for k in cuadros:
        d = np.abs(V[k, y0:y1, x0:x1].astype(np.int16) - R).max(2) > umbral
        filas.append([round(float(d[:, b:b + bloque].mean()), 3) for b in range(0, x1 - x0, bloque)])
    return filas
