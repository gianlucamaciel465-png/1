# Pruebas de la fila 6 de Marca A v04 (doc 31 de Roma). Uso:
#   python3 scripts/jornada/qc_fila6_v04.py V04.mp4 HASHES_V04.json HASHES_V03.json CARPETA
# Caja fija x 150–950, y 430–770 (sobre el ROCCÉ de la negra), con la misma transformación del recorte en cada cuadro.
# 1) nitidez antes de codificar (cuadros que entran al codificador, rearmados con la receta y comprobados contra su sha1),
#    relativa al cuadro real más cercano con la misma transformación y el mismo grano: mediana ≥ 0,90 y mínimo ≥ 0,75 (193–235);
# 2) pérdida del códec: (decodificado ÷ antes de codificar) en 193–235 ≥ el peor de 192 y 236 − 0,10;
# 3) temblor: corrimiento de la caja (correlación de fase) a ≤ 1 px de la interpolación lineal entre los dos cuadros reales vecinos;
# 4) recortes al 100 %: 192, 214, 236 y el peor de la prueba 1 (ROCCÉ, cursiva, borde izquierdo) y el borde de la remera sobre la
#    madera en 197, 204, 214, 224 y 231;
# 5) identidad: sha1 por cuadro igual a la v03 fuera de 193–235.
import sys, os, json, subprocess
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont

mp4, hv4, hv3, out = sys.argv[1:5]
os.makedirs(out, exist_ok=True)
RAIZ = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
receta = os.path.join(RAIZ, "scripts/jornada/marca_a_v04.py")
sys.argv = ["x", "/tmp/sin_salida.mp4"]
src = open(receta, encoding="utf-8").read().replace("render(salida, N, SEG, T, sonido, [], techo=0.86, extra_audio=MAR)", "pass")
src = src.replace("if REC5333: json.dump", "if False: json.dump")
sys.path.insert(0, os.path.dirname(receta))
g = {"__file__": receta, "__name__": "qc"}
exec(compile(src, receta, "exec"), g)
W, H, C0, N6 = 1080, 1920, 192, 45
BX = (150, 430, 950, 770)
FONT = ImageFont.truetype("/usr/share/fonts/opentype/inter/Inter-SemiBold.otf", 28)
import hashlib

r = subprocess.run(["ffmpeg", "-v", "error", "-i", g["S5333"], "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True)
F = np.frombuffer(r.stdout, np.uint8).reshape(-1, H, W, 3)
r = subprocess.run(["ffmpeg", "-v", "error", "-i", mp4, "-vf", "select='between(n\\,192\\,236)'", "-vsync", "0", "-f", "rawvideo",
                    "-pix_fmt", "rgb24", "-"], capture_output=True)
D = np.frombuffer(r.stdout, np.uint8).reshape(-1, H, W, 3)
H4, H3 = json.load(open(hv4)), json.load(open(hv3))


def tr(a, p):
    xl = g["xl_5333"](p / 30); s = W / (W - xl)
    m = np.array([[s, 0, -xl * s], [0, s, 1010 - 990 * s]], np.float32)
    return a if (abs(s - 1) < 1e-6 and abs(xl) < 1e-6) else cv2.warpAffine(a, m, (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT)


def color(a): return g["neutro_blancos"](g["neutro_oscuros"](a))
def gris(a): return cv2.cvtColor(a[BX[1]:BX[3], BX[0]:BX[2]], cv2.COLOR_RGB2GRAY)
def lv(a): return float(cv2.Laplacian(gris(a), cv2.CV_64F).var())


win = cv2.createHanningWindow((BX[2] - BX[0], BX[3] - BX[1]), cv2.CV_64F)
def corr(a, b): return np.array(cv2.phaseCorrelate(gris(a).astype(np.float64), gris(b).astype(np.float64), win)[0])


fuente = g["SEG"][5]["fuente"]
filas, pre_img = [], {}
for k in range(N6):
    c = C0 + k
    img = np.ascontiguousarray(fuente(c, k), np.uint8).copy()       # con consola, como en render()
    sin_grano = img.copy()
    pre = g["grano"](img, 2.0, c)
    sha_ok = hashlib.sha1(np.ascontiguousarray(pre).tobytes()).hexdigest()[:20] == H4[c]
    p = 60 + k * 31 / 44; i = int(np.floor(p + 1e-9)); t = p - i
    ref = g["grano"](g["con_consola"](lambda cc, kk: color(tr(F[int(round(p))], p)))(c, k).copy(), 2.0, c)
    n_pre, n_ref, n_dec = lv(pre), lv(ref), lv(D[k])
    f = dict(cuadro=c, fuente=round(p, 3), t=round(t, 3), real=t < 1e-6, sha1_igual_al_render=sha_ok,
             nitidez_pre=round(n_pre, 1), nitidez_real_cercano=round(n_ref, 1), rel_pre=round(n_pre / n_ref, 3),
             nitidez_mp4=round(n_dec, 1), conserva_codec=round(n_dec / n_pre, 3))
    if t > 1e-6:
        A = color(tr(F[i], p)); Bn = color(tr(F[i + 1], p))
        d0 = corr(A, sin_grano); d1 = corr(A, Bn)
        f["temblor_px"] = round(float(np.hypot(*(d0 - t * d1))), 2)
    filas.append(f); pre_img[c] = pre
sint = [f for f in filas if not f["real"]]
rel = [f["rel_pre"] for f in sint]
peor = min(sint, key=lambda f: f["rel_pre"])["cuadro"]
lim2 = min(filas[0]["conserva_codec"], filas[-1]["conserva_codec"]) - 0.10
pr = {
    "1_nitidez_pre": dict(mediana=round(float(np.median(rel)), 3), minimo=round(min(rel), 3), peor_cuadro=peor,
                          pasa=bool(np.median(rel) >= 0.90 and min(rel) >= 0.75)),
    "2_codec": dict(limite=round(lim2, 3), minimo=round(min(f["conserva_codec"] for f in sint), 3),
                    pasa=bool(min(f["conserva_codec"] for f in sint) >= lim2)),
    "3_temblor": dict(maximo_px=max(f["temblor_px"] for f in sint), pasa=bool(max(f["temblor_px"] for f in sint) <= 1.0)),
    "sha1_rearmado_igual_al_render": all(f["sha1_igual_al_render"] for f in filas),
}
dist = [i for i in range(min(len(H4), len(H3))) if H4[i] != H3[i]]
fuera = [i for i in dist if not (193 <= i <= 235)]
pr["5_identidad"] = dict(cuadros_distintos=len(dist), primero=min(dist) if dist else None, ultimo=max(dist) if dist else None,
                         fuera_de_193_235=fuera, pasa=not fuera)


def tira(c, a, recs):
    fila = []
    for nombre, (x0, y0, x1, y1) in recs:
        im = Image.fromarray(a[y0:y1, x0:x1]).copy()
        ImageDraw.Draw(im).text((8, 6), f"{c} · {nombre}", font=FONT, fill=(255, 255, 0)); fila.append(im)
    return fila


def lamina(tiras, nombre):
    wm = max(sum(t.width for t in f) for f in tiras); hm = sum(max(t.height for t in f) for f in tiras)
    S = Image.new("RGB", (wm, hm)); y = 0
    for f in tiras:
        x = 0
        for t in f: S.paste(t, (x, y)); x += t.width
        y += max(t.height for t in f)
    S.save(os.path.join(out, nombre))


tiras = []
for c in sorted({192, 214, 236, peor}):
    tiras.append(tira(c, D[c - C0], [("ROCCÉ", (150, 430, 950, 790)), ("cursiva", (150, 700, 950, 1040)),
                                     ("borde izq.", (0, 500, 300, 1040))]))
lamina(tiras, "marca_a_v04_fila6_recortes_100.png")
tiras = [tira(c, D[c - C0], [("borde sobre la madera", (560, 300, 1080, 760))]) for c in (197, 204, 214, 224, 231)]
lamina(tiras, "marca_a_v04_fila6_bordes_madera_100.png")
json.dump(dict(pruebas=pr, cuadros=filas), open(os.path.join(out, "marca_a_v04_fila6_pruebas.json"), "w"), indent=1, ensure_ascii=False)
print(json.dumps(pr, indent=1, ensure_ascii=False))
