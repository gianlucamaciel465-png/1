# Álbum Roccé · Track 05 «Del scroll a vos» (09/12/2026). Referencia de Gianluca: Reel DdXBb3t5Ke de gat.noir (mano con
# celular: cada toque cambia el producto real que está abajo, y después un stop motion de 360). «Lo puedes hacer con
# Higgsfield… que la prenda se note muy bien a detalle… no gastes muchos créditos.»
# - El celular muestra rocce.shop DE VERDAD: capturas del 09/12 de la ficha con «Blanca» y «Negra» elegidas (Playwright).
# - La mano con el celular es una imagen generada en Higgsfield (gpt_image_2_6, 0,75 créditos) con pantalla verde.
# - Abajo, la remera es siempre la foto real de PRODUCTO/ (mismo piso, misma luz); el stop motion usa esas fotos y las
#   macros reales.
# Mismos tiempos y misma música que la referencia (permiso del 09/12).
# Uso: python3 scripts/album/del_scroll.py SALIDA.mp4
import sys, os, json
sys.path.insert(0, os.path.dirname(__file__))
from comun_album import *
from fotos import srgb

REF = os.path.join(RAIZ, "TRABAJO/ads3/refs/RDd6XBb3t5Ke.mp4")
T4, T5 = os.path.join(RAIZ, "TRABAJO/ads3/t04"), os.path.join(RAIZ, "TRABAJO/ads3/t05")
TRACK = 6                                   # 10/12: pasa a 06 (Frases es 05) para cerrar el álbum con compra y web
N_CIERRE = 78
PANTALLA = np.float32([[237, 341], [561, 341], [561, 1056], [237, 1056]])     # esquinas del verde en mano_a.png
BOTON = {"Blanca": (225, 1071), "Negra": (585, 1071)}                         # centro de los botones en la captura (×3)


def f(t): return round(t * FPS)


# ---------------------------------------------------------------- piso: fotos reales a lo ancho, con piso reflejado arriba
def foto(nombre):
    return np.ascontiguousarray(srgb(os.path.join(RAIZ, "PRODUCTO", nombre))[..., :3])


def plato(nombre, y0=None, ancho=W):
    img = foto(nombre)
    s = ancho / img.shape[1]
    img = cv2.resize(img, (ancho, int(img.shape[0] * s)), interpolation=cv2.INTER_AREA)
    h = img.shape[0]
    if y0 is None: y0 = H - h
    arriba, abajo = max(0, y0), max(0, H - (y0 + h))
    lado = (W - ancho) // 2
    lienzo_ = cv2.copyMakeBorder(img, arriba, abajo, lado, W - ancho - lado, cv2.BORDER_REFLECT_101)
    if arriba > 0:                    # arriba: piso estirado y desenfocado (el reflejo dejaba una remera fantasma; Roma, 10/12)
        piso = cv2.resize(img[:60][::-1], (img.shape[1], arriba), interpolation=cv2.INTER_LINEAR)   # la fila 0 queda en la unión
        lienzo_[:arriba, lado:lado + ancho] = cv2.GaussianBlur(piso, (0, 0), 18)
    lienzo_ = lienzo_[max(0, -y0):max(0, -y0) + H, :W]
    # lo reflejado, apenas desenfocado y más oscuro (queda debajo del celular)
    m = np.ones((H, W), np.float32); m[arriba:arriba + h, lado:lado + ancho] = 0
    m = cv2.GaussianBlur(m, (0, 0), 20)[..., None]
    borr = cv2.GaussianBlur(lienzo_, (0, 0), 3).astype(np.float32) * 0.93
    return (lienzo_.astype(np.float32) * (1 - m) + borr * m).astype(np.uint8)


def plato_bajo(nombre, baja):
    """Como plato() alineado abajo, pero con la foto corrida `baja` px hacia abajo (se recorta el piso de abajo)."""
    img = foto(nombre)
    h = int(img.shape[0] * W / img.shape[1])
    return plato(nombre, y0=H - h + baja)


def macro(nombre, cx, cy, ancho):
    """Ventana 9:16 de una macro real, centrada en (cx, cy) con ese ancho (px de la foto)."""
    img = foto(nombre)
    hh = ancho * 16 / 9
    x0, y0 = int(max(0, min(img.shape[1] - ancho, cx - ancho / 2))), int(max(0, min(img.shape[0] - hh, cy - hh / 2)))
    return cv2.resize(img[y0:y0 + int(hh), x0:x0 + ancho], (W, H), interpolation=cv2.INTER_CUBIC)


def neutro(a, ganancia=None):
    """Las fotos de estudio están subexpuestas y algo frías: ganancia para que el 99,5 % de la luma llegue a ~244
    (la blanca se ve blanca sin quemar el bordado) y un toque cálido."""
    x = a.astype(np.float32)
    if ganancia is None:
        l = 0.2126 * x[..., 0] + 0.7152 * x[..., 1] + 0.0722 * x[..., 2]
        ganancia = 244.0 / max(1.0, np.percentile(l, 99.5))
    x = x * ganancia * np.array([1.02, 1.0, 0.98])
    return np.clip(x, 0, 255).astype(np.uint8)


# ---------------------------------------------------------------- mano y celular
class Celular:
    def __init__(self, escala=0.90):
        # mano_c (10/12): misma mano y mismo celular, con el pulgar en el borde (mano_a tenía el pulgar fijo sobre «Negra»
        # y no podía tocar «Blanca»; Roma, ronda 2). Los toques se ven como en una grabación con toques visibles.
        im = np.array(Image.open(os.path.join(T5, "mano_c.png")).convert("RGB"))
        x = im.astype(np.int32)
        R, G, B = x[..., 0], x[..., 1], x[..., 2]
        verde = ((G > 150) & (R < 150) & (B < 150) & (G - np.maximum(R, B) > 50)).astype(np.uint8) * 255
        blanco = ((np.minimum(np.minimum(R, G), B) > 236) & ((np.maximum(np.maximum(R, G), B) - np.minimum(np.minimum(R, G), B)) < 16))
        fondo = blanco.astype(np.uint8)
        n, lab, st, _ = cv2.connectedComponentsWithStats(fondo)          # solo el blanco conectado con el borde
        borde = set(np.unique(np.concatenate([lab[0], lab[-1], lab[:, 0], lab[:, -1]]))) - {0}
        fondo = np.isin(lab, list(borde)).astype(np.uint8) * 255
        # borde de la mano: comer 2 px del fondo blanco para que no quede un halo claro sobre el piso
        fondo = cv2.dilate(fondo, np.ones((5, 5), np.uint8))
        alfa = 255 - cv2.GaussianBlur(fondo, (0, 0), 1.0)
        # pantalla verde: mate suave (los píxeles mezcla de pulgar y verde pasan a mezcla de pulgar y pantalla)
        dif = (G - np.maximum(R, B)).astype(np.float32)
        cerca = cv2.dilate(verde, np.ones((9, 9), np.uint8)) > 0
        suave = np.clip((dif - 12.0) / 40.0, 0, 1) * cerca
        verde = np.maximum(verde.astype(np.float32) / 255, suave)
        verde = (verde * 255).astype(np.uint8)
        im2 = im.copy().astype(np.float32)
        im2[..., 1] = np.where(cerca, np.minimum(G, np.maximum(R, B)), G)   # sin reflejo verde en el borde
        im2 = np.clip(im2 * 0.93, 0, 255)                                 # luz del piso (más tenue que la foto generada)
        self.s = escala
        self.rgb = cv2.resize(im2.astype(np.uint8), None, fx=escala, fy=escala, interpolation=cv2.INTER_AREA)
        self.alfa = cv2.resize(alfa, None, fx=escala, fy=escala, interpolation=cv2.INTER_AREA).astype(np.float32) / 255
        self.verde = cv2.resize(verde, None, fx=escala, fy=escala, interpolation=cv2.INTER_AREA).astype(np.float32) / 255
        self.pant = PANTALLA * escala
        self.cap = {k: np.array(Image.open(os.path.join(T4, f"color_{k}.png")).convert("RGB")) for k in ("blanca", "negra")}

    def capa(self, estado, toque=None, u_toque=0.0):
        """RGB + alfa del celular en su propio lienzo, con la captura real en la pantalla y, si hay, el toque."""
        cap = self.cap[estado].copy()
        if toque is not None and u_toque > 0:
            cx, cy = BOTON[toque]
            v = 1 - u_toque                                   # 0 en el toque → 1 a los 0,30 s
            punto = cap.copy(); cv2.circle(punto, (cx, cy), 52, (200, 204, 210), -1, lineType=cv2.LINE_AA)
            k = 0.62 * (1 - v) ** 0.7
            cap = (cap.astype(np.float32) * (1 - k) + punto.astype(np.float32) * k).astype(np.uint8)
            aro = cap.copy(); cv2.circle(aro, (cx, cy), int(52 + 130 * v), (150, 196, 232), 9, lineType=cv2.LINE_AA)
            k = 0.75 * (1 - v)
            cap = (cap.astype(np.float32) * (1 - k) + aro.astype(np.float32) * k).astype(np.uint8)
        h, w = self.rgb.shape[:2]
        src = np.float32([[0, 0], [cap.shape[1], 0], [cap.shape[1], cap.shape[0]], [0, cap.shape[0]]])
        M = cv2.getPerspectiveTransform(src, self.pant)
        pant = cv2.warpPerspective(cap, M, (w, h), flags=cv2.INTER_AREA)
        g = self.verde[..., None]
        rgb = self.rgb.astype(np.float32) * (1 - g) + pant.astype(np.float32) * g
        return rgb, self.alfa


def pegar_celular(a, rgb, alfa, x0, y0, blur_y=0):
    h, w = alfa.shape
    if blur_y > 1:
        L = int(blur_y) | 1
        rgb = cv2.blur(rgb, (1, L)); alfa = cv2.blur(alfa, (1, L))
    out = a.astype(np.float32)
    # sombra suave sobre el piso
    sh = cv2.GaussianBlur(alfa, (0, 0), 26) * 0.32
    for (capa_a, capa_rgb, dx, dy) in ((sh, None, 34, 48), (alfa, rgb, 0, 0)):
        X0, Y0 = x0 + dx, y0 + dy
        xa, ya, xb, yb = max(0, X0), max(0, Y0), min(W, X0 + w), min(H, Y0 + h)
        if xb <= xa or yb <= ya: continue
        al = capa_a[ya - Y0:yb - Y0, xa - X0:xb - X0][..., None]
        if capa_rgb is None:
            out[ya:yb, xa:xb] *= (1 - al)
        else:
            out[ya:yb, xa:xb] = out[ya:yb, xa:xb] * (1 - al) + capa_rgb[ya - Y0:yb - Y0, xa - X0:xb - X0] * al
    return np.clip(out, 0, 255).astype(np.uint8)


# ---------------------------------------------------------------- poses
def pose(img, zoom=1.0, rot=0.0, cx=0.5, cy=0.5):
    M = cv2.getRotationMatrix2D((cx * W, cy * H), rot, zoom)
    M[0, 2] += W / 2 - cx * W; M[1, 2] += H / 2 - cy * H
    return cv2.warpAffine(img, M, (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT_101)


def caida(img, k, n=3):
    """La remera «cae» sobre el piso: 3 cuadros de desenfoque vertical y escala que baja a 1."""
    if k >= n: return img
    u = 1 - k / n
    a = pose(img, 1 + 0.05 * u, 0, 0.5, 0.6)
    L = int(60 * u) | 1
    return cv2.blur(a, (1, L)) if L > 2 else a


def render(salida):
    P = {"bf": neutro(plato("blanca_frente_estudio.jpg")),
         "be": neutro(plato("blanca_espalda_estudio.jpg", y0=90)),
         "ne": neutro(plato("negra_espalda_estudio.jpg", y0=40)),
         "mb": macro("blanca_frente_detalle_estampado.jpg", 640, 1180, 760),
         "mn": macro("negra_frente_detalle_estampado.jpg", 650, 1120, 760)}
    # 10/12 (Roma): precio y selector dentro de la zona segura (y ≥ 300) y el celular entero en cuadro.
    # Celular a 1,15: precio en y ≈ 312, selector en y ≈ 446, borde superior en y ≈ 74; las remeras bajan 170 px.
    cel = Celular(1.15)
    CX0, CY0 = 336, -294
    BAJA = 170
    PC = {"bf": neutro(plato_bajo("blanca_frente_estudio.jpg", BAJA)),
          "be": neutro(plato("blanca_espalda_estudio.jpg", y0=90 + BAJA)),
          "ne": neutro(plato("negra_espalda_estudio.jpg", y0=40 + BAJA + 160))}   # el ROCCÉ de la negra queda abajo del celular
    # cambios con cada toque: (t, estado en pantalla, botón tocado, piso)
    TOQUES = [(0.00, "blanca", None, "bf"), (0.37, "negra", "Negra", "ne"), (1.00, "blanca", "Blanca", "be"),
              (1.63, "negra", "Negra", "ne"), (2.30, "blanca", "Blanca", "bf")]
    # stop motion (desde 2,97 s): (duración en cuadros, foto, zoom, giro, cx, cy)
    STOP = [(9, "bf", 1.00, 0, .5, .55), (3, "bf", 1.00, -5, .5, .55), (3, "bf", 1.00, -10, .5, .55),
            (9, "be", 1.00, 0, .5, .5), (3, "be", 1.25, 4, .5, .45), (9, "be", 1.55, 7, .5, .43),
            (9, "ne", 1.00, 0, .5, .5), (3, "ne", 1.25, -5, .5, .48), (9, "ne", 1.50, -8, .5, .47),
            (3, "mb", 1.00, 0, .5, .5), (3, "mb", 1.12, 4, .5, .5), (9, "mb", 1.20, 7, .5, .5),
            (3, "mn", 1.00, 0, .5, .5), (9, "mn", 1.15, -5, .5, .5),
            (3, "bf", 1.0, 0, .5, .55), (3, "ne", 1.0, 0, .5, .5), (3, "be", 1.0, 0, .5, .5), (3, "bf", 1.0, 0, .5, .55),
            (3, "ne", 1.0, 0, .5, .5), (99, "be", 1.0, 0, .5, .5)]
    N = f(8.0)
    enc = Codificador(salida, crf=16)
    ult = None
    t_sal0, t_sal1 = 2.73, 2.97
    stop_ini = f(t_sal1)
    # índice de pose del stop motion por cuadro
    seq = []
    for p in STOP: seq += [p] * p[0]
    for i in range(N):
        t = i / FPS
        if i < stop_ini:
            j = max(k for k, x in enumerate(TOQUES) if x[0] <= t + 1e-6)
            t0, estado, boton, piso = TOQUES[j]
            a = caida(PC[piso], i - f(t0)) if j > 0 else PC[piso].copy()
            u_t = (t - t0) / 0.30 if boton else 0
            rgb, al = cel.capa(estado, boton, 1 - min(1, u_t) if 0 <= u_t <= 1 else 0)
            if t < t_sal0:
                a = pegar_celular(a, rgb, al, CX0, CY0)
            else:                                               # la mano se va hacia arriba
                u = suave((t - t_sal0) / (t_sal1 - t_sal0))
                a = pegar_celular(a, rgb, al, int(CX0 + 120 * u), int(CY0 - 1250 * u), blur_y=80 * np.sin(np.pi * u))
        else:
            _, fn, z, r, cx, cy = seq[min(i - stop_ini, len(seq) - 1)]
            a = pose(P[fn], z, r, cx, cy)
            if seq[min(i - stop_ini, len(seq) - 1)][0] == 99:      # pose final: empuje lento
                k = i - stop_ini - sum(p[0] for p in STOP[:-1])
                a = pose(P[fn], 1 + 0.04 * suave(k / 30), 0, .5, .5)
        a = grano(a, 2.4, i)
        if i >= stop_ini:                                       # con el celular en cuadro no hay etiqueta
            a = etiqueta_album(a, TRACK, alfa=0.9, color=(255, 255, 255) if seq[min(i - stop_ini, len(seq) - 1)][1] in ("ne", "mn") else NOCHE)
        enc.poner(a); ult = a
    for k in range(N_CIERRE):
        enc.poner(grano(cierre(k, TRACK, desde=ult), 2.0, N + k))
    NT = N + N_CIERRE
    dur = NT / FPS
    est = np.zeros((int(dur * SR) + SR, 2))
    mus = audio_ref(REF, 0.0, N / FPS)
    nf = int(0.25 * SR); mus[-nf:] *= np.linspace(1, 0, nf)[:, None]
    est[:len(mus)] += mus * 0.9
    x = np.zeros(len(est))
    t_c = N / FPS
    golpe(x, t_c, g=0.45, f0=50, caida=0.8)
    brillo(x, t_c + 0.4, g=0.09, dur=1.6)
    colchon(x, t_c - 0.3, dur, [98.0, 146.83, 196.0, 246.94, 293.66], g=0.24, ataque=0.4, suelta=0.9)
    est[:, 0] += x; est[:, 1] += x
    est = est[:int(dur * SR)]
    wav = salida + ".wav"
    m = masterizar(est, wav)
    enc.cerrar(wav); os.remove(wav)
    json.dump(dict(cuadros=NT, sonoridad=m, higgsfield="mano con celular: gpt_image_2_6, 0,75 créd. (2 variantes, 1,5)",
                   capturas="rocce.shop/products/founders-privee-2026, 09/12 ~17:15 UTC"), open(salida + ".json", "w"), indent=1)
    print("listo", salida, NT, m)


if __name__ == "__main__":
    render(sys.argv[1])
