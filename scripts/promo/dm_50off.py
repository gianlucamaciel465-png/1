# Placa «+50% OFF · escribime al DM» (Gianluca, 11/12/2026 23:39 UTC). Historia 1080×1920 y posteo 1080×1350.
# Foto real: PRODUCTO/blanca_espalda_rocas_espuma.jpg (P3 → sRGB), entera de ancho: la manga izquierda toca el borde,
# así que no se recorta a lo ancho. Sistema de sus pines (memoria rocce-estilo-pines-gianlucca): Anton en mayúsculas
# con degradé y sombra, un renglón en celeste, logo original sin fondo con borde blanco, chico, debajo de la frase.
# Uso: python3 scripts/promo/dm_50off.py SALIDA_DIR [V]
import os, sys, io, json
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageCms

RAIZ = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
OUT = sys.argv[1]; os.makedirs(OUT, exist_ok=True)
V = sys.argv[2] if len(sys.argv) > 2 else "v01"
ANTON = os.path.join(RAIZ, "scripts/fuentes/Anton-Regular.ttf")
INTER = "/usr/share/fonts/opentype/inter/Inter-SemiBold.otf"
CEL = (170, 208, 240)
FOTO = os.path.join(RAIZ, "PRODUCTO/blanca_espalda_rocas_espuma.jpg")
SRGB = ImageCms.createProfile("sRGB")

L_BIG, L_CTA, L_SUB = "+50% OFF", "ESCRIBIME AL DM", "Y TE PASO UN DESCUENTO ÚNICO"


def foto_srgb(p):
    im = Image.open(p); icc = im.info.get("icc_profile")
    if icc:
        im = ImageCms.profileToProfile(im, ImageCms.ImageCmsProfile(io.BytesIO(icc)), SRGB, outputMode="RGB")
    return im.convert("RGB")


def oscurecer(im, arriba, h_arriba, abajo=0.0, h_abajo=1):
    """Degradé oscuro suave detrás de los textos (arriba y, si hace falta, abajo)."""
    x = np.asarray(im).astype(np.float32)
    H = x.shape[0]; yy = np.arange(H, dtype=np.float32)[:, None, None]
    k = 1 - arriba * np.clip(1 - yy / h_arriba, 0, 1) ** 1.4
    k *= 1 - abajo * np.clip((yy - (H - h_abajo)) / h_abajo, 0, 1) ** 1.4
    return Image.fromarray(np.clip(x * k, 0, 255).astype(np.uint8))


CONTRASTE = {}


def lum_rel(rgb):
    c = np.asarray(rgb, np.float32) / 255.0
    c = np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)
    return 0.2126 * c[..., 0] + 0.7152 * c[..., 1] + 0.0722 * c[..., 2]


def texto(base, linea, fuente, y, color_arriba, color_abajo, sombra=1.0, track=0):
    """Un renglón centrado con relleno en degradé vertical y doble sombra (difusa + en relieve)."""
    W, H = base.size
    ancho = fuente.getlength(linea) + track * (len(linea) - 1)
    x0 = (W - ancho) / 2
    capa = Image.new("L", (W, H), 0); d = ImageDraw.Draw(capa)
    if track:
        x = x0
        for ch in linea:
            d.text((x, y), ch, font=fuente, fill=255); x += fuente.getlength(ch) + track
    else:
        d.text((x0, y), linea, font=fuente, fill=255)
    bb = capa.getbbox()
    # contraste (WCAG) del color medio de la letra contra el fondo real dentro de la caja, sin contar la sombra
    # (la sombra lo sube: es una cota baja)
    fz = np.asarray(base.convert("RGB")).astype(np.float32)[bb[1]:bb[3], bb[0]:bb[2]]
    mk = np.asarray(capa)[bb[1]:bb[3], bb[0]:bb[2]] == 0
    lt = lum_rel(np.array([(np.array(color_arriba) + np.array(color_abajo)) / 2]))[0]
    lf = float(np.median(lum_rel(fz[mk])))
    CONTRASTE[linea] = round(float((max(lt, lf) + 0.05) / (min(lt, lf) + 0.05)), 2)
    for blur, dy, a in ((16, 0, 0.80), (3, 6, 0.60)):
        m = Image.new("L", (W, H), 0); m.paste(capa, (0, dy))
        m = m.filter(ImageFilter.GaussianBlur(blur)).point(lambda v: int(v * a * sombra))
        sh = Image.new("RGBA", (W, H), (0, 0, 0, 0)); sh.putalpha(m); base = Image.alpha_composite(base, sh)
    g = np.zeros((H, W, 3), np.float32)
    t = np.clip((np.arange(H) - bb[1]) / max(bb[3] - bb[1], 1), 0, 1)[:, None, None]
    g[:] = np.array(color_arriba) * (1 - t) + np.array(color_abajo) * t
    rel = Image.fromarray(g.astype(np.uint8)).convert("RGBA"); rel.putalpha(capa)
    return Image.alpha_composite(base, rel), bb


def ajustar(linea, ancho_max, fuente_path, s=400):
    while ImageFont.truetype(fuente_path, s).getlength(linea) > ancho_max: s -= 2
    return ImageFont.truetype(fuente_path, s)


def logo(base, cx, y, alto):
    lg = Image.open(os.path.join(RAIZ, "LOGO/ROCCE_logo_sin_fondo.png")).convert("RGBA")
    lg = lg.crop(lg.getbbox()); w = int(lg.width * alto / lg.height)
    lg = lg.resize((w, alto), Image.LANCZOS)
    borde = lg.split()[3].filter(ImageFilter.MaxFilter(5))
    b = Image.new("RGBA", lg.size, (255, 255, 255, 0)); b.putalpha(borde)
    x = int(cx - w / 2)
    base.alpha_composite(b, (x, y)); base.alpha_composite(lg, (x, y))
    return base, (x, y, x + w, y + alto)


def bloque(base, y0, ancho_big, ancho_cta, s_sub, gap1, gap2, con_logo, alto_logo=96, gap_logo=26):
    W = base.size[0]; cajas = {}
    f_big = ajustar(L_BIG, W * ancho_big, ANTON)
    f_cta = ajustar(L_CTA, W * ancho_cta, ANTON)
    f_sub = ImageFont.truetype(INTER, s_sub)
    asc = f_big.getbbox(L_BIG)[1]                       # Anton deja aire arriba: alinear por la caja real
    base, bb = texto(base, L_BIG, f_big, y0 - asc, (255, 255, 255), (214, 220, 228)); cajas["big"] = bb
    y = bb[3] + gap1 - f_cta.getbbox(L_CTA)[1]
    base, bb = texto(base, L_CTA, f_cta, y, CEL, tuple(int(c * 0.9) for c in CEL)); cajas["cta"] = bb
    y = bb[3] + gap2 - f_sub.getbbox(L_SUB)[1]
    base, bb = texto(base, L_SUB, f_sub, y, (245, 247, 250), (235, 238, 242), sombra=0.9, track=3); cajas["sub"] = bb
    if con_logo:
        base, bb = logo(base, W / 2, bb[3] + gap_logo, alto_logo); cajas["logo"] = bb
    return base, cajas, dict(big=f_big.size, cta=f_cta.size, sub=s_sub)


foto = foto_srgb(FOTO)                                       # 1932×2576
ESC = 1080 / foto.width
nitida = foto.resize((1080, round(foto.height * ESC)), Image.LANCZOS)   # 1080×1440
info = {}

# ── historia 1080×1920: fondo = la misma foto ampliada y desenfocada; la foto nítida entera de ancho, más abajo,
#    con el borde de arriba fundido (un borde recto parece una foto pegada)
H = 1920; Y_FOTO = int(os.environ.get("Y_FOTO", 400))
fondo = foto.resize((round(foto.width * H / foto.height), H), Image.LANCZOS)
fondo = fondo.crop(((fondo.width - 1080) // 2, 0, (fondo.width - 1080) // 2 + 1080, H)).filter(ImageFilter.GaussianBlur(28))
fondo = Image.fromarray((np.asarray(fondo).astype(np.float32) * 0.62).astype(np.uint8))
mask = np.ones((nitida.height, 1080), np.float32)
FUND = 300
mask[:FUND] = (np.linspace(0, 1, FUND) ** 1.2)[:, None]
FUND_AB = 120                                                # abajo la foto termina en 1840: también se funde
mask[-FUND_AB:] = np.minimum(mask[-FUND_AB:], np.linspace(1, 0, FUND_AB)[:, None])
lienzo = fondo.copy(); lienzo.paste(nitida, (0, Y_FOTO), Image.fromarray((mask * 255).astype(np.uint8)))
lienzo = oscurecer(lienzo, 0.62, 980)
base = lienzo.convert("RGBA")
base, cajas, tam = bloque(base, 262, 0.86, 0.70, 40, 28, 30, False)   # v04: sin logo (Roma: a 360 px parecía un cursor; la remera ya dice ROCCÉ)
st = os.path.join(OUT, f"ROCCE_DM_50OFF_HISTORIA_{V}.png")
base.convert("RGB").save(st, icc_profile=ImageCms.ImageCmsProfile(SRGB).tobytes())
info["historia"] = dict(archivo=os.path.basename(st), cajas=cajas, tam=tam, y_foto=Y_FOTO,
                       remera_y=(447 + Y_FOTO, 1250 + Y_FOTO), contraste=dict(CONTRASTE)); CONTRASTE.clear()

# ── posteo 1080×1350: la foto nítida a sangre (recorte vertical de 1440 a 1350), textos arriba y abajo con degradé
Y0 = int(os.environ.get("Y_POST", 60))
post = nitida.crop((0, Y0, 1080, Y0 + 1350))
post = oscurecer(post, 0.66, 560, abajo=0.55, h_abajo=300)
base = post.convert("RGBA"); cajas = {}
f_big = ajustar(L_BIG, 1080 * 0.66, ANTON); f_cta = ajustar(L_CTA, 1080 * 0.56, ANTON)
base, bb = texto(base, L_BIG, f_big, 46 - f_big.getbbox(L_BIG)[1], (255, 255, 255), (214, 220, 228)); cajas["big"] = bb
base, bb = texto(base, L_CTA, f_cta, bb[3] + 22 - f_cta.getbbox(L_CTA)[1], CEL, tuple(int(c * 0.9) for c in CEL)); cajas["cta"] = bb
f_sub = ImageFont.truetype(INTER, 36)
base, bb = texto(base, L_SUB, f_sub, 1350 - 70 - f_sub.getbbox(L_SUB)[3], (245, 247, 250), (235, 238, 242), sombra=0.9, track=3)
cajas["sub"] = bb
pp = os.path.join(OUT, f"ROCCE_DM_50OFF_POSTEO_{V}.png")
base.convert("RGB").save(pp, icc_profile=ImageCms.ImageCmsProfile(SRGB).tobytes())
info["posteo"] = dict(archivo=os.path.basename(pp), cajas=cajas, y_recorte=Y0, remera_y=(447 - Y0, 1250 - Y0),
                     contraste=dict(CONTRASTE))
json.dump(info, open(os.path.join(OUT, f"control_{V}.json"), "w"), ensure_ascii=False, indent=1)
print(json.dumps(info, ensure_ascii=False))
