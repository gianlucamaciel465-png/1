# Pines de Pinterest P19–P21 (29/11/2026; mismo sistema que P16–P18 del 28/11), rama aprobada por Gianluca el 25/11 (pines v06/v07): foto de otra persona, sola,
# frase en mayúsculas condensadas (Anton) en el tercio superior, el primer renglón abre la tensión y el último (celeste) la
# resuelve; logo original sin fondo, chico, justo debajo de la frase, con borde blanco fino sobre fondo oscuro.
# Sin Black Friday en la imagen (el pin circula meses). Fotos: cuadros de videos de Mixkit (licencia libre de Mixkit: uso
# comercial, sin atribución), en TRABAJO/pines/mixkit/ (fuera de git). Uso: python3 scripts/pines/pines_29.py SALIDA_DIR
# P19 lleva la firma del autor de la frase (Osvaldo Zubeldía; la frase es la bandera de Estudiantes en la final del 28/11).
import os, sys, io, subprocess
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageCms
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from relleno import relleno, control
import json
CONTROL = []

RAIZ = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
OUT = sys.argv[1]; os.makedirs(OUT, exist_ok=True)
PW, PH = 1000, 1500
ANTON = os.path.join(RAIZ, "scripts/fuentes/Anton-Regular.ttf")
CEL = (170, 208, 240)
MX = os.path.join(RAIZ, "TRABAJO/pines/mixkit")
V = os.environ.get("V", "v02")   # v02 (Roma): P20 y P21 con ≥40 px entre el logo y el pelo; P20 con la pelota girando (marca ilegible)
ANCHO = {19: 0.74, 20: 0.74, 21: 0.72}
FIRMA = {19: "— OSVALDO ZUBELDÍA"}
INTER = "/usr/share/fonts/opentype/inter/Inter-SemiBold.otf"
BAJAR = {19: 0.58, 20: 0.50, 21: 0.47}   # la toma ocupa abajo esa fracción del alto, a todo el ancho (ventana más ancha)
LOGO_ABAJO = set()   # baja la toma para que la cabeza quede debajo de la frase

PINES = [
    # (n, slug, video, t, centro x (0–1), líneas, oscurecer arriba)
    (19, "rosas", "2278", 0.02, 0.60, ["A LA GLORIA", "NO SE LLEGA", "POR UN CAMINO", "DE ROSAS."], 0.50),
    (20, "llegar", "44458", 0.40, 0.42, ["PARA PERDER", "UNA FINAL,", "PRIMERO HAY QUE", "LLEGAR."], 0.50),
    (21, "martes", "40264", 0.40, 0.45, ["NADIE APLAUDE", "EL ROUND", "DEL MARTES.", "LO PELEÁS IGUAL."], 0.50),
]


def cuadro(vid, frac, cx):
    src = os.path.join(MX, vid + ".mp4")
    d = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", src],
                             capture_output=True, text=True).stdout)
    raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{d * frac:.3f}", "-i", src, "-frames:v", "1", "-f", "rawvideo",
                          "-pix_fmt", "rgb24", "-"], capture_output=True).stdout
    w, h = map(int, subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
                                    "stream=width,height", "-of", "csv=p=0", src],
                                   capture_output=True, text=True).stdout.strip().split(","))
    a = np.frombuffer(raw, np.uint8).reshape(h, w, 3)
    if w > h:  # horizontal: ventana 2:3 a lo alto, centrada en cx
        cw = h * 2 // 3; x0 = int(min(w - cw, max(0, cx * w - cw / 2)))
        return Image.fromarray(a[:, x0:x0 + cw]).resize((PW, PH), Image.LANCZOS)
    # vertical: ventana 2:3 a lo ancho; cx se usa como posición vertical (0 = arriba, 1 = abajo)
    ch = w * 3 // 2; y0 = int((h - ch) * cx)
    return Image.fromarray(a[y0:y0 + ch, :]).resize((PW, PH), Image.LANCZOS)


def cuadro_bajo(vid, frac, cx, k):
    """Ventana más ancha de la toma horizontal: a todo el ancho del pin ocupa k del alto, apoyada abajo. Arriba, las primeras
    filas de la misma ventana estiradas y desenfocadas, con fundido; ahí va la frase."""
    src = os.path.join(MX, vid + ".mp4")
    d = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", src],
                             capture_output=True, text=True).stdout)
    w, h = map(int, subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
                                    "stream=width,height", "-of", "csv=p=0", src], capture_output=True, text=True).stdout.strip().split(","))
    raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{d * frac:.3f}", "-i", src, "-frames:v", "1", "-f", "rawvideo",
                          "-pix_fmt", "rgb24", "-"], capture_output=True).stdout
    a = np.frombuffer(raw, np.uint8).reshape(h, w, 3)
    cw = min(w, int(round(h * PW / (PH * k)))); x0 = int(min(w - cw, max(0, cx * w - cw / 2)))
    hh = int(round(PH * k))
    abajo = Image.fromarray(a[:, x0:x0 + cw]).resize((PW, hh), Image.LANCZOS)
    arriba = abajo.crop((0, 0, PW, max(8, hh // 12))).resize((PW, PH - hh + 120), Image.BICUBIC).filter(ImageFilter.GaussianBlur(24))
    base = Image.new("RGB", (PW, PH)); base.paste(arriba, (0, 0))
    m = Image.linear_gradient("L").resize((PW, 120)); mm = Image.new("L", (PW, hh), 255); mm.paste(m, (0, 0))
    base.paste(abajo, (0, PH - hh), mm)
    return base


def bajar(im, k):
    """Achica la toma al k y la apoya abajo; arriba, las primeras filas de cielo estiradas y desenfocadas (sin persona)."""
    w, h = int(PW * k), int(PH * k)
    chico = im.resize((w, h), Image.LANCZOS)
    fondo = im.crop((0, 0, PW, int(PH * 0.10))).resize((PW, PH), Image.BICUBIC).filter(ImageFilter.GaussianBlur(18))
    lado = im.resize((PW, PH)).filter(ImageFilter.GaussianBlur(30))
    base = Image.composite(fondo, lado, Image.linear_gradient("L").resize((PW, PH)).point(lambda v: 255 - v))
    m = Image.new("L", (w, h), 255)
    m = m.filter(ImageFilter.GaussianBlur(0))
    borde = Image.new("L", (w, h), 0); ImageDraw.Draw(borde).rectangle((40, 60, w - 41, h), fill=255)
    borde = borde.filter(ImageFilter.GaussianBlur(28))
    base.paste(chico, ((PW - w) // 2, PH - h), borde)
    return base


def grado(im, g_arr):
    x = np.asarray(im).astype(np.float32) / 255
    lum = (0.2126 * x[..., 0] + 0.7152 * x[..., 1] + 0.0722 * x[..., 2])[..., None]
    x = lum + (x - lum) * 0.82                                     # menos saturación
    x = 0.02 + 0.96 * np.power(np.clip(x, 0, 1), 1.12)             # más contraste, negros apenas levantados
    yy = np.arange(PH, dtype=np.float32)[:, None, None]
    m = 1 - g_arr * np.clip(1 - yy / (PH * 0.55), 0, 1) ** 1.4     # oscurece el tercio superior (texto)
    x *= m
    rng = np.random.default_rng(7)
    x += rng.normal(0, 0.012, x.shape[:2])[..., None]              # grano
    return Image.fromarray(np.clip(x * 255, 0, 255).astype(np.uint8))


def frase(img, lineas, ancho=0.82):
    """Anton centrado; renglón más ancho ≈ 82 % del ancho; degradé blanco→gris claro, sombra marcada; último renglón celeste."""
    s = 200
    while max(ImageFont.truetype(ANTON, s).getlength(l) for l in lineas) > PW * ancho: s -= 2
    f = ImageFont.truetype(ANTON, s)
    lh = int(s * 1.08)
    y0 = int(PH * (0.075 if ancho >= 0.8 else 0.06))
    capa = Image.new("L", (PW, PH), 0); dc = ImageDraw.Draw(capa)
    for i, l in enumerate(lineas):
        dc.text(((PW - f.getlength(l)) / 2, y0 + i * lh), l, font=f, fill=255)
    sombra = capa.filter(ImageFilter.GaussianBlur(14)).point(lambda v: int(v * 0.85))
    som2 = Image.new("L", (PW, PH), 0); som2.paste(capa, (0, 6)); som2 = som2.filter(ImageFilter.GaussianBlur(3)).point(lambda v: int(v * 0.6))
    base = img.convert("RGBA")
    for sm in (sombra, som2):
        sh = Image.new("RGBA", (PW, PH), (0, 0, 0, 0)); sh.putalpha(sm); base = Image.alpha_composite(base, sh)
    # relleno: degradé vertical por renglón (blanco → gris muy claro); el último en celeste
    # (29/11, doc 10 de Roma) cada renglón sobre su propia máscara: ver relleno.py
    cols = [(CEL, tuple(np.array(CEL) * 0.9)) if i == len(lineas) - 1 else ((255, 255, 255), (222, 226, 230))
            for i in range(len(lineas))]
    rel, masks = relleno((PW, PH), f, lineas, [(PW - f.getlength(l)) / 2 for l in lineas], y0, lh, cols)
    txt = Image.fromarray(rel.astype(np.uint8)).convert("RGBA"); txt.putalpha(capa)
    base = Image.alpha_composite(base, txt)
    CONTROL.append(dict(lineas=lineas, renglones=control(base.convert("RGB"), masks, capa, {len(lineas) - 1})))
    bbox = capa.getbbox()
    return base, bbox


def logo(base, y, alto_rel=0.12):
    lg = Image.open(os.path.join(RAIZ, "LOGO/ROCCE_logo_sin_fondo.png")).convert("RGBA")
    lg = lg.crop(lg.getbbox())
    h = int(PW * alto_rel); w = int(lg.width * h / lg.height)
    lg = lg.resize((w, h), Image.LANCZOS)
    a = lg.split()[3]
    borde = a.filter(ImageFilter.MaxFilter(5))                       # borde blanco fino (fondo oscuro)
    b = Image.new("RGBA", lg.size, (255, 255, 255, 0)); b.putalpha(borde)
    x = (PW - w) // 2
    base.alpha_composite(b, (x, y)); base.alpha_composite(lg, (x, y))
    return base


srgb = ImageCms.ImageCmsProfile(ImageCms.createProfile("sRGB")).tobytes()
for n, slug, vid, frac, cx, lineas, g in PINES:
    im = cuadro_bajo(vid, frac, cx, BAJAR[n]) if n in BAJAR else cuadro(vid, frac, cx)
    im = grado(im, g)
    base, bb = frase(im, lineas, ANCHO.get(n, 0.82))
    yl = bb[3] + 34
    if n in FIRMA:
        f = ImageFont.truetype(INTER, 30); t = FIRMA[n]
        capa = Image.new("RGBA", (PW, PH), (0, 0, 0, 0)); d = ImageDraw.Draw(capa)
        x = (PW - f.getlength(t)) / 2
        d.text((x, yl - 8), t, font=f, fill=(0, 0, 0, 150))
        capa = capa.filter(ImageFilter.GaussianBlur(4)); base = Image.alpha_composite(base, capa)
        ImageDraw.Draw(base).text((x, yl - 10), t, font=f, fill=(235, 238, 242, 255))
        yl += 56
    base = logo(base, PH - 240 if n in LOGO_ABAJO else yl)
    p = os.path.join(OUT, f"ROCCE_LIFE_PIN_{n}_{slug}_{V}.png")
    base.convert("RGB").save(p, optimize=True, icc_profile=srgb)
    print(p, bb, 'logo_y', yl)
json.dump(CONTROL, open(os.path.join(OUT, f"control_relleno_{V}.json"), "w"), indent=1, ensure_ascii=False)
print("control relleno:", [(c["lineas"][-1], [(r["negros"], r["color_ajeno"]) for r in c["renglones"]]) for c in CONTROL])
