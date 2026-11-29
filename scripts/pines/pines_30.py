# Pines de Pinterest P22–P24 (jornada 30/11/2026, guion de Fede doc 04 + cambios de Roma doc 05). Mismo sistema de texto que
# P16–P21 (Anton en mayúsculas, último renglón en celeste, logo original sin fondo, chico, debajo de la frase), pero con fotos
# propias de Roccé en vez de tomas de stock:
#   P22 «LA PRESIÓN / ES UN / PRIVILEGIO.» — Billie Jean King · PRODUCTO/blanca_espalda_roca_ola.jpg (Display P3 → sRGB)
#   P23 «EL PRIMER SET / NO DEFINE / EL PARTIDO.» (texto v02 de Roma) · IMG_7887 a 3,5 s (después de 3,0 s: 0,9–2,9 ya está en V1)
#   P24 «SI TE QUEDASTE CERCA, / YA CONOCÉS / EL CAMINO.» · IMG_4631 a 3,75 s (HLG → SDR; v02: el cuadro más nítido de 2,8–4,0
#   medido sobre el estampado de la blanca, varianza del laplaciano 146,6 contra 86,7 en 3,5)
# Controles de Roma: contraste del celeste contra el fondo real detrás de cada letra (≥ 3:1; si no, ese renglón va en blanco),
# logo a ≥ 40 px de la prenda y del pelo (se mide a mano sobre la vista), PNG en sRGB.
# Uso: python3 scripts/pines/pines_30.py SALIDA_DIR   (los cuadros de video se extraen a TRABAJO/jornada5/pines/)
import os, sys, io, json, subprocess
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageCms
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from relleno import relleno, control

RAIZ = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
OUT = sys.argv[1]; os.makedirs(OUT, exist_ok=True)
TMP = os.path.join(RAIZ, "TRABAJO/jornada5/pines"); os.makedirs(TMP, exist_ok=True)
PW, PH = 1000, 1500
ANTON = os.path.join(RAIZ, "scripts/fuentes/Anton-Regular.ttf")
INTER = "/usr/share/fonts/opentype/inter/Inter-SemiBold.otf"
CEL = (170, 208, 240)
V = os.environ.get("V", "v01")
HLG = ("zscale=t=linear:npl=203,format=gbrpf32le,zscale=p=bt709,tonemap=tonemap=mobius:desat=0,"
       "zscale=t=bt709:m=bt709:r=tv,format=yuv420p")
SRGB = ImageCms.createProfile("sRGB")


def foto_srgb(p):
    im = Image.open(p)
    icc = im.info.get("icc_profile")
    if icc:
        im = ImageCms.profileToProfile(im, ImageCms.ImageCmsProfile(io.BytesIO(icc)), SRGB, outputMode="RGB")
    return im.convert("RGB")


def cuadro(mov, t, hlg=False):
    dst = os.path.join(TMP, f"{os.path.basename(mov)}_{t}.png")
    if not os.path.exists(dst):
        vf = ["-vf", HLG] if hlg else []
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", str(t), "-i", mov, "-frames:v", "1", *vf, "-update", "1", dst],
                       check=True)
    return Image.open(dst).convert("RGB")


def recorte(im, x0, y0, w):
    """Ventana 2:3 de ancho w desde (x0, y0), llevada a 1000×1500."""
    h = w * 3 // 2
    return im.crop((x0, y0, x0 + w, y0 + h)).resize((PW, PH), Image.LANCZOS)


def grado(im, g, hasta=0.55):
    x = np.asarray(im).astype(np.float32) / 255
    lum = (0.2126 * x[..., 0] + 0.7152 * x[..., 1] + 0.0722 * x[..., 2])[..., None]
    x = lum + (x - lum) * 0.86
    x = 0.02 + 0.96 * np.power(np.clip(x, 0, 1), 1.10)
    yy = np.arange(PH, dtype=np.float32)[:, None, None]
    x *= 1 - g * np.clip(1 - yy / (PH * hasta), 0, 1) ** 1.3        # degradé oscuro suave detrás de la frase
    rng = np.random.default_rng(7)
    x += rng.normal(0, 0.010, x.shape[:2])[..., None]
    return Image.fromarray(np.clip(x * 255, 0, 255).astype(np.uint8))


def lum_rel(rgb):
    c = rgb / 255.0
    c = np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)
    return 0.2126 * c[..., 0] + 0.7152 * c[..., 1] + 0.0722 * c[..., 2]


def frase(img, lineas, ancho, y0, ultimo_celeste=True):
    s = 200
    while max(ImageFont.truetype(ANTON, s).getlength(l) for l in lineas) > PW * ancho: s -= 2
    f = ImageFont.truetype(ANTON, s)
    lh = int(s * 1.08)
    capa = Image.new("L", (PW, PH), 0); dc = ImageDraw.Draw(capa)
    caps = []
    for i, l in enumerate(lineas):
        c1 = Image.new("L", (PW, PH), 0)
        ImageDraw.Draw(c1).text(((PW - f.getlength(l)) / 2, y0 + i * lh), l, font=f, fill=255)
        caps.append(c1)
        dc.text(((PW - f.getlength(l)) / 2, y0 + i * lh), l, font=f, fill=255)
    sombra = capa.filter(ImageFilter.GaussianBlur(14)).point(lambda v: int(v * 0.85))
    som2 = Image.new("L", (PW, PH), 0); som2.paste(capa, (0, 6)); som2 = som2.filter(ImageFilter.GaussianBlur(3)).point(lambda v: int(v * 0.6))
    base = img.convert("RGBA")
    for sm in (sombra, som2):
        sh = Image.new("RGBA", (PW, PH), (0, 0, 0, 0)); sh.putalpha(sm); base = Image.alpha_composite(base, sh)
    # contraste del último renglón contra el fondo real (con degradé y sombra), letra por letra, con el color que sale de
    # verdad (el degradé celeste baja hasta CEL·0,9): fondo = imagen sin texto alrededor de cada píxel de la letra
    fondo = np.asarray(base.convert("RGB").filter(ImageFilter.GaussianBlur(10))).astype(np.float32)
    import cv2
    xs = [(PW - f.getlength(l)) / 2 for l in lineas]
    blanco = ((255, 255, 255), (222, 226, 230))
    cols = [blanco] * (len(lineas) - 1) + [(CEL, tuple(np.array(CEL) * 0.9))]
    rel, masks = relleno((PW, PH), f, lineas, xs, y0, lh, cols)
    nlet, etiq = cv2.connectedComponents(masks[-1].astype(np.uint8))
    por_letra = []
    for k in range(1, nlet):
        sel = etiq == k
        if sel.sum() < 80:      # el punto final y restos chicos cuentan con la letra vecina
            continue
        lt, lf = lum_rel(rel[sel]).mean(), lum_rel(fondo[sel]).mean()
        por_letra.append(float((max(lt, lf) + 0.05) / (min(lt, lf) + 0.05)))
    contraste = dict(letras=len(por_letra), min_letra=round(min(por_letra), 2), mediana=round(float(np.median(por_letra)), 2))
    celeste = ultimo_celeste and contraste["min_letra"] >= 3.0
    if not celeste:
        rel, masks = relleno((PW, PH), f, lineas, xs, y0, lh, [blanco] * len(lineas))
    txt = Image.fromarray(rel.astype(np.uint8)).convert("RGBA"); txt.putalpha(capa)
    base = Image.alpha_composite(base, txt)
    ctrl = control(base.convert("RGB"), masks, capa, {len(lineas) - 1} if celeste else set())
    return base, capa.getbbox(), contraste, celeste, ctrl


def firma(base, texto, y):
    f = ImageFont.truetype(INTER, 30)
    capa = Image.new("RGBA", (PW, PH), (0, 0, 0, 0)); d = ImageDraw.Draw(capa)
    x = (PW - f.getlength(texto)) / 2
    d.text((x, y + 2), texto, font=f, fill=(0, 0, 0, 160))
    capa = capa.filter(ImageFilter.GaussianBlur(4)); base = Image.alpha_composite(base, capa)
    ImageDraw.Draw(base).text((x, y), texto, font=f, fill=(235, 238, 242, 255))
    return base, y + 46


def logo(base, y, alto_rel=0.12):
    lg = Image.open(os.path.join(RAIZ, "LOGO/ROCCE_logo_sin_fondo.png")).convert("RGBA")
    lg = lg.crop(lg.getbbox())
    h = int(PW * alto_rel); w = int(lg.width * h / lg.height)
    lg = lg.resize((w, h), Image.LANCZOS)
    borde = lg.split()[3].filter(ImageFilter.MaxFilter(5))
    b = Image.new("RGBA", lg.size, (255, 255, 255, 0)); b.putalpha(borde)
    x = (PW - w) // 2
    base.alpha_composite(b, (x, y)); base.alpha_composite(lg, (x, y))
    return base, (x, y, x + w, y + h)


PINES = [
    # n, slug, base(), líneas, ancho de renglón, y de la frase, oscurecer, firma
    (22, "presion", lambda: recorte(foto_srgb(os.path.join(RAIZ, "PRODUCTO/blanca_espalda_roca_ola.jpg")), 84, 0, 1344),
     ["LA PRESIÓN", "ES UN", "PRIVILEGIO."], 0.50, 100, 0.62, "— BILLIE JEAN KING"),
    (23, "primer_set", lambda: recorte(cuadro(os.path.join(RAIZ, "ORIGINALES/IMG_7887.mov"), 3.5), 0, 0, 2160),
     ["EL PRIMER SET", "NO DEFINE", "EL PARTIDO."], 0.60, 90, 0.60, None),
    (24, "cerca", lambda: recorte(cuadro(os.path.join(RAIZ, "ORIGINALES/IMG_4631.mov"), 3.75, hlg=True), 0, 300, 1080),
     ["SI TE QUEDASTE CERCA,", "YA CONOCÉS", "EL CAMINO."], 0.80, 100, float(os.environ.get("G24", 0.62)), None),
]

srgb = ImageCms.ImageCmsProfile(SRGB).tobytes()
info = {}
solo = set(int(x) for x in os.environ.get("SOLO", "").split(",") if x)
for n, slug, fbase, lineas, ancho, y0, g, autor in PINES:
    if solo and n not in solo:
        continue
    im = grado(fbase(), g)
    base, bb, contraste, celeste, ctrl = frase(im, lineas, ancho, y0)
    yl = bb[3] + 30
    if autor:
        base, yl = firma(base, autor, yl)
    base, caja_logo = logo(base, yl)
    p = os.path.join(OUT, f"ROCCE_LIFE_PIN_{n}_{slug}_J30_{V}.png")
    base.convert("RGB").save(p, optimize=True, icc_profile=srgb)
    info[n] = dict(archivo=os.path.basename(p), frase_bbox=bb, logo=caja_logo, contraste_celeste=contraste,
                   ultimo_renglon="celeste" if celeste else "blanco (no llega a 3:1)", control_relleno=ctrl)
    print(n, info[n])
json.dump(info, open(os.path.join(OUT, f"pines_J30_{V}.json"), "w"), indent=1, ensure_ascii=False)
