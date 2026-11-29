"""Busca marcas conocidas en TODOS los cuadros de un MP4 por plantilla (escala 1/2, variantes con desenfoque horizontal).
Uso: python3 buscar_marcas.py VIDEO.mp4 SALIDA.json nombre=clip.mp4@t@x0,y0,x1,y1 [...]
Informa, por marca, los cuadros con correlación ≥ 0,55 y el máximo de cada cuadro."""
import sys, json, subprocess, numpy as np, cv2

def cuadro(src, t):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", str(t), "-i", src, "-frames:v", "1", "-vf", "scale=1080:1920",
                          "-f", "rawvideo", "-pix_fmt", "gray", "-"], capture_output=True).stdout
    return np.frombuffer(raw, np.uint8).reshape(1920, 1080)

video, salida = sys.argv[1], sys.argv[2]
marcas = {}
for arg in sys.argv[3:]:
    nombre, resto = arg.split("=")
    src, t, caja = resto.split("@")
    x0, y0, x1, y1 = map(int, caja.split(","))
    g = cuadro(src, float(t))[y0:y1, x0:x1].astype(np.float32)
    g = cv2.resize(g, ((x1 - x0) // 2, (y1 - y0) // 2), interpolation=cv2.INTER_AREA)
    marcas[nombre] = [g] + [cv2.blur(g, (k, 1)) for k in (3, 5, 9)]
p = subprocess.Popen(["ffmpeg", "-v", "error", "-i", video, "-vf", "scale=540:960", "-f", "rawvideo", "-pix_fmt", "gray", "-"],
                     stdout=subprocess.PIPE)
res = {n: [] for n in marcas}
k = 0
while True:
    b = p.stdout.read(540 * 960)
    if len(b) < 540 * 960: break
    a = np.frombuffer(b, np.uint8).reshape(960, 540).astype(np.float32)
    for n, ps in marcas.items():
        mx, pos = -1, None
        for t_ in ps:
            r = cv2.matchTemplate(a, t_, cv2.TM_CCOEFF_NORMED)
            _, m, _, l = cv2.minMaxLoc(r)
            if m > mx: mx, pos = m, l
        res[n].append((k, round(float(mx), 3), pos[0] * 2, pos[1] * 2))
    k += 1
out = {}
for n, v in res.items():
    hits = [x for x in v if x[1] >= 0.55]
    out[n] = {"cuadros": k, "max": max(v, key=lambda x: x[1]), "aciertos_>=0.55": hits}
    print(n, "cuadros", k, "máximo", out[n]["max"], "aciertos", len(hits), (hits[0][0], hits[-1][0]) if hits else "")
json.dump(out, open(salida, "w"))
