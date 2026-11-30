#!/usr/bin/env python3
"""Margen derecho de los textos de una receta de jornada, cuadro por cuadro y con la entrada (pop) incluida.

Uso: margen_mp4.py RECETA.py MASTER.mp4 SALIDA.json [CARPETA_PRIMEROS]
- geometría: arma la lista T de la receta (hasta «# ---------- sonido») y replica el pegado del motor (pegar_esc con
  pop(k, 4, p)): x de la última letra (alfa > 128) en cada cuadro de cada texto;
- MP4: en esos mismos cuadros, dentro de la franja en y del texto y desde x 900, la última columna con ≥ 3 píxeles de
  color de letra (blanco ≥ 230 o celeste 170/208/240 ± 28). Puede contar algo blanco del fondo: se revisa con los cuadros.
- regla (doc 39 de Roma): debajo de y 1000, ningún texto pasa x 950 más de 3 cuadros ni más de 30 px.
Si se da CARPETA_PRIMEROS, guarda el primer cuadro de cada texto a 1080 (PNG) con una raya en x 950.
"""
import sys, os, json, subprocess, numpy as np, cv2
rec, mp4, out = sys.argv[1], sys.argv[2], sys.argv[3]
carp = sys.argv[4] if len(sys.argv) > 4 else None
src = open(rec).read()
cut = src.index("# ---------- sonido") if "# ---------- sonido" in src else src.index("\ndef sonido(")
sys.argv = ["x", "/dev/null"]; sys.path.insert(0, os.path.dirname(os.path.abspath(rec)))
g = {"__name__": "margen", "__file__": rec}
exec(compile(src[:cut], rec, "exec"), g)
from PIL import Image
W, H = 1080, 1920
def suave(t):
    t = min(max(t, 0.0), 1.0); return t * t * (3 - 2 * t)
def pop(k, dur=4, desde=1.18):
    return 1.0 if k >= dur else desde + (1 - desde) * suave(max(k, 0) / dur)
textos = []
for i, t in enumerate(g["T"]):
    c = t["capa"]
    if not isinstance(c, Image.Image) or c.mode != "RGBA": continue
    arr = np.array(c); a = arr[..., 3]
    if (a == 255).mean() > 0.4: continue                       # placas de pantalla completa
    # letras: opacas y claras (blanco o celeste); así no cuentan las bandas oscuras ni las sombras
    ys, xs = np.nonzero((a > 240) & (arr[..., :3].astype(int).sum(axis=2) > 450))
    if not len(ys): continue
    textos.append((i, t, xs.min(), xs.max(), ys.min(), ys.max(), c.size))
raw = subprocess.run(["ffmpeg", "-v", "error", "-i", mp4, "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True).stdout
A = np.frombuffer(raw, np.uint8).reshape(-1, H, W, 3)
CEL = np.array([170, 208, 240])
res = []
for i, t, lx0, lx1, ly0, ly1, (cw, ch) in textos:
    filas = []
    for c in range(t["c0"], min(t["c1"], len(A))):
        k = c - t["c0"]
        p = t.get("pop", 1.0)
        esc = pop(k, 4, p) if (p != 1 and t.get("x") is None) else 1.0
        ox = t.get("x") or 0
        if t.get("x") is not None:
            x1 = ox + lx1; y0 = t["y"] + ly0; y1 = t["y"] + ly1
        else:
            x1 = (W - cw * esc) / 2 + lx1 * esc
            y0 = t["y"] - (ch * esc - ch) / 2 + ly0 * esc; y1 = t["y"] - (ch * esc - ch) / 2 + ly1 * esc
        ya, yb = max(0, int(y0) - 4), min(H, int(y1) + 5)
        f = A[c, ya:yb, 900:].astype(np.int16)
        m = (f.min(axis=2) >= 230) | (np.abs(f - CEL).max(axis=2) <= 28)
        cols = np.nonzero(m.sum(axis=0) >= 3)[0]
        xm = int(900 + cols.max()) if len(cols) else None
        filas.append(dict(c=c, k=k, esc=round(esc, 4), x1_geom=round(float(x1), 1), x1_mp4=xm, y=[round(float(y0)), round(float(y1))]))
    sobre = [f for f in filas if f["x1_geom"] > 950]
    abajo = [f for f in sobre if f["y"][1] > 1000]
    d = dict(texto=i, c0=t["c0"], c1=t["c1"], pop=t.get("pop", 1.0), y=filas[-1]["y"] if filas else None,
             x1_reposo=filas[-1]["x1_geom"] if filas else None, cuadros_x_mayor_950=len(sobre),
             x_max=max([f["x1_geom"] for f in filas] or [0]), cuadros_x_mayor_950_bajo_y1000=len(abajo),
             x_max_mp4=max([f["x1_mp4"] or 0 for f in filas[:6]] or [0]),
             cumple=(len(abajo) <= 3 and all(f["x1_geom"] - 950 <= 30 for f in abajo)) and (filas[-1]["x1_geom"] <= 950 if filas else True),
             cuadros=filas[:6])
    res.append(d)
    if carp and filas:
        os.makedirs(carp, exist_ok=True)
        im = A[t["c0"]].copy(); cv2.line(im, (950, 0), (950, H - 1), (255, 0, 0), 1)
        cv2.imwrite(os.path.join(carp, f"c{t['c0']:03d}_texto{i}.png"), cv2.cvtColor(im, cv2.COLOR_RGB2BGR))
json.dump(res, open(out, "w"), indent=1)
print(f"{'c0':>4} {'c1':>4} {'pop':>5} {'y':>11} {'reposo':>7} {'máx':>6} {'>950':>4} {'>950 y>1000':>11} {'mp4':>5}  cumple")
for d in res:
    print(f"{d['c0']:>4} {d['c1']:>4} {d['pop']:>5} {str(d['y']):>11} {d['x1_reposo']:>7} {d['x_max']:>6} {d['cuadros_x_mayor_950']:>4} {d['cuadros_x_mayor_950_bajo_y1000']:>11} {d['x_max_mp4']:>5}  {d['cumple']}")
