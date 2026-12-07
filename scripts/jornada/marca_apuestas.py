#!/usr/bin/env python3
"""Detecta un logo (p. ej. una marca de apuestas en los LED de una arena) cuadro a cuadro.

Uso: marca_apuestas.py PLANTILLA.png VIDEO.mp4 SALIDA.json [fps_muestreo=6]
Coincidencia de plantilla multiescala (TM_CCOEFF_NORMED) sobre gris a media resolución,
con la plantilla normal e invertida (el LED puede mostrar el logo claro u oscuro).
Escribe por cuadro muestreado: t, puntaje, escala y caja (x, y, w, h) a resolución completa.
"""
import sys, json, subprocess, numpy as np, cv2

tpl_p, vid, out = sys.argv[1], sys.argv[2], sys.argv[3]
fps = float(sys.argv[4]) if len(sys.argv) > 4 else 6.0
tpl = cv2.cvtColor(cv2.imread(tpl_p), cv2.COLOR_BGR2GRAY)
info = json.loads(subprocess.check_output(["ffprobe", "-v", "error", "-select_streams", "v", "-show_entries",
                                           "stream=width,height", "-of", "json", vid]))["streams"][0]
W, H = info["width"], info["height"]
R = 0.5
w2, h2 = int(W * R), int(H * R)
p = subprocess.Popen(["ffmpeg", "-v", "error", "-i", vid, "-vf", f"fps={fps},scale={w2}:{h2}", "-f", "rawvideo",
                      "-pix_fmt", "gray", "-"], stdout=subprocess.PIPE)
import os
# < 0,45 (≈65 px de ancho a 1080) no se lee en el teléfono. ESC_MAX amplía el tope (1,6 = 232 px): en el reel de D1
# «betsson» mide ≈480 px y con 1,6 no lo encontraba (control positivo del 30/11)
escalas = np.geomspace(float(os.environ.get("ESC_MIN", 0.45)), float(os.environ.get("ESC_MAX", 1.6)), int(os.environ.get("N_ESC", 16)))
plantillas = []
for s in escalas:
    t = cv2.resize(tpl, None, fx=s * R, fy=s * R, interpolation=cv2.INTER_AREA)
    if t.shape[1] < 20:
        continue
    plantillas.append((s, t, 255 - t))
res = []
k = 0
while True:
    buf = p.stdout.read(w2 * h2)
    if len(buf) < w2 * h2:
        break
    g = np.frombuffer(buf, np.uint8).reshape(h2, w2)
    mejor = (-1, 0, 0, 0, 0, 0)
    gf = g.astype(np.float32)
    for s, t, ti in plantillas:
        th, tw = t.shape
        # desvío local de la imagen en la ventana de la plantilla: las zonas lisas no cuentan
        mu = cv2.boxFilter(gf, -1, (tw, th), normalize=True, borderType=cv2.BORDER_CONSTANT)
        mu2 = cv2.boxFilter(gf * gf, -1, (tw, th), normalize=True, borderType=cv2.BORDER_CONSTANT)
        sd = np.sqrt(np.maximum(mu2 - mu * mu, 0))
        x0, y0 = tw // 2, th // 2
        sd = sd[y0:y0 + gf.shape[0] - th + 1, x0:x0 + gf.shape[1] - tw + 1]
        tsd = float(t.std())
        for tt in (t, ti):
            m = cv2.matchTemplate(g, tt, cv2.TM_CCOEFF_NORMED)
            m = np.nan_to_num(m, nan=0, posinf=0, neginf=0)
            m[sd < 0.5 * tsd] = 0
            _, mx, _, loc = cv2.minMaxLoc(m)
            if mx > mejor[0]:
                mejor = (mx, s, loc[0] / R, loc[1] / R, tt.shape[1] / R, tt.shape[0] / R)
    res.append(dict(t=round(k / fps, 3), puntaje=round(float(mejor[0]), 3), escala=round(float(mejor[1]), 3),
                    caja=[int(mejor[2]), int(mejor[3]), int(mejor[4]), int(mejor[5])]))
    k += 1
json.dump(res, open(out, "w"), indent=0)
print(vid.split("/")[-1], "cuadros", k, "max", max(r["puntaje"] for r in res))
