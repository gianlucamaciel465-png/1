# Control de Marca A v03 sobre el MP4 final (28/11/2026), con los pedidos de Roma del doc 26.
# Uso: python3 scripts/jornada/qc_marca_a_v03.py V03.mp4 V02.mp4 CARPETA [HASHES_V03.json HASHES_V02_REPRO.json]
# 1) cuadro 0: la pregunta entera (cuadros 0, 1, 2 y 15 a 1080 y a 360 px);
# 2) blancos por zonas fijas sobre la remera (x, y, ancho, alto en el json) + lámina con las zonas marcadas; máscara: luminancia
#    > 120, saturación < 0,30, sin jean ni cursiva (dilatados 4 px). La negra de la fila 6, con su propia zona;
# 3) fila 6: hoja cada 3 cuadros (sin la blanca, ROCCÉ de la negra entero);
# 4) giro: borde superior de ROCCÉ = grupo de ≥ 4 letras azul noche alineadas (la sombra de la madera no cuenta);
# 5) FRÍO limpio en las filas de 8004 (igual que la v02);
# 6) diferencias contra la v02: cuadros compuestos antes de codificar (sha1 por cuadro) y cuadros decodificados; hoja cada 0,5 s.
import sys, os, json, subprocess
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont

src, v02, out = sys.argv[1], sys.argv[2], sys.argv[3]
hv3, hv2 = (sys.argv[4], sys.argv[5]) if len(sys.argv) > 5 else (None, None)
os.makedirs(out, exist_ok=True)
W, H, SH = 1080, 1920, 1040
FONT = ImageFont.truetype("/usr/share/fonts/opentype/inter/Inter-SemiBold.otf", 26)
FIL = {"r1": (0, 36), "r2": (36, 66), "r3": (66, 111), "r4": (111, 147), "r5": (147, 192), "r6": (192, 237), "r7": (237, 282),
       "r8": (282, 342), "giro": (342, 378), "cta": (378, 459)}


def leer(p):
    r = subprocess.run(["ffmpeg", "-v", "error", "-i", p, "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True)
    return np.frombuffer(r.stdout, np.uint8).reshape(-1, H, W, 3)


V = leer(src)
n = len(V)
inf = {"n_cuadros": int(n)}


def cursiva(a, minimo=300):
    a = a.astype(np.int16); r, g, b = a[..., 0], a[..., 1], a[..., 2]
    m = ((b - r > 35) & (b > 140) & (g > r + 12)).astype(np.uint8)
    k, lab, st, _ = cv2.connectedComponentsWithStats(m, 8)
    keep = np.zeros(k, bool); keep[1:] = st[1:, 4] >= minimo
    return keep[lab]


def letras(a):
    a = a.astype(np.int16); r, b = a[..., 0], a[..., 2]
    return (a.max(2) < 95) & (b - r >= 8)


# ---------- 1 · cuadro 0 ----------
for c in (0, 1, 2, 15):
    Image.fromarray(V[c]).save(os.path.join(out, f"marca_a_v03_cuadro{c:02d}_1080.png"))
    Image.fromarray(V[c]).resize((360, 640), Image.LANCZOS).save(os.path.join(out, f"marca_a_v03_cuadro{c:02d}_360.png"))
zona_preg = (slice(1140, 1260), slice(100, 980))           # renglones de la pregunta dentro de la consola
blanco = [int(((V[c][zona_preg].min(2) > 200)).sum()) for c in (0, 1, 2, 15)]
inf["pregunta_px_blancos_cuadros_0_1_2_15"] = blanco

# ---------- 2 · blancos por zonas ----------
ZON = {"r1": (18, [(430, 960, 560, 75)]), "r2": (51, [(0, 740, 1000, 60), (0, 990, 1000, 45)]),
       "r3": (88, [(60, 665, 380, 80), (560, 760, 240, 120)]), "r4": (129, [(0, 990, 1080, 45), (360, 700, 300, 120)]),
       "r5": (169, [(100, 760, 280, 270), (700, 760, 180, 270)]), "r7": (259, [(440, 540, 140, 40), (440, 820, 200, 210)]),
       "r8": (312, [(0, 990, 1080, 45)]), "giro": (360, [(80, 760, 900, 280)]), "cta": (418, [(170, 900, 230, 110)])}
NEGRA = (214, [(420, 545, 360, 45)])                         # fila 6: tela negra arriba de ROCCÉ


def mascara(a):
    ai = a.astype(np.int16); x = a.astype(np.float32); mx, mn, l = x.max(2), x.min(2), x.mean(2)
    ch = (mx - mn) / np.maximum(mx, 1)
    cur = ((ai[..., 2] - ai[..., 0] > 35) & (ai[..., 2] > 140) & (ai[..., 1] > ai[..., 0] + 12)).astype(np.uint8)
    jean = ((ai.max(2) < 95) & (ai[..., 2] - ai[..., 0] >= 8)).astype(np.uint8)
    prot = cv2.dilate(cur | jean, np.ones((9, 9), np.uint8)) > 0
    return (l > 120) & (ch < 0.30) & ~prot


def zona_sel(rects, m):
    sel = np.zeros(m.shape, bool)
    for x, y, w, h in rects: sel[y:y + h, x:x + w] = True
    return sel & m


bl, tiles = {}, []
for fila, (c, rects) in list(ZON.items()) + [("r6_negra", NEGRA)]:
    a = V[c]
    if fila == "r6_negra":
        x = a.astype(np.float32); m = (x.mean(2) < 110)
    else:
        m = mascara(a)
    sel = zona_sel(rects, m)
    med = np.median(a[sel].astype(np.float32), 0)
    por_zona = [[int(round(v)) for v in np.median(a[zona_sel([r], m)].astype(np.float32), 0)] for r in rects]
    bl[fila] = dict(cuadro=c, t=round(c / 30, 2), zonas=[list(r) for r in rects], mediana=[int(round(v)) for v in med],
                    dif_max_min=int(round(med.max() - med.min())), por_zona=por_zona, px=int(sel.sum()))
    o = a.copy(); o[~sel] = (o[~sel] * 0.35).astype(np.uint8)
    im = Image.fromarray(o[:1100]); d = ImageDraw.Draw(im)
    for x0, y0, w, h in rects: d.rectangle([x0, y0, x0 + w, y0 + h], outline=(255, 0, 255), width=6)
    im = im.resize((270, 275)); dd = ImageDraw.Draw(im)
    dd.text((4, 4), f"{fila} {c / 30:.2f}s", font=FONT, fill=(255, 255, 0))
    dd.text((4, 240), "/".join(str(v) for v in bl[fila]["mediana"]), font=FONT, fill=(255, 255, 0))
    tiles.append(im)
inf["blancos"] = bl
S = Image.new("RGB", (270 * 5, 275 * 2))
for i, t in enumerate(tiles): S.paste(t, (270 * (i % 5), 275 * (i // 5)))
S.save(os.path.join(out, "marca_a_v03_blancos_zonas.jpg"), quality=90)

# ---------- 3 · fila 6 ----------
c0, c1 = FIL["r6"]
cs6 = list(range(c0, c1, 3)) + [c1 - 1]
tiles = []
for c in cs6:
    im = Image.fromarray(V[c][:SH]).resize((216, 208)); ImageDraw.Draw(im).text((4, 2), f"{c / 30:.2f}", font=FONT, fill=(255, 255, 0))
    tiles.append(im)
cols = 8; rows = (len(tiles) + cols - 1) // cols
S = Image.new("RGB", (216 * cols, 208 * rows))
for i, t in enumerate(tiles): S.paste(t, (216 * (i % cols), 208 * (i // cols)))
S.save(os.path.join(out, "marca_a_v03_fila6_cada3.jpg"), quality=88)
Image.fromarray(V[c0]).save(os.path.join(out, "marca_a_v03_fila6_primer_cuadro_1080.png"))

# ---------- 4 · giro ----------
giro = []
for c in (342, 351, 363, 377):
    L = letras(V[c]).astype(np.uint8); L[:600] = 0; L[1150:] = 0
    k, lab, st, cen = cv2.connectedComponentsWithStats(L, 8)
    cand = [i for i in range(1, k) if st[i, 4] > 600 and 40 < st[i, 3] < 260 and st[i, 2] < 200]   # sin la madera oscura (ancha)
    grupo = []
    if cand:
        ymed = np.median([cen[i][1] for i in cand])
        grupo = [i for i in cand if abs(cen[i][1] - ymed) < 120]
    top = int(min(st[i, 1] for i in grupo)) if len(grupo) >= 4 else None
    giro.append(dict(t=round(c / 30, 2), letras=len(grupo), rocce_arriba=top, aire_hasta_caja_632=(top - 632) if top else None))
inf["giro"] = giro

# ---------- 5 · FRÍO limpio (filas de 8004) ----------
res = {}
for fila in ("r1", "r2", "r4", "r8"):
    c0, c1 = FIL[fila]
    pc = max(int(cursiva(V[c][:SH]).sum()) for c in range(c0, c1))
    lt = max(int(letras(V[c][SH - 6:SH]).sum()) for c in range(c0, c1))
    res[fila] = dict(cuadros=f"{c0}-{c1 - 1}", cursiva_px_max_sobre_consola=pc, letras_px_max_en_borde=lt)
inf["filas_8004"] = res

# ---------- 6 · diferencias contra la v02 ----------
V2 = leer(v02)
dif = np.array([float(np.abs(V[c].astype(np.int16) - V2[c].astype(np.int16)).mean()) for c in range(min(n, len(V2)))])
tramos = {f: dict(dif_media_max=round(float(dif[a:b].max()), 3)) for f, (a, b) in FIL.items()}
inf["decodificado_dif_media_por_fila"] = tramos
if hv3 and hv2:
    h3, h2 = json.load(open(hv3)), json.load(open(hv2))
    distintos = [i for i in range(min(len(h3), len(h2))) if h3[i] != h2[i]]
    rangos, ini = [], None
    for i in distintos:
        if ini is None: ini = prev = i
        elif i != prev + 1: rangos.append([ini, prev]); ini = i
        prev = i
    if ini is not None: rangos.append([ini, prev])
    inf["compuestos_antes_de_codificar"] = dict(cuadros_distintos=len(distintos), rangos=rangos, total=len(h3))

cs_ = list(range(0, n, 15))
tiles = [Image.fromarray(V[c]).resize((216, 384)) for c in cs_]
cols = 8; rows = (len(tiles) + cols - 1) // cols
S = Image.new("RGB", (216 * cols, 384 * rows))
for i, t in enumerate(tiles):
    ImageDraw.Draw(t).text((6, 4), f"{cs_[i] / 30:.1f}", font=FONT, fill=(255, 255, 0)); S.paste(t, (216 * (i % cols), 384 * (i // cols)))
S.save(os.path.join(out, "marca_a_v03_hoja_0,5s.jpg"), quality=85)
json.dump(inf, open(os.path.join(out, "marca_a_v03_qc.json"), "w"), indent=1, ensure_ascii=False)
print(json.dumps(inf, indent=1, ensure_ascii=False))
