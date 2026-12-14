# Video 1 (14/12/2026) · «¿CUÁL ES LA REAL?» · ingenio propio para @rocce.ar.
# Apuesta desde el cuadro 0: cuatro fotos del pecho de la remera blanca y una pregunta, ¿cuál es la real?
# Evidencia a toda velocidad: se descartan tres por un error visible (R en cursiva, estrella bordada, «so» más chico).
# Queda una: tilde, estrella y punto bien. Giro: también la hizo una IA (las cuatro son de Higgsfield, 14/12).
# Resolución lo más tarde posible: la real aparece recién a los 12,6 s, en video, en una mano. Cierre: una foto se
# copia, tu número no (ficha de rocce.shop: «tu número permanente, del 001 al 100»).
# Las cuatro imágenes de IA salen de la foto real PRODUCTO/blanca_frente_detalle_estampado.jpg como referencia
# (gpt_image_2_6, nano_banana_3 y seedream_5_5; ids en el LEEME). No se dice en ningún momento que una sea real.
# Uso: python3 v1_cual_es_la_real.py CARPETA_IA SALIDA_DIR [VER]
import os, sys, math, json
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from comun import *

IA_DIR, OUT = sys.argv[1], sys.argv[2]; VER = sys.argv[3] if len(sys.argv) > 3 else "v01"
os.makedirs(OUT, exist_ok=True)
BASE = os.path.join(OUT, f"ROCCE_CUAL_ES_LA_REAL_{VER}")

# ------------------------------------------------------------------ cartas (posición: imagen, caja del logo)
CARTAS = {1: ("s1.png", (298, 877, 1450, 1697)),   # seedream: el «so» sale más chico y más alto
          2: ("n2.png", (56, 438, 808, 823)),       # nano banana: la R de ROCCÉ en cursiva
          3: ("n1.png", (97, 417, 776, 800)),       # nano banana: no se le ve el error (giro)
          4: ("g2.png", (77, 359, 852, 800))}       # gpt image: la estrella bordada (la real es estampada)
# detalles: carta → (centro x, centro y, radio del anillo) en píxeles de la imagen de origen, zoom en pantalla
DET = {2: dict(c=(400, 560), zoom=1.25, anillo=(185, 495, 80), txt="la R, en cursiva."),
       4: dict(c=(420, 700), zoom=1.35, anillo=(338, 693, 70), txt="la estrella, bordada."),
       1: dict(c=(760, 1330), zoom=0.80, anillo=(350, 1230, 95), txt="el «so», más chico.")}
CHECKS = [dict(c=(700, 520), zoom=2.4, anillo=(720, 460, 45), txt="tilde"),
          dict(c=(360, 700), zoom=2.4, anillo=(319, 700, 55), txt="estrella lisa"),
          dict(c=(700, 640), zoom=2.6, anillo=(776, 678, 30), txt="punto final")]

# v02 (Roma, aprobación 1): en Reels la descripción y el usuario tapan desde y ≈ 1450 → todo el texto va a y ≤ 1450
# (grilla más chica y más arriba, panel subido, comentarios bajo el título o bajo el panel).
CW, CH, GAP = 404, 539, 20
GX0, GY0 = (W - 2 * CW - GAP) // 2, 385
POS = {1: (GX0, GY0), 2: (GX0 + CW + GAP, GY0), 3: (GX0, GY0 + CH + GAP), 4: (GX0 + CW + GAP, GY0 + CH + GAP)}
PANEL = (60, 370, 1020, 1330)          # x0, y0, x1, y1 (960×960)
Y_COM = 1405                           # comentario bajo el panel (caja ≤ 1450)
Y_SUB = 332                            # línea bajo el título
FULL_W = 760                           # carta 3 entera (no le encuentro el error / giro)

src = {k: Image.open(os.path.join(IA_DIR, v[0])).convert("RGB") for k, v in CARTAS.items()}


def recorte_carta(k):
    im = src[k]; x0, y0, x1, y1 = CARTAS[k][1]; cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    cw = (x1 - x0) / 0.80; cw = min(cw, im.width, im.height * 3 / 4); ch = cw * 4 / 3
    bx = [cx - cw / 2, cy - ch / 2]
    bx[0] = min(max(bx[0], 0), im.width - cw); bx[1] = min(max(bx[1], 0), im.height - ch)
    return im.crop((int(bx[0]), int(bx[1]), int(bx[0] + cw), int(bx[1] + ch))).resize((CW, CH), Image.LANCZOS)


CARD = {k: recorte_carta(k) for k in CARTAS}


def redondear(im, r=26):
    m = Image.new("L", im.size, 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, im.width - 1, im.height - 1), radius=r, fill=255)
    out = Image.new("RGBA", im.size, (0, 0, 0, 0)); out.paste(im, (0, 0), m); return out


def detalle(k, d, size=960):
    """Recorte cuadrado ampliado. v02 (Roma): la caja se limita a la imagen (n1.png mide 864 de ancho y la de
    «tilde» llegaba a x = 900 → banda negra de ≈ 86 px en el panel entre 9,3 y 10,95 s)."""
    im = src[k]; S = min(size / d["zoom"], im.width, im.height); cx, cy = d["c"]
    x0 = min(max(cx - S / 2, 0), im.width - S); y0 = min(max(cy - S / 2, 0), im.height - S)
    box = (int(round(x0)), int(round(y0)), int(round(x0 + S)), int(round(y0 + S)))
    cr = im.crop(box).resize((size, size), Image.LANCZOS)
    z = size / (box[2] - box[0])
    ax, ay, ar = d["anillo"]
    ring = ((ax - box[0]) * z, (ay - box[1]) * z, ar * z)
    return cr, ring


# fondo azul noche con viñeta
yy, xx = np.mgrid[0:H, 0:W]
vig = 1 - 0.55 * (((xx - W / 2) / (W * 0.75)) ** 2 + ((yy - H * 0.47) / (H * 0.62)) ** 2)
FONDO = Image.fromarray(np.clip(np.array(NAVY)[None, None, :] * np.clip(vig, 0.35, 1.15)[..., None] +
                                rng.normal(0, 2.2, (H, W, 1)), 0, 255).astype(np.uint8)).convert("RGBA")


def badge(img, n, x, y, r=30, alpha=1.0):
    d = ImageDraw.Draw(img)
    d.ellipse((x - r, y - r, x + r, y + r), fill=(255, 255, 255, int(255 * alpha)))
    texto(img, str(n), y + 1, 38, F_XB, fill=NAVY, sombra=False, x=x, alpha=alpha)


def marca_ia(img, x, y, w, h, alpha=1.0, grande=False):
    capa = Image.new("RGBA", img.size, (0, 0, 0, 0)); d = ImageDraw.Draw(capa)
    d.rounded_rectangle((x, y, x + w, y + h), radius=26, fill=(5, 10, 18, int(165 * alpha)))
    img.alpha_composite(capa)
    texto(img, "IA", y + h / 2, 120 if grande else 96, F_BLACK, fill=(255, 255, 255), x=x + w / 2, alpha=alpha)


def cruz(img, x, y, s, alpha=1.0, color=(255, 255, 255)):
    d = ImageDraw.Draw(img); c = color + (int(255 * alpha),)
    d.line((x - s, y - s, x + s, y + s), fill=c, width=max(4, s // 4)); d.line((x - s, y + s, x + s, y - s), fill=c, width=max(4, s // 4))


def tilde(img, x, y, s, alpha=1.0, color=CELESTE):
    d = ImageDraw.Draw(img); c = color + (int(255 * alpha),)
    d.line((x - s, y, x - s * 0.3, y + s * 0.7, x + s, y - s * 0.7), fill=c, width=max(5, s // 4), joint="curve")


def anillo(img, cx, cy, r, prog=1.0, alpha=1.0):
    if prog <= 0: return
    capa = Image.new("RGBA", img.size, (0, 0, 0, 0)); d = ImageDraw.Draw(capa)
    bb = (cx - r, cy - r, cx + r, cy + r)
    d.arc(bb, -90, -90 + 360 * min(prog, 1), fill=(0, 0, 0, int(120 * alpha)), width=16)
    capa = capa.filter(ImageFilter.GaussianBlur(4)); d = ImageDraw.Draw(capa)
    d.arc(bb, -90, -90 + 360 * min(prog, 1), fill=CELESTE + (int(255 * alpha),), width=9)
    img.alpha_composite(capa)


def lerp(a, b, u): return tuple(a[i] + (b[i] - a[i]) * u for i in range(len(a)))


ELIMS = [(2.30, 2), (4.30, 4), (6.30, 1)]
T_QUEDA, T_CHECK, T_NOERR, T_GIRO, T_REAL, T_CTA, DUR = 8.30, 9.30, 10.95, 11.60, 12.60, 14.65, 17.20


def eliminadas_hasta(t):
    return [k for (t0, k) in ELIMS if t >= t0 + 1.85]


def dibujar_grilla(img, t, destacada=None, sacar=None, lift=0.0):
    elim = eliminadas_hasta(t)
    for k in (1, 2, 3, 4):
        if k == sacar: continue
        x, y = POS[k]
        cd = redondear(CARD[k].convert("RGB"))
        if k == destacada and lift > 0:
            d = ImageDraw.Draw(img)
            d.rounded_rectangle((x - 8, y - 8, x + CW + 8, y + CH + 8), radius=32, outline=CELESTE + (int(255 * lift),), width=6)
        img.alpha_composite(cd, (x, y))
        badge(img, k, x + 46, y + 46)
        if k in elim: marca_ia(img, x, y, CW, CH)


def panel_desde_carta(img, k, contenido, u):
    """Transición carta → panel (u 0→1) con el contenido del panel."""
    x, y = POS[k]
    r0 = (x, y, x + CW, y + CH); r1 = PANEL
    r = lerp(r0, r1, ease_out(u))
    w, h = int(r[2] - r[0]), int(r[3] - r[1])
    a = CARD[k].resize((w, h), Image.LANCZOS).convert("RGBA")
    b = contenido.resize((w, h), Image.LANCZOS).convert("RGBA")
    m = Image.blend(a, b, ease(u))
    img.alpha_composite(redondear(m.convert("RGB"), 30), (int(r[0]), int(r[1])))


# ------------------------------------------------------------------ tomas reales
REAL = tomar(os.path.join(ORIG, "IMG_3375.mov"), 0.25, 2.30, True,
             os.environ.get("WB3375", "colorchannelmixer=rr=0.975:gg=1.115:bb=1.29"))
CTA_V = tomar(os.path.join(ORIG, "IMG_3453.mov"), 1.60, 4.20, True,
              "colorchannelmixer=rr=0.90:gg=0.98:bb=1.10,eq=gamma=0.70:saturation=0.85")
CHIP = logo_chip(150)

TITULO = "¿cuál es la remera real?"
eventos = []


def cuadro(f):
    t = f / FPS
    img = FONDO.copy()
    if t < T_REAL:
        # título fijo arriba durante todo el juego
        if t < T_GIRO:
            texto(img, TITULO, 250, 74, F_XB)
        # --- gancho
        if t < ELIMS[0][0]:
            # el marco celeste salta de carta en carta (0,45 s): la apuesta se mueve desde el cuadro 0
            dibujar_grilla(img, t, destacada=1 + int(t / 0.45) % 4, lift=1.0)
            if t >= 0.6: texto(img, "pista: buscá el error.", Y_SUB, 46, F_SEMI, fill=CELESTE, alpha=ease((t - 0.6) / 0.15))
            return img
        # --- descartes
        for (t0, k) in ELIMS:
            if t0 <= t < t0 + 2.0:
                s = t - t0; d = DET[k]; cont, (rx, ry, rr) = detalle(k, d)
                if s < 0.22 or s >= 1.75:
                    u = s / 0.22 if s < 0.22 else 1 - (s - 1.75) / 0.25
                    dibujar_grilla(img, t, sacar=k)
                    panel_desde_carta(img, k, cont, u)
                    if s >= 1.75: marca_ia(img, *lerp((PANEL[0], PANEL[1], 960, 960), (POS[k][0], POS[k][1], CW, CH), 1 - u), alpha=1)
                    return img
                img.alpha_composite(redondear(cont, 30), (PANEL[0], PANEL[1]))
                badge(img, k, PANEL[0] + 56, PANEL[1] + 56, r=38)
                anillo(img, PANEL[0] + rx, PANEL[1] + ry, rr, prog=(s - 0.22) / 0.25)
                if s >= 0.35: texto(img, d["txt"], Y_COM, 60, F_BOLD, alpha=ease((s - 0.35) / 0.12))
                if s >= 1.0:
                    pop = 1 + 0.18 * max(0, 1 - (s - 1.0) / 0.12)
                    marca_ia(img, PANEL[0] + 300, PANEL[1] + 760, 360, 150, alpha=1)
                return img
        # --- queda una
        if t < T_CHECK:
            s = t - T_QUEDA
            if s < 0.75:
                dibujar_grilla(img, t, destacada=3, lift=ease(s / 0.3))
                texto(img, "queda una.", Y_SUB, 52, F_XB, alpha=ease(s / 0.15))
            else:
                u = (s - 0.75) / 0.25
                dibujar_grilla(img, t, sacar=3)
                c0, _ = detalle(3, CHECKS[0])
                panel_desde_carta(img, 3, c0, u)
            return img
        # --- a favor: tilde, estrella, punto
        if t < T_NOERR:
            s = t - T_CHECK; i = min(int(s / 0.55), 2); ss = s - i * 0.55
            c, (rx, ry, rr) = detalle(3, CHECKS[i])
            img.alpha_composite(redondear(c, 30), (PANEL[0], PANEL[1]))
            badge(img, 3, PANEL[0] + 56, PANEL[1] + 56, r=38)
            anillo(img, PANEL[0] + rx, PANEL[1] + ry, rr, prog=ss / 0.18)
            lab = CHECKS[i]["txt"]
            if ss >= 0.12:
                b = texto(img, lab, Y_COM, 60, F_BOLD, alpha=1)
                tilde(img, b[2] + 50, Y_COM, 26)
            return img
        # --- no le encuentro el error
        full = CARD[3].resize((FULL_W, int(FULL_W * CH / CW)), Image.LANCZOS)
        fy = 335
        if t < T_GIRO:
            s = t - T_NOERR
            img.alpha_composite(redondear(full, 30), ((W - FULL_W) // 2, fy))
            badge(img, 3, (W - FULL_W) // 2 + 56, fy + 56, r=38)
            texto(img, "no le encuentro el error.", Y_COM, 60, F_BOLD, fondo=(0, 0, 0), alpha=ease(s / 0.1))
            return img
        # --- giro: también la hizo una IA (se pixela y se va a negro)
        s = t - T_GIRO; u = s / (T_REAL - T_GIRO)
        q = max(1, int(1 + 60 * ease(max(0, (u - 0.25) / 0.75))))
        px = full.resize((max(1, FULL_W // q), max(1, full.height // q)), Image.BILINEAR).resize(full.size, Image.NEAREST)
        sacudida = int(10 * math.sin(s * 90) * max(0, 1 - s / 0.25))
        img.alpha_composite(redondear(px, 30), ((W - FULL_W) // 2 + sacudida, fy))
        marca_ia(img, (W - 420) // 2, fy + 740, 420, 175, alpha=1, grande=True)
        texto(img, "también la hizo una IA.", 250, 76, F_XB, fill=(255, 255, 255), escala=1 + 0.12 * max(0, 1 - s / 0.15))
        if u > 0.6:
            negro = Image.new("RGBA", img.size, (0, 0, 0, int(255 * ease((u - 0.6) / 0.4)))); img.alpha_composite(negro)
        return img
    if t < T_CTA:
        s = t - T_REAL; i = min(int(round(s * FPS)), len(REAL) - 1)
        img = a_img(REAL[i])
        if s >= 0.25:
            texto(img, "la real se toca.", 300, 78, F_XB, fondo=(0, 0, 0), alpha=ease((s - 0.25) / 0.12), escala=1 + 0.08 * max(0, 1 - (s - 0.25) / 0.12))
        return img
    s = t - T_CTA; i = min(int(round(s * FPS)), len(CTA_V) - 1)
    base = Image.fromarray((CTA_V[i].astype(np.float32) * 0.30).astype(np.uint8)).convert("RGBA")
    texto(base, "una foto se copia.", 760, 66, F_BOLD, alpha=ease((s - 0.10) / 0.15))
    if s >= 0.70:
        texto(base, "tu número, no.", 900, 104, F_BLACK, alpha=ease((s - 0.70) / 0.10), escala=1 + 0.10 * max(0, 1 - (s - 0.7) / 0.12))
    if s >= 1.20:
        texto(base, "Founders Privée · del 001 al 100", 1030, 44, F_SEMI, fill=CELESTE, alpha=ease((s - 1.2) / 0.15))
    if s >= 1.45:
        a = ease((s - 1.45) / 0.2); ch = CHIP.copy(); ch.putalpha(ch.getchannel("A").point(lambda v: int(v * a)))
        base.alpha_composite(ch, ((W - 150) // 2, 1210))
    return base


def sonido(path):
    m = Mezcla(DUR)
    m.put(kick(140, 50, 0.3, 0.6), 0.0, -4)
    m.put(dron(45, T_QUEDA + 0.1, pulso_hz=2.0, brillo=700), 0.0, -9)
    for k in range(int(T_QUEDA / 0.5)):
        m.put(tick(2900 if k % 2 == 0 else 2400), k * 0.5, -17)
    m.put(tick(1800), 0.6, -10)
    for (t0, k) in ELIMS:
        m.put(whoosh(0.3, 300, 5000), t0 - 0.08, -9)
        m.put(tick(3400), t0 + 0.22, -10)
        m.put(kick(95, 38, 0.22, 0.6), t0 + 1.0, -2)
        m.put(lp(rng.standard_normal(int(0.25 * SR)), 1200) * env(int(0.25 * SR), 0.002, 0.06), t0 + 1.0, -8)
        m.put(whoosh(0.25, 5000, 400), t0 + 1.72, -12)
    for k in range(3): m.put(latido(), T_QUEDA + 0.05 + k * 0.95, -3)
    m.put(dron(40, T_GIRO - T_QUEDA, brillo=300), T_QUEDA, -14)
    for i, n in enumerate((79, 83, 86)):
        m.put(campana(nota(n), 0.7), T_CHECK + i * 0.55 + 0.12, -11)
    m.put(glitch(0.55), T_GIRO, -7)
    m.put(boom(2.4), T_GIRO, 0)
    m.put(subida(0.6) * 0.6, T_REAL - 0.6, -14)
    m.put(pad([57, 61, 64, 69, 73], DUR - T_REAL, ataque=0.08, cola=0.9, brillo=2600), T_REAL, -3)
    m.put(kick(110, 45, 0.25, 0.6), T_REAL, -6)
    m.put(kick(120, 42, 0.35, 0.8), T_CTA + 0.70, -2)
    m.put(campana(nota(81), 1.2), T_CTA + 1.45, -14)
    m.guardar(path, DUR)


if __name__ == "__main__":
    n = int(round(DUR * FPS))
    if os.environ.get("SOLO"):
        for f in map(int, os.environ["SOLO"].split(",")):
            cuadro(f).convert("RGB").save(f"{BASE}_c{f:03d}.png")
        sys.exit()
    enc = Encoder(BASE + "_video.mkv")
    for f in range(n): enc.put(cuadro(f))
    enc.close()
    sonido(BASE + "_audio.wav")
    i, g = masterizar(BASE + "_video.mkv", BASE + "_audio.wav", BASE + ".mp4")
    json.dump(dict(cuadros=n, dur=DUR, lufs_previo=i, ganancia_db=g,
                   tiempos=dict(gancho=0, descartes=ELIMS, queda=T_QUEDA, a_favor=T_CHECK, sin_error=T_NOERR,
                                giro=T_GIRO, real=T_REAL, cta=T_CTA)), open(BASE + "_info.json", "w"), indent=1)
    print(BASE + ".mp4")
