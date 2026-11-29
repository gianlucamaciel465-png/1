"""Control de A1 «La bandera» v03, sacado del MP4 entregado (cuadros exactos).
1. CO (filas 3 y 7): prueba geométrica por cuadro (x0 del recorte contra el borde derecho del escudo de River, medido por
   plantilla en la fuente) + hojas de la franja izquierda a 1080.
2. Globo «AM…» en BA (filas 2 y 6): plantillas del globo sacadas de la fuente, probadas contra la fuente donde el globo está
   (2,6–3,3 y 5,4–6,0) y pasadas por todos los cuadros de las filas 2 y 6 del máster, en varias escalas.
3. Hojas cuadro por cuadro: GO fila 4 (franja de LED y alfombra), BA filas 2 y 6 (zona de tribuna y globo), AB filas 1 y 5 (pechos).
Uso: python3 hojas_a1_v03.py MASTER.mp4 RECORTE.json RIVER.json CARPETA_SALIDA"""
import sys, subprocess, json, numpy as np, cv2
from PIL import Image, ImageDraw
M, REC, RIV, OUT = sys.argv[1:5]
CL = "/home/user/1/TRABAJO/jornada4/clips/"
BA = CL + "7713313155673246984.mp4"
W, H = 1080, 1920

def leer(src, ss=None, t=None, fps=None):
    cmd = ["ffmpeg", "-v", "error"] + (["-ss", f"{ss}"] if ss is not None else []) + ["-i", src] + (["-t", f"{t}"] if t else [])
    cmd += (["-vf", f"fps={fps},scale={W}:{H}"] if fps else ["-vf", f"scale={W}:{H}"]) + ["-f", "rawvideo", "-pix_fmt", "rgb24", "-"]
    p = subprocess.Popen(cmd, stdout=subprocess.PIPE)
    while True:
        b = p.stdout.read(W * H * 3)
        if len(b) < W * H * 3: break
        yield np.frombuffer(b, np.uint8).reshape(H, W, 3)

FILAS = {"r1": (0, 27), "r2": (27, 135), "r3": (135, 174), "r4": (174, 249), "r5": (249, 303), "r6": (303, 387), "r7": (387, 453)}
fila = lambda k: next(n for n, (a, b) in FILAS.items() if a <= k < b) if k < 453 else "r8+"

# ---------- 1. prueba geométrica CO ----------
rec = json.load(open(REC)); riv = json.load(open(RIV))
geo = []
for nombre, k, ts, x0, cw in rec:
    river = 268 - 401 * (ts - 15.70)        # modelo lineal del borde derecho; se coteja con la medición de la fuente
    med = [r for r in riv if abs(r["t"] - ts) < 1 / 120 and r["corr"] > 0.85]
    geo.append(dict(fila=nombre, k=k, t_fuente=ts, x0=x0, ancho=cw, river_modelo=round(river, 1),
                    river_medido=med[0]["river_der"] if med else None, margen_px_fuente=round(x0 - max(river, med[0]["river_der"] if med else -1e9), 1)))
print("CO: margen mínimo (px de fuente) =", min(g["margen_px_fuente"] for g in geo), "en", len(geo), "cuadros")

# ---------- 2. plantillas del globo ----------
def gris(a, s=0.5): return cv2.cvtColor(cv2.resize(a, None, fx=s, fy=s, interpolation=cv2.INTER_AREA), cv2.COLOR_RGB2GRAY)
f58 = next(leer(BA, ss=5.8)); f30 = next(leer(BA, ss=3.0))
PL = {"globo_5.8": gris(f58)[1245 // 2:1485 // 2, 435 // 2:675 // 2], "globo_3.0": gris(f30)[1275 // 2:1395 // 2, 105 // 2:225 // 2]}
ESC = [0.5, 0.7, 0.85, 1.0, 1.2, 1.45, 1.7]
def score(a):
    g = gris(a); best = (0, None)
    for n, T in PL.items():
        for e in ESC:
            t = cv2.resize(T, None, fx=e, fy=e, interpolation=cv2.INTER_AREA)
            if t.shape[0] < 12 or t.shape[0] >= g.shape[0] or t.shape[1] >= g.shape[1]: continue
            m = cv2.matchTemplate(g, t, cv2.TM_CCOEFF_NORMED); _, mx, _, loc = cv2.minMaxLoc(m)
            if mx > best[0]: best = (round(float(mx), 3), dict(plantilla=n, escala=e, x=loc[0] * 2, y=loc[1] * 2))
    return best
pos = []
for a0, d in ((2.6, 0.7), (5.4, 0.6)):
    for i, a in enumerate(leer(BA, ss=a0, t=d, fps=10)):
        s, w = score(a); pos.append(dict(t=round(a0 + i / 10, 2), corr=s, donde=w))
print("prueba positiva (fuente con globo): mínimo", min(p["corr"] for p in pos), "máximo", max(p["corr"] for p in pos))

# ---------- 3. recorrer el máster una vez ----------
CAJAS = {  # (x0, y0, x1, y1, escala, columnas)
    "co_r3": ("r3", (0, 400, 300, 1350), 1.0, 13), "co_r7": ("r7", (0, 400, 300, 1350), 1.0, 11),
    "go_r4": ("r4", (0, 0, 1080, 430), 0.5, 5),
    "ba_r2": ("r2", (0, 980, 1080, 1620), 1 / 3, 12), "ba_r6": ("r6", (0, 980, 1080, 1620), 1 / 3, 12),
    "ab_r1": ("r1", (0, 480, 1080, 1320), 0.5, 9), "ab_r5": ("r5", (0, 1040, 1080, 1920), 0.5, 9),
}
tiles = {n: [] for n in CAJAS}; neg = []
for k, a in enumerate(leer(M)):
    f = fila(k)
    for n, (fl, (x0, y0, x1, y1), e, _) in CAJAS.items():
        if fl == f:
            im = Image.fromarray(a[y0:y1, x0:x1])
            if e != 1.0: im = im.resize((int((x1 - x0) * e), int((y1 - y0) * e)), Image.LANCZOS)
            ImageDraw.Draw(im).text((4, 2), f"#{k}", fill=(255, 255, 0)); tiles[n].append(im)
    if f in ("r2", "r6"):
        s, w = score(a); neg.append(dict(cuadro=k, fila=f, corr=s, donde=w))
print("máster filas 2 y 6:", len(neg), "cuadros; máximo", max(x["corr"] for x in neg))
for n, (fl, caja, e, cols) in CAJAS.items():
    T = tiles[n]; w, h = T[0].size; rows = (len(T) + cols - 1) // cols
    S = Image.new("RGB", (w * cols + 4 * (cols - 1), h * rows + 4 * (rows - 1)), (255, 0, 255))
    for i, im in enumerate(T): S.paste(im, ((i % cols) * (w + 4), (i // cols) * (h + 4)))
    S.save(f"{OUT}/a1v03_{n}_todos.jpg", quality=80)
    print(n, len(T), "cuadros", S.size)
json.dump(dict(co_geometria=geo, globo_prueba_positiva_fuente=pos, globo_master_filas_2_6=neg), open(f"{OUT}/a1v03_controles.json", "w"), indent=0)
