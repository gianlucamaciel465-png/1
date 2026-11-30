#!/usr/bin/env python3
"""Margen derecho de los textos de una receta de jornada, cuadro por cuadro y con la entrada (pop) incluida.

Uso: margen_mp4.py RECETA.py MASTER.mp4 SALIDA.json [CARPETA_HOJA]
     (las variables de la receta van por entorno: SIN_MUSICA=1, B_VERSION=v02, V1_VERSION=v02, V2_VERSION=v02…)
- geometría: arma la lista T de la receta (hasta «# ---------- sonido») y replica el pegado del motor (pegar_esc con
  pop(k, 4, p)): x de la última letra (opaca y clara) en cada cuadro de cada texto;
- regla (Roma, docs 39 y 41):
  · letras con y > 1000 (a la derecha están los botones de IG): x ≤ 950; durante la entrada se toleran hasta 3 cuadros
    y 30 px;
  · letras en reposo: x ≤ 950 a cualquier altura;
  · el rótulo de la fuente («Video: …», letra 235/235/235): desde el 30/11 (regla de Gianluca, Roma doc 44) es FALLA en
    cualquier máster. Solo con CREDITO=1 (reproducir versiones viejas) se controla como antes: entero en el cuadro y fuera
    de la zona de botones (x > 950 con y > 1000), y avisa si queda debajo de y 1350;
  · excepciones registradas por hash del flujo de video (EXCEPCIONES): se marcan, pero no hacen fallar el control;
- MP4 (solo aviso): en los primeros cuadros de cada texto, la última columna desde x 900 con ≥ 3 píxeles de color de
  letra (blanco ≥ 230 o celeste 170/208/240 ± 28) dentro de su franja. Da falsos positivos con la red, la espuma o
  la ropa blanca: se revisa con la hoja.
Si se da CARPETA_HOJA, guarda el cuadro de x máxima de cada texto a 1080 (PNG) con una raya en x 950.
Sale con código 0 si cumple (o es una excepción registrada) y 1 si no.
"""
import sys, os, json, subprocess, numpy as np, cv2
rec, mp4, out = sys.argv[1], sys.argv[2], sys.argv[3]
carp = sys.argv[4] if len(sys.argv) > 4 else None
EXCEPCIONES = {"f21b72fefef202e3": "C v02 «El capitán»: excepción registrada (Roma, doc 39)",
               "a2b5043622cd66d2": "C v03 «El capitán» (v02 sin el crédito, regla del 30/11): misma excepción del doc 39"}
W, H = 1080, 1920
src = open(rec).read()
cut = src.index("# ---------- sonido") if "# ---------- sonido" in src else src.index("\ndef sonido(")
sys.argv = ["x", "/dev/null"]; sys.path.insert(0, os.path.dirname(os.path.abspath(rec)))
g = {"__name__": "margen", "__file__": rec}
exec(compile(src[:cut], rec, "exec"), g)
from PIL import Image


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
    let = (a > 240) & (arr[..., :3].astype(int).sum(axis=2) > 450)
    ys, xs = np.nonzero(let)
    if not len(ys): continue
    med = np.median(arr[let][:, :3], axis=0)
    fuente = bool(np.all(np.abs(med - 235) <= 2) and ys.max() - ys.min() <= 40)
    textos.append((i, t, xs.min(), xs.max(), ys.min(), ys.max(), c.size, fuente))
vh = subprocess.run(["ffmpeg", "-v", "error", "-i", mp4, "-map", "0:v", "-c", "copy", "-f", "streamhash", "-hash", "sha256", "-"],
                    capture_output=True, text=True).stdout.strip().split("=")[-1]
excepcion = EXCEPCIONES.get(vh[:16])
raw = subprocess.run(["ffmpeg", "-v", "error", "-i", mp4, "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True).stdout
A = np.frombuffer(raw, np.uint8).reshape(-1, H, W, 3)
CEL = np.array([170, 208, 240])
res = []
for i, t, lx0, lx1, ly0, ly1, (cw, ch), fuente in textos:
    filas = []
    for c in range(t["c0"], min(t["c1"], len(A))):
        k = c - t["c0"]
        p = t.get("pop", 1.0)
        libre = t.get("x") is None
        esc = pop(k, 4, p) if (p != 1 and libre) else 1.0
        if not libre:
            ox = t["x"]; x0 = ox + lx0; x1 = ox + lx1; y0 = t["y"] + ly0; y1 = t["y"] + ly1
        else:
            x0 = (W - cw * esc) / 2 + lx0 * esc; x1 = (W - cw * esc) / 2 + lx1 * esc
            y0 = t["y"] - (ch * esc - ch) / 2 + ly0 * esc; y1 = t["y"] - (ch * esc - ch) / 2 + ly1 * esc
        xm = None
        if k < 6:
            ya, yb = max(0, int(y0) - 4), min(H, int(y1) + 5)
            f = A[c, ya:yb, 900:].astype(np.int16)
            m = (f.min(axis=2) >= 230) | (np.abs(f - CEL).max(axis=2) <= 28)
            cols = np.nonzero(m.sum(axis=0) >= 3)[0]
            xm = int(900 + cols.max()) if len(cols) else None
        filas.append(dict(c=c, k=k, esc=round(esc, 4), x0_geom=round(float(x0), 1), x1_geom=round(float(x1), 1),
                          x1_mp4=xm, y=[round(float(y0)), round(float(y1))]))
    if not filas: continue
    reposo = filas[-1]
    sobre = [f for f in filas if f["x1_geom"] > 950]
    abajo = [f for f in sobre if f["y"][1] > 1000]
    avisos = []
    if fuente:
        entero = all(f["x0_geom"] >= 0 and f["x1_geom"] <= W - 1 and f["y"][0] >= 0 and f["y"][1] <= H - 1 for f in filas)
        cumple = entero and not abajo
        if os.environ.get("CREDITO") != "1":
            # regla de Gianluca (30/11/2026 07:43 UTC) y Roma doc 44: nunca créditos dentro del video
            cumple = False
            avisos.append("rótulo de fuente en el video: prohibido desde el 30/11 (solo se tolera con CREDITO=1)")
        if any(f["y"][1] > 1350 for f in filas): avisos.append("rótulo debajo de y 1350: mirar el pie en la vista previa")
    else:
        cumple = len(abajo) <= 3 and all(f["x1_geom"] - 950 <= 30 for f in abajo) and reposo["x1_geom"] <= 950
    xmp4 = max([f["x1_mp4"] or 0 for f in filas] or [0])
    if xmp4 > 950 and max(f["x1_geom"] for f in filas[:6]) <= 950:
        avisos.append(f"el MP4 da color de letra hasta x {xmp4} en los primeros cuadros: revisar la hoja (red, espuma, ropa)")
    peor = max(filas, key=lambda f: f["x1_geom"])
    d = dict(texto=i, tipo="rótulo de fuente" if fuente else "texto", c0=t["c0"], c1=t["c1"], pop=t.get("pop", 1.0),
             y=reposo["y"], x1_reposo=reposo["x1_geom"], x_max=peor["x1_geom"], c_x_max=peor["c"],
             cuadros_x_mayor_950=len(sobre), cuadros_x_mayor_950_bajo_y1000=len(abajo), x_max_mp4=xmp4,
             cumple=bool(cumple), avisos=avisos, cuadros=filas[:6])
    res.append(d)
    if carp:
        os.makedirs(carp, exist_ok=True)
        im = A[peor["c"]].copy(); cv2.line(im, (950, 0), (950, H - 1), (255, 0, 0), 1)
        cv2.imwrite(os.path.join(carp, f"c{peor['c']:03d}_texto{i}_xmax.png"), cv2.cvtColor(im, cv2.COLOR_RGB2BGR))
fallan = [d for d in res if not d["cumple"]]
estado = "CUMPLE" if not fallan else ("EXCEPCIÓN REGISTRADA" if excepcion else "FALLA")
json.dump(dict(mp4=os.path.basename(mp4), flujo_video=vh, estado=estado, excepcion=excepcion,
               textos_que_fallan=[d["texto"] for d in fallan], textos=res), open(out, "w"), indent=1, ensure_ascii=False)
print(f"{'c0':>4} {'c1':>4} {'pop':>5} {'y':>12} {'reposo':>7} {'máx':>6} {'>950':>4} {'abajo':>5} {'mp4':>5}  tipo · cumple")
for d in res:
    print(f"{d['c0']:>4} {d['c1']:>4} {d['pop']:>5} {str(d['y']):>12} {d['x1_reposo']:>7} {d['x_max']:>6} "
          f"{d['cuadros_x_mayor_950']:>4} {d['cuadros_x_mayor_950_bajo_y1000']:>5} {d['x_max_mp4']:>5}  {d['tipo']} · {d['cumple']}"
          + ("".join(f"\n      aviso: {a}" for a in d["avisos"])))
print(f"== margen derecho: {estado}" + (f" ({excepcion})" if excepcion else "") +
      (f" · fallan {len(fallan)} textos" if fallan else ""))
sys.exit(0 if estado != "FALLA" else 1)
