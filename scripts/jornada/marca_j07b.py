# Videos de marca para @rocce.ar, jornada 07/12/2026 (segunda versión). Gianluca, 07/12 15:05 UTC: «TikToks más de marca de
# ropa y menos de contar historias», sacados de sus publicaciones reales de @rocce.ar y del TikTok normal. Reemplazan a M1/M2.
#   PIEZA=MA «¿Blanca o negra?» (v02, Roma doc 12): fit check al ritmo (120 BPM): blanca y negra alternadas, cortes con latigazo horizontal,
#     barra translúcida tipo Snapchat (como su reel «😱Wtf una remera con tela de Jean😱») y cierre con las dos juntas en las
#     piedras. La pregunta queda abierta desde el cuadro 0 y se cierra con el pedido de comentario.
#   PIEZA=MB «GIVE HISTORY YOUR NAME.» (v02, Roma doc 12): edición en blanco y negro (como su reel «COMFORT KILLS DREAMS.»), la frase palabra
#     por palabra sobre los cortes, y el color vuelve en «NAME.» sobre la espalda con ROCCÉ.
# Tomas propias: ORIGINALES (4K verticales; 7859 horizontal → toma_ancha) y material del 26/11 (HLG → SDR con TM).
# Música sintetizada (sin temas de terceros); SIN_MUSICA=1 deja solo un ambiente bajo, para poner un sonido en la app.
# Uso: PIEZA=MA python3 scripts/jornada/marca_j07b.py SALIDA.mp4
import sys, os
import cv2
from PIL import ImageFont
sys.path.insert(0, os.path.dirname(__file__))
from historia import *
from marca_comun import TM, neutro_blancos, lila_a_neutro

PIEZA = os.environ.get("PIEZA", "MA")
SIN_MUSICA = os.environ.get("SIN_MUSICA") == "1"
OR = os.path.join(RAIZ, "ORIGINALES")
M26 = "/mnt/project-files/material_gianluca/2026-11-26"
HLG = {"5325", "5326", "5327", "5333", "5359", "5361", "3375", "3453", "4530", "4625", "4627", "4631"}
CHICAS = {"5325", "5326", "5327", "5333", "5359", "5361", "3375", "3453", "4530", "4625", "4627", "4631"}   # 1080×1920
COLOR = {"3453": "colorchannelmixer=rr=0.90:gg=0.98:bb=1.10,eq=gamma=0.70:saturation=0.85",
         "4530": "colorchannelmixer=rr=1.05:gg=1.03:bb=0.92"}
EMOJI = "/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf"
salida = sys.argv[1]


def V(n):
    p = os.path.join(OR, f"IMG_{n}.mov")
    return p if os.path.exists(p) else os.path.join(M26, f"IMG_{n}.mov")


def pre_de(n):
    p = [TM] if n in HLG else []
    if n in COLOR: p.append(COLOR[n])
    return ",".join(p)


def toma(nombre, n, t0, zoom=1.0, cx=0.5, cy=0.5, empuje=1.0, lila=False):
    """Recorte en la resolución de la fuente (las 4K se amplían sin perder detalle). empuje > 1: acercamiento lento a lo
    largo del tramo (se lee a empuje × 1080 y se recorta por cuadro)."""
    sw, sh = (1080, 1920) if n in CHICAS else (2160, 3840)

    def f(c, k):
        if k == 0 or nombre not in estado:
            if nombre in estado: estado[nombre].cerrar()
            cw, ch = int(sw / zoom) // 2 * 2, int(sh / zoom) // 2 * 2
            x = int(max(0, min(sw - cw, cx * sw - cw / 2))); y = int(max(0, min(sh - ch, cy * sh - ch / 2)))
            ow, oh = int(W * empuje) // 2 * 2, int(H * empuje) // 2 * 2
            estado[nombre] = Lector(V(n), t0, ow, oh, crop=f"{cw}:{ch}:{x}:{y}" if zoom != 1.0 else None,
                                    uno_a_uno=False, vf_pre=pre_de(n))
            estado[nombre + "_k"] = 0
        a = estado[nombre].cuadro()
        if empuje != 1.0:
            dur = DURS[nombre]
            z = 1 + (empuje - 1) * suave(min(k, dur) / max(dur, 1))      # 1 → empuje: ventana de (ow/z) × (oh/z)
            oh_, ow_ = a.shape[:2]
            cw, ch = int(ow_ / z), int(oh_ / z)
            x0, y0 = (ow_ - cw) // 2, (oh_ - ch) // 2
            a = cv2.resize(np.ascontiguousarray(a[y0:y0 + ch, x0:x0 + cw]), (W, H), interpolation=cv2.INTER_AREA)
        a = neutro_blancos(a.copy())
        return lila_a_neutro(a) if lila else a
    return f


def toma_ancha(nombre, n, t0, cx, zona, ancho=1600, arriba=None):
    """Igual que en marca_j07.py (M2 v04): toma horizontal 4K (7859) con ventana de 1600 px escalada a 1080 de ancho;
    arriba=0 pega la imagen arriba (la cabeza ya toca el borde) y rellena abajo con un espejo desenfocado y oscurecido."""
    h2 = int(round(2160 * W / ancho)) // 2 * 2
    y0 = (H - h2) // 2 if arriba is None else arriba
    rampa = np.ones((h2, 1, 1), np.float32)
    r = np.linspace(0, 1, 28, dtype=np.float32)[:, None, None]
    if y0 > 0: rampa[:28] = r
    rampa[-28:] = r[::-1]

    def f(c, k):
        if k == 0 or nombre not in estado:
            for s_ in (nombre, nombre + "_f"):
                if s_ in estado: estado[s_].cerrar()
            x = int(max(0, min(3840 - ancho, cx * 3840 - ancho / 2)))
            estado[nombre] = Lector(V(n), t0, W, h2, crop=f"{ancho}:2160:{x}:0", uno_a_uno=False)
            estado[nombre + "_f"] = Lector(V(n), t0, 108, 192, crop=zona, uno_a_uno=False)
        a = estado[nombre].cuadro().astype(np.float32)
        b = Image.fromarray(estado[nombre + "_f"].cuadro()).filter(ImageFilter.GaussianBlur(3))
        fondo = np.asarray(b.resize((W, H), Image.BICUBIC), np.float32) * 0.82
        abajo = np.concatenate([a[h2 - 28:], a[h2 - (H - y0 - h2):][::-1]], 0)
        hb = abajo.shape[0]
        ab = Image.fromarray(np.clip(abajo, 0, 255).astype(np.uint8)).resize((W // 8, max(4, hb // 8)), Image.BILINEAR)
        ab = np.asarray(ab.filter(ImageFilter.GaussianBlur(max(2.5, hb / 80))).resize((W, hb), Image.BICUBIC), np.float32)
        osc = np.linspace(0.92, 0.62 if hb < 300 else 0.48, hb, dtype=np.float32)[:, None, None]
        fondo[y0 + h2 - 28:] = ab * osc
        out = fondo.copy()
        out[y0:y0 + h2] = a * rampa + fondo[y0:y0 + h2] * (1 - rampa)
        return neutro_blancos(np.clip(out, 0, 255).astype(np.uint8))
    return f


def desliz(a, dx):
    """corrimiento horizontal con desenfoque de movimiento proporcional (latigazo); bordes reflejados, sin costura."""
    M = np.float32([[1, 0, dx], [0, 1, 0]])
    b = cv2.warpAffine(a, M, (W, H), borderMode=cv2.BORDER_REFLECT)
    L = int(abs(dx) * 0.9) | 1
    return cv2.blur(b, (L, 1)) if L > 2 else b


def latigo(f, n, d_in, d_out, cuadros=2):
    """envuelve una fuente: sale corriéndose hacia d_out en sus últimos cuadros y entra desde el lado opuesto a d_in en los
    primeros (mismo sentido que el corte anterior, como un paneo rápido continuo). d = −1 izquierda, +1 derecha, 0 nada."""
    perfil = [0.30, 0.12] if cuadros == 2 else [0.24]

    def g(c, k):
        a = f(c, k)
        if d_in and k < cuadros:
            return desliz(a, -d_in * perfil[k] * W)
        if d_out and k >= n - cuadros:
            return desliz(a, d_out * perfil[::-1][k - (n - cuadros)] * W)
        return a
    return g


def gris(a, contraste=1.28):
    """blanco y negro de alto contraste, como su reel «COMFORT KILLS DREAMS.» (luma BT.709 + curva en S)."""
    x = a.astype(np.float32) / 255
    l = 0.2126 * x[..., 0] + 0.7152 * x[..., 1] + 0.0722 * x[..., 2]
    l = np.clip((l - 0.5) * contraste + 0.5, 0, 1)
    l = 0.6 * l + 0.4 * l * l * (3 - 2 * l)
    return np.repeat((l * 255)[..., None], 3, 2)


def en_bn(f):
    return lambda c, k: gris(f(c, k)).astype(np.uint8)


def color_vuelve(f, k0, cuadros=9):
    """blanco y negro hasta k0 y el color entra en «cuadros» (no es un corte: se ve volver)."""
    def g(c, k):
        a = f(c, k)
        m = suave((k - k0) / cuadros) if k >= k0 else 0.0
        if m >= 1: return a
        return (gris(a) * (1 - m) + a.astype(np.float32) * m).astype(np.uint8)
    return g


def destello(f, cuadros=(0.55, 0.25)):
    def g(c, k):
        a = f(c, k)
        if k < len(cuadros):
            a = (a.astype(np.float32) * (1 - cuadros[k]) + 255 * cuadros[k]).astype(np.uint8)
        return a
    return g


T = []


def txt(a, b, capa, y=0, x=None, pop=1.0, entra=0, sale=True):
    d = dict(c0=cs(a), c1=cs(b), capa=capa, y=y, pop=pop, entra=entra, sale=sale)
    if x is not None: d["x"] = x
    T.append(d)


def emoji(ch, alto):
    f = ImageFont.truetype(EMOJI, 109)
    im = Image.new("RGBA", (160, 160), (0, 0, 0, 0))
    ImageDraw.Draw(im).text((8, 8), ch, font=f, embedded_color=True)
    im = im.crop(im.getbbox())
    return im.resize((int(im.size[0] * alto / im.size[1]), alto), Image.LANCZOS)


def barra(texto, emo=None, size=50, alfa=0.58):
    """barra tipo Snapchat: franja negra translúcida de lado a lado y texto blanco centrado (su reel de la tela de jean).
    Las letras quedan dentro de x ≤ 950 (botones de IG); la franja no cuenta como letra en margen_mp4."""
    f = fuente("disp_b", size)
    em = emoji(emo, int(size * 1.05)) if emo else None
    gap = 12
    tw = f.getlength(texto) + ((em.size[0] + gap) if em else 0)
    while tw > 800:
        size -= 1; f = fuente("disp_b", size)
        em = emoji(emo, int(size * 1.05)) if emo else None
        tw = f.getlength(texto) + ((em.size[0] + gap) if em else 0)
    bh = int(size * 1.85)
    img = Image.new("RGBA", (W, bh), (0, 0, 0, int(255 * alfa)))
    d = ImageDraw.Draw(img)
    asc, desc = f.getmetrics()
    x = (W - tw) / 2
    d.text((x, (bh - (asc + desc)) / 2 + 1), texto, font=f, fill=(255, 255, 255, 255))
    if em:
        img.alpha_composite(em, (int(x + f.getlength(texto) + gap), (bh - em.size[1]) // 2))
    return img


# ---------- piezas
if PIEZA == "MA":
    # (inicio, fuente, toma, t0, extras): blanca (B) y negra (N) alternadas; 120 BPM → negra = 0,5 s
    PLAN = [
        (0.0, "w1", "7857", 5.4, {}),                                    # B · espalda frente al mar (cuadro 0 sin latigazo; en 5,0 la cursiva toca el borde)
        (1.0, "n1", "7793", 3.2, {}),                                    # N · balcón, gráfica entera 3,15–4,4
        (2.0, "w2", "7884", 3.4, {}),                                    # B · en las piedras, de cerca (7859 pedía relleno espejado:
                                                                         #   Roma lo aceptó solo para M2 v04, doc 08)
        (3.0, "n2", "7887", 0.5, {}),                                    # N · Gianluca en las piedras (v02: desde 2,4 la cursiva
                                                                         #   tocaba el borde derecho; entera con margen entre 0,0 y 1,7)
        (4.0, "w3", "4530", 1.0, {}),                                    # B · en la mano, rambla
        (4.5, "n3", "7824", 1.0, {}),                                    # N · en la mano, rambla
        (5.0, "w4", "8002", 3.0, {}),                                    # B · baranda de troncos, ROCCÉ de cerca
        (5.5, "n4", "3453", 2.5, {}),                                    # N · macro (v02: tramo sin dedo de L03 v02; en 0,3 un dedo
                                                                         #   tapaba «so f»; color de la lección 07/12)
        (6.0, "w5", "5327", 4.4, {"lila": True}),                        # B · macro
        (6.5, "n5", "7793", 3.8, {}),                                    # N · balcón
        (7.0, "w6", "4627", 1.8, {}),                                    # B · en la piedra con la ola
        (7.5, "n6", "7887", 1.2, {}),                                    # N · piedras (v02: antes 2,9, cursiva en el borde)
        (8.0, "fin", "7896", 3.0, {"zoom": 1.22, "cx": 0.455, "cy": 0.55}),   # las dos juntas (v02: sin empuje; la cámara ya se acerca:
                                                                         #   en 6,0 las remeras ocupan x 0,10–0,81 de la toma)
    ]
    DUR = 11.0
else:
    # 80 BPM (negra = 0,75 s). v02 (Roma doc 12): «NAME.» al 75 % (7,5 de 10,0 s) y 2,5 s de cierre; un tiempo más en B/N
    # antes de «YOUR» con la negra de protagonista; tres cortes en corcheas; una corchea casi en silencio y el color en «NAME.».
    PLAN = [
        (0.0, "g1", "7887", 0.0, {"bn": True}),                          # ola que rompe, Gianluca con la negra
        (1.5, "g2", "4627", 1.8, {"bn": True}),                          # la blanca en la piedra con la ola
        (3.0, "g4", "7824", 2.0, {"bn": True}),                          # la negra en la mano, frente al mar
        (4.5, "g3", "7896", 4.5, {"bn": True, "zoom": 1.2, "cx": 0.455, "cy": 0.57}),   # las dos en las piedras (enteras hasta 6,0)
        (6.0, "r1", "7793", 3.3, {"bn": True}),                          # la negra puesta (balcón)
        (6.375, "r2", "8002", 3.0, {"bn": True}),                        # ROCCÉ de cerca en la baranda (detalle)
        (6.75, "r3", "4625", 1.2, {"bn": True}),                         # la blanca en la piedra (4530 desde 1,2 dejaba la «F» en el borde)
        (7.125, "fin", "7857", 2.5, {"color_en": 7.5}),                   # espalda frente al mar: el color vuelve en «NAME.»
        # 7857: gráfica entera solo entre 2,5 y 4,0 s (en 2,0–2,25 y 4,25–4,75 la cursiva toca el borde izquierdo)
        (8.625, "cierre", "7896", 2.5, {"zoom": 1.35, "cx": 0.43, "cy": 0.55, "empuje": 1.06}),   # las dos, ya en color
    ]
    DUR = 10.0

N = cs(DUR)
T0 = {p[1]: p[0] for p in PLAN}
orden = [p[1] for p in PLAN]
DURS = {k: (cs(T0[orden[i + 1]]) if i + 1 < len(orden) else N) - cs(T0[k]) for i, k in enumerate(orden)}
FUENTES = {}
for i, (a, k, n, t0, ex) in enumerate(PLAN):
    if ex.get("ancha"):
        base = toma_ancha(k, n, t0, cx=0.59, zona="1100:2160:0:0")              # como f2 de M2 v04
    else:
        base = toma(k, n, t0, zoom=ex.get("zoom", 1.0), cx=ex.get("cx", 0.5), cy=ex.get("cy", 0.5), empuje=ex.get("empuje", 1.0),
                    lila=ex.get("lila", False))
    if PIEZA == "MA":
        cuadros = 2 if DURS[k] >= 30 else 1
        d_in = 0 if i == 0 or k == "fin" else (-1 if i % 2 else 1)
        d_out = 0 if k == "fin" or orden[i + 1] == "fin" else (1 if i % 2 else -1)
        # el sentido de salida de un tramo es el de entrada del siguiente (−d_in del siguiente = d_out de este)
        base = latigo(base, DURS[k], d_in, d_out, cuadros)
        if k == "fin": base = destello(base)
    else:
        if ex.get("bn"): base = en_bn(base)
        if "color_en" in ex: base = color_vuelve(base, cs(ex["color_en"]) - cs(a))
    FUENTES[k] = base

if PIEZA == "MA":
    YB = 560                                                             # cuello y hombros: debajo de las cabezas y arriba de ROCCÉ (y ≥ 730)
    txt(0.0, 8.0, barra("¿Blanca o negra?", "👀"), y=YB, x=0, sale=False)
    txt(8.0, 9.5, barra("Las dos son Founders Privée."), y=YB, x=0, sale=False)
    txt(9.5, DUR, barra("Comentá cuál te llevás", "👇"), y=YB, x=0, sale=False)
    VOCES = []
    CORTES = [p[0] for p in PLAN[1:]]

    def sonido(x, dur):
        rng = np.random.default_rng(81)
        x += np.convolve(rng.normal(0, 1, len(x)), np.ones(80) / 80, "same") * 0.004
        if SIN_MUSICA:
            return
        beat = 0.5
        acordes = [[110.0, 130.8, 164.8], [87.3, 110.0, 130.8], [130.8, 164.8, 196.0], [98.0, 123.5, 146.8]]   # Am F C G
        bajos = [55.0, 43.65, 65.4, 49.0]
        n_b = int(round(dur / beat))
        for b in range(n_b):
            t = b * beat
            if t >= dur - 0.3: break
            golpe(x, t, 0.42 if b % 2 == 0 else 0.34, f0=50, caida=0.20)            # bombo en cada negra
            # contratiempo: platillo cerrado (ruido agudo corto)
            n = int(0.04 * SR); i = int((t + 0.25) * SR)
            if i + n < len(x):
                r = rng.normal(0, 1, n); r = r - np.convolve(r, np.ones(6) / 6, "same")
                x[i:i + n] += r * np.exp(-np.arange(n) / SR / 0.012) * 0.06
            if b % 2 == 1:                                                           # palma en 2 y 4
                n = int(0.16 * SR); i = int(t * SR)
                r = rng.normal(0, 1, n); r = np.convolve(r, np.ones(3) / 3, "same") - np.convolve(r, np.ones(30) / 30, "same")
                x[i:i + n] += (r * np.exp(-np.arange(n) / SR / 0.05) * 0.16)[: len(x) - i]
            # bajo en corcheas con la tónica del compás
            fb = bajos[(b // 4) % 4]
            for h in (0, 0.25):
                n = int(0.22 * SR); i = int((t + h) * SR); tt = np.arange(n) / SR
                s = (np.sin(2 * np.pi * fb * tt) + 0.35 * np.sin(4 * np.pi * fb * tt)) * np.exp(-tt / 0.12) * 0.16
                x[i:i + n] += s[: len(x) - i]
        for c in range(0, int(dur / 2) + 1):                                         # acordes por compás (2 s)
            t0 = c * 2.0; t1 = min(dur - 0.05, t0 + 2.0)
            if t1 - t0 > 0.3:
                colchon(x, t0, t1, acordes[c % 4], 0.05 if t0 < 8 else 0.07, ataque=0.05, suelta=0.15)
        for t in CORTES[:-1]: barrido(x, t - 0.12, 0.24, 0.05, 600, 6000)          # latigazo en cada corte
        golpe(x, 8.0, 0.30, f0=44, caida=0.6); brillo(x, 8.02, 0.06); barrido(x, 7.7, 0.32, 0.08, 300, 5000)
else:
    PAL = ["GIVE", "HISTORY", "YOUR", "NAME."]
    YF = 1480                                                            # debajo de las gráficas (se controla por cuadro)

    def frase(desde, hasta, size=52, esp=4, color_ult=None, banda=True):     # 56/5 llegaba a x 963 (margen 950)
        """la frase entera se arma una vez, centrada; cada capa dibuja solo las palabras desde..hasta-1 en su lugar fijo
        (las palabras aparecen en su sitio, sin que la línea se corra). Fondo suave para leer sobre blanco."""
        f = fuente("disp_b", size)
        ancho = lambda w: sum(f.getlength(ch) for ch in w) + esp * (len(w) - 1)
        hueco = f.getlength(" ") + esp * 2
        total = sum(ancho(w) for w in PAL) + hueco * (len(PAL) - 1)
        bh = int(size * 1.9)
        img = Image.new("RGBA", (W, bh), (0, 0, 0, 0))
        x = (W - total) / 2
        pos = []
        for w in PAL:
            pos.append(x); x += ancho(w) + hueco
        sh = Image.new("RGBA", img.size, (0, 0, 0, 0)); ds = ImageDraw.Draw(sh)
        d = ImageDraw.Draw(img)
        asc, desc = f.getmetrics(); y = (bh - (asc + desc)) / 2
        for capa_, dib in ((ds, True), (d, False)):
            for i in range(desde, hasta):
                xx = pos[i]
                col = (color_ult if (color_ult and i == len(PAL) - 1) else (255, 255, 255)) + (255,)
                for ch in PAL[i]:
                    if dib: capa_.text((xx, y + 3), ch, font=f, fill=(0, 0, 0, 200))
                    else: capa_.text((xx, y), ch, font=f, fill=col)
                    xx += f.getlength(ch) + esp
        sh = sh.filter(ImageFilter.GaussianBlur(9))
        img = Image.alpha_composite(sh, img)
        # degradé oscuro suave detrás (CLAUDE.md: texto blanco sobre fondo claro) para leer sobre la remera blanca;
        # la capa lleva 70 px de margen arriba y abajo (va en YF − 70)
        out = Image.new("RGBA", (W, bh + 140), (0, 0, 0, 0))
        if banda:
            yy = np.arange(bh + 140, dtype=np.float32)
            al = np.exp(-0.5 * ((yy - (bh + 140) / 2) / ((bh + 140) / 4.2)) ** 2) * 0.46 * 255
            band = np.zeros((bh + 140, W, 4), np.uint8); band[..., 3] = al[:, None].astype(np.uint8)
            out = Image.fromarray(band, "RGBA")
        out.alpha_composite(img, (0, 70))
        return out

    txt(0.0, 1.5, frase(0, 1), y=YF - 70, x=0, sale=False)
    txt(1.5, 4.5, frase(0, 2), y=YF - 70, x=0, sale=False)
    txt(4.5, DUR, frase(0, 3), y=YF - 70, x=0, sale=False)
    txt(7.5, DUR, frase(3, 4, color_ult=CEL, banda=False), y=YF - 70, x=0, entra=3, sale=False)
    VOCES = []
    M7887 = audio_clip(V("7887"), 0.0, 1.6, gan=1.0, fade=0.05)          # la ola que rompe, sincronizada con la imagen
    M7896 = audio_clip(V("7896"), 0.0, 5.7, gan=0.7, fade=0.4)           # mar de fondo hasta el silencio (7,1 s)

    def nota(x, t, f, g=0.10, dur=1.8):
        n = int(dur * SR); i = int(t * SR); tt = np.arange(n) / SR
        s_ = sum(a_ * np.sin(2 * np.pi * f * h * tt) * np.exp(-tt / (0.7 / h)) for h, a_ in ((1, 1), (2, .45), (3, .2), (4, .1)))
        x[i:i + n] += (s_ * np.minimum(1, tt / 0.004) * g)[: len(x) - i]

    def sonido(x, dur):
        rng = np.random.default_rng(82)
        x += np.convolve(rng.normal(0, 1, len(x)), np.ones(80) / 80, "same") * 0.004
        for t_, a_ in ((0.0, M7887), (1.4, M7896)):
            i = int(t_ * SR); m = min(len(a_), len(x) - i); x[i:i + m] += a_[:m]
        if SIN_MUSICA:
            return
        dron(x, 0.0, 7.12, f=55, g=0.05)
        for t_, f_ in ((0.0, 220.0), (1.5, 261.6), (3.0, 246.9), (4.5, 329.6)):
            golpe(x, t_, 0.26, f0=46, caida=0.5); nota(x, t_, f_)
        for t_ in (0.75, 2.25, 3.75, 5.25): golpe(x, t_, 0.12, f0=50, caida=0.25)
        for t_ in (6.0, 6.375, 6.75): golpe(x, t_, 0.22, f0=54, caida=0.15); tic(x, t_, 0.06)
        barrido(x, 5.9, 1.2, 0.06, 200, 6000)                            # subida hasta el silencio (7,125–7,5)
        golpe(x, 7.5, 0.42, f0=40, caida=0.9); brillo(x, 7.52, 0.07); nota(x, 7.5, 440.0, 0.10, 2.4)
        colchon(x, 7.5, dur - 0.05, [110.0, 164.8, 220.0, 246.9, 329.6], 0.07, ataque=0.05, suelta=1.2)
        for b in range(1, 4):
            t_ = 7.5 + 0.75 * b
            if t_ < dur - 0.5: golpe(x, t_, 0.18, f0=50, caida=0.25)
        nota(x, 8.625, 329.6, 0.06, 1.6)

# ---------- sonido (ya definido arriba, por pieza) y montaje
SEG = []
for i, k in enumerate(orden):
    fin = T0[orden[i + 1]] if i + 1 < len(orden) else N
    SEG.append(seg(T0[k], fin, FUENTES[k], k))

print(PIEZA, "duración", DUR, T0)
render(salida, N, SEG, T, sonido, VOCES, techo=0.8, extra_audio=[], corregir=True)
