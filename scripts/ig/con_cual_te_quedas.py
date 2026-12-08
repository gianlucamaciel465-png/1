# Carrusel de imágenes «¿Con cuál te quedás?» (07/12/2026) para el feed de @rocce.ar: 4:5, 8 láminas PNG, sin precio ni oferta.
# Pedido de Gianluca (07/12 15:05 UTC): «un carrusel de imágenes», como sus carruseles reales (fotos con un texto corto).
# Fotos reales de PRODUCTO/ (Display P3 → sRGB), sin retoque más que el recorte a 4:5. Portada con la pregunta, seis fotos
# numeradas y cierre con el pedido de comentario: la pregunta queda abierta hasta la última lámina.
# Uso: V=v02 python3 scripts/ig/con_cual_te_quedas.py SALIDA_DIR
import sys, os, io
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageCms, ImageOps
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "fomo"))
from comun import fuente, RAIZ

OUT = sys.argv[1]
os.makedirs(OUT, exist_ok=True)
PW, PH = 1080, 1350
NOCHE = (16, 28, 48)
CEL = (170, 208, 240)
P = os.path.join(RAIZ, "PRODUCTO")
LOGO = os.path.join(RAIZ, "LOGO/rocce_logo.png")
V = os.environ.get("V", "v01")

# (archivo, centro vertical del recorte 0–1): las fotos son 3:4 o más altas; el recorte a 4:5 saca ≤ 8 % de alto salvo aviso
FOTOS = [
    ("blanca_espalda_roca_ola.jpg", 0.55),
    ("detras_escena_negra_puesta_fotografia_blanca_rocas.jpg", 0.5),
    ("blanca_puesta_espalda_balcon_playa.jpg", 0.55),
    ("negra_frente_detalle_estampado.jpg", 0.5),
    ("blanca_espalda_rocas_espuma.jpg", 0.5),
    ("video:7793:3.2", 0.36),                                        # v02 (Roma doc 12): la negra puesta de protagonista, cuadro 4K
    #   de 7793 en 3,2 s (el más nítido de la ventana 3,15–4,4 en la zona de la gráfica). La foto detras_escena_blanca_rocas_mar
    #   cortaba la cursiva de la negra en el borde derecho; negra_espalda_arena es un recorte pegado sobre arena (se ve el halo)
]
PORTADA = ("blanca_negra_espalda_playa_2.jpg", 0.5)


def srgb(p):
    im = Image.open(p)
    icc = im.info.get("icc_profile")
    im = ImageOps.exif_transpose(im)
    if icc:
        im = ImageCms.profileToProfile(im, ImageCms.ImageCmsProfile(io.BytesIO(icc)), ImageCms.createProfile("sRGB"),
                                       outputMode="RGB")
    return im.convert("RGB")


def cuadro_video(n, s):
    """cuadro de una toma propia de ORIGINALES (4K vertical SDR BT.709, rotación aplicada por ffmpeg)."""
    import subprocess
    raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{s}", "-i", os.path.join(RAIZ, "ORIGINALES", f"IMG_{n}.mov"),
                          "-frames:v", "1", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True).stdout
    return Image.frombuffer("RGB", (2160, 3840), raw).copy()


def recorte(nombre, cy):
    if nombre.startswith("video:"):
        _, n, s = nombre.split(":")
        im = cuadro_video(n, float(s))
    else:
        im = srgb(os.path.join(P, nombre))
    w, h = im.size
    if w / h > PW / PH:                                   # más ancha que 4:5: recorte lateral centrado
        cw = int(h * PW / PH); x0 = (w - cw) // 2
        im = im.crop((x0, 0, x0 + cw, h))
    else:
        ch = int(w * PH / PW); y0 = int(max(0, min(h - ch, cy * h - ch / 2)))
        im = im.crop((0, y0, w, y0 + ch))
    return im.resize((PW, PH), Image.LANCZOS)


def degrade(im, y0, y1, g, arriba=True):
    a = np.asarray(im, np.float32)
    yy = np.arange(PH, dtype=np.float32)[:, None, None]
    t = np.clip((y1 - yy) / (y1 - y0), 0, 1) if arriba else np.clip((yy - y0) / (y1 - y0), 0, 1)
    a = a * (1 - g * t * t * (3 - 2 * t))
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))


def texto(im, x, y, s, fk, size, color=(255, 255, 255), al="c", sombra=0.75, radio=14, esp=0):
    f = fuente(fk, size)
    tw = sum(f.getlength(ch) for ch in s) + esp * (len(s) - 1)
    x0 = x - tw / 2 if al == "c" else x
    cap = Image.new("RGBA", im.size, (0, 0, 0, 0)); sh = Image.new("RGBA", im.size, (0, 0, 0, 0))
    d, ds = ImageDraw.Draw(cap), ImageDraw.Draw(sh)
    xx = x0
    for ch in s:
        ds.text((xx, y + 3), ch, font=f, fill=(0, 0, 0, int(255 * sombra)))
        d.text((xx, y), ch, font=f, fill=color + (255,))
        xx += f.getlength(ch) + esp
    base = im.convert("RGBA")
    if sombra: base = Image.alpha_composite(base, sh.filter(ImageFilter.GaussianBlur(radio)))
    return Image.alpha_composite(base, cap).convert("RGB"), (x0, x0 + tw)


def ficha_logo(lado):
    lg = Image.open(LOGO).convert("RGB").resize((lado, lado), Image.LANCZOS)
    m = Image.new("L", (lado, lado), 0)
    ImageDraw.Draw(m).rounded_rectangle([0, 0, lado - 1, lado - 1], radius=int(lado * 0.12), fill=255)
    return lg, m


def guardar(im, n):
    p = os.path.join(OUT, f"ROCCE_CON_CUAL_TE_QUEDAS_{n:02d}_{V}.png")
    im.save(p, optimize=True, icc_profile=ImageCms.ImageCmsProfile(ImageCms.createProfile("sRGB")).tobytes())
    return p


laminas = []
# 01 · portada: las dos en la arena; pregunta arriba sobre un degradé suave (la arena es clara)
im = degrade(recorte(*PORTADA), 0, 470, 0.55)
im, _ = texto(im, PW / 2, 120, "¿Con cuál te quedás?", "disp_xb", 92, sombra=0.8)
im, _ = texto(im, PW / 2, 248, "Seis fotos. Deslizá.", "disp_b", 44, color=CEL, sombra=0.8)
laminas.append(guardar(im, 1))
# 02–07 · seis fotos numeradas (número chico arriba a la izquierda, como un índice de álbum)
for i, (nombre, cy) in enumerate(FOTOS, 1):
    im = degrade(recorte(nombre, cy), 0, 260, 0.28)
    im, _ = texto(im, 64, 52, f"{i}", "disp_xb", 96, al="l", sombra=0.8)
    laminas.append(guardar(im, i + 1))
# 08 · cierre: azul noche, ficha del logo, pedido de comentario y la colección en mayúsculas chicas espaciadas
im = Image.new("RGB", (PW, PH), NOCHE)
lg, m = ficha_logo(190); im.paste(lg, ((PW - 190) // 2, 360), m)
im, _ = texto(im, PW / 2, 640, "Comentá el número.", "disp_xb", 86, sombra=0)
im, _ = texto(im, PW / 2, 760, "1 · 2 · 3 · 4 · 5 · 6", "disp_b", 48, color=CEL, sombra=0)
im, _ = texto(im, PW / 2, 1010, "FOUNDERS PRIVÉE", "inter_sb", 32, color=(225, 232, 242), sombra=0, esp=10)
laminas.append(guardar(im, 8))
# vista conjunta para revisar
th = 360; tw = int(th * PW / PH)
hoja = Image.new("RGB", (tw * len(laminas), th), (30, 30, 30))
for k, p in enumerate(laminas):
    hoja.paste(Image.open(p).convert("RGB").resize((tw, th), Image.LANCZOS), (k * tw, 0))
hoja.save(os.path.join(OUT, f"VISTA_CON_CUAL_TE_QUEDAS_{V}.jpg"), quality=88)
print("\n".join(laminas))
