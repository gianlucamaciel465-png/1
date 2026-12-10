# Álbum Roccé · Track 08 «Costa» (10/12/2026). Referencia de Gianluca: Reel DfEi119TiwF (el bordado del logo clavado en
# el mismo lugar mientras cambia la tela; después el mundo de la marca en cortes de 2 a 5 cuadros; un héroe en cámara
# lenta; otra ráfaga y el logo). «Fíjate la estética de mi perfil… tonos muy de costa, como costa azzurra: el celeste,
# el cremita, el azul potente.» Higgsfield sí, ahorrando.
# Apuesta desde el cuadro 0: una pelota en cámara lentísima baja hacia la línea de una cancha azul frente al mar. «¿Entra?»
# Cortamos sin responder: el bordado real del pecho («ROCCÉ / so f★cking close.») fijo mientras pasan las remeras y la
# placa; el mundo Roccé en la costa (fotos reales nuestras + 10 imágenes de Higgsfield sin prenda ni gente). Volvemos a
# la pelota en el silencio de la música: su sombra pisa la línea, la pelota no. Pica a un pelo, afuera. Ráfaga final, el
# bordado de nuevo y el cierre con la placa: «so f★cking close.» (frente de la remera, ficha de Shopify del 10/12).
# Uso: python3 scripts/album/costa.py SALIDA.mp4
import sys, os, json, subprocess
sys.path.insert(0, os.path.dirname(__file__))
from comun_album import *
from alinear import matriz, alinear

TRACK = 8
REF = os.path.join(RAIZ, "TRABAJO/ads4/refs/R9_DfEi119TiwF.mp4")
IA = os.path.join(RAIZ, "TRABAJO/ads4/ia/out")
SRC = os.path.join(RAIZ, "TRABAJO/ads3/src")
MAC = os.path.join(RAIZ, "TRABAJO/ads4/costa/macro")
MAT = "/mnt/project-files/material_gianluca/2026-11-26"
ORI = os.path.join(RAIZ, "ORIGINALES")
LW, CY_M = 840, 780                    # «ROCCÉ» del pecho: más grande y más arriba que en el track 03 (760, 880); así la mano que sostiene la remera en IMG_3375 queda afuera
N_CIERRE = 78

# ── tiempos (cuadros a 30 fps, sobre la música de la referencia) ─────────────────────────────────────────────────────
APERTURA = 20                           # pelota + «¿Entra?»
MACRO_DUR = [12, 10, 9, 8, 7, 6, 6, 5, 5, 4, 4, 4, 4, 3, 3]          # 20 → 110, se acelera como la referencia
MACRO_SRC = ["m10", "u", "m16", "ag", "m21", "ad", "ag", "u", "m10", "m21", "ag", "m16", "u", "m21", "m10"]
# «ai» quedó afuera (10/12, Roma): el reflejo de la placa borra la «n» de «Founders»
# «ac» quedó afuera: la foto es más chica que la pantalla a este tamaño y el relleno se ve como un recuadro pegado
# el mundo: una imagen por tiempo de la música (≈ 2,7 por segundo) y un reencuadre en el contratiempo. La v01 cortaba
# cada 3 cuadros como la referencia y daba 8 destellos por segundo (WCAG 2.3.1 pide ≤ 3): el reencuadre conserva el
# golpe del corte sin cambiar la luz de la pantalla
MUNDO = [110, 121, 132, 143, 155, 168, 181, 194, 205, 218]
REENCUADRE = [115, 127, 137, 149, 161, 175, 187, 198, 211]
HEROE, CONTACTO, VUELO, FIN_HEROE = 218, 266, 278, 284   # la música de la referencia se vacía en 226–272 (golpes en
                                                          # 230, 244, 256, 266): la pelota pica en el golpe de 266
TAU_HEROE = 56                                            # vuelve donde la dejó la última pista, en cámara lenta
FINAL = [284, 296, 306]                                  # dos tomas reales cuando vuelve la música (284)
REENCUADRE_FINAL = [290, 302]
BORDADO, CIERRE = 306, 318
N = CIERRE + N_CIERRE

# ── medidas de «ROCCÉ» del pecho (centro, ancho, giro) ───────────────────────────────────────────────────────────────
MED = {"ac": dict(cx=822.9, cy=1019.7, ancho=1267.2, ang=-3.74), "ad": dict(cx=765.9, cy=1025.9, ancho=962.7, ang=-0.33),
       "u": dict(cx=637.5, cy=762.0, ancho=625.0, ang=7.0),     # 10/12 Roma: estaba girada 6°; pie de las letras 7,35°
       "ai": dict(cx=561.6, cy=1064.4, ancho=546.2, ang=2.86), "ag": dict(cx=519.3, cy=1160.6, ancho=717.1, ang=-0.18)}
# IMG_3375 (macro del pecho de la blanca, 1080×1920): extremos de la palabra sobre una grilla, afinados por proyección
PUNTAS = {"m10": ((0.337, 0.377), (0.867, 0.427)), "m16": ((0.417, 0.385), (0.870, 0.448)),
          "m21": ((0.444, 0.391), (0.898, 0.458))}
ARCH_M = {"m10": "m3375_1.0.png", "m16": "m3375_1.6.png", "m21": "m3375_2.1.png"}


def afinar(a, p0, p1, alto_rel=0.20):
    """Extremos y altura de «ROCCÉ» afinados: se endereza la franja de la palabra y se buscan sus letras (oscuras)."""
    p0, p1 = np.array(p0, float), np.array(p1, float)
    d = p1 - p0; L = np.hypot(*d); ang = np.degrees(np.arctan2(d[1], d[0]))
    c = (p0 + p1) / 2
    M = cv2.getRotationMatrix2D(tuple(c), ang, 1.0)
    r = cv2.warpAffine(a, M, (a.shape[1], a.shape[0]), flags=cv2.INTER_LINEAR)
    h = int(L * alto_rel)
    x0, x1 = int(c[0] - L * 0.62), int(c[0] + L * 0.62)
    y0, y1 = int(c[1] - h * 0.55), int(c[1] + h * 0.55)
    g = cv2.cvtColor(r[max(0, y0):y1, max(0, x0):x1], cv2.COLOR_RGB2GRAY)
    _, m = cv2.threshold(g, 0, 255, cv2.THRESH_BINARY_INV + cv2.THRESH_OTSU)
    m = cv2.morphologyEx(m, cv2.MORPH_OPEN, np.ones((3, 3), np.uint8))
    col = (m > 0).sum(0); fil = (m > 0).sum(1)
    xs = np.where(col > 2)[0]; ys = np.where(fil > max(3, fil.max() * 0.15))[0]
    xa, xb = xs.min() + max(0, x0), xs.max() + max(0, x0)
    yc = (ys.min() + ys.max()) / 2 + max(0, y0)
    Mi = cv2.invertAffineTransform(M)
    q0 = Mi @ np.array([xa, yc, 1.0]); q1 = Mi @ np.array([xb, yc, 1.0])
    cc = (q0 + q1) / 2
    return dict(cx=float(cc[0]), cy=float(cc[1]), ancho=float(np.hypot(*(q1 - q0))), ang=float(ang))


_c = {}


def macro(k):
    """Cuadro con el «ROCCÉ» del pecho en el mismo lugar y tamaño; lo que la foto no cubre se completa con la misma
    tela reflejada y desenfocada (como en el track 03)."""
    if k in _c: return _c[k]
    if k in ARCH_M:
        a = np.array(Image.open(os.path.join(MAC, ARCH_M[k])).convert("RGB"))
        (x0, y0), (x1, y1) = PUNTAS[k]
        m = afinar(a, (x0 * a.shape[1], y0 * a.shape[0]), (x1 * a.shape[1], y1 * a.shape[0]))
        MED[k] = m
    else:
        a = np.array(Image.open(os.path.join(SRC, f"{k}.png")).convert("RGB"))
        m = MED[k]
    M = matriz(m, LW, cy=CY_M)
    ref = cv2.warpAffine(a, M, (W, H), flags=cv2.INTER_AREA if LW < m["ancho"] else cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT101)
    cob = cv2.warpAffine(np.full(a.shape[:2], 255, np.uint8), M, (W, H), flags=cv2.INTER_NEAREST, borderValue=0)
    if cob.min() == 0:
        fondo = cv2.GaussianBlur(cv2.resize(ref, (W // 4, H // 4), interpolation=cv2.INTER_AREA), (0, 0), 9)
        fondo = cv2.resize(fondo, (W, H), interpolation=cv2.INTER_CUBIC).astype(np.float32) * 0.9
        # lejos de la foto el relleno cae a sombra (viñeta) para que no se lea como una franja pegada
        d = cv2.distanceTransform((cob == 0).astype(np.uint8), cv2.DIST_L2, 5)
        fondo *= (1 - 0.45 * np.clip(d / 260, 0, 1) ** 0.8)[..., None]
        kk = cv2.GaussianBlur((cob > 0).astype(np.float32), (0, 0), 14)
        kk = (np.clip((kk - 0.5) * 2.2 + 0.5, 0, 1) * (cob > 0))[..., None]
        ref = (ref * kk + fondo * (1 - kk)).astype(np.uint8)
    if k in NEUTRO_SRC: ref = neutralizar(ref)
    _c[k] = ref
    return ref


def costa(a, ia=False):
    """Color de la costa para unir lo real (Mar del Plata, días nublados) con las imágenes de Higgsfield (sol del sur de
    Francia): sombras hacia el azul noche, luces neutras (la blanca sigue blanca), saturación pareja."""
    x = a.astype(np.float32) / 255
    l = (x @ np.array([0.2126, 0.7152, 0.0722], np.float32))[..., None]
    sat = 0.86 if ia else 1.06
    x = l + (x - l) * sat
    x = x + np.array([-0.012, 0.0, 0.030], np.float32) * (1 - l) ** 2
    x = 0.015 + x * 0.975
    return (np.clip(x, 0, 1) * 255).astype(np.uint8)


def cubrir(a, cx=0.5, cy=0.5):
    h, w = a.shape[:2]; s = max(W / w, H / h)
    r = cv2.resize(a, (int(np.ceil(w * s)), int(np.ceil(h * s))), interpolation=cv2.INTER_AREA if s < 1 else cv2.INTER_CUBIC)
    x0 = int(np.clip(cx * r.shape[1] - W / 2, 0, r.shape[1] - W)); y0 = int(np.clip(cy * r.shape[0] - H / 2, 0, r.shape[0] - H))
    return r[y0:y0 + H, x0:x0 + W]


def clip(ruta, t0, n, cx=0.5):
    """n cuadros reales seguidos desde t0, a pantalla completa (encuadre horizontal: ventana centrada en cx)."""
    k = ("clip", ruta, t0, n, cx)
    if k in _c: return _c[k]
    b = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{t0:.3f}", "-i", ruta, "-frames:v", str(n), "-vf", "scale=-2:1920",
                        "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True).stdout
    p = subprocess.run(["ffprobe", "-v", "error", "-i", ruta, "-select_streams", "v:0", "-show_entries", "stream=width,height",
                        "-of", "csv=p=0"], capture_output=True, text=True).stdout.strip().split(",")
    w0, h0 = int(p[0]), int(p[1])
    n_bytes = len(b) // n
    wh = n_bytes // 3
    # el ancho real después de rotar y escalar: probamos las dos orientaciones
    for ww in (int(round(w0 * 1920 / h0 / 2) * 2), int(round(h0 * 1920 / w0 / 2) * 2)):
        if ww * 1920 == wh: break
    fr = [cubrir(np.frombuffer(b[i * n_bytes:(i + 1) * n_bytes], np.uint8).reshape(1920, ww, 3), cx) for i in range(n)]
    _c[k] = [costa(f) for f in fr]
    return _c[k]


# ── el mundo: (tipo, fuente, arranque/encuadre). Nada de prenda generada: las remeras son siempre tomas reales ─────────

def item(it, n):
    """Lista de n cuadros (1080×1920) para un ítem del mundo."""
    if isinstance(it, str):
        k = ("ia", it)
        if k not in _c:
            _c[k] = costa(cubrir(np.array(Image.open(os.path.join(IA, f"{it}.png")).convert("RGB"))), ia=True)
        return [_c[k]] * n
    tipo, f, t0, cx = it
    if tipo == "f":
        k = ("f", f)
        if k not in _c: _c[k] = costa(cubrir(np.array(Image.open(os.path.join(SRC, f"{f}.png")).convert("RGB")), cx))
        return [_c[k]] * n
    return clip(f, t0, max(n, 6), cx)[:n]


# alterna Higgsfield y fotos propias; termina en la cancha vista desde arriba, que corta a la línea de la pelota
# 10/12 (Roma): la apuesta se dormía 6,6 s; tres tomas de la pelota (cada una más cerca de la línea, cortadas antes de
# que se sepa) reemplazan la lancha, las sombrillas y el espresso
ORDEN_MUNDO = ["c_red", ("f", "a", 0, 0.5), ("pelota", 20, 32, (1.25, 540, 1152), (1.45, 500, 1280)),
               ("f", "r", 0, 0.5), ("pelota", 32, 44, (1.60, 480, 1250), (1.80, 490, 1260)),
               ("v", f"{MAT}/IMG_5325.mov", 2.0, 0.5), ("pelota", 44, 56, (1.95, 500, 1230), (2.30, 520, 1220)),
               ("f", "y", 0, 0.5), "c_cancha"]


def con_reencuadre(cuadros_, corte):
    """Empuje lento en toda la toma y un salto de 1,00 a 1,10 en el cuadro «corte» (contratiempo de la música)."""
    n = len(cuadros_); out = []
    for i, a in enumerate(cuadros_):
        z = (1.10 if i >= corte else 1.0) + 0.02 * i / max(n - 1, 1)
        M = cv2.getRotationMatrix2D((540, 900), 0, z)
        out.append(cv2.warpAffine(a, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT101))
    return out


# ── la pelota ───────────────────────────────────────────────────────────────────────────────────────────────────────
PLACA_C = os.path.join(IA, "c_linea2.png")          # Higgsfield (gpt_image_2_6 high 2k): línea de fondo, cancha azul, mar
PELOTA = os.path.join(IA, "c_pelota.png")
S = 1512 / 1080                                      # espacio de la foto de la cancha (1512×2688) respecto de la pantalla
R_B = 44                                             # radio de la pelota en pantalla base
TC = 68                                              # τ del pique


def cancha():
    if "cancha" not in _c:
        im = np.array(Image.open(PLACA_C).convert("RGB"))[:, 4:1516]
        g = cv2.cvtColor(im, cv2.COLOR_RGB2GRAY).astype(np.float32)
        fil = g[:, 200:1300].mean(1)
        zona = np.arange(int(0.55 * len(fil)), int(0.70 * len(fil)))
        blanco = zona[fil[zona] > (fil[zona].max() + np.median(fil[zona])) / 2]
        _c["cancha"] = (im, blanco.min() / S, blanco.max() / S)       # borde de arriba y de abajo de la línea (base)
    return _c["cancha"]


def pelota_rgba():
    if "pel" not in _c:
        p = np.array(Image.open(PELOTA).convert("RGBA"))
        ys, xs = np.where(p[..., 3] > 128)
        p = p[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
        d = int(round(2 * R_B * S))
        _c["pel"] = cv2.resize(p, (d, d), interpolation=cv2.INTER_AREA)
    return _c["pel"]


def trayecto(tau):
    """Punto del suelo bajo la pelota (x, y en pantalla base) y altura del borde de abajo (px). Antes del pique viene
    desde la cámara hacia la línea, bajando ~18°; después sube y se aleja."""
    _, l_arr, _ = cancha()
    yc = l_arr - 12 - 0.357 * R_B         # pique: la silueta queda 12 px pasada la línea (afuera por nada)
    xc = 560.0
    if tau <= TC:
        u = TC - tau
        return xc - 3.0 * u, yc + 10.0 * u, 4.2 * u
    u = tau - TC
    return xc + 3.0 * u, yc - 9.0 * u, 3.6 * u


def tau_de(f):
    if f < APERTURA: return float(f)
    if f < CONTACTO: return TAU_HEROE + (f - HEROE) * (TC - TAU_HEROE) / (CONTACTO - HEROE)   # cámara lenta (×0,25)
    if f < VUELO: return float(TC)                                       # detenida en el pique: la cámara empuja al hueco
    return TC + 6.0 * (f - VUELO + 1)


def camara(f):
    """Zoom y centro (pantalla base). Apertura: cancha, línea y mar arriba; héroe: se acerca; pique: empuja al hueco."""
    _, l_arr, _ = cancha()
    if f < APERTURA: z, cx, cy = 1.18 + 0.01 * f / APERTURA, 540, 1107
    elif f < CONTACTO:
        u = suave((f - HEROE) / (CONTACTO - HEROE))
        z = 1.50 + 0.40 * u; cx = 530 + 30 * u; cy = 1200 + (l_arr - 10 - 1200) * u
    else:
        u = suave(min(1, (f - CONTACTO) / (VUELO - CONTACTO)))
        z = 1.90 + 0.40 * u; cx = 560; cy = l_arr - 10
    return encuadre(z, cx, cy)


def encuadre(z, cx, cy):
    hw, hh = W / z / 2, H / z / 2
    return z, float(np.clip(cx, hw, W - hw)), float(np.clip(cy, hh, H - hh))


def pelota(f):
    return pelota_en(tau_de(f), camara(f))


def toma_pelota(n, t0, t1, cam0, cam1, corte):
    """Toma de la pelota dentro del mundo (pista para la apuesta): vuelo de τ t0 a t1 en n cuadros, con un salto de
    encuadre en el contratiempo (cuadro «corte»). cam = (zoom, cx, cy) en pantalla base."""
    return [pelota_en(t0 + (t1 - t0) * i / (n - 1), encuadre(*(cam0 if i < corte else cam1))) for i in range(n)]


def pelota_en(tau, cam):
    im, l_arr, l_ab = cancha()
    a = im.astype(np.float32).copy()
    xg, yg, Y = trayecto(tau)
    # sombra: sol alto desde arriba a la izquierda; cae a la derecha y apenas hacia la cámara, así en el pique asoma
    # al costado de la pelota y se lee el contacto (10/12, Roma: en 266–277 parecía flotar)
    xs, ys = xg + 0.30 * Y + 0.55 * R_B, yg + 0.04 * Y + 0.08 * R_B
    rx = R_B * (1.05 + 0.002 * Y) * S; ry = rx * 0.40
    som = np.zeros(a.shape[:2], np.float32)
    cv2.ellipse(som, (int(xs * S), int(ys * S)), (int(rx), int(ry)), 0, 0, 360, 1.0, -1, cv2.LINE_AA)
    som = cv2.GaussianBlur(som, (0, 0), S * (1.5 + 0.035 * Y)) * 0.85 * np.exp(-Y / 600)
    if Y < 24:                                        # núcleo de contacto pegado a la base
        k = (1 - Y / 24) ** 1.5
        nu = np.zeros_like(som)
        cv2.ellipse(nu, (int((xg + 0.35 * R_B) * S), int((yg + 0.10 * R_B) * S)), (int(R_B * 0.85 * S), int(R_B * 0.26 * S)),
                    0, 0, 360, 1.0, -1, cv2.LINE_AA)
        som = np.maximum(som, cv2.GaussianBlur(nu, (0, 0), 1.2 * S) * 0.95 * k)
    a *= (1 - som[..., None] * np.array([0.70, 0.66, 0.55], np.float32))
    # pelota: centro arriba del punto del suelo (vista desde ~50°), giro, aplastada en el pique
    p = pelota_rgba()
    ang = -2.2 * tau
    M = cv2.getRotationMatrix2D((p.shape[1] / 2, p.shape[0] / 2), ang, 1.0)
    p = cv2.warpAffine(p, M, (p.shape[1], p.shape[0]), flags=cv2.INTER_LINEAR)
    sq = max(0.0, 1 - abs(tau - TC) / 1.2) if tau >= TC - 1.2 else 0.0
    sx, sy = 1 + 0.10 * sq, 1 - 0.13 * sq
    pw, ph = int(p.shape[1] * sx), int(p.shape[0] * sy)
    p = cv2.resize(p, (pw, ph), interpolation=cv2.INTER_AREA)
    # sombreado propio: la mitad de abajo apenas más oscura (cerca del piso azul)
    yy = np.linspace(0, 1, ph)[:, None]
    p = p.astype(np.float32)
    abajo = np.clip((yy - 0.40) / 0.60, 0, 1) ** 1.4
    p[..., :3] *= (1 - 0.22 * abajo)[..., None]                       # la parte de abajo recibe menos sol
    p[..., :3] += (abajo * 0.10)[..., None] * (np.array([30, 70, 160], np.float32) - p[..., :3])   # rebote azul del piso
    l = p[..., :3].mean(2, keepdims=True); p[..., :3] = l + (p[..., :3] - l) * 0.88
    cxp = xg * S
    base_y = (yg - 0.643 * Y) * S + 0.357 * R_B * S   # borde de abajo de la silueta
    if sq: base_y = (yg - 0.643 * Y) * S + 0.357 * R_B * S
    cyp = base_y - ph / 2
    pegar_f(a, p, cxp, cyp)
    a = np.clip(a, 0, 255).astype(np.uint8)
    z, cx, cy = cam
    hw, hh = W / z / 2 * S, H / z / 2 * S
    x0, y0 = cx * S - hw, cy * S - hh
    Mc = np.float32([[W / (2 * hw), 0, -x0 * W / (2 * hw)], [0, H / (2 * hh), -y0 * H / (2 * hh)]])
    out = cv2.warpAffine(a, Mc, (W, H), flags=cv2.INTER_AREA if z < S else cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
    return costa(out, ia=True)


def pegar_f(base, rgba, cx, cy):
    h, w = rgba.shape[:2]
    x0, y0 = int(round(cx - w / 2)), int(round(cy - h / 2))
    X0, Y0, X1, Y1 = max(0, x0), max(0, y0), min(base.shape[1], x0 + w), min(base.shape[0], y0 + h)
    if X1 <= X0 or Y1 <= Y0: return
    c = rgba[Y0 - y0:Y1 - y0, X0 - x0:X1 - x0]
    al = c[..., 3:4] / 255.0
    base[Y0:Y1, X0:X1] = base[Y0:Y1, X0:X1] * (1 - al) + c[..., :3] * al


def pregunta(a, f):
    """«¿Entra?» en Garamond itálica azul noche, sobre el celeste de afuera de la cancha."""
    t = texto("¿Entra?", fuente("garamond_i", 132, 500), NOCHE)
    return pegar(a, t, 540, 640)


def plan_final():
    return [("f", "a3", 0, 0.5), ("v", f"{MAT}/IMG_5361.mov", 1.0, 0.5)]   # puesta con cielo azul y la placa entera


def cuadros():
    """Genera (cuadro, registro) en orden."""
    reg = []
    # apertura
    for f in range(APERTURA):
        yield f, pregunta(pelota(f), f), "pelota"
    # bordado del pecho fijo
    f = APERTURA
    for d, k in zip(MACRO_DUR, MACRO_SRC):
        for i in range(d):
            z = 1.0 + 0.012 * i / d
            a = macro(k)
            if z != 1.0:
                M = cv2.getRotationMatrix2D((540, CY_M), 0, z); a = cv2.warpAffine(a, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT101)
            yield f, a, f"pecho:{k}"; f += 1
    assert f == MUNDO[0]
    for j, it in enumerate(ORDEN_MUNDO):
        n = MUNDO[j + 1] - MUNDO[j]
        corte = REENCUADRE[j] - MUNDO[j]
        if isinstance(it, tuple) and it[0] == "pelota":
            fr, que = toma_pelota(n, it[1], it[2], it[3], it[4], corte), f"pista:{it[1]}-{it[2]}"
        else:
            fr, que = con_reencuadre(item(it, n), corte), f"mundo:{it if isinstance(it, str) else it[1]}"
        for a in fr:
            yield f, a, que; f += 1
    for f in range(HEROE, FIN_HEROE):
        yield f, pelota(f), "pelota"
    f = FIN_HEROE
    fin = plan_final()
    for j in range(len(FINAL) - 1):
        n = FINAL[j + 1] - FINAL[j]
        for a in con_reencuadre(item(fin[j], n), REENCUADRE_FINAL[j] - FINAL[j]):
            yield f, a, f"final:{fin[j][1]}"; f += 1
        f = FINAL[j + 1]
    f = BORDADO
    for i in range(CIERRE - BORDADO):
        z = 1.0 + 0.03 * suave(i / (CIERRE - BORDADO))
        M = cv2.getRotationMatrix2D((540, CY_M), 0, z)
        yield f, cv2.warpAffine(macro("m10"), M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT101), "pecho:m10"
        f += 1


if __name__ == "__main__":
    salida = sys.argv[1]
    enc = Codificador(salida, crf=16)
    registro, ult, cuenta = [], None, 0
    for f, a, que in cuadros():
        assert f == cuenta, (f, cuenta)
        a = etiqueta_album(velo_superior(a, 0.26), TRACK)
        a = grano(a, 2.6, f); ult = a; enc.poner(a); cuenta += 1
        if not registro or registro[-1][1] != que: registro.append((f, que))
    assert cuenta == CIERRE
    for k in range(N_CIERRE):
        enc.poner(grano(cierre(k, TRACK, desde=ult), 2.0, CIERRE + k))

    # sonido: la música de la referencia entera (se vacía durante la pelota y vuelve en 284); el pique de la pelota
    # en el golpe de 266; colchón y brillo del cierre común
    dur = N / FPS
    est = np.zeros((int(dur * SR) + SR, 2))
    mus = audio_ref(REF)
    fade = np.ones(len(mus)); nf = int(0.25 * SR); fade[-nf:] = np.linspace(1, 0, nf)
    est[: len(mus)] += mus * fade[:, None] * 0.9
    x = np.zeros(len(est))
    t_p = CONTACTO / FPS
    tic(x, t_p, g=0.32, f=1150); golpe(x, t_p, g=0.22, f0=95, caida=0.25)
    t_c = CIERRE / FPS
    colchon(x, t_c - 0.25, dur, [110.0, 164.81, 220.0, 277.18, 329.63], g=0.22, ataque=0.6, suelta=0.9)
    brillo(x, t_c + 12 / FPS + 0.3, g=0.09, dur=1.4)
    est[:, 0] += x; est[:, 1] += x
    est = est[: int(dur * SR)]
    wav = salida + ".wav"
    m = masterizar(est, wav)
    enc.cerrar(wav); os.remove(wav)
    json.dump(dict(registro=registro, sonoridad=m, N=N, medidas={k: MED[k] for k in MED}), open(salida + ".json", "w"), indent=1)
    print("listo", salida, N, "cuadros", m)
