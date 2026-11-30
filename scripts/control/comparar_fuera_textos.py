#!/usr/bin/env python3
"""Compara dos versiones de un máster de jornada fuera de las franjas de los textos que cambiaron.

Uso: VAR=V2_VERSION comparar_fuera_textos.py RECETA.py VIEJA.mp4 NUEVA.mp4 VER_VIEJA VER_NUEVA SALIDA.json
- arma la lista T de la receta dos veces (VAR=VER_VIEJA y VAR=VER_NUEVA, hasta «# ---------- sonido»);
- un texto cambió si su capa no es idéntica en las dos versiones. En cada cuadro se excluye la franja de ancho completo
  de cada texto que cambió (las dos versiones, con la geometría del pop y la capa entera: letras, sombra y placa) ± 24 px;
- en el resto: diferencia media por píxel (0–255) y % de píxeles que cambian más de 24 niveles en algún canal.
Los textos que no cambiaron (marcadores, CTA iguales) no se excluyen: entran en la comparación.
"""
import sys, os, json, subprocess, numpy as np
rec, vieja, nueva, ver0, ver1, out = sys.argv[1:7]
VAR = os.environ.get("VAR", "V2_VERSION")
W, H = 1080, 1920
src = open(rec).read()
cut = src.index("# ---------- sonido") if "# ---------- sonido" in src else src.index("\ndef sonido(")
sys.path.insert(0, os.path.dirname(os.path.abspath(rec)))
from PIL import Image


def lista(ver):
    os.environ[VAR] = ver
    sys.argv = ["x", "/dev/null"]
    g = {"__name__": "comparar", "__file__": rec}
    exec(compile(src[:cut], rec, "exec"), g)
    return g["T"]


def suave(t):
    t = min(max(t, 0.0), 1.0); return t * t * (3 - 2 * t)


def pop(k, dur=4, desde=1.18):
    return 1.0 if k >= dur else desde + (1 - desde) * suave(max(k, 0) / dur)


T0, T1 = lista(ver0), lista(ver1)
assert len(T0) == len(T1), (len(T0), len(T1))
franjas = []                                                  # (c0, c1, función k → (y0, y1))
cambiados = 0
for a, b in zip(T0, T1):
    ca, cb = a["capa"], b["capa"]
    if ca.size == cb.size and np.array_equal(np.asarray(ca), np.asarray(cb)) and a["y"] == b["y"]: continue
    cambiados += 1
    for t in (a, b):
        c = t["capa"]; al = np.asarray(c)[..., 3]; ys = np.nonzero((al > 8).any(1))[0]
        if not len(ys): continue
        ch = c.size[1]; p = t.get("pop", 1.0); libre = t.get("x") is None

        def fr(k, t=t, ys=ys, ch=ch, p=p, libre=libre):
            esc = pop(k, 4, p) if (p != 1 and libre) else 1.0
            y_ = t["y"] - (ch * esc - ch) / 2
            return int(y_ + ys.min() * esc) - 24, int(y_ + ys.max() * esc) + 25
        franjas.append((t["c0"], t["c1"], fr))


def lector(p):
    return subprocess.Popen(["ffmpeg", "-v", "error", "-i", p, "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)


pa, pb = lector(vieja), lector(nueva)
n = W * H * 3
por = []
c = 0
while True:
    ra, rb = pa.stdout.read(n), pb.stdout.read(n)
    if len(ra) < n or len(rb) < n: break
    A = np.frombuffer(ra, np.uint8).reshape(H, W, 3).astype(np.int16)
    B = np.frombuffer(rb, np.uint8).reshape(H, W, 3).astype(np.int16)
    m = np.ones(H, bool)
    for c0, c1, fr in franjas:
        if c0 <= c < c1:
            y0, y1 = fr(c - c0); m[max(0, y0):max(0, min(H, y1))] = False
    d = np.abs(A[m] - B[m])
    por.append(dict(c=c, media=round(float(d.mean()), 3) if d.size else None,
                    pct24=round(float((d.max(axis=-1) > 24).mean() * 100), 4) if d.size else None,
                    filas_comparadas=int(m.sum())))
    c += 1
v = [p for p in por if p["media"] is not None]
peor = max(v, key=lambda p: p["pct24"])
res = dict(resumen=dict(cuadros=len(por), textos_que_cambian=cambiados, media_max=max(p["media"] for p in v),
                        media_prom=round(sum(p["media"] for p in v) / len(v), 3), pct_px_mayor24_max=peor["pct24"],
                        peor_cuadro=peor["c"]),
           nota="fuera de las franjas de los textos que cambian (las dos versiones, geometría con el pop, capa entera) ± 24 px",
           por_cuadro=por)
json.dump(res, open(out, "w"), indent=1)
print(json.dumps(res["resumen"]))
