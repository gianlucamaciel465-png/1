# 3 historias de IG para @rocce.ar (29/11/2026), mismo sistema visual que las del 26–28/11 (Instrument Serif + Inter,
# grado «lujo silencioso»). Video real en las tres, 5 s, sin audio:
# H1 encuesta «VIENE LA OLA. SALVÁS UNA.» sobre las dos remeras en la roca mientras la ola llega y rompe (IMG_4631, HLG);
# H2 pregunta «¿A DÓNDE LA LLEVÁS PRIMERO?» sobre la blanca que cae en la arena (IMG_7996). No va el mismo día que B1
#    y siempre después de B2;
# H3 revelación de precio: «HASTA EL LUNES 30/11, ¿CUÁNTO SALE?» → «$48.750» sobre la blanca en la reposera (IMG_5326, HLG)
#    + datos verificados en rocce.shop (29/11 03:06 UTC) + zona de link. Sin hora de cierre ni escasez.
# Uso: python3 scripts/ig/historias_29.py SALIDA_DIR
import sys, os, json
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "fomo"))
from comun import Lector, Codificador, fuente, suave, fill_cover, grano, RAIZ

OUT = sys.argv[1]
for d in ("historias", "guia"):
    os.makedirs(os.path.join(OUT, d), exist_ok=True)
SW, SH = 1080, 1920
BLANCO = (255, 255, 255)
CEL = (170, 208, 240)
NOCHE = (14, 24, 44)
V = os.environ.get("V", "v01")
SOLO = os.environ.get("SOLO", "123")                                # qué historias renderizar
OR = os.path.join(RAIZ, "ORIGINALES")
MG = "/mnt/project-files/material_gianluca/2026-11-26"
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "jornada"))
from marca_comun import neutro_blancos as nb_marca, TM, lila_a_neutro
LOGO = os.path.join(RAIZ, "LOGO/rocce_logo.png")


def neutro_oscuros(a, umbral=0.42, ancho_=0.22):
    """quita el tinte cálido de los oscuros (en 3453 la negra seguía marrón: R−B 8–12 en la tela, Roma doc 17)."""
    x = a.astype(np.float32) / 255.0
    lum = (0.2126 * x[..., 0] + 0.7152 * x[..., 1] + 0.0722 * x[..., 2])[..., None]
    w = np.clip((umbral - lum) / ancho_, 0, 1)
    x = x + (lum - x) * w
    return np.clip(x * 255, 0, 255).astype(np.uint8)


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


def capa():
    return Image.new("RGBA", (SW, SH), (0, 0, 0, 0))


def renglon(img, y, tramos, track=0, sombra=0.5, radio=16):
    """renglón centrado con tramos de distinta fuente o color: [(texto, fuente, tamaño, color), ...]. Devuelve el ancho."""
    def ancho(s, f):
        return sum(f.getlength(c) for c in s) + track * (len(s) - 1) if track else f.getlength(s)
    fs = [(s, fuente(fk, sz), col) for s, fk, sz, col in tramos]
    w = sum(ancho(s, f) for s, f, _ in fs)
    sm = Image.new("L", img.size, 0); dm = ImageDraw.Draw(sm); d = ImageDraw.Draw(img)
    for paso in ("sombra", "texto"):
        x = SW / 2 - w / 2
        for s, f, col in fs:
            if track:
                for ch in s:
                    (dm.text((x, y + 3), ch, font=f, fill=255) if paso == "sombra" else d.text((x, y), ch, font=f, fill=col + (255,)))
                    x += f.getlength(ch) + track
            else:
                (dm.text((x, y + 3), s, font=f, fill=255) if paso == "sombra" else d.text((x, y), s, font=f, fill=col + (255,)))
                x += f.getlength(s)
        if paso == "sombra" and sombra:
            sh = capa(); sh.putalpha(sm.filter(ImageFilter.GaussianBlur(radio)).point(lambda v: int(v * sombra)))
            img.alpha_composite(sh)
    return w


def ajustar(tramos, maximo=920):
    """baja el tamaño de todos los tramos por igual hasta que el renglón entra en `maximo` px."""
    k = 1.0
    while sum(fuente(fk, int(sz * k)).getlength(s) for s, fk, sz, _ in tramos) > maximo: k -= 0.02
    return [(s, fk, int(sz * k), c) for s, fk, sz, c in tramos]


def ficha_logo(lado):
    lg = Image.open(LOGO).convert("RGB").resize((lado, lado), Image.LANCZOS)
    m = Image.new("L", (lado, lado), 0); ImageDraw.Draw(m).rounded_rectangle([0, 0, lado - 1, lado - 1], radius=int(lado * 0.12), fill=255)
    return lg, m


def frames(src, t0, n):
    L = Lector(src, t0, SW, SH); out = [L.cuadro().copy() for _ in range(n)]; L.cerrar(); return out


control, GUIA = {}, {}


def historia(nombre, fr, capas, zonas):
    """capas: (desde_cuadro, hasta_cuadro o None, capa RGBA, fundido en cuadros). Guarda MP4, último cuadro y guía."""
    cod = Codificador(os.path.join(OUT, "historias", nombre + ".mp4"), w=SW, h=SH)
    ult = None
    for k, f in enumerate(fr):
        b = Image.fromarray(f).convert("RGBA")
        for k0, k1, cp, fd in capas:
            if k >= k0 and (k1 is None or k < k1):
                al = suave((k - k0) / fd) if fd else 1.0
                if al < 1:
                    c2 = np.asarray(cp).astype(np.float32); c2[..., 3] *= al
                    b.alpha_composite(Image.fromarray(c2.astype(np.uint8), "RGBA"))
                else:
                    b.alpha_composite(cp)
        ult = grano(np.asarray(b.convert("RGB")), 2.5, k)
        cod.poner(ult)
    cod.cerrar()
    control[nombre] = dict(cuadros=cod.n, segundos=round(cod.n / 30, 2))
    Image.fromarray(ult).save(os.path.join(OUT, "historias", nombre + "_cuadro_final.png"), optimize=True)
    g = Image.fromarray(ult).convert("RGBA"); d = ImageDraw.Draw(g)
    for (x0, y0, x1, y1), t in zonas:
        for xx in range(int(x0), int(x1), 28):
            d.line([(xx, y0), (min(xx + 14, x1), y0)], fill=(255, 230, 0, 255), width=4)
            d.line([(xx, y1), (min(xx + 14, x1), y1)], fill=(255, 230, 0, 255), width=4)
        for yy in range(int(y0), int(y1), 28):
            d.line([(x0, yy), (x0, min(yy + 14, y1))], fill=(255, 230, 0, 255), width=4)
            d.line([(x1, yy), (x1, min(yy + 14, y1))], fill=(255, 230, 0, 255), width=4)
        renglon(g, (y0 + y1) / 2 - 18, [(t, "inter_sb", 28, (255, 230, 0))], sombra=0.8)
    for y in (220, SH - 300):  # zona segura: perfil arriba, respuesta abajo
        d.line([(0, y), (SW, y)], fill=(255, 80, 80, 200), width=2)
    g.convert("RGB").save(os.path.join(OUT, "guia", nombre + "_GUIA.jpg"), quality=88)
    GUIA[nombre] = [dict(zona=z, sticker=t) for z, t in zonas]




def frames_hlg(src, t0, n):
    L = Lector(src, t0, SW, SH, vf_pre=TM); out = [L.cuadro().copy() for _ in range(n)]; L.cerrar(); return out


def estirar(fr, total, cy=0.5, zoom=0.035):
    """completa hasta `total` cuadros con un acercamiento lento sobre el último cuadro (sin congelado duro)."""
    ult = Image.fromarray(fr[-1]); n = total - len(fr)
    return fr + [np.asarray(fill_cover(ult, SW, SH, cy=cy, zoom=1.0 + zoom * suave((k + 1) / n))) for k in range(n)]


# ---------------- H1 · encuesta: viene la ola (IMG_4631 1,2–6,2 s; rompe ≈ 3 s; desde 6,2 s la cámara cae a las rocas) ----------------
if "1" in SOLO:
    fr = [degrade(grado(nb_marca(a)), 0, 960, 0.50) for a in frames_hlg(os.path.join(OR, "IMG_4631.mov"), 1.2, 150)]
    c1 = capa()
    renglon(c1, 250, ajustar([("VIENE LA OLA.", "serif", 132, BLANCO)], 930), sombra=0.55, radio=18)
    c2 = capa()
    renglon(c2, 392, ajustar([("SALVÁS UNA.", "serif_i", 132, CEL)], 930), sombra=0.55, radio=18)
    historia(f"ROCCE_IG_29_HISTORIA_1_ENCUESTA_{V}", fr, [(0, None, c1, 0), (36, None, c2, 6)],
             [((170, 580, 910, 800), "ENCUESTA: «LA BLANCA» / «LA NEGRA»")])

# ---------------- H2 · pregunta: la blanca cae en la arena (IMG_7996 2,0–5,5 s + acercamiento de 1,5 s) ----------------
# La remera crece hasta y ≈ 520: títulos más arriba y el sticker sobre el cuello (ROCCÉ empieza en y ≈ 760).
if "2" in SOLO:
    f = frames(os.path.join(OR, "IMG_7996.mov"), 2.0, 105)
    f = estirar(f, 150, cy=0.55)
    fr = [degrade(grado(nb_marca(a)), 0, 900, 0.48) for a in f]
    c = capa()
    renglon(c, 236, ajustar([("¿A DÓNDE LA", "serif", 112, BLANCO)], 930), sombra=0.55, radio=18)
    renglon(c, 348, ajustar([("LLEVÁS ", "serif", 112, BLANCO), ("PRIMERO?", "serif_i", 112, CEL)], 930), sombra=0.55, radio=18)
    historia(f"ROCCE_IG_29_HISTORIA_2_PREGUNTA_{V}", fr, [(0, None, c, 0)],
             [((170, 485, 910, 700), "PREGUNTA: «LA PRIMERA SALIDA ES…»")])

# ---------------- H3 · revelación del precio (IMG_5326 1,0–3,47 s + acercamiento) ----------------
# La remera llena el cuadro desde 1,0 s: ROCCÉ ≈ y 460–700 y la cursiva ≈ 680–1000; arriba queda la madera oscura
# (los títulos) y debajo de la cursiva la tela lisa (placa de datos y link), así nada tapa el estampado.
if "3" in SOLO:
    f = frames_hlg(os.path.join(MG, "IMG_5326.mov"), 1.0, 74)
    # v02: acercamiento centrado (cy 0,5). Con cy 0,45 el recorte quedaba pegado arriba y la cursiva bajaba 31 px hacia la placa.
    f = estirar(f, 150, cy=0.5 if V >= "v02" else 0.45, zoom=0.03)
    # v02: sombras lila de la tela a gris (Roma doc 17), solo debajo de la madera de arriba (y ≥ 420)
    fr = [degrade(grado(lila_a_neutro(nb_marca(a), 420) if V >= "v02" else nb_marca(a)), 0, 520, 0.55) for a in f]
    REVELA = 54                                                       # 1,8 s
    c1 = capa()
    renglon(c1, 232, [("HASTA EL LUNES 30/11,", "inter_sb", 36, CEL)], track=5, sombra=0.7)
    renglon(c1, 292, ajustar([("¿CUÁNTO SALE?", "serif", 118, BLANCO)], 930), sombra=0.6, radio=18)
    c2 = capa()
    renglon(c2, 232, [("HASTA EL LUNES 30/11", "inter_sb", 36, CEL)], track=5, sombra=0.7)
    renglon(c2, 272, [("$48.750", "serif_i", 150, BLANCO)], sombra=0.6, radio=18)
    c3 = capa()
    pl = Image.new("RGBA", (SW, SH), (0, 0, 0, 0))
    BAJA = 40 if V >= "v02" else 0                                    # v02: aire bajo la cursiva (Roma doc 17)
    ImageDraw.Draw(pl).rounded_rectangle([150, 1060 + BAJA, 930, 1206 + BAJA], radius=30, fill=(8, 14, 26, 160))
    c3.alpha_composite(pl.filter(ImageFilter.GaussianBlur(12)))
    renglon(c3, 1078 + BAJA, [("Antes $65.000 · −25 %", "inter_sb", 44, BLANCO)], sombra=0.7)
    renglon(c3, 1138 + BAJA, [("Envío gratis · Placa incluida", "inter_m", 42, CEL)], sombra=0.7)
    c3.save(os.path.join(OUT, "guia", f"H3_capa_placa_{V}.png"))
    historia(f"ROCCE_IG_29_HISTORIA_3_REVELACION_{V}", fr, [(0, REVELA, c1, 0), (REVELA, None, c2, 5), (REVELA + 8, None, c3, 8)],
             [((290, 1250 + BAJA, 790, 1350 + BAJA), "LINK: rocce.shop")])

json.dump(dict(control=control, guia=GUIA), open(os.path.join(OUT, "guia", "control.json"), "w"), indent=1, ensure_ascii=False)
print(json.dumps(dict(control=control)))
