# Control de Marca A v02 sobre el MP4 final (28/11/2026). Uso: python3 scripts/jornada/qc_marca_a_v02.py MASTER.mp4 CARPETA
# 1) cursiva fuera de la consola: píxeles celestes de la cursiva por encima de y=SH en todos los cuadros de las filas 1, 2, 4 y 8
#    (componentes de 300 px o más; las motas sueltas de pelusa no cuentan) y letras que toquen el borde de la consola;
# 2) hoja de las rondas FRÍO cada 0,2 s a 1080 (recorte arriba de la consola) y a 360 px, más la misma hoja aclarada ×2 con la máscara;
# 3) giro: borde inferior de los textos contra el borde superior de ROCCÉ en 11,40–12,60; 4) blancos por fila; 5) captura del CTA a 360 px.
import sys, os, json, subprocess
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont

src, out = sys.argv[1], sys.argv[2]
os.makedirs(out, exist_ok=True)
W, H, SH = 1080, 1920, 1040
p = subprocess.run(["ffmpeg", "-v", "error", "-i", src, "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True)
V = np.frombuffer(p.stdout, np.uint8).reshape(-1, H, W, 3)
n = len(V)
FIL = {"r1": (0, 36), "r2": (36, 66), "r3": (66, 111), "r4": (111, 147), "r5": (147, 192), "r6": (192, 237), "r7": (237, 282),
       "r8": (282, 342), "giro": (342, 378), "cta": (378, 459)}
FONT = ImageFont.truetype("/usr/share/fonts/opentype/inter/Inter-SemiBold.otf", 26)


def cursiva(a):
    a = a.astype(np.int16); r, g, b = a[..., 0], a[..., 1], a[..., 2]
    m = ((b - r > 35) & (b > 140) & (g > r + 12)).astype(np.uint8)
    k, lab, st, _ = cv2.connectedComponentsWithStats(m, 8)
    keep = np.zeros(k, bool); keep[1:] = st[1:, 4] >= 300
    return keep[lab]


def letras(a):
    a = a.astype(np.int16); r, b = a[..., 0], a[..., 2]
    return (a.max(2) < 95) & (b - r >= 8)


inf = {"n_cuadros": int(n)}
res = {}
for fila in ("r1", "r2", "r4", "r8"):
    c0, c1 = FIL[fila]
    peor_c, toca, filas_c = 0, 0, []
    for c in range(c0, c1):
        cm = cursiva(V[c][:SH]); pc = int(cm.sum())
        peor_c = max(peor_c, pc)
        lt = int(letras(V[c][SH - 6:SH]).sum())          # letras en las 6 filas justo encima de la consola
        toca = max(toca, lt)
        ly = np.where(letras(V[c][:SH]).sum(1) >= 6)[0]
        filas_c.append((c, int(ly.max()) if len(ly) else -1))
    res[fila] = dict(cuadros=f"{c0}-{c1 - 1}", cursiva_px_max_sobre_consola=peor_c, letras_px_max_en_borde=toca,
                     letras_abajo_max=max(v for _, v in filas_c), letras_arriba_min=min(
                         int(np.where(letras(V[c][:SH]).sum(1) >= 6)[0].min()) for c in range(c0, c1)))
inf["filas_8004"] = res

# hoja FRÍO cada 0,2 s
def hoja(cuadros, nombre, aclarar=False):
    tiles = []
    for c in cuadros:
        a = V[c][:SH].copy()
        if aclarar:
            a = np.clip(a.astype(np.int16) * 2, 0, 255).astype(np.uint8)
            m = cursiva(V[c][:SH]); a[m] = (0, 255, 0)
        im = Image.fromarray(a).resize((360, 347))
        d = ImageDraw.Draw(im); d.text((8, 6), f"{c / 30:.2f} s", font=FONT, fill=(255, 255, 0))
        tiles.append(im)
    cols = 6; rows = (len(tiles) + cols - 1) // cols
    S = Image.new("RGB", (360 * cols, 347 * rows), "black")
    for i, t in enumerate(tiles): S.paste(t, (360 * (i % cols), 347 * (i // cols)))
    S.save(os.path.join(out, nombre), quality=88)


frio = [c for c in range(36, 66, 6)] + [65] + [c for c in range(111, 147, 6)] + [146]
hoja(frio, "marca_a_v02_frio_cada_0,2s.jpg")
hoja(frio, "marca_a_v02_frio_aclarado_mascara.jpg", aclarar=True)
# a 1080: cuadro completo de cada ronda FRÍO (mitad) y a 360 px
for c in (50, 128):
    Image.fromarray(V[c]).save(os.path.join(out, f"marca_a_v02_frio_{c / 30:.2f}s_1080.png"))
    Image.fromarray(V[c]).resize((360, 640), Image.LANCZOS).save(os.path.join(out, f"marca_a_v02_frio_{c / 30:.2f}s_360.png"))

# giro: ROCCÉ (azul noche) contra el texto
giro = []
for c in (342, 351, 363, 377):
    a = V[c]
    L = letras(a).astype(np.uint8); L[:600] = 0; L[1150:] = 0
    k, lab, st, _ = cv2.connectedComponentsWithStats(L, 8)
    tops = [st[i, 1] for i in range(1, k) if st[i, 4] > 600 and 60 < st[i, 3] < 260]
    giro.append(dict(t=round(c / 30, 2), roccé_arriba=int(min(tops)) if tops else None))
inf["giro"] = giro
tiles = [Image.fromarray(V[c]).resize((360, 640), Image.LANCZOS) for c in (342, 351, 363, 377)]
S = Image.new("RGB", (1440, 640)); [S.paste(t, (360 * i, 0)) for i, t in enumerate(tiles)]
S.save(os.path.join(out, "marca_a_v02_giro_4cuadros_360.jpg"), quality=88)

# blancos: mediana de los píxeles claros poco saturados por fila (zona de la remera, encima de la consola)
bl = {}
for fila, (c0, c1) in FIL.items():
    a = V[(c0 + c1) // 2].astype(np.float32)
    zona = a[:SH] if fila not in ("giro", "cta") else a
    mx, mn, lum = zona.max(2), zona.min(2), zona.mean(2)
    m = (lum > 170) & ((mx - mn) / np.maximum(mx, 1) < 0.12)
    bl[fila] = [round(float(x), 1) for x in np.median(zona[m], 0)] if m.sum() > 500 else None
inf["blancos"] = bl
Image.fromarray(V[440]).resize((360, 640), Image.LANCZOS).save(os.path.join(out, "marca_a_v02_cta_360.png"))
# hoja general cada 0,5 s
cs_ = list(range(0, n, 15))
tiles = [Image.fromarray(V[c]).resize((216, 384)) for c in cs_]
cols = 8; rows = (len(tiles) + cols - 1) // cols
S = Image.new("RGB", (216 * cols, 384 * rows))
for i, t in enumerate(tiles):
    d = ImageDraw.Draw(t); d.text((6, 4), f"{cs_[i] / 30:.1f}", font=FONT, fill=(255, 255, 0)); S.paste(t, (216 * (i % cols), 384 * (i // cols)))
S.save(os.path.join(out, "marca_a_v02_hoja_0,5s.jpg"), quality=85)
json.dump(inf, open(os.path.join(out, "marca_a_v02_qc.json"), "w"), indent=1, ensure_ascii=False)
print(json.dumps(inf, indent=1, ensure_ascii=False))
