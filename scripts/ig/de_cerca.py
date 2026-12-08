# Carrusel de feed «De cerca.» (07/12/2026) para @rocce.ar: 4:5, 6 láminas (5 con video real en MP4, cierre en PNG), sin precio.
# Datos de producto (talles, placa igual para todos) de la ficha vigente de rocce.shop, leída el 07/12.
# Mismo sistema que «Antes de pagar» (scripts/ig/antes_de_pagar.py): grado
# «lujo silencioso», Instrument Serif + Inter, banda de papel celeste humo debajo de la ventana de video.
# Tramos (ninguno se repite con las piezas del día: M1 usa 5325 9,35–11,35 y 13,35–18, 5327 1,9–3,9, 5361 1,8–2,8; M2 usa 3375
# entero y 5333):
#  L01 5325 11,4–13,3 (el acercamiento a las letras) · L02 5327 4,4–5,1 (la cursiva) · L03 3453 2,4–3,2 (el frente de la negra) ·
#  L04 5361 0,3–1,4 (la placa) · L05 7895 0,0–1,2 (las dos en las rocas, la ola detrás) · L06 PNG de cierre.
# Cada lámina de video dura ≥ 3 s: ida y vuelta repetido entero (lecciones de edición, carrusel de IG).
# Uso: python3 scripts/ig/de_cerca.py SALIDA_DIR   (SOLO=03 rehace una lámina)
import sys, os, io, json
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageCms, ImageOps
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "fomo"))
from comun import Lector, Codificador, fuente, suave, fill_cover, grano, RAIZ
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "jornada"))
from marca_comun import lila_a_neutro

OUT = sys.argv[1]
os.makedirs(OUT, exist_ok=True)
PW, PH = 1080, 1350
BLANCO = (255, 255, 255)
HUMO = (214, 225, 233)
NOCHE = (16, 28, 48)
CEL = (170, 208, 240)
M = 84
V = os.environ.get("V", "v01")
SOLO = os.environ.get("SOLO", "")                                # v03: rehacer una sola lámina (p. ej. SOLO=05)
OR = os.path.join(RAIZ, "ORIGINALES")
M26 = "/mnt/project-files/material_gianluca/2026-11-26"
TM = ("zscale=t=linear:npl=203,format=gbrpf32le,zscale=p=bt709,tonemap=tonemap=mobius:desat=0,"
      "zscale=t=bt709:m=bt709:r=tv,format=yuv420p")      # HLG → SDR BT.709 (CLAUDE.md)
VENTANA = 1110


# ---------- imagen ----------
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
    """blancos poco saturados a neutro; la cursiva celeste y el cielo azul quedan protegidos (máscara suave por B−R)."""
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


def degrade(a, y0, y1, g, arriba=True):
    yy = np.arange(a.shape[0], dtype=np.float32)
    t = np.clip((yy - y0) / max(1.0, y1 - y0), 0, 1)
    t = t * t * (3 - 2 * t)
    m = (1 - t) if arriba else t
    return (a.astype(np.float32) * (1 - g * m)[:, None, None]).astype(np.uint8)


# ---------- texto ----------
def capa(w=PW, h=PH):
    return Image.new("RGBA", (w, h), (0, 0, 0, 0))


def ancho(s, f):
    return f.getlength(s)


def escribir(img, x, y, s, fk, size, color, al="l", sombra=0.0, radio=16):
    f = fuente(fk, size)
    w = ancho(s, f)
    x0 = x - w / 2 if al == "c" else (x - w if al == "r" else x)
    if sombra:
        sm = Image.new("L", img.size, 0)
        ImageDraw.Draw(sm).text((x0, y + 3), s, font=f, fill=255)
        sm = sm.filter(ImageFilter.GaussianBlur(radio))
        sh = Image.new("RGBA", img.size, (0, 0, 0, 0)); sh.putalpha(sm.point(lambda v: int(v * sombra)))
        img.alpha_composite(sh)
    ImageDraw.Draw(img).text((x0, y), s, font=f, fill=color + (255,))
    return w


def ajustar(s, fk, size, maximo):
    while ancho(s, fuente(fk, size)) > maximo: size -= 2
    return size


def compo(base, cap):
    im = Image.fromarray(base).convert("RGBA")
    im.alpha_composite(cap)
    return np.asarray(im.convert("RGB"))


def guardar_png(a, nombre):
    p = os.path.join(OUT, nombre)
    Image.fromarray(a).save(p, optimize=True, icc_profile=ImageCms.ImageCmsProfile(ImageCms.createProfile("sRGB")).tobytes())
    return p


def ficha_logo(lado):
    lg = Image.open(os.path.join(RAIZ, "LOGO/rocce_logo.png")).convert("RGB").resize((lado, lado), Image.LANCZOS)
    m = Image.new("L", (lado, lado), 0)
    ImageDraw.Draw(m).rounded_rectangle([0, 0, lado - 1, lado - 1], radius=int(lado * 0.11), fill=255)
    c = capa(lado + 80, lado + 80)
    sh = capa(lado + 80, lado + 80)
    ImageDraw.Draw(sh).rounded_rectangle([40, 46, 40 + lado, 46 + lado], radius=int(lado * 0.11), fill=(0, 0, 0, 90))
    c.alpha_composite(sh.filter(ImageFilter.GaussianBlur(14)))
    c.paste(lg, (40, 40), m)
    return c                                        # el logo empieza en (40, 40) dentro de la capa


control = {}
nom = lambda n, ext: f"ROCCE_FEED_DE_CERCA_{n}_{V}.{ext}"


def papel(titulo, chico, chico_italica=False):
    """banda de papel celeste humo debajo de la ventana: título serif + línea chica."""
    c = capa()
    y = VENTANA + 54
    escribir(c, M, y, titulo, "serif", ajustar(titulo, "serif", 58, PW - 2 * M), NOCHE)
    fk = "serif_i" if chico_italica else "inter_m"
    escribir(c, M, y + 86, chico, fk, ajustar(chico, fk, 46 if chico_italica else 40, PW - 2 * M), NOCHE)   # v02: 40 px (34 se leía chico a 360 px)
    return c


def estrella(d, cx, cy, r, color):
    pts = []
    for i in range(10):
        a = -np.pi / 2 + i * np.pi / 5
        rr = r if i % 2 == 0 else r * 0.42
        pts.append((cx + rr * np.cos(a), cy + rr * np.sin(a)))
    d.polygon(pts, fill=color + (255,))


def con_estrella(img, x, y, partes, fk, size, color, color_estrella, al="l", sombra=0.0):
    """escribe partes[0] + ★ + partes[1] (Instrument Serif no tiene la estrella: va dibujada, del alto de la x)."""
    f = fuente(fk, size)
    asc, _ = f.getmetrics()
    xh = f.getbbox("x")
    r = (xh[3] - xh[1]) * 0.62
    w_e = r * 2.0
    w = ancho(partes[0], f) + w_e + ancho(partes[1], f)
    x0 = x - w / 2 if al == "c" else x
    if sombra:
        sm = Image.new("L", img.size, 0); ds = ImageDraw.Draw(sm)
        ds.text((x0, y + 3), partes[0], font=f, fill=255)
        estrella(ds, x0 + ancho(partes[0], f) + w_e / 2, y + 3 + (xh[1] + xh[3]) / 2, r, (255,))
        ds.text((x0 + ancho(partes[0], f) + w_e, y + 3), partes[1], font=f, fill=255)
        sm = sm.filter(ImageFilter.GaussianBlur(14))
        sh = Image.new("RGBA", img.size, (0, 0, 0, 0)); sh.putalpha(sm.point(lambda v: int(v * sombra)))
        img.alpha_composite(sh)
    d = ImageDraw.Draw(img)
    d.text((x0, y), partes[0], font=f, fill=color + (255,))
    estrella(d, x0 + ancho(partes[0], f) + w_e / 2, y + (xh[1] + xh[3]) / 2, r, color_estrella)
    d.text((x0 + ancho(partes[0], f) + w_e, y), partes[1], font=f, fill=color + (255,))
    return w


def lamina_video(n, cuadros, cap_papel, extra=None):
    """cuadros: lista de arreglos 1080×VENTANA ya corregidos. Banda de papel fija debajo; `extra` va encima de todo."""
    # v02: Instagram pide videos de 3 s como mínimo en el carrusel. Los ciclos de ida y vuelta se repiten enteros
    # (empalman sin salto); la placa (L05) se completa antes con un acercamiento lento sobre su último cuadro.
    base = list(cuadros)
    while len(cuadros) < 90: cuadros = cuadros + base
    pap = compo(np.vstack([np.zeros((VENTANA, PW, 3), np.uint8), np.full((PH - VENTANA, PW, 3), HUMO, np.uint8)]), cap_papel)[VENTANA:]
    if os.environ.get("RESERVA"):   # PNG de reserva: el cuadro 0 de la lámina, sin codificar (Roma doc 21, por si el ida y vuelta se lee rebobinado)
        a = np.vstack([grado(cuadros[0]), pap])
        if extra is not None: a = compo(a, extra)
        guardar_png(grano(a, 2.2, 0), nom(n + "_RESERVA_CUADRO0", "png"))
        return 1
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


def ventana_vertical(fr, x0, y0, cw, ch):
    """recorte (x0, y0, cw, ch) en píxeles del cuadro leído → 1080×VENTANA."""
    return [np.asarray(Image.fromarray(np.ascontiguousarray(f[y0:y0 + ch, x0:x0 + cw])).resize((PW, VENTANA), Image.LANCZOS)) for f in fr]




# ---------- L01 · portada: 5325 11,4–13,3, el acercamiento a ROCCÉ ----------
if not SOLO or SOLO == "01":
    fr = leer(os.path.join(M26, "IMG_5325.mov"), 11.4, 57, 1080, 1920, vf=TM)
    Y1 = int(os.environ.get("Y1", 330))
    cuadros = [lila_a_neutro(neutro_blancos(a)) for a in ventana_vertical(fr, 0, Y1, 1080, VENTANA)]
    cuadros = cuadros + cuadros[-2:0:-1]
    c = capa(); y = VENTANA + 34
    escribir(c, M, y, "De cerca.", "serif", 104, NOCHE)
    escribir(c, M, y + 132, "Founders Privée · 2026", "inter_m", 40, NOCHE)
    lg = ficha_logo(96)
    ex = capa(); ex.alpha_composite(lg, (PW - 96 - 48 - 40, 48 - 40))
    n1 = lamina_video("01", cuadros, c, ex)
    control[nom("01", "mp4")] = dict(cuadros=n1, fuente="IMG_5325.mov", desde=11.4, hasta=13.3, ida_y_vuelta=True, recorte_y=Y1)

# ---------- L02 · la cursiva: 5327 3,9–5,1 ----------
if not SOLO or SOLO == "02":
    fr = leer(os.path.join(M26, "IMG_5327.mov"), 4.4, 21, 1080, 1920, vf=TM)   # v02 (Roma doc 05): desde 4,4 s la cursiva entra entera con margen
    X2, Y2, W2 = int(os.environ.get("X2", 12)), int(os.environ.get("Y2", 560)), int(os.environ.get("W2", 1060))   # cursiva medida por color en 4,4–5,1: x 60–1026
    cuadros = [lila_a_neutro(neutro_blancos(a)) for a in ventana_vertical(fr, X2, Y2, W2, int(round(W2 * VENTANA / PW)))]
    cuadros = cuadros + cuadros[-2:0:-1]
    n2 = lamina_video("02", cuadros, papel("La cursiva, en celeste.", "Founders Privée, en la espalda de la blanca."))
    control[nom("02", "mp4")] = dict(cuadros=n2, fuente="IMG_5327.mov", desde=4.4, hasta=5.1, ida_y_vuelta=True,
                                     recorte=[X2, Y2, W2, int(round(W2 * VENTANA / PW))], ampliacion=round(PW / W2, 3))

# ---------- L03 · el frente de la negra: 3453 2,3–3,4 ----------
if not SOLO or SOLO == "03":
    # v02 (Roma doc 05): corrección de CAMPANA_ACTUAL para 3453 (negra carbón, estampado gris claro) y tramo sin dedos: piel
    # medida por color, y mínima 1759 en 2,4–3,2 s contra el borde de la ventana en 1670.
    fr = leer(os.path.join(OR, "IMG_3453.mov"), 2.4, 24, 1080, 1920, vf=TM + ",colorchannelmixer=rr=0.90:gg=0.98:bb=1.10,eq=gamma=0.70:saturation=0.85")
    Y3 = int(os.environ.get("Y3", 560))
    cuadros = [neutro_oscuros(a) for a in ventana_vertical(fr, 0, Y3, 1080, VENTANA)]
    cuadros = cuadros + cuadros[-2:0:-1]
    c = capa(); y = VENTANA + 54
    con_estrella(c, M, y, ["Adelante: so f", "cking close."], "serif", 58, NOCHE, NOCHE)
    escribir(c, M, y + 86, "En la negra, gris claro sobre negro.", "inter_m", 40, NOCHE)
    n3 = lamina_video("03", cuadros, c)
    control[nom("03", "mp4")] = dict(cuadros=n3, fuente="IMG_3453.mov", desde=2.4, hasta=3.2, color="colorchannelmixer=rr=0.90:gg=0.98:bb=1.10,eq=gamma=0.70:saturation=0.85", ida_y_vuelta=True, recorte_y=Y3)

# ---------- L04 · la placa: 5361 0,3–1,4 ----------
if not SOLO or SOLO == "04":
    fr = leer(os.path.join(M26, "IMG_5361.mov"), 0.3, 33, 1080, 1920, vf=TM)
    Y4 = int(os.environ.get("Y4", 660))
    cuadros = [lila_a_neutro(neutro_blancos(a)) for a in ventana_vertical(fr, 0, Y4, 1080, VENTANA)]
    cuadros = cuadros + cuadros[-2:0:-1]
    n4 = lamina_video("04", cuadros, papel("La placa Founders,", "igual para todos los Founders."))   # Roma doc 03; ficha vigente de rocce.shop (07/12)
    control[nom("04", "mp4")] = dict(cuadros=n4, fuente="IMG_5361.mov", desde=0.3, hasta=1.4, ida_y_vuelta=True, recorte_y=Y4)

# ---------- L05 · blanca o negra: 7895 0,0–1,2 (4K vertical) ----------
if not SOLO or SOLO == "05":
    fr = leer(os.path.join(OR, "IMG_7895.mov"), 0.0, 36, 2160, 3840)
    X5, Y5, W5 = int(os.environ.get("X5", 560)), int(os.environ.get("Y5", 820)), 1500
    cuadros = [neutro_blancos(a) for a in ventana_vertical(fr, X5, Y5, W5, int(round(W5 * VENTANA / PW)))]
    cuadros = cuadros + cuadros[-2:0:-1]
    n5 = lamina_video("05", cuadros, papel("Blanca o negra.", "Talles S, M y L."))   # guion de Fede; talles de la ficha vigente de rocce.shop (07/12)
    control[nom("05", "mp4")] = dict(cuadros=n5, fuente="IMG_7895.mov", desde=0.0, hasta=1.2, ida_y_vuelta=True,
                                     recorte=[X5, Y5, W5, int(round(W5 * VENTANA / PW))])

# ---------- L06 · cierre en PNG: papel, logo, lema ----------
if not SOLO or SOLO == "06":
    a = np.full((PH, PW, 3), HUMO, np.uint8)
    c = capa()
    L = 200
    c.alpha_composite(ficha_logo(L), ((PW - L) // 2 - 40, 360 - 40))
    escribir(c, PW / 2, 640, "GIVE HISTORY YOUR NAME.", "serif", ajustar("GIVE HISTORY YOUR NAME.", "serif", 76, PW - 2 * M), NOCHE, al="c")
    escribir(c, PW / 2, 760, "Drop Founders Privée · rocce.shop", "inter_m", 38, NOCHE, al="c")
    guardar_png(grano(compo(a, c), 1.6, 6), nom("06", "png"))
    control[nom("06", "png")] = dict(fondo="papel celeste humo", logo="LOGO/rocce_logo.png (ficha #FEFEFE)")

json.dump(control, open(os.path.join(OUT, f"control_carrusel{'_' + SOLO if SOLO else ''}.json"), "w"), indent=1, ensure_ascii=False)
print(json.dumps(control, indent=1, ensure_ascii=False))
