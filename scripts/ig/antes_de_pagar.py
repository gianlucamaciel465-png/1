# Carrusel de feed «Antes de pagar» (29/11/2026) para @rocce.ar: 4:5, 6 láminas (4 con video real, 2 fotos de PRODUCTO/), sin
# precio. Guion de Fede (piezas/JORNADA_2026-11-29/04_fede_guiones.md, C) con los cambios de Roma (05_roma_revision_guiones.md, C,
# y 13_roma_aprobacion_B1_v02.md, punto 5). Mismo sistema que «Mar de fondo» C02 (scripts/ig/mar_de_fondo_c02.py): grado «lujo
# silencioso», Instrument Serif + Inter, papel celeste humo; en las láminas de video el texto va en una banda de papel debajo de
# la ventana.
# Tramos (ninguno se repite con las piezas del día, Marca A v04 ni el C02):
#  L01 7859 0,0–3,0 (horizontal: ventana que sigue a la persona) · L03 7887 0,00–0,90 ida y vuelta (v02) ·
#  L04 7824 3,9–5,1 / 4627 4,0–5,2 (v02, ida y vuelta) · L05 5361 1,45–2,90 (la placa) y L05b, la alternativa, 7896 0,0–3,0.
# Uso: python3 scripts/ig/antes_de_pagar.py SALIDA_DIR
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
nom = lambda n, ext: f"ROCCE_FEED_ANTES_DE_PAGAR_{n}_{V}.{ext}"


def papel(titulo, chico, chico_italica=False):
    """banda de papel celeste humo debajo de la ventana: título serif + línea chica."""
    c = capa()
    y = VENTANA + 54
    escribir(c, M, y, titulo, "serif", ajustar(titulo, "serif", 58, PW - 2 * M), NOCHE)
    fk = "serif_i" if chico_italica else "inter_m"
    escribir(c, M, y + 86, chico, fk, ajustar(chico, fk, 46 if chico_italica else 40, PW - 2 * M), NOCHE)   # v02: 40 px (34 se leía chico a 360 px)
    return c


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


# ---------- L01 · portada en video: 7859 0,0–3,0 (horizontal; la ventana sigue a la persona de derecha al centro) ----------
if not SOLO or SOLO == "01":
    fr = leer(os.path.join(OR, "IMG_7859.mov"), 0.0, 90, 2880, 1620)
    CW = int(round(1620 * PW / VENTANA)) // 2 * 2                    # 1576 px a 0,75 de la fuente (2102 px de la 4K)
    cuadros, xs = [], []
    for k, f in enumerate(fr):
        u = suave(k / 89)
        cx = (2304 + (1910 - 2304) * u) * 0.75                       # centro de la remera medido a 0,0 y 3,0 s (fuente 4K)
        x0 = int(round(min(2880 - CW, max(0, cx - CW / 2))))
        xs.append(x0)
        cuadros.append(np.asarray(Image.fromarray(np.ascontiguousarray(f[:, x0:x0 + CW])).resize((PW, VENTANA), Image.LANCZOS)))
    cuadros = [neutro_blancos(a) for a in cuadros]
    lg = ficha_logo(96)
    ex = capa(); ex.alpha_composite(lg, (PW - 96 - 48 - 40, 48 - 40))
    n1 = lamina_video("01", cuadros, papel("Antes de pagar una remera, mirá cuatro cosas.", "La quinta no entra en una foto.", True), ex)
    control[nom("01", "mp4")] = dict(cuadros=n1, fuente="IMG_7859.mov", desde=0.0, hasta=3.0, ventana_x0_a_075=[xs[0], xs[-1]])

# ---------- L02 · foto: la blanca puesta de espaldas en el balcón ----------
if not SOLO or SOLO == "02":
    im = srgb(os.path.join(RAIZ, "PRODUCTO", "blanca_puesta_espalda_balcon_playa.jpg"))   # 1932×2576
    ch_ = int(round(im.width * PH / PW))                            # 2415: se recorta abajo (base de la baranda); el ruedo queda
    a = np.asarray(im.crop((0, 0, im.width, ch_)).resize((PW, PH), Image.LANCZOS))
    a = grado(neutro_blancos(a))
    c = capa()
    escribir(c, M, 70, "01 · Cómo cae.", "serif", 92, NOCHE)
    s2 = "Hombros y espalda con presencia, cintura limpia."
    escribir(c, M, 186, s2, "inter_m", ajustar(s2, "inter_m", 40, PW - 2 * M), NOCHE)
    guardar_png(grano(compo(a, c), 2.0, 2), nom("02", "png"))
    control[nom("02", "png")] = dict(fuente="PRODUCTO/blanca_puesta_espalda_balcon_playa.jpg", recorte=[0, 0, im.width, ch_])

# ---------- L03 · video: la negra con el pantalón oscuro (7887 0,00–0,90, ida y vuelta) ----------
if not SOLO or SOLO == "03":
    # v02: 7793 2,00–2,60 no sirve: en la fuente la cursiva sale cortada a la derecha y el pantalón casi no entra.
    # 7884 tiene el pantalón entero pero la espalda toca el borde derecho. IMG_7887 (Gianluca sentado en las rocas, confirmado)
    # muestra remera con el estampado, pantalón y zapatillas enteros, con margen, de 0,0 a 0,9 s (después la zapatilla se corta).
    fr = leer(os.path.join(OR, "IMG_7887.mov"), 0.00, 27, 2160, 3840)
    X03, Y03, W03 = 800, 1420, 1360
    cuadros = ventana_vertical(fr, X03, Y03, W03, int(round(W03 * VENTANA / PW)))
    cuadros = [neutro_blancos(a) for a in cuadros]
    cuadros = cuadros + cuadros[-2:0:-1]                             # 1,73 s en loop sin salto
    n3 = lamina_video("03", cuadros, papel("02 · Con qué va.", "La negra, con un pantalón oscuro."))
    control[nom("03", "mp4")] = dict(cuadros=n3, fuente="IMG_7887.mov", desde=0.00, hasta=0.90, ida_y_vuelta=True,
                                     recorte=[X03, Y03, W03, int(round(W03 * VENTANA / PW))])

# ---------- L04 · díptico en video: la espalda de la negra (7824 4,5–6,5) y de la blanca (4627 4,0–6,0) ----------
if not SOLO or SOLO == "04":
    MITAD = (VENTANA - 10) // 2                                      # 550
    fa = leer(os.path.join(OR, "IMG_7824.mov"), 3.9, 36, 2160, 3840)   # v02: 3,9–5,1, la cursiva entra entera (de 5,25 a 6,75 se corta)
    fb = leer(os.path.join(OR, "IMG_4627.mov"), 4.0, 36, 1080, 1920, vf=TM)
    Y4A, Y4B, X4B, W4B = 1300, 930, 0, 860                          # v02: ROCCÉ + cursiva enteros en las dos mitades
    cuadros = []
    for a_, b_ in zip(fa, fb):
        arr = np.asarray(Image.fromarray(np.ascontiguousarray(a_[Y4A:Y4A + 1100, :])).resize((PW, MITAD), Image.LANCZOS))
        hb = int(round(W4B * MITAD / PW))
        abj = np.asarray(Image.fromarray(np.ascontiguousarray(b_[Y4B:Y4B + hb, X4B:X4B + W4B])).resize((PW, MITAD), Image.LANCZOS))
        cuadros.append(np.vstack([neutro_oscuros(arr), np.full((10, PW, 3), HUMO, np.uint8), neutro_blancos(abj)]))
    cuadros = cuadros + cuadros[-2:0:-1]                             # 2,33 s en loop sin salto
    n4 = lamina_video("04", cuadros, papel("03 · La espalda: Founders Privée.", "Gris en la negra, celeste en la blanca."))
    control[nom("04", "mp4")] = dict(cuadros=n4, arriba=dict(fuente="IMG_7824.mov", desde=3.9, hasta=5.1, recorte_y=Y4A),
                                     abajo=dict(fuente="IMG_4627.mov", desde=4.0, hasta=5.2, recorte=[X4B, Y4B, W4B],
                                                ampliacion=round(PW / W4B, 3)))

# ---------- L05 · video: la placa (5361 1,45–2,90) · L05b alternativa: las dos frente al mar (7896 0,0–3,0) ----------
if not SOLO or SOLO == "05":
    fr = leer(os.path.join(M26, "IMG_5361.mov"), 1.45, 44, 1080, 1920, vf=TM)
    cuadros = [neutro_blancos(a) for a in ventana_vertical(fr, 0, 1920 - VENTANA, 1080, VENTANA)]
    if V >= "v03":   # las sombras de la tela de fondo salían lila (Roma doc 17, cambio 2): a gris, sin tocar la cursiva celeste
        import cv2
        def sin_placa(a):
            """solo la tela: la placa de metal (fondo celeste, letras espejadas con reflejos) se deja como está."""
            x = a.astype(np.float32); r, g, b = x[..., 0], x[..., 1], x[..., 2]
            cel = ((b - r > 25) & (g - r > 15) & (0.2126 * r + 0.7152 * g + 0.0722 * b > 120)).astype(np.uint8)
            n, lab, st, _ = cv2.connectedComponentsWithStats(cel, 8)
            m = np.zeros(cel.shape, np.uint8)
            if n > 1:
                k = 1 + int(np.argmax(st[1:, cv2.CC_STAT_AREA]))
                cnts, _ = cv2.findContours((lab == k).astype(np.uint8), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
                cv2.fillPoly(m, [cv2.convexHull(max(cnts, key=cv2.contourArea))], 1)
            m = cv2.GaussianBlur(cv2.dilate(m, np.ones((31, 31), np.uint8)).astype(np.float32), (0, 0), 4.0)[..., None]
            return np.clip(a * m + lila_a_neutro(a) * (1 - m) + 0.5, 0, 255).astype(np.uint8)
        cuadros = [sin_placa(a) for a in cuadros]
    _u = Image.fromarray(cuadros[-1])
    cuadros += [np.asarray(fill_cover(_u, PW, VENTANA, cy=0.5, zoom=1.0 + 0.03 * suave((k + 1) / 46))) for k in range(46)]   # 3,0 s
    n5 = lamina_video("05", cuadros, papel("04 · Qué viene con ella.", "Una placa de metal: ROCCÉ · Founders Privée · 2026."))
    control[nom("05", "mp4")] = dict(cuadros=n5, fuente="IMG_5361.mov", desde=1.45, hasta=2.90, recorte_y=1920 - VENTANA)
# ---------- L05b · alternativa (7896) ----------
if not SOLO or SOLO == "05b":
    fr = leer(os.path.join(OR, "IMG_7896.mov"), 0.0, 90, 2160, 3840)
    cuadros = [neutro_blancos(a) for a in ventana_vertical(fr, 0, 3840 - 2220, 2160, 2220)]
    n5b = lamina_video("05b_ALTERNATIVA", cuadros, papel("04 · Dónde la llevás.", "Las dos, frente al mar."))
    control[nom("05b_ALTERNATIVA", "mp4")] = dict(cuadros=n5b, fuente="IMG_7896.mov", desde=0.0, hasta=3.0, recorte_y=3840 - 2220)

# ---------- L06 · cierre: las dos en la arena (PRODUCTO/blanca_negra_espalda_playa_2.jpg) + ficha del logo ----------
if not SOLO or SOLO == "06":
    im = srgb(os.path.join(RAIZ, "PRODUCTO", "blanca_negra_espalda_playa_2.jpg"))
    ch_ = int(round(im.width * PH / PW)); y0 = (im.height - ch_) // 2
    a = grado(neutro_blancos(np.asarray(im.crop((0, y0, im.width, y0 + ch_)).resize((PW, PH), Image.LANCZOS))))
    a = degrade(degrade(a, 0, 380, 0.45), PH - 380, PH, 0.5, arriba=False)
    c = capa()
    escribir(c, PW / 2, 64, "05 · Cómo te queda a vos.", "serif", 80, BLANCO, al="c", sombra=0.55, radio=18)
    escribir(c, PW / 2, 162, "Esa prueba es tuya.", "serif_i", 80, BLANCO, al="c", sombra=0.55, radio=18)
    lg = ficha_logo(120)
    c.alpha_composite(lg, ((PW - 120) // 2 - 40, PH - 300 - 40))
    escribir(c, PW / 2, PH - 146, "rocce.shop", "serif_i", 54, BLANCO, al="c", sombra=0.5)
    guardar_png(grano(compo(a, c), 2.0, 6), nom("06", "png"))
    control[nom("06", "png")] = dict(fuente="PRODUCTO/blanca_negra_espalda_playa_2.jpg", recorte=[0, y0, im.width, ch_])

json.dump(control, open(os.path.join(OUT, f"control_carrusel{'_' + SOLO if SOLO else ''}.json"), "w"), indent=1, ensure_ascii=False)
print(json.dumps(control, indent=1, ensure_ascii=False))
