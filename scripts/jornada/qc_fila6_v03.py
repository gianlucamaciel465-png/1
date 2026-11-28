# Prueba de la fila 6 de Marca A v03 (pedido de Roma, doc 29): cuadros 192, 214 y 236 del MP4 decodificado a 1080 con recortes
# al 100 % (ROCCÉ, cursiva, borde izquierdo) y nitidez por cuadro (varianza del laplaciano en la caja del ROCCÉ) de 192 a 236.
# Para separar el efecto del recorte (que se abre de ×1,38 a ×1) del de los cuadros por flujo óptico, cada cuadro se compara con
# el cuadro real más cercano de la fuente pasado por la misma transformación (sin grano ni códec), en la misma caja.
# Uso: python3 scripts/jornada/qc_fila6_v03.py V03.mp4 RECORTE_5333.json CARPETA
import sys, os, json, subprocess
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
src, rec, out = sys.argv[1], sys.argv[2], sys.argv[3]
os.makedirs(out, exist_ok=True)
W, H, C0 = 1080, 1920, 192
RAIZ = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
FONT = ImageFont.truetype("/usr/share/fonts/opentype/inter/Inter-SemiBold.otf", 28)
r = subprocess.run(["ffmpeg", "-v", "error", "-i", src, "-vf", "select='between(n\\,192\\,236)'", "-vsync", "0",
                    "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True)
V = np.frombuffer(r.stdout, np.uint8).reshape(-1, H, W, 3)
r = subprocess.run(["ffmpeg", "-v", "error", "-i", os.path.join(RAIZ, "TRABAJO/fomo/gl/sdr_5333.mp4"), "-f", "rawvideo",
                    "-pix_fmt", "rgb24", "-"], capture_output=True)
F = np.frombuffer(r.stdout, np.uint8).reshape(-1, H, W, 3)
R = json.load(open(rec))


def caja_rocce(a):
    """letras grises del ROCCÉ de la negra: claras y poco saturadas, dentro de la remera negra y arriba de la cursiva blanca."""
    x = a.astype(np.float32); l = x.mean(2); ch = (x.max(2) - x.min(2)) / np.maximum(x.max(2), 1)
    osc = cv2.morphologyEx(((l < 75) & (ch < 0.25)).astype(np.uint8), cv2.MORPH_CLOSE, np.ones((41, 41), np.uint8)); osc[1040:] = 0
    k, lab, st, _ = cv2.connectedComponentsWithStats(osc, 8)
    i = 1 + int(np.argmax(st[1:, 4]))
    cnt, _ = cv2.findContours((lab == i).astype(np.uint8), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    casco = np.zeros(l.shape, np.uint8); cv2.fillPoly(casco, [cv2.convexHull(max(cnt, key=cv2.contourArea))], 1)
    bl = ((l > 222) & (casco > 0)).astype(np.uint8)
    kb, lb, sb, _ = cv2.connectedComponentsWithStats(bl, 8)
    tope_cursiva = min([sb[j, 1] for j in range(1, kb) if sb[j, 4] > 2000] or [1040])
    m = ((l > 105) & (l < 215) & (ch < 0.18) & (casco > 0)).astype(np.uint8); m[tope_cursiva - 10:] = 0
    m = cv2.morphologyEx(m, cv2.MORPH_OPEN, np.ones((3, 3), np.uint8))
    k, lab, st, _ = cv2.connectedComponentsWithStats(m, 8)
    letras = [j for j in range(1, k) if st[j, 4] > 1500 and 40 < st[j, 3] < 300 and st[j, 2] < 260]
    x0 = min(st[j, 0] for j in letras); y0 = min(st[j, 1] for j in letras)
    x1 = max(st[j, 0] + st[j, 2] for j in letras); y1 = max(st[j, 1] + st[j, 3] for j in letras)
    return int(x0), int(y0), int(x1), int(y1), len(letras)


def lapvar(a, b):
    g = cv2.cvtColor(a[b[1]:b[3], b[0]:b[2]], cv2.COLOR_RGB2GRAY)
    return float(cv2.Laplacian(g, cv2.CV_64F).var())


filas = []
for k in range(len(V)):
    q = R[k]; p = q["cuadro_fuente"]; s = q["escala"]; xl = q["x_izq"]
    m = np.array([[s, 0, -xl * s], [0, s, 1010 - 990 * s]], np.float32)
    ref = F[int(round(p))]
    if abs(s - 1) > 1e-6 or abs(xl) > 1e-6: ref = cv2.warpAffine(ref, m, (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT)
    b = caja_rocce(V[k])
    lv_mp4, lv_ref = lapvar(V[k], b), lapvar(ref, b)
    real = abs(p - round(p)) < 1e-6
    filas.append(dict(cuadro=C0 + k, fuente=p, real=real, escala=s, caja=b[:4], letras=b[4], nitidez_mp4=round(lv_mp4, 1),
                      nitidez_real_cercano=round(lv_ref, 1)))
# grano y códec suman nitidez a todo el MP4 por igual: se compara la serie contra su propia tendencia
nm = np.array([f["nitidez_mp4"] for f in filas]); idx = np.arange(len(nm))
tend = np.polyval(np.polyfit(idx, nm, 2), idx)
for f, t_ in zip(filas, tend): f["mp4_sobre_tendencia"] = round(float(f["nitidez_mp4"] / t_), 3)
sint = [f for f in filas if not f["real"]]
res = dict(cuadros=filas, sinteticos=len(sint),
           mp4_sobre_tendencia_min=min(f["mp4_sobre_tendencia"] for f in filas),
           mp4_sobre_tendencia_max=max(f["mp4_sobre_tendencia"] for f in filas))
json.dump(res, open(os.path.join(out, "marca_a_v03_fila6_nitidez.json"), "w"), indent=1)

# recortes al 100 % de 192, 214 y 236: ROCCÉ, cursiva y borde izquierdo
tiles = []
for c in (192, 214, 236):
    a = V[c - C0]; b = filas[c - C0]["caja"]
    cx = (b[0] + b[2]) // 2
    recs = [("ROCCÉ", (max(0, cx - 360), b[1] - 40, min(W, cx + 360), b[1] + 260)),
            ("cursiva", (max(0, cx - 360), b[3] + 10, min(W, cx + 360), min(1040, b[3] + 310))),
            ("borde izq.", (0, 500, 360, 1040))]
    fila = []
    for nombre, (x0, y0, x1, y1) in recs:
        im = Image.fromarray(a[y0:y1, x0:x1]).copy()
        ImageDraw.Draw(im).text((8, 6), f"{c} · {nombre}", font=FONT, fill=(255, 255, 0)); fila.append(im)
    tiles.append(fila)
wmax = max(sum(t.width for t in f) for f in tiles); hmax = sum(max(t.height for t in f) for f in tiles)
S = Image.new("RGB", (wmax, hmax)); y = 0
for f in tiles:
    x = 0
    for t in f: S.paste(t, (x, y)); x += t.width
    y += max(t.height for t in f)
S.save(os.path.join(out, "marca_a_v03_fila6_recortes_100.png"))
for c in (192, 214, 236): Image.fromarray(V[c - C0]).save(os.path.join(out, f"marca_a_v03_cuadro{c}_1080.png"))
print(json.dumps({k: v for k, v in res.items() if k != "cuadros"}))
for f in filas: print(f["cuadro"], f["fuente"], "R" if f["real"] else "s", f["escala"], f["letras"], f["nitidez_mp4"], f["nitidez_real_cercano"], f["mp4_sobre_tendencia"])
