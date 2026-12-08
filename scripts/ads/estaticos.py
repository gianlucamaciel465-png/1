# Carruseles y estáticos para Meta Ads de Roccé (08/12/2026). Fotos reales de PRODUCTO/ (Display P3 → sRGB) y un cuadro real
# de IMG_5361 (la placa). Carrusel 1:1 (1080×1080, sirve en todas las ubicaciones), estáticos 4:5 (1080×1350) y 9:16.
# Uso: python3 scripts/ads/estaticos.py CARPETA_SALIDA
import sys, os, io, subprocess
sys.path.insert(0, os.path.dirname(__file__))
from comun_ads import *
from PIL import ImageCms

OUT = sys.argv[1]
os.makedirs(OUT, exist_ok=True)
PR = os.path.join(RAIZ, "PRODUCTO")
SRGB = ImageCms.createProfile("sRGB")


def foto(nombre):
    im = Image.open(os.path.join(PR, nombre))
    icc = im.info.get("icc_profile")
    im = im.convert("RGB")
    if icc:
        im = ImageCms.profileToProfile(im, ImageCms.ImageCmsProfile(io.BytesIO(icc)), SRGB, outputMode="RGB")
    return im


def cuadro_video(n, t):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", str(t), "-i", V(n), "-frames:v", "1", "-vf", TM + ",format=rgb24",
                          "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True).stdout
    return Image.frombytes("RGB", (1080, 1920), raw)


def lienzo_foto(im, w, h, cx=0.5, cy=0.5, zoom=1.0, osc=0.62, y_osc=0.62):
    base = fill_cover(im, w, h, cx, cy, zoom).convert("RGB")
    a = np.asarray(base, np.float32)
    yy = np.arange(h, dtype=np.float32)[:, None, None]
    m = 1 - osc * np.clip(1 - yy / (h * y_osc), 0, 1) ** 1.3
    return Image.fromarray(np.clip(a * m, 0, 255).astype(np.uint8)).convert("RGBA")


def pone(img, capa, y):
    img.alpha_composite(capa, (0, int(y)))


def titulo(t, size=92, color=(255, 255, 255), fk="disp_xb", max_w=940):
    while fuente(fk, size).getlength(t) > max_w: size -= 2
    return texto_linea(t, fk, size, color, sombra=0.85, radio=14)[0]


def bloque_precio(img, y, chico=False):
    s = 0.8 if chico else 1.0
    a, (xa0, xa1, ya, asc) = texto_linea(ANTES, "disp_m", int(62 * s), (235, 235, 235), sombra=0.85)
    ImageDraw.Draw(a).rectangle([xa0 - 8, ya + asc * 0.62 - 3, xa1 + 8, ya + asc * 0.62 + 3], fill=(255, 255, 255, 255))
    pone(img, a, y)
    pone(img, texto_linea(PRECIO, "disp_xb", int(160 * s), (255, 255, 255), sombra=0.9, radio=16)[0], y + int(78 * s))
    pone(img, pastilla(DESC, int(38 * s)), y + int(300 * s))
    return y + int(300 * s) + 70


def guardar(img, nombre):
    p = os.path.join(OUT, nombre)
    img.convert("RGB").save(p, icc_profile=ImageCms.ImageCmsProfile(SRGB).tobytes())
    print(p, img.size)


# ---------- C1 «Lo que no ves en la foto» (1:1, 6 tarjetas: mismo orden que AD2, la placa al final)
S = 1080
c = lienzo_foto(foto("detras_escena_blanca_rocas_mar.jpg"), S, S, cy=0.5, osc=0.55, y_osc=0.55)
pone(c, capa_centro(logo_ficha(110)), 70)
pone(c, titulo("Lo que no ves", 104), 210); pone(c, titulo("en la foto.", 104, CEL), 320)
pone(c, texto_linea("Deslizá →", "inter_sb", 44, (255, 255, 255), sombra=0.9)[0], 450)
guardar(c, "ROCCE_ADS_C1_01_v01.png")

for i, (img_, cx, cy, z, num, lineas, ang, y) in enumerate([
        (foto("blanca_espalda_estudio.jpg"), 0.5, 0.55, 1.0, "1.", ["305 g.", "100 % algodón."], -3, 710),
        (foto("blanca_espalda_rocas_espuma.jpg"), 0.5, 0.55, 1.0, "2.", ["ROCCÉ bordado", "en tela de jean."], 2.5, 730),
        (foto("blanca_puesta_espalda_balcon_playa.jpg"), 0.5, 0.42, 1.0, "3.", ["Corte V: hace ver", "la espalda más ancha", "y marca la cintura."], -2, 10),
        (cuadro_video("5361", 2.7), 0.5, 0.62, 1.0, "4.", ["Viene con la", "placa Founders."], 2, 30)]):
    c = lienzo_foto(img_, S, S, cx, cy, z, osc=0.25, y_osc=0.5)
    pone(c, postit(lineas, num=num, size=60 if num == '3.' else 64, ang=ang, dx=-230 if num == '3.' else 0), y)
    guardar(c, f"ROCCE_ADS_C1_{i + 2:02d}_v01.png")

c = lienzo_foto(foto("blanca_negra_espalda_playa_2.jpg"), S, S, cy=0.30, osc=0.70, y_osc=0.42)
y = bloque_precio(c, 18, chico=True)
pone(c, texto_linea("Envío gratis a todo el país", "inter_sb", 44, (255, 255, 255), sombra=0.9)[0], y - 14)
guardar(c, "ROCCE_ADS_C1_06_v01.png")

# ---------- C2 «¿Blanca o negra?» (1:1, 4 tarjetas)
c = Image.new("RGBA", (S, S))
iz = lienzo_foto(foto("blanca_espalda_estudio.jpg"), S // 2, S, cy=0.5, zoom=1.0, osc=0.35, y_osc=0.45)
de = lienzo_foto(foto("negra_espalda_estudio.jpg"), S // 2, S, cy=0.5, zoom=1.0, osc=0.35, y_osc=0.45)
c.alpha_composite(iz, (0, 0)); c.alpha_composite(de, (S // 2, 0))
ImageDraw.Draw(c).rectangle([S // 2 - 3, 0, S // 2 + 3, S], fill=(255, 255, 255, 255))
pone(c, barra("¿Blanca o negra?", "👀", size=70), 70)
guardar(c, "ROCCE_ADS_C2_01_v01.png")
for i, (nm, et, cx, cy) in enumerate([("blanca_espalda_roca_ola.jpg", "BLANCA", 0.5, 0.62),
                                      ("negra_frente_playa.jpg", "NEGRA", 0.5, 0.58)]):
    c = lienzo_foto(foto(nm), S, S, cx, cy, osc=0.6, y_osc=0.5)
    pone(c, titulo(et, 120), 60)
    a, (xa0, xa1, ya, asc) = texto_linea(ANTES, "disp_m", 46, (235, 235, 235), sombra=0.85)   # tachado, como S1 (Roma)
    ImageDraw.Draw(a).rectangle([xa0 - 6, ya + asc * 0.62 - 2, xa1 + 6, ya + asc * 0.62 + 3], fill=(255, 255, 255, 255))
    pone(c, a, 195)
    pone(c, texto_linea(PRECIO, "disp_xb", 96, (255, 255, 255), sombra=0.9)[0], 250)
    pone(c, pastilla(DESC, 34), 385)
    guardar(c, f"ROCCE_ADS_C2_{i + 2:02d}_v01.png")
c = lienzo_foto(foto("blanca_negra_espalda_playa.jpg"), S, S, cy=0.5, osc=0.0, y_osc=0.65)
a_ = np.asarray(c, np.float32); yy = np.arange(S, dtype=np.float32)[:, None, None]
a_[..., :3] *= 1 - 0.72 * np.clip((yy - 600) / 480, 0, 1) ** 1.2; c = Image.fromarray(a_.astype(np.uint8), "RGBA")
pone(c, titulo("Las dos son", 80), 690); pone(c, titulo("Founders Privée.", 80, CEL), 775)
a, (xa0, xa1, ya, asc) = texto_linea(ANTES, "disp_m", 40, (235, 235, 235), sombra=0.85)
ImageDraw.Draw(a).rectangle([xa0 - 6, ya + asc * 0.62 - 2, xa1 + 6, ya + asc * 0.62 + 3], fill=(255, 255, 255, 255))
a = a.transform(a.size, Image.AFFINE, (1, 0, 150, 0, 1, 0))                     # $65.000 tachado a la izquierda del precio
pone(c, a, 890)
p_ = texto_linea(PRECIO, "disp_xb", 60, (255, 255, 255), sombra=0.9)[0].transform(a.size if False else (W, 75), Image.AFFINE, (1, 0, -95, 0, 1, 0))
pone(c, p_, 880)
pone(c, texto_linea("Envío gratis a todo el país", "inter_sb", 44, (255, 255, 255), sombra=0.9)[0], 965)
guardar(c, "ROCCE_ADS_C2_04_v01.png")

# ---------- estáticos
# S1 4:5 «precio primero» (oferta arriba, como los anuncios argentinos de indumentaria de la Biblioteca de anuncios)
c = lienzo_foto(foto("blanca_espalda_roca_ola.jpg"), 1080, 1350, cy=0.0, osc=0.72, y_osc=0.55)
pone(c, capa_centro(logo_ficha(100)), 40)
pone(c, texto_linea("FOUNDERS PRIVÉE 2026", "inter_sb", 34, CEL, esp=7, sombra=0.9)[0], 155)
y = bloque_precio(c, 205)
pone(c, texto_linea("Envío gratis a todo el país", "inter_sb", 48, (255, 255, 255), sombra=0.9)[0], y)
guardar(c, "ROCCE_ADS_S1_precio_4x5_v01.png")

# S2 4:5 «notas» (tres datos de la ficha en notas adhesivas sobre la blanca en las rocas)
c = lienzo_foto(foto("blanca_espalda_rocas_espuma.jpg"), 1080, 1350, cy=0.6, osc=0.3, y_osc=0.4)
pone(c, postit(["305 g · 100 % algodón"], size=52, ang=-3, dx=-170), 10)
pone(c, postit(["Bordado en tela de jean"], size=52, ang=2.5, dx=170), 150)
pone(c, postit(["Placa Founders incluida"], size=58, ang=-1.5), 1090)
guardar(c, "ROCCE_ADS_S2_notas_4x5_v01.png")

# S3 9:16 historia «precio» (textos entre y 300 y 1250)
c = lienzo_foto(foto("blanca_espalda_roca_ola.jpg"), 1080, 1920, cy=0.5, osc=0.7, y_osc=0.5)
pone(c, capa_centro(logo_ficha(100)), 290)
pone(c, texto_linea("FOUNDERS PRIVÉE 2026", "inter_sb", 34, CEL, esp=7, sombra=0.9)[0], 400)
y = bloque_precio(c, 450, chico=True)
pone(c, texto_linea("Envío gratis a todo el país", "inter_sb", 46, (255, 255, 255), sombra=0.9)[0], y - 10)
pone(c, texto_linea("Elegí la tuya en rocce.shop", "disp_b", 42, CEL, sombra=0.9)[0], y + 55)
guardar(c, "ROCCE_ADS_S3_precio_9x16_v01.png")
