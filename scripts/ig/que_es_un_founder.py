# Carrusel de feed J30-CAR «¿Qué es un Founder?» (jornada 30/11/2026) para @rocce.ar: 4:5, 6 láminas (4 MP4 con video real,
# 2 PNG). Guion de Fede (piezas/JORNADA_2026-11-30/04_fede_guiones.md, carrusel) con los cambios de 06_fede_guiones_v02.md
# (L01 y L05) y de Roma (05_roma_revision_guiones.md). Mecánica: apuesta en L01, evidencia en L02–L04, freno en L05,
# resolución y CTA en L06. Solo beneficios confirmados; sin escasez, placa, cifras, precio ni link.
# Copia adaptada de scripts/ig/antes_de_pagar.py (29/11, no se toca): mismo grado «lujo silencioso», Instrument Serif + Inter,
# banda de papel celeste humo debajo de la ventana en las láminas de video. Cambios: ventana 1080×1020 y banda de 330 px
# (los textos de L04 y L06 no entran en un renglón a 40 px o más), títulos y líneas chicas de hasta dos renglones.
# Tramos (ninguno pisa los de las otras piezas del día):
#  L01 5333 0,0–3,0 (solo de ida: la toma dura 3,07 s) · L02 7896 0,0–3,0 · L03 cuadro de 7887 a 2,9 s ·
#  L04 5325 13,4–16,4 · L05 PRODUCTO/blanca_negra_espalda_playa.jpg (1200×1500 desde y = 0) · L06 4627 8,0–11,0.
# Uso: python3 scripts/ig/que_es_un_founder.py SALIDA_DIR      (SOLO=01 rehace una sola lámina)
import sys, os, io, json
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageCms, ImageOps
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "fomo"))
from comun import Lector, Codificador, fuente, suave, grano, RAIZ
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "jornada"))
from marca_comun import TM

OUT = sys.argv[1]
os.makedirs(OUT, exist_ok=True)
PW, PH = 1080, 1350
BLANCO = (255, 255, 255)
HUMO = (214, 225, 233)
NOCHE = (16, 28, 48)
M = 84
V = os.environ.get("V", "v01")
SOLO = os.environ.get("SOLO", "")
OR = os.path.join(RAIZ, "ORIGINALES")
M26 = "/mnt/project-files/material_gianluca/2026-11-26"
VENTANA = 1020
NCUAD = 90                                                          # 3,0 s a 30 fps (Instagram pide 3 s o más)


# ---------- imagen (copiado de antes_de_pagar.py) ----------
def srgb(p):
    im = Image.open(p)
    icc = im.info.get("icc_profile")
    if icc:
        im = ImageCms.profileToProfile(im, ImageCms.ImageCmsProfile(io.BytesIO(icc)), ImageCms.createProfile("sRGB"),
                                       outputMode="RGB")
    return ImageOps.exif_transpose(im).convert("RGB")


def grado(a, sat=0.84, lev=0.026):
    x = a.astype(np.float32) / 255.0
    r, g, b = x[..., 0], x[..., 1], x[..., 2]
    lum = (0.2126 * r + 0.7152 * g + 0.0722 * b)[..., None]
    celeste = np.clip((b - np.maximum(r, g)) * 8, 0, 1)[..., None]
    x = lum + (x - lum) * (sat + (1 - sat) * celeste)
    x = lev + (1 - lev - 0.02) * np.power(np.clip(x, 0, 1), 1.05)
    x = np.where(x > 0.84, 0.84 + (x - 0.84) * 0.7, x)
    x[..., 2] *= 1.0 + 0.010 * (1 - lum[..., 0])
    return np.clip(x * 255, 0, 255).astype(np.uint8)


def neutro_blancos(a, l0=0.45, l1=0.65, c0=0.10, c1=0.20):
    """blancos poco saturados a neutro; la cursiva celeste queda protegida (máscara suave por B−R)."""
    import cv2
    x = a.astype(np.float32) / 255.0
    lum = (0.2126 * x[..., 0] + 0.7152 * x[..., 1] + 0.0722 * x[..., 2])[..., None]
    mx = x.max(2, keepdims=True); mn = x.min(2, keepdims=True)
    ch = (mx - mn) / np.maximum(mx, 1e-3)
    w = np.clip((lum - l0) / (l1 - l0), 0, 1); w = w * w * (3 - 2 * w)
    w = w * np.clip((c1 - ch) / (c1 - c0), 0, 1)
    ai = a.astype(np.int16)
    cur = ((ai[..., 2] - ai[..., 0] > 22) & (ai[..., 2] > 130)).astype(np.float32)
    prot = cv2.GaussianBlur(cv2.dilate(cur, np.ones((7, 7), np.uint8)), (0, 0), 2.5)[..., None]
    w = w * (1 - prot)
    return np.clip((x + (lum - x) * w) * 255 + 0.5, 0, 255).astype(np.uint8)


def neutro_oscuros(a, umbral=0.42, ancho_=0.22):
    x = a.astype(np.float32) / 255.0
    lum = (0.2126 * x[..., 0] + 0.7152 * x[..., 1] + 0.0722 * x[..., 2])[..., None]
    w = np.clip((umbral - lum) / ancho_, 0, 1)
    return np.clip((x + (lum - x) * w) * 255, 0, 255).astype(np.uint8)


def sin_azul_fuera_de_cursiva(a, y0=0):
    """v01 (J30): en las tomas HLG la remera blanca trae sombras y reflejos de cielo azules o lila (el reflejo del cuello en
    5325 y 5333 salía como una mancha azul saturada, porque lila_a_neutro protege todo lo que tiene G − R ≥ 10 y el grado
    conserva la saturación del celeste). Se separa por tono: la cursiva real (foto de producto: 181, 202, 231) tiene
    G − R ≈ 0,42·(B − R); las sombras y el reflejo, 0,13–0,25. Se protege lo que tiene G − R > 0,30·(B − R) + 3,
    G − R > 13 y B − R > 25, en manchas de 120 px o más (los trazos de la cursiva). Todo lo demás que sea frío, claro y poco
    saturado pasa a gris con su misma luminancia. Las letras azul marino (oscuras y saturadas) y lo cálido no se tocan."""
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


def color_hlg(a):
    """tomas HLG ya pasadas a SDR: azul fuera de la cursiva → gris, después blancos neutros."""
    return neutro_blancos(sin_azul_fuera_de_cursiva(a))


# ---------- texto ----------
def capa(w=PW, h=PH):
    return Image.new("RGBA", (w, h), (0, 0, 0, 0))


def escribir(img, x, y, s, fk, size, color, al="l", sombra=0.0, radio=16):
    f = fuente(fk, size)
    w = f.getlength(s)
    x0 = x - w / 2 if al == "c" else (x - w if al == "r" else x)
    if sombra:
        sm = Image.new("L", img.size, 0)
        ImageDraw.Draw(sm).text((x0, y + 3), s, font=f, fill=255)
        sm = sm.filter(ImageFilter.GaussianBlur(radio))
        sh = Image.new("RGBA", img.size, (0, 0, 0, 0)); sh.putalpha(sm.point(lambda v: int(v * sombra)))
        img.alpha_composite(sh)
    ImageDraw.Draw(img).text((x0, y), s, font=f, fill=color + (255,))
    return w


def partir(s, fk, size, maximo):
    """un renglón si entra; si no, dos renglones con el corte que deja el renglón más largo lo más corto posible.
    El texto no cambia: solo se elige dónde salta de renglón."""
    f = fuente(fk, size)
    if f.getlength(s) <= maximo: return [s]
    pal = s.split(" ")
    mejor = None
    for i in range(1, len(pal)):
        a, b = " ".join(pal[:i]), " ".join(pal[i:])
        w = max(f.getlength(a), f.getlength(b))
        if w <= maximo and (mejor is None or w < mejor[0]): mejor = (w, [a, b])
    assert mejor, f"no entra en dos renglones: {s}"
    return mejor[1]


def compo(base, cap):
    im = Image.fromarray(base).convert("RGBA")
    im.alpha_composite(cap)
    return np.asarray(im.convert("RGB"))


def guardar_png(a, nombre):
    p = os.path.join(OUT, nombre)
    Image.fromarray(a).save(p, optimize=True, icc_profile=ImageCms.ImageCmsProfile(ImageCms.createProfile("sRGB")).tobytes())
    return p


def ficha_logo(lado):
    """LOGO/rocce_logo.png original, solo escalado, como ficha de esquinas redondeadas (radio 11 %: el dibujo empieza a
    182/1254 = 14,5 % del borde, así que solo se recorta fondo #FEFEFE) con sombra suave."""
    lg = Image.open(os.path.join(RAIZ, "LOGO/rocce_logo.png")).convert("RGB").resize((lado, lado), Image.LANCZOS)
    m = Image.new("L", (lado, lado), 0)
    ImageDraw.Draw(m).rounded_rectangle([0, 0, lado - 1, lado - 1], radius=int(lado * 0.11), fill=255)
    c = capa(lado + 80, lado + 80)
    sh = capa(lado + 80, lado + 80)
    ImageDraw.Draw(sh).rounded_rectangle([40, 46, 40 + lado, 46 + lado], radius=int(lado * 0.11), fill=(0, 0, 0, 90))
    c.alpha_composite(sh.filter(ImageFilter.GaussianBlur(14)))
    c.paste(lg, (40, 40), m)
    return c                                        # el logo empieza en (40, 40) dentro de la capa


def lum_rel(rgb):
    c = np.asarray(rgb, np.float32) / 255.0
    c = np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)
    return 0.2126 * c[..., 0] + 0.7152 * c[..., 1] + 0.0722 * c[..., 2]


def contraste_oscuro(fondo, cp, color):
    """contraste WCAG de un texto oscuro contra el fondo real alrededor de sus letras (anillo de 2 a 5 px).
    Peor caso: el 5.º percentil de luminancia del fondo."""
    import cv2
    a = np.asarray(cp)
    gl = ((a[..., 3] >= 250) & (np.abs(a[..., :3].astype(int) - np.array(color)).max(2) <= 8)).astype(np.uint8)
    anillo = (cv2.dilate(gl, np.ones((11, 11), np.uint8)) > 0) & ~(cv2.dilate(gl, np.ones((5, 5), np.uint8)) > 0)
    lb = np.percentile(lum_rel(fondo[anillo]), 5)
    return round(float((lb + 0.05) / (lum_rel(np.array(color)) + 0.05)), 2)


control = {"contraste_banda_NOCHE_sobre_HUMO": round(float((lum_rel(np.array(HUMO)) + 0.05) / (lum_rel(np.array(NOCHE)) + 0.05)), 2)}
nom = lambda n, ext: f"ROCCE_FEED_QUE_ES_UN_FOUNDER_J30_{n}_{V}.{ext}"


def papel(titulo, chico, portada=False):
    """banda de papel celeste humo debajo de la ventana. Portada: título grande + cursiva. Resto: título serif 60
    (hasta 2 renglones) + línea chica Inter 40 (hasta 2 renglones; 40 px es el mínimo legible a 360 px de ancho)."""
    c = capa()
    y = VENTANA + 52
    cajas = []
    if portada:
        specs = [(titulo, "serif", 104, 104), (chico, "serif_i", 52, 58)]
    else:
        specs = [(titulo, "serif", 60, 66), (chico, "inter_m", 40, 50)]
    for j, (s, fk, sz, lh) in enumerate(specs):
        for ln in partir(s, fk, sz, PW - 2 * M):
            w = escribir(c, M, y, ln, fk, sz, NOCHE)
            cajas.append([M, y, M + w, y + lh])
            y += lh
        if j == 0: y += 16 if not portada else 22
    return c, cajas


def lamina_video(n, cuadros, cap, extra=None):
    """cuadros: arreglos 1080×VENTANA ya corregidos (NCUAD exactos). Banda de papel fija debajo; `extra` va encima de todo."""
    assert len(cuadros) == NCUAD, (n, len(cuadros))
    pap = compo(np.vstack([np.zeros((VENTANA, PW, 3), np.uint8), np.full((PH - VENTANA, PW, 3), HUMO, np.uint8)]), cap)[VENTANA:]
    cod = Codificador(os.path.join(OUT, nom(n, "mp4")), w=PW, h=PH)
    for k, f in enumerate(cuadros):
        a = np.vstack([grado(f), pap])
        if extra is not None: a = compo(a, extra)
        cod.poner(grano(a, 2.2, k))
    cod.cerrar()
    return cod.n


def leer(src, t0, n, w, h, vf=""):
    L = Lector(src, t0, w, h, uno_a_uno=False, vf_pre=vf)
    out = [L.cuadro().copy() for _ in range(n)]
    L.cerrar()
    return out


def recorte(f, x0, y0, cw, ch):
    """recorte (x0, y0, cw, ch) en píxeles del cuadro leído → 1080×VENTANA (solo se achica o queda igual)."""
    return np.asarray(Image.fromarray(np.ascontiguousarray(f[y0:y0 + ch, x0:x0 + cw])).resize((PW, VENTANA), Image.LANCZOS))


# ---------- L01 · APUESTA: el paneo de la blanca a la negra (5333 0,0–3,0, HLG) + ficha del logo ----------
if not SOLO or SOLO == "01":
    fr = leer(os.path.join(M26, "IMG_5333.mov"), 0.0, NCUAD, 1080, 1920, vf=TM)
    Y01 = 440                                                       # estampado blanco 760–1240, negro 640–960 (medido)
    cuadros = [neutro_oscuros(color_hlg(recorte(f, 0, Y01, 1080, VENTANA))) for f in fr]
    cap, cajas = papel("¿Qué es un Founder?", "Uno de ellos gana algo más. Adiviná qué.", portada=True)
    lg = ficha_logo(96)
    ex = capa(); ex.alpha_composite(lg, (PW - 96 - 48 - 40, 48 - 40))
    n1 = lamina_video("01", cuadros, cap, ex)
    control[nom("01", "mp4")] = dict(cuadros=n1, fuente="IMG_5333.mov (2026-11-26, HLG→SDR)", desde=0.0, hasta=3.0,
                                     solo_ida=True, recorte=[0, Y01, 1080, VENTANA], textos=cajas, logo=[PW - 144, 48, 96])

# ---------- L02 · prueba: las dos en las rocas (7896 0,0–3,0) ----------
if not SOLO or SOLO == "02":
    fr = leer(os.path.join(OR, "IMG_7896.mov"), 0.0, NCUAD, 2160, 3840)
    Y02, H02 = 1000, int(round(2160 * VENTANA / PW))               # espuma arriba, las dos remeras en el centro, rocas abajo
    cuadros = [neutro_blancos(recorte(f, 0, Y02, 2160, H02)) for f in fr]
    cap, cajas = papel("01 · Los primeros 100 que compran la remera.", "Numerados del 001 al 100.")
    n2 = lamina_video("02", cuadros, cap)
    control[nom("02", "mp4")] = dict(cuadros=n2, fuente="IMG_7896.mov", desde=0.0, hasta=3.0, recorte_4k=[0, Y02, 2160, H02],
                                     textos=cajas)

# ---------- L03 · prueba: Gianluca en las rocas (cuadro de 7887 a 2,9 s), PNG ----------
if not SOLO or SOLO == "03":
    f = leer(os.path.join(OR, "IMG_7887.mov"), 2.9, 1, 2160, 3840)[0]
    Y03, H03 = 1120, int(round(2160 * VENTANA / PW))
    a = grado(neutro_oscuros(neutro_blancos(sin_azul_fuera_de_cursiva(recorte(f, 0, Y03, 2160, H03)))))
    cap, cajas = papel("02 · Entran a un grupo privado de WhatsApp.", "Los 100 Founders y Gianluca, que creó Roccé.")
    full = np.vstack([a, np.full((PH - VENTANA, PW, 3), HUMO, np.uint8)])
    guardar_png(grano(compo(full, cap), 2.0, 3), nom("03", "png"))
    control[nom("03", "png")] = dict(fuente="IMG_7887.mov", cuadro_s=2.9, recorte_4k=[0, Y03, 2160, H03], textos=cajas)

# ---------- L04 · prueba: del macro del parche a la cursiva (5325 13,4–16,4, HLG) ----------
if not SOLO or SOLO == "04":
    fr = leer(os.path.join(M26, "IMG_5325.mov"), 13.4, NCUAD, 1080, 1920, vf=TM)
    # la ventana sigue a la toma: arriba durante el macro de las letras (0–0,8 s) y baja 300 px hasta 2,2 s, cuando la
    # cámara se abre y el estampado entero queda en y ≈ 626–1166 de la fuente.
    ys = [int(round(300 * suave((k / 30 - 0.8) / 1.4))) for k in range(NCUAD)]
    cuadros = [color_hlg(recorte(f, 0, y, 1080, VENTANA)) for f, y in zip(fr, ys)]
    cap, cajas = papel("03 · Uno de ellos diseña una prenda Roccé, a su gusto.", "El 001. Si no quiere, el 002. Y así.")
    n4 = lamina_video("04", cuadros, cap)
    control[nom("04", "mp4")] = dict(cuadros=n4, fuente="IMG_5325.mov (2026-11-26, HLG→SDR)", desde=13.4, hasta=16.4,
                                     ventana_y=[ys[0], ys[-1]], textos=cajas)

# ---------- L05 · FRENO: las dos en la arena (PRODUCTO/blanca_negra_espalda_playa.jpg), PNG ----------
if not SOLO or SOLO == "05":
    src5 = os.path.join(RAIZ, "PRODUCTO", "blanca_negra_espalda_playa.jpg")
    im = srgb(src5)                                                 # 1200×1600; sin perfil ICC (se toma como sRGB)
    a = np.asarray(im.crop((0, 0, 1200, 1500)).resize((PW, PH), Image.LANCZOS))
    a = grado(neutro_blancos(a))
    # velo claro sobre la arena detrás del texto (la textura le restaba lectura a la cursiva): 0,58 hasta y = 250 y se
    # apaga hasta y = 390, antes del cuello de la blanca (≈ y 400). Sin velo: 3,1:1; con 0,70 se veía como una franja de bruma.
    yy = np.arange(PH, dtype=np.float32)
    t = np.clip((yy - 250) / 140.0, 0, 1); t = t * t * (3 - 2 * t)
    vel = (0.58 * (1 - t))[:, None, None]
    a = (a.astype(np.float32) * (1 - vel) + np.array(HUMO, np.float32) * vel).astype(np.uint8)
    c = capa()
    t1, t2 = "¿Y qué gana el que la diseña?", "Respondé antes de deslizar."
    w1 = escribir(c, PW / 2, 92, t1, "serif", 84, NOCHE, al="c")
    w2 = escribir(c, PW / 2, 196, t2, "serif_i", 60, NOCHE, al="c")
    cajas = [[PW / 2 - w1 / 2, 92, PW / 2 + w1 / 2, 92 + 92], [PW / 2 - w2 / 2, 196, PW / 2 + w2 / 2, 196 + 70]]
    ct5 = contraste_oscuro(a, c, NOCHE)
    guardar_png(grano(compo(a, c), 2.0, 5), nom("05", "png"))
    control[nom("05", "png")] = dict(fuente="PRODUCTO/blanca_negra_espalda_playa.jpg", recorte=[0, 0, 1200, 1500],
                                     icc=bool(Image.open(src5).info.get("icc_profile")), textos=cajas,
                                     contraste_minimo_texto=ct5)

# ---------- L06 · RESOLUCIÓN + CTA: la blanca en la roca (4627 8,0–11,0, HLG) + ficha del logo ----------
if not SOLO or SOLO == "06":
    fr = leer(os.path.join(OR, "IMG_4627.mov"), 8.0, NCUAD, 1080, 1920, vf=TM)
    Y06 = 700                                                       # la remera entera (≈ y 840–1680 de la fuente) con roca alrededor
    cuadros = [color_hlg(recorte(f, 0, Y06, 1080, VENTANA)) for f in fr]
    cap, cajas = papel("Un porcentaje de la ganancia de esa prenda.", "Guardalo para cuando te pregunten qué es un Founder.")
    lg = ficha_logo(96)
    ex = capa(); ex.alpha_composite(lg, (PW - 96 - 48 - 40, 48 - 40))
    n6 = lamina_video("06", cuadros, cap, ex)
    control[nom("06", "mp4")] = dict(cuadros=n6, fuente="IMG_4627.mov (HLG→SDR)", desde=8.0, hasta=11.0,
                                     recorte=[0, Y06, 1080, VENTANA], textos=cajas, logo=[PW - 144, 48, 96])

json.dump(control, open(os.path.join(OUT, f"control_carrusel{'_' + SOLO if SOLO else ''}.json"), "w"), indent=1, ensure_ascii=False)
print(json.dumps({k: ({kk: vv for kk, vv in v.items() if kk != "textos"} if isinstance(v, dict) else v) for k, v in control.items()}, indent=1, ensure_ascii=False))
