# 3 historias de IG para @rocce.ar (jornada 30/11/2026): J30-H1 «UN CUADRO», J30-H2 «EL 001», J30-H3 «EL PECHO».
# Guion: piezas/JORNADA_2026-11-30/04_fede_guiones.md (historias) + 06_fede_guiones_v02.md + 05_roma_revision_guiones.md.
# Copia adaptada de scripts/ig/historias_29.py (no se toca): mismo sistema (Instrument Serif + Inter, grado «lujo
# silencioso»), video real, 5 s, sin audio. Los stickers (encuesta, preguntas, quiz) los pone Gianluca en la app: acá solo
# se deja libre su zona (control.json → "zonas"); no se dibujan.
# H1: 8008 0,0–1,4 (cuadros 0–41) en loop. Es la espalda de la blanca. ROCCÉ entero (con la tilde) se lee en los cuadros
#     27–29 (0,900–0,967 s): 3 cuadros por vuelta. Se deja afuera 1,43–2,13 s, donde se lee 21 cuadros seguidos. El paneo
#     de 5325 a 2× no sirve: en 9,6–12,4 ROCCÉ nunca entra entero (cuando aparece la R, a 11,33 s, la É ya salió).
# H2: 5325 2,0–7,0 (HLG): la remera entera, ROCCÉ legible. Cambio de texto a 2,0 s.
# H3: 4641 0,0–4,0 (HLG, 29,97 fps) en loop. El quiz va arriba de la remera: el cielo termina en y ≈ 400 y los 220 px de arriba
#     son la cabecera de IG, así que la zona libre ocupa el cielo bajo y el mar.
# Uso: python3 scripts/ig/historias_30.py SALIDA_DIR        (SOLO=1, 2, 3 o combinaciones)
import sys, os, json
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "fomo"))
from comun import Lector, Codificador, fuente, suave, grano, RAIZ
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "jornada"))
from marca_comun import neutro_blancos as nb_marca, TM
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

OUT = sys.argv[1]
os.makedirs(OUT, exist_ok=True)
SW, SH = 1080, 1920
BLANCO = (255, 255, 255)
CEL = (170, 208, 240)
V = os.environ.get("V", "v01")
SOLO = os.environ.get("SOLO", "123")
OR = os.path.join(RAIZ, "ORIGINALES")
MG = "/mnt/project-files/material_gianluca/2026-11-26"
N = 150                                                             # 5,0 s a 30 fps


def grado(a):
    x = a.astype(np.float32) / 255.0
    r, g, b = x[..., 0], x[..., 1], x[..., 2]
    lum = (0.2126 * r + 0.7152 * g + 0.0722 * b)[..., None]
    celeste = np.clip((b - np.maximum(r, g)) * 8, 0, 1)[..., None]
    x = lum + (x - lum) * (0.86 + 0.14 * celeste)
    x = 0.022 + 0.958 * np.power(np.clip(x, 0, 1), 1.04)
    x = np.where(x > 0.84, 0.84 + (x - 0.84) * 0.72, x)
    return np.clip(x * 255, 0, 255).astype(np.uint8)


def degrade(a, y0, y1, g, arriba=True):
    yy = np.arange(a.shape[0], dtype=np.float32)
    t = np.clip((yy - y0) / max(1.0, y1 - y0), 0, 1)
    t = t * t * (3 - 2 * t)
    m = (1 - t) if arriba else t
    return (a.astype(np.float32) * (1 - g * m)[:, None, None]).astype(np.uint8)


def sin_azul_fuera_de_cursiva(a, y0=0):
    """igual que en que_es_un_founder.py: sombras y reflejos de cielo de la remera blanca → gris; la cursiva celeste
    (G − R > 0,30·(B − R) + 3) y las letras azul marino quedan. Arriba de y0 no se toca (cielo y mar en H3)."""
    import cv2
    x = a.astype(np.float32); r, g, b = x[..., 0], x[..., 1], x[..., 2]
    lum = 0.2126 * r + 0.7152 * g + 0.0722 * b
    ch = (x.max(2) - x.min(2)) / np.maximum(x.max(2), 1)
    frio = np.maximum(b - r, (r + b) / 2 - g)
    # croma: hasta 0,42 en general; en lo claro (lum > 115) hasta 0,58, para el reflejo de cielo chico y saturado en un
    # pliegue del cuello (5333 cuadro 0: 15 px, croma 0,32 antes del grado). Las letras azul marino tienen lum < 100.
    gch = np.where(lum > 115, np.clip((0.58 - ch) / 0.10, 0, 1), np.clip((0.42 - ch) / 0.08, 0, 1))
    w = np.clip((frio - 3) / 6, 0, 1) * np.clip((lum - 95) / 25, 0, 1) * gch
    cel = (((g - r) - 0.30 * (b - r) > 3) & (g - r > 13) & (b - r > 25)).astype(np.uint8)
    cel = cv2.morphologyEx(cel, cv2.MORPH_OPEN, np.ones((3, 3), np.uint8))
    n, lab, st, _ = cv2.connectedComponentsWithStats(cel, 8)
    keep = np.zeros(n, bool); keep[1:] = st[1:, cv2.CC_STAT_AREA] >= 120
    prot = cv2.GaussianBlur(cv2.dilate(keep[lab].astype(np.uint8), np.ones((7, 7), np.uint8)).astype(np.float32), (0, 0), 2.0)
    w *= 1 - np.clip(prot, 0, 1)
    w[:y0] = 0
    w = cv2.GaussianBlur(w, (0, 0), 1.2)
    return np.clip(x + (lum[..., None] - x) * w[..., None] + 0.5, 0, 255).astype(np.uint8)


def capa():
    return Image.new("RGBA", (SW, SH), (0, 0, 0, 0))


def renglon(img, y, tramos, sombra=0.5, radio=16):
    """renglón centrado con tramos de distinta fuente o color: [(texto, fuente, tamaño, color), ...]. Devuelve (x0, ancho)."""
    fs = [(s, fuente(fk, sz), col) for s, fk, sz, col in tramos]
    w = sum(f.getlength(s) for s, f, _ in fs)
    sm = Image.new("L", img.size, 0); dm = ImageDraw.Draw(sm); d = ImageDraw.Draw(img)
    for paso in ("sombra", "texto"):
        x = SW / 2 - w / 2
        for s, f, col in fs:
            (dm.text((x, y + 3), s, font=f, fill=255) if paso == "sombra" else d.text((x, y), s, font=f, fill=col + (255,)))
            x += f.getlength(s)
        if paso == "sombra" and sombra:
            sh = capa(); sh.putalpha(sm.filter(ImageFilter.GaussianBlur(radio)).point(lambda v: int(v * sombra)))
            img.alpha_composite(sh)
    return SW / 2 - w / 2, w


def ajustar(tramos, maximo=920):
    k = 1.0
    while sum(fuente(fk, int(sz * k)).getlength(s) for s, fk, sz, _ in tramos) > maximo: k -= 0.02
    return [(s, fk, int(sz * k), c) for s, fk, sz, c in tramos]


def placa(c, x0, y0, x1, y1, alfa=150):
    """placa oscura translúcida de bordes suaves detrás del texto (sobre la remera blanca el blanco no se lee sin ella)."""
    pl = capa()
    ImageDraw.Draw(pl).rounded_rectangle([x0, y0, x1, y1], radius=36, fill=(8, 14, 26, alfa))
    c.alpha_composite(pl.filter(ImageFilter.GaussianBlur(12)))


def frames(src, t0, n, vf="", uno_a_uno=False):
    L = Lector(src, t0, SW, SH, uno_a_uno=uno_a_uno, vf_pre=vf); out = [L.cuadro().copy() for _ in range(n)]; L.cerrar(); return out


control, ZONAS = {}, {}


def lum_rel(rgb):
    c = np.asarray(rgb, np.float32) / 255.0
    c = np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)
    return 0.2126 * c[..., 0] + 0.7152 * c[..., 1] + 0.0722 * c[..., 2]


def contraste(fondo, cp, color):
    """contraste WCAG del texto `color` contra el fondo real alrededor de sus letras (anillo de 2 a 5 px), sin contar la
    sombra del texto. Peor caso: el 95.º percentil de luminancia del fondo (para texto claro)."""
    import cv2
    a = np.asarray(cp)
    gl = ((a[..., 3] >= 250) & (np.abs(a[..., :3].astype(int) - np.array(color)).max(2) <= 8)).astype(np.uint8)
    if gl.sum() == 0: return None
    anillo = (cv2.dilate(gl, np.ones((11, 11), np.uint8)) > 0) & ~(cv2.dilate(gl, np.ones((5, 5), np.uint8)) > 0)
    lb = np.percentile(lum_rel(fondo[anillo]), 95)
    return round(float((lum_rel(np.array(color)) + 0.05) / (lb + 0.05)), 2)


def historia(nombre, fr, capas, zonas):
    """capas: (desde, hasta o None, capa RGBA, fundido de entrada, fundido de salida, tipo, colores) en cuadros; tipo
    "placa" o "texto". Guarda solo el MP4 y mide el contraste de cada texto (cada 5 cuadros, con la capa entera)."""
    assert len(fr) == N, (nombre, len(fr))
    cod = Codificador(os.path.join(OUT, nombre + ".mp4"), w=SW, h=SH)
    peor = {}
    for k, f in enumerate(fr):
        b = Image.fromarray(f).convert("RGBA")
        for j, (k0, k1, cp, fi, fo, tipo, cols) in enumerate(capas):
            if k >= k0 and (k1 is None or k < k1):
                al = suave((k - k0 + 1) / fi) if fi else 1.0
                if fo and k1 is not None: al = min(al, suave((k1 - k) / fo))
                if tipo == "texto" and al >= 1 and k % 5 == 0:
                    fondo = np.asarray(b.convert("RGB"))             # cuadro + placas ya puestas, sin este texto
                    for col in cols:
                        cr = contraste(fondo, cp, col)
                        key = f"capa{j}_{'celeste' if col == CEL else 'blanco'}"
                        if cr is not None and (key not in peor or cr < peor[key][0]): peor[key] = (cr, k)
                if al < 1:
                    c2 = np.asarray(cp).astype(np.float32); c2[..., 3] *= al
                    b.alpha_composite(Image.fromarray(c2.astype(np.uint8), "RGBA"))
                else:
                    b.alpha_composite(cp)
        cod.poner(grano(np.asarray(b.convert("RGB")), 2.5, k))
    cod.cerrar()
    control[nombre] = dict(cuadros=cod.n, segundos=round(cod.n / 30, 3),
                           contraste_minimo={kk: dict(razon=v[0], cuadro=v[1]) for kk, v in peor.items()})
    ZONAS[nombre] = [dict(zona=[int(v) for v in z], sticker=t) for z, t in zonas]


def loop(fr, n=N):
    out = []
    while len(out) < n: out += fr
    return out[:n]


# ---------------- H1 · «UN CUADRO»: 8008 0,0–1,4 en loop (la espalda de la blanca) ----------------
if "1" in SOLO:
    base = frames(os.path.join(OR, "IMG_8008.mov"), 0.0, 42)        # cuadros 0–41 de la fuente (30 fps)
    base = [grado(nb_marca(sin_azul_fuera_de_cursiva(a))) for a in base]
    fr = loop(base)
    cp = capa(); placa(cp, 56, 214, SW - 56, 566)
    c = capa()
    renglon(c, 236, ajustar([("FRENALA CUANDO SE LEA", "serif", 100, BLANCO)], 900), sombra=0.4)
    renglon(c, 340, ajustar([("ROCCÉ ENTERO.", "serif_i", 100, CEL)], 900), sombra=0.4)
    renglon(c, 478, [("Mantené apretado para frenar.", "inter_m", 44, BLANCO)], sombra=0.5)
    historia(f"ROCCE_IG_J30_H1_UN_CUADRO_{V}", fr, [(0, None, cp, 0, 0, "placa", []), (0, None, c, 0, 0, "texto", [BLANCO, CEL])],
             [((190, 1330, 890, 1600), "ENCUESTA «¿LA FRENASTE?» → «JUSTO EN ROCCÉ» / «UN CUADRO TARDE»")])
    control[f"ROCCE_IG_J30_H1_UN_CUADRO_{V}"].update(fuente="IMG_8008.mov", desde=0.0, hasta=1.4, cuadros_fuente=[0, 41],
                                                     rocce_entero_cuadros_fuente=[27, 28, 29],
                                                     rocce_entero_cuadros_salida=[k for k in range(N) if k % 42 in (27, 28, 29)])

# ---------------- H2 · «EL 001»: 5325 2,0–7,0 (HLG), la remera entera ----------------
if "2" in SOLO:
    fr = frames(os.path.join(MG, "IMG_5325.mov"), 2.0, N, vf=TM)
    fr = [degrade(grado(nb_marca(sin_azul_fuera_de_cursiva(a))), 0, 640, 0.55) for a in fr]
    CAMBIA = 60                                                     # 2,0 s
    # placa como en H1: con el movimiento de cámara el pasto claro entra detrás del título y la cursiva celeste no se leía
    cp = capa(); placa(cp, 56, 212, SW - 56, 462)
    c1 = capa()
    renglon(c1, 232, ajustar([("EL FOUNDER 001 DISEÑA", "serif", 96, BLANCO)], 900), sombra=0.4)
    renglon(c1, 334, ajustar([("UNA PRENDA ROCCÉ.", "serif", 96, BLANCO)], 900), sombra=0.4)
    c2 = capa()
    renglon(c2, 232, ajustar([("SI FUERAS VOS,", "serif", 96, BLANCO)], 900), sombra=0.4)
    renglon(c2, 334, ajustar([("¿QUÉ DISEÑARÍAS?", "serif_i", 96, CEL)], 900), sombra=0.4)
    historia(f"ROCCE_IG_J30_H2_EL_001_{V}", fr, [(0, None, cp, 0, 0, "placa", []), (0, CAMBIA, c1, 0, 6, "texto", [BLANCO]),
                                               (CAMBIA, None, c2, 6, 0, "texto", [BLANCO, CEL])],
             [((170, 1150, 910, 1480), "PREGUNTAS «Yo diseñaría…»")])
    control[f"ROCCE_IG_J30_H2_EL_001_{V}"].update(fuente="IMG_5325.mov (HLG→SDR)", desde=2.0, hasta=7.0, cambio_texto_s=2.0)

# ---------------- H3 · «EL PECHO»: 4641 0,0–4,0 (HLG) en loop ----------------
if "3" in SOLO:
    base = frames(os.path.join(OR, "IMG_4641.mov"), 0.0, 120, vf=TM, uno_a_uno=True)   # 120 cuadros de la fuente a 29,97
    base = [degrade(grado(nb_marca(sin_azul_fuera_de_cursiva(a, 700))), 0, 760, 0.55) for a in base]
    # vuelta con corte seco: entre 3,97 y 0,0 s la cámara se corre 1,3 px (solo cambia la ola). Un fundido de 8 cuadros
    # dejaba doble imagen de la remera (en los últimos cuadros la cámara se mueve hasta 8 px por cuadro).
    FUNDE = int(os.environ.get("FUNDE", "0"))
    if FUNDE:
        fr = base[:120 - FUNDE]
        for i in range(FUNDE):
            s = suave((i + 1) / (FUNDE + 1))
            fr.append((base[120 - FUNDE + i].astype(np.float32) * (1 - s) + base[i].astype(np.float32) * s).astype(np.uint8))
        fr += base[FUNDE:FUNDE + (N - len(fr))]
    else:
        fr = loop(base)
    # placa como en H1 y H2: sobre las nubes el blanco solo con degradé medía 2,4:1
    cp = capa(); placa(cp, 56, 212, SW - 56, 462)
    c = capa()
    renglon(c, 232, ajustar([("¿QUÉ DICE EL PECHO", "serif", 96, BLANCO)], 900), sombra=0.4)
    renglon(c, 334, ajustar([("DE ESTA REMERA?", "serif_i", 96, BLANCO)], 900), sombra=0.4)
    historia(f"ROCCE_IG_J30_H3_EL_PECHO_{V}", fr, [(0, None, cp, 0, 0, "placa", []), (0, None, c, 0, 0, "texto", [BLANCO])],
             [((120, 480, 960, 740), "QUIZ «¿Qué dice el pecho?» → «so close.» / «so f★cking close.» (correcta) / «almost there.»")])
    control[f"ROCCE_IG_J30_H3_EL_PECHO_{V}"].update(fuente="IMG_4641.mov (HLG→SDR, 29,97 fps leído cuadro a cuadro)",
                                                    desde=0.0, hasta=4.0, fundido_vuelta=FUNDE)

json.dump(dict(control=control, zonas=ZONAS), open(os.path.join(OUT, f"control_historias{'_' + SOLO if SOLO != '123' else ''}.json"), "w"),
          indent=1, ensure_ascii=False)
print(json.dumps(dict(control=control), ensure_ascii=False))
