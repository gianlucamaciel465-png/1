# Álbum Roccé · Track 09 «Forma» (10/12/2026). Referencia de Gianluca: Reel Dgv3Z2tu1Gq (WRNSWEATS, «From matter to
# form»): la prenda nace de la materia en cortes de 4 cuadros, aparece puesta y cierra con la marca. «Algo así también
# puedes hacer con la paleta del álbum.»
# Acá la materia es el mar: espuma para la blanca y agua profunda para la negra (6 imágenes de Higgsfield, sin prenda,
# sin texto ni logo). La forma final es siempre la foto real recortada (las mismas que liberó Roma en el track 01), y
# las puestas son tomas reales de Gianluca. Paleta del álbum y del perfil: azul cobalto, azul noche, crema y celeste.
# v02 (10/12, dictamen de Roma sobre v01: la pregunta se resolvía a los 0,5 s). Apuesta desde el cuadro 0: la materia
# alterna en cada golpe entre espuma (blanca) y mar de fondo (negra) sobre el mismo cobalto: ¿cuál va a ser? Desde 1,5 s
# la materia se rasga y asoman pedazos de la prenda real (la cursiva celeste y ROCCÉ de la blanca, el pecho de la negra),
# cada vez más grandes y más seguidos. La blanca se abre entera en el golpe fuerte de 3,3 s; la negra contesta enseguida
# (las dos), después las puestas, la marca y el cierre.
# Destellos: espuma ↔ mar cambia solo la silueta (≈ 35 % del cuadro) y una vez por golpe (≈ 1,5 por segundo); el claro
# ↔ oscuro de fondo ocurre en 122, 155, 166 y en el cierre.
# Música: la de R10 (162,5 BPM), armada por compases: el primer compás, el compás que crece (golpes 10–14) y después
# el tema desde el principio, así su golpe fuerte cae en la apertura de la blanca (cuadro 100). Empalmes en el golpe.
# Uso: python3 scripts/album/forma.py SALIDA.mp4
import sys, os, json
sys.path.insert(0, os.path.dirname(__file__))
from comun_album import *
import intro

TRACK = 9
REF = os.path.join(RAIZ, "TRABAJO/ads4/refs/R10_Dgv3Z2tu1Gq.mp4")
IA = os.path.join(RAIZ, "TRABAJO/ads4/ia/out")          # Higgsfield gpt_image_2_6, 10/12 (prompts en el documento)
REC = os.path.join(RAIZ, "TRABAJO/ads4/forma")          # recortes reales (intro.recorte, mismos parámetros que el 01)
AZUL, AZUL_N = (18, 58, 150), NOCHE2                     # luminancia relativa 0,053 y 0,013
CREMA, CEL = (242, 236, 224), CELESTE                    # 0,842 y 0,788
CY = 930
N_CIERRE = 78

# (desde, hasta, qué, fondo A, fondo B). Fondo alterna A/B cada 4 cuadros contados desde el comienzo del tramo.
# Golpes de la música cada 11,08 cuadros desde el 0. Vistazos: ("vistazo", prenda, materia, cx, cy, rx, ry, semilla), en
# fracciones de la caja de la prenda real.
B = ("vistazo", "blanca")
NG = ("vistazo", "negra")
CUR, ROC, LAS2, GRANDE = (0.62, 0.33, 0.36, 0.08), (0.64, 0.19, 0.26, 0.07), (0.62, 0.27, 0.42, 0.16), (0.60, 0.32, 0.56, 0.30)
PECHO, PECHO2 = (0.66, 0.27, 0.13, 0.06), (0.62, 0.30, 0.30, 0.15)
PLAN = [
    (0, 11, ("ia", "f_b0"), AZUL, AZUL), (11, 22, ("ia", "f_n0"), AZUL, AZUL),
    (22, 28, ("ia", "f_b1"), AZUL, AZUL), (28, 33, ("ia", "f_b2"), AZUL, AZUL),
    (33, 39, ("ia", "f_n1"), AZUL, AZUL), (39, 44, ("ia", "f_n2"), AZUL, AZUL),
    (44, 48, ("ia", "f_b0"), AZUL, AZUL), (48, 52, B + ("f_b2",) + CUR + (1,), AZUL, AZUL), (52, 55, ("ia", "f_b1"), AZUL, AZUL),
    (55, 59, ("ia", "f_n0"), AZUL, AZUL), (59, 63, NG + ("f_n2",) + PECHO + (2,), AZUL, AZUL), (63, 66, ("ia", "f_n1"), AZUL, AZUL),
    (66, 69, ("ia", "f_b2"), AZUL, AZUL), (69, 72, B + ("f_b1",) + ROC + (3,), AZUL, AZUL), (72, 75, ("ia", "f_b0"), AZUL, AZUL),
    (75, 78, B + ("f_b2",) + LAS2 + (4,), AZUL, AZUL),
    (78, 81, ("ia", "f_n2"), AZUL, AZUL), (81, 84, NG + ("f_n1",) + PECHO + (5,), AZUL, AZUL), (84, 86, ("ia", "f_n0"), AZUL, AZUL),
    (86, 89, NG + ("f_n2",) + PECHO2 + (6,), AZUL, AZUL),
    (89, 91, ("ia", "f_b1"), AZUL, AZUL), (91, 93, ("ia", "f_b2"), AZUL, AZUL), (93, 96, B + ("f_b0",) + LAS2 + (7,), AZUL, AZUL),
    (96, 98, ("ia", "f_b1"), AZUL, AZUL), (98, 100, B + ("f_b2",) + GRANDE + (8,), AZUL, AZUL),
    (100, 111, ("abre", "blanca", "f_b2"), AZUL, AZUL), (111, 122, ("real", "blanca"), AZUL, AZUL_N),
    (122, 128, ("ia", "f_n2"), CREMA, CEL), (128, 133, ("abre", "negra", "f_n2"), CEL, CREMA),
    (133, 155, ("real", "negra"), CREMA, CEL),
    (155, 166, ("real", "puesta"), AZUL, AZUL_N), (166, 177, ("real", "s2"), CREMA, CEL),
    (177, 188, ("marca_entra",), CREMA, CEL), (188, 199, ("marca",), CREMA, CEL),
    (199, 210, ("partida",), CEL, CREMA), (210, 244, ("lema",), CREMA, CEL),
]
FIN = PLAN[-1][1]
N = FIN + N_CIERRE

_cache = {}
ARCHIVO = {"blanca": "blanca_espalda.png", "negra": "negra_frente.png", "puesta": "puesta_espalda.png"}


def real(k):
    """RGBA real con sombra, ya escalado, y su centro en pantalla."""
    if k in _cache: return _cache[k]
    if k == "s2":
        r = intro.recorte(os.path.join(REC, "in/s2_rembg.png"), 1.0, limpiar=True, neutro=False)
    else:
        r = np.array(Image.open(os.path.join(REC, ARCHIVO[k])))
    h, w = r.shape[:2]
    if k in ("blanca", "negra"): s = 900 / w
    else: s = 1360 / h                                      # puestas: de la cabeza a la cadera
    r = cv2.resize(r, (int(w * s), int(h * s)), interpolation=cv2.INTER_AREA)
    blancas = {"blanca", "puesta"}
    r = intro.con_sombra(r, fuerza=0.28 if k in blancas else 0.20)
    cy = CY if k in ("blanca", "negra") else 1920 - r.shape[0] / 2 + 40     # las puestas apoyan abajo (cuerpo cortado)
    _cache[k] = (r, 540, cy)
    return _cache[k]


def caja_real(k):
    r, cx, cy = real(k)
    a = r[..., 3] > 128
    ys, xs = np.where(a)
    x0 = cx - r.shape[1] / 2; y0 = cy - r.shape[0] / 2
    return x0 + xs.min(), y0 + ys.min(), x0 + xs.max(), y0 + ys.max()


def ia(nombre, prenda):
    """Imagen de materia de Higgsfield: fondo plano medido en el borde, alfa por diferencia con ese fondo, y alineada a la
    caja de la prenda real (escala uniforme y centro) para que el corte caiga sobre la misma silueta."""
    k = ("ia", nombre)
    if k in _cache: return _cache[k]
    im = np.array(Image.open(os.path.join(IA, f"{nombre}.png")).convert("RGB")).astype(np.float32)
    borde = np.concatenate([im[:24].reshape(-1, 3), im[-24:].reshape(-1, 3), im[:, :24].reshape(-1, 3), im[:, -24:].reshape(-1, 3)])
    bg = np.median(borde, axis=0)
    ref = np.array([245, 245, 245.0]) if nombre.startswith("f_b") else np.array([10, 15, 30.0])
    d = np.linalg.norm(im - bg, axis=2)
    al = np.clip((d - 8) / (0.8 * np.linalg.norm(ref - bg) - 8), 0, 1)
    al = cv2.GaussianBlur(al, (0, 0), 0.8)
    # adentro de la materia el alfa por distancia queda bajo en las sombras azuladas de la espuma (y el cambio de fondo
    # las volvía verdosas): el interior macizo (huecos rellenos, erosionado) va con alfa 1; bordes y gotas, por distancia
    m0 = (al > 0.4).astype(np.uint8)
    n0, lab0, st0, _ = cv2.connectedComponentsWithStats(m0)
    j = 1 + np.argmax(st0[1:, cv2.CC_STAT_AREA])
    macizo = (lab0 == j).astype(np.uint8)
    cont, _ = cv2.findContours(macizo, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
    macizo = np.zeros_like(macizo); cv2.drawContours(macizo, cont, -1, 1, -1)
    macizo = cv2.GaussianBlur(cv2.erode(macizo, np.ones((5, 5), np.uint8)).astype(np.float32), (0, 0), 2)
    al = np.maximum(al, macizo)
    m = (al > 0.5).astype(np.uint8)
    n, lab, st, _ = cv2.connectedComponentsWithStats(m)
    i = 1 + np.argmax(st[1:, cv2.CC_STAT_AREA])
    ax0, ay0, aw, ah = st[i, :4]
    rx0, ry0, rx1, ry1 = caja_real(prenda)
    s = np.sqrt((rx1 - rx0) / aw * (ry1 - ry0) / ah)
    M = np.float32([[s, 0, (rx0 + rx1) / 2 - s * (ax0 + aw / 2)], [0, s, (ry0 + ry1) / 2 - s * (ay0 + ah / 2)]])
    imw = cv2.warpAffine(im, M, (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_CONSTANT, borderValue=tuple(float(v) for v in bg))
    alw = cv2.warpAffine(al, M, (W, H), flags=cv2.INTER_LINEAR, borderValue=0)
    _cache[k] = (imw, alw, bg)
    return _cache[k]


def con_fondo(imw, alw, bg, color):
    """Cambia el fondo plano de la imagen de IA por el color del tramo, sin tocar la materia (alfa 1)."""
    out = imw + (np.array(color, np.float32) - bg) * (1 - alw[..., None])
    return np.clip(out, 0, 255)


def desgarro(k, cxr, cyr, rxr, ryr, semilla):
    """Máscara de la materia rasgada sobre la prenda real: elipse blanda en la zona del bordado, borde roto por ruido."""
    x0, y0, x1, y1 = caja_real(k)
    cx, cy = x0 + cxr * (x1 - x0), y0 + cyr * (y1 - y0); rx, ry = rxr * (x1 - x0), ryr * (y1 - y0)
    m = np.zeros((H, W), np.float32)
    cv2.ellipse(m, (int(cx), int(cy)), (max(1, int(rx)), max(1, int(ry))), 0, 0, 360, 1.0, -1)
    m = cv2.GaussianBlur(m, (0, 0), max(rx, ry) * 0.35 + 1)
    kr = ("ruido", semilla)
    if kr not in _cache:
        n = np.random.default_rng(semilla).random((48, 27)).astype(np.float32)
        _cache[kr] = cv2.GaussianBlur(cv2.resize(n, (W, H), interpolation=cv2.INTER_CUBIC), (0, 0), 6)
    v = np.clip((m * 1.25 + (_cache[kr] - 0.5) * 0.9 - 0.45) * 6, 0, 1)
    return cv2.GaussianBlur(v, (0, 0), 2.5) * alfa_real(k)


def lienzo(color):
    a = np.empty((H, W, 3), np.uint8); a[:] = color; return a


def poner_real(a, k):
    r, cx, cy = real(k)
    return pegar(a, r, cx, cy)


def alfa_real(k):
    r, cx, cy = real(k)
    m = np.zeros((H, W), np.float32)
    hh, ww = r.shape[:2]; x0, y0 = int(round(cx - ww / 2)), int(round(cy - hh / 2))
    X0, Y0, X1, Y1 = max(0, x0), max(0, y0), min(W, x0 + ww), min(H, y0 + hh)
    m[Y0:Y1, X0:X1] = r[Y0 - y0:Y1 - y0, X0 - x0:X1 - x0, 3] / 255.0
    return m


def marca(color, desenfoque=0, alfa=1.0):
    """«ROCCÉ» espaciado como en la cabecera de rocce.shop; entra con un barrido horizontal que se aclara."""
    t = texto("ROCCÉ", fuente("garamond", 196, 500), color, tracking=40)
    if desenfoque > 1:
        k = np.zeros((1, int(desenfoque)), np.float32); k[:] = 1 / int(desenfoque)
        pad = int(desenfoque)
        t = np.pad(t, ((0, 0), (pad, pad), (0, 0)))
        t[..., 3] = cv2.filter2D(t[..., 3], -1, k)
        t[..., :3] = color
    if alfa < 1: t = t.copy(); t[..., 3] = (t[..., 3] * alfa).astype(np.uint8)
    return t


def partida(color):
    """«ROC / CÉ» gigante, de borde a borde (la palabra partida de la referencia)."""
    if "partida" not in _cache:                     # tamaño para que «ROC» entre entero en 1000 px
        for size in range(560, 300, -10):
            if texto("ROC", fuente("garamond", size, 500), (0, 0, 0), tracking=10).shape[1] <= 1000: break
        _cache["partida"] = size
    f = fuente("garamond", _cache["partida"], 500)
    l1, l2 = texto("ROC", f, color, tracking=10), texto("CÉ", f, color, tracking=10)
    return l1, l2


def cuadro(f):
    for d, h, que, fa, fb in PLAN:
        if d <= f < h: break
    i = f - d
    fondo = fa if (i // 4) % 2 == 0 else fb
    oscuro = fondo in (AZUL, AZUL_N)
    tinta = BLANCO_ROTO if oscuro else NOCHE
    tipo = que[0]
    if tipo == "ia":
        prenda = "blanca" if que[1].startswith("f_b") else "negra"
        imw, alw, bg = ia(que[1], prenda)
        a = con_fondo(imw, alw, bg, fondo).astype(np.uint8)
    elif tipo == "jirones":                          # la materia se asienta sobre la remera real
        a = poner_real(lienzo(fondo), que[1]).astype(np.float32)
        imw, alw, bg = ia(que[2], que[1])
        mat = con_fondo(imw, alw, bg, fondo)
        ar = alfa_real(que[1])
        w = (alw * (1 - 0.72 * ar) * (1 - i / 4 * 0.5))[..., None]
        a = (a * (1 - w) + mat * w).astype(np.uint8)
    elif tipo == "vistazo":                          # la materia se rasga y asoma un pedazo de la prenda real
        _, prenda, mat, cxr, cyr, rxr, ryr, sem = que
        imw, alw, bg = ia(mat, prenda)
        base = con_fondo(imw, alw, bg, fondo)
        g = 1 + 0.15 * i / max(1, h - d - 1)
        m = desgarro(prenda, cxr, cyr, rxr * g, ryr * g, sem)[..., None]
        a = (base * (1 - m) + poner_real(lienzo(fondo), prenda).astype(np.float32) * m).astype(np.uint8)
    elif tipo == "abre":                             # se abre desde el bordado hasta mostrar la prenda entera
        prenda, mat = que[1], que[2]
        imw, alw, bg = ia(mat, prenda)
        base = con_fondo(imw, alw, bg, fondo)
        u = suave(i / max(1, h - d - 1))
        cxr, cyr = (0.62, 0.30) if prenda == "blanca" else (0.66, 0.28)
        m = np.maximum(desgarro(prenda, cxr, cyr, 0.36 + 1.1 * u, 0.12 + 1.0 * u, 11 if prenda == "blanca" else 12),
                       u ** 3 * alfa_real(prenda))
        real_ = poner_real(lienzo(fondo), prenda).astype(np.float32)
        a = base * (1 - m[..., None]) + real_ * m[..., None]
        fuera = (alw * (1 - alfa_real(prenda)) * (1 - u))[..., None]          # gotas que quedan afuera y se van
        a = (a * (1 - fuera) + base * fuera).astype(np.uint8)
    elif tipo == "real":
        a = poner_real(lienzo(fondo), que[1])
    elif tipo in ("marca_entra", "marca"):
        a = lienzo(fondo)
        u = suave(min(1, i / (h - d))) if tipo == "marca_entra" else 1.0
        m = marca(tinta, desenfoque=150 * (1 - u) ** 2, alfa=min(1, 0.25 + u))
        pegar(a, m, 540 + 60 * (1 - u), CY)
    elif tipo == "partida":
        a = lienzo(fondo)
        l1, l2 = partida(tinta)
        pegar(a, l1, 540, CY - 215); pegar(a, l2, 540, CY + 215)
    else:                                            # lema
        a = lienzo(fondo)
        pegar(a, marca(tinta), 540, CY)
        u = suave(min(1, i / 8))
        lema = texto("GIVE HISTORY YOUR NAME.", fuente("tight", 46, 600), tinta, tracking=10)   # Roma: 30 px no se leía
        pegar(a, lema, 540, CY + 150 + 10 * (1 - u), alfa=u)
    # vida: un acercamiento mínimo y continuo dentro de cada tramo (como el producto que flota en la referencia)
    if tipo in ("ia", "jirones", "real", "vistazo", "abre"):
        z = 1.0 + 0.018 * (i / max(1, h - d))
        M = cv2.getRotationMatrix2D((540, CY), 0, z)
        a = cv2.warpAffine(a, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    return etiqueta_album(a, TRACK, color=tinta), fondo, que


if __name__ == "__main__":
    salida = sys.argv[1]
    enc = Codificador(salida, crf=16)
    registro, ult = [], None
    for f in range(FIN):
        a, fondo, que = cuadro(f)
        a = grano(a, 2.5, f); ult = a
        enc.poner(a)
        if not registro or registro[-1][1] != list(que): registro.append((f, list(que)))
    for k in range(N_CIERRE):
        enc.poner(grano(cierre(k, TRACK, desde=ult), 2.0, FIN + k))

    # sonido: la música de la referencia (162 BPM, densa de punta a punta) hasta el lema, se va con el cierre;
    # colchón y brillo del cierre común del álbum
    dur = N / FPS
    est = np.zeros((int(dur * SR) + SR, 2))
    ref = audio_ref(REF)
    P = 60 / 162.5; t0 = 0.085                              # golpe medido sobre la referencia (flujo espectral)
    def tramo(b0, b1): return ref[int((t0 + b0 * P) * SR): int((t0 + b1 * P) * SR)]
    partes = [tramo(0, 4), tramo(10, 14), ref[int(t0 * SR):]]     # gancho, el compás que crece y el tema entero
    nf = int(0.012 * SR); mus = partes[0]
    for q in partes[1:]:                                    # empalmes en el golpe, fundidos de 12 ms
        r = np.linspace(0, 1, nf)[:, None]
        mus = np.concatenate([mus[:-nf], mus[-nf:] * (1 - r) + q[:nf] * r, q[nf:]])
    mus = mus[: int((FIN + 18) / FPS * SR)]
    fade = np.ones(len(mus)); nf = int(0.6 * SR); fade[-nf:] = np.linspace(1, 0, nf) ** 1.5
    est[: len(mus)] += mus * fade[:, None] * 0.9
    x = np.zeros(len(est))
    golpe(x, 100 / FPS, g=0.26, f0=55, caida=0.5)         # se abre la blanca
    golpe(x, 133 / FPS, g=0.26, f0=50, caida=0.5)         # aparece la negra
    t_c = FIN / FPS
    colchon(x, t_c - 0.25, dur, [110.0, 164.81, 220.0, 277.18, 329.63], g=0.24, ataque=0.5, suelta=0.9)
    brillo(x, t_c + 12 / FPS + 0.3, g=0.09, dur=1.4)
    est[:, 0] += x; est[:, 1] += x
    est = est[: int(dur * SR)]
    wav = salida + ".wav"
    m = masterizar(est, wav)
    enc.cerrar(wav); os.remove(wav)
    json.dump(dict(registro=registro, sonoridad=m, N=N), open(salida + ".json", "w"), indent=1)
    print("listo", salida, N, "cuadros", m)
