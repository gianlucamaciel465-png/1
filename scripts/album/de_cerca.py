# Álbum Roccé · Track 04 «De cerca» (09/12/2026). Referencia de Gianluca: Reel DfpJtO0RrJ1 (OFFSEN «afterlove»): remera
# flotando en un estudio blanco, el bordado que se cose solo en macro, vuelta atrás y cierre de colección. «Una barbaridad
# visual… 100 % para venta. Quiero uno así.» Mismos tiempos y misma música que la referencia (permiso del 09/12).
# - Estudio: imagen generada en Higgsfield (gpt_image_2_6) y movimiento con Higgsfield (Hailuo 2.3, 1080p) a partir de la
#   remera REAL recortada (scripts/album/estudio_flotante.py). 11,5 créditos en total. El estampado del pecho del clip se
#   reemplaza cuadro a cuadro por el real (la IA lo ablanda).
# - Macros: fotos y tomas reales (PRODUCTO/blanca_frente_detalle_estampado.jpg, IMG_7859 a los 4,5 s); el bordado vuelve
#   a aparecer puntada por puntada sobre la tela real (scripts/album/bordado.py).
# Uso: python3 scripts/album/de_cerca.py SALIDA.mp4
import sys, os, json, subprocess
sys.path.insert(0, os.path.dirname(__file__))
from comun_album import *
from bordado import mascara, limpiar_componentes, tela_sin_bordado, Bordado, destello
from fotos import srgb

REF = os.path.join(RAIZ, "TRABAJO/ads3/refs/RDfpJtO0RrJ1.mp4")
T4 = os.path.join(RAIZ, "TRABAJO/ads3/t04")
TRACK = 4
N_CIERRE = 78
PRECIO, ANTES = "$48.750", "$65.000"          # rocce.shop/products/founders-privee-2026, leído el 09/12/2026


def f(t): return round(t * FPS)


# ---------------------------------------------------------------- clip de Higgsfield (24 fps) con el pecho real
def cargar_clip():
    b = subprocess.run(["ffmpeg", "-v", "error", "-i", os.path.join(T4, "hf_flotante.mp4"), "-f", "rawvideo",
                        "-pix_fmt", "rgb24", "-"], capture_output=True, check=True).stdout
    return np.frombuffer(b, np.uint8).reshape(-1, H, W, 3)


class PechoReal:
    """Capa del estampado real del pecho (de la macro), para pegarla sobre el pecho de la remera del clip."""

    def __init__(self):
        img = np.ascontiguousarray(srgb(os.path.join(RAIZ, "PRODUCTO/blanca_frente_detalle_estampado.jpg"))[..., :3])
        m = cv2.bitwise_or(limpiar_componentes(mascara(img, "oscuro", 105), 150), limpiar_componentes(mascara(img, "celeste", 14), 300))
        ys, xs = np.nonzero(m)
        y0, y1, x0, x1 = ys.min() - 6, ys.max() + 7, xs.min() - 6, xs.max() + 7
        al = cv2.GaussianBlur(cv2.dilate(m, np.ones((3, 3), np.uint8)), (0, 0), 1.0)[y0:y1, x0:x1]
        self.rgba = np.dstack([img[y0:y1, x0:x1], al])
        self.w = x1 - x0

    def seguir(self, clip):
        """Centro y ancho del estampado en cada cuadro del clip (texto oscuro del pecho, sin la etiqueta del cuello),
        suavizados en el tiempo para que la capa real no tiemble."""
        pos = []
        for a in clip:
            x = a.astype(np.float32)
            l = 0.2126 * x[..., 0] + 0.7152 * x[..., 1] + 0.0722 * x[..., 2]
            RX0, RY0, RX1, RY1 = 615, 585, 800, 740
            ys, xs = np.nonzero(l[RY0:RY1, RX0:RX1] < 115)
            if len(xs) < 30: pos.append(pos[-1] if pos else (690, 650, 85)); continue
            bx0, bx1 = np.percentile(xs, 0.5), np.percentile(xs, 99.5)
            by0, by1 = np.percentile(ys, 0.5), np.percentile(ys, 99.5)
            pos.append((RX0 + (bx0 + bx1) / 2, RY0 + (by0 + by1) / 2, bx1 - bx0))
        p = np.array(pos, np.float64)
        k = np.ones(7) / 7
        lisa = np.stack([np.convolve(np.pad(p[:, j], 3, mode="edge"), k, mode="valid") for j in range(3)], axis=1)
        self.pista = lisa
        return lisa

    def aplicar(self, a, k):
        cx, cy, ancho = self.pista[k]
        a = a.copy()
        x = a.astype(np.float32)
        l = 0.2126 * x[..., 0] + 0.7152 * x[..., 1] + 0.0722 * x[..., 2]
        hw, hh = ancho * 0.62, ancho * 0.36
        RX0, RX1, RY0, RY1 = int(cx - hw), int(cx + hw), int(cy - hh), int(cy + hh)
        reg = (l[RY0:RY1, RX0:RX1] < 165).astype(np.uint8) * 255
        # borrar el estampado del clip (convolución normalizada sobre la tela vecina)
        mk = np.zeros(l.shape, np.uint8); mk[RY0:RY1, RX0:RX1] = cv2.dilate(reg, np.ones((7, 7), np.uint8))
        wgt = (mk == 0).astype(np.float32)
        num = cv2.GaussianBlur(x * wgt[..., None], (0, 0), 6); den = cv2.GaussianBlur(wgt, (0, 0), 6)[..., None]
        lleno = num / np.maximum(den, 1e-3)
        al = cv2.GaussianBlur(mk.astype(np.float32) / 255, (0, 0), 1.5)[..., None]
        x = x * (1 - al) + lleno * al
        a = np.clip(x, 0, 255).astype(np.uint8)
        esc = ancho * 1.0 / self.w
        capa = cv2.resize(self.rgba, (max(8, int(self.rgba.shape[1] * esc)), max(4, int(self.rgba.shape[0] * esc))),
                          interpolation=cv2.INTER_AREA)
        capa = cv2.GaussianBlur(capa, (0, 0), 0.45)
        capa[..., :3] = np.clip(capa[..., :3].astype(np.float32) + 18, 0, 255).astype(np.uint8)   # luz del estudio
        return pegar(a, capa, cx, cy, alfa=0.95)


def clip_t(clip, pecho, t, cache={}):
    k = min(len(clip) - 1, int(round(t * 24)))
    if k not in cache: cache[k] = pecho.aplicar(clip[k], k)
    return cache[k]


# ---------------------------------------------------------------- macros con bordado
class Macro:
    def __init__(self, img, piezas, zona_libre):
        """piezas: lista de (nombre, máscara). La tela base se arma sin ninguna de las piezas."""
        self.img = img
        todo = np.zeros(img.shape[:2], np.uint8)
        for _, m in piezas: todo = cv2.bitwise_or(todo, m)
        self.base, _ = tela_sin_bordado(img, cv2.dilate(todo, np.ones((5, 5), np.uint8)), zona_libre=zona_libre)
        self.B = {n: Bordado(img, cv2.dilate(m, np.ones((5, 5), np.uint8)), solape=0.35 if n != "estrella" else 0.0)
                  for n, m in piezas}

    def cuadro(self, prog, ventana, glint=True):
        """prog: {pieza: p}; ventana: (cx, cy, ancho) en la imagen. Devuelve 1080×1920."""
        cx, cy, ww = ventana
        hh = ww * 16 / 9
        x0, y0 = int(max(0, cx - ww / 2 - 40)), int(max(0, cy - hh / 2 - 40))
        x1, y1 = int(min(self.img.shape[1], cx + ww / 2 + 40)), int(min(self.img.shape[0], cy + hh / 2 + 40))
        fb = self.base[y0:y1, x0:x1].astype(np.float32)
        glints = []
        for n, B in self.B.items():
            p = prog.get(n, 0.0)
            if p <= 0: continue
            a = cv2.GaussianBlur(B.alfa(p)[y0:y1, x0:x1].astype(np.float32), (0, 0), 1.6)[..., None]   # borde suave: sin escalones al ampliar (Roma, 10/12)
            fb = fb * (1 - a) + B.img[y0:y1, x0:x1] * a
            if glint and 0 < p < 1: glints += [(gx - x0, gy - y0) for gx, gy in B.frente(p)]
        for gx, gy in glints: fb = destello(fb, gx, gy, r=int(ww / 70))
        s = W / ww
        M = np.float32([[s, 0, W / 2 - (cx - x0) * s], [0, s, H / 2 - (cy - y0) * s]])
        return cv2.warpAffine(np.clip(fb, 0, 255).astype(np.uint8), M, (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT)


def macro_frente():
    img = np.ascontiguousarray(srgb(os.path.join(RAIZ, "PRODUCTO/blanca_frente_detalle_estampado.jpg"))[..., :3])
    osc = limpiar_componentes(mascara(img, "oscuro", 105), 150)
    cel = limpiar_componentes(mascara(img, "celeste", 14), 300)
    roc = osc.copy(); roc[1215:] = 0
    tag = osc.copy(); tag[:1215] = 0
    return Macro(img, [("rocce", roc), ("frase", tag), ("estrella", cel)], (150, 700))


def macro_espalda(x0=950, x1=2750):
    p = os.path.join(T4, "7859_4.5.png")
    img = np.array(Image.open(p).convert("RGB"))[:, x0:x1].copy()               # espalda (4K horizontal), alto entero
    x = img.astype(np.float32)
    luma = 0.2126 * x[..., 0] + 0.7152 * x[..., 1] + 0.0722 * x[..., 2]
    letras = ((luma < 75).astype(np.uint8) * 255)
    letras[:650] = 0; letras[1100:] = 0                    # solo la fila de ROCCÉ
    letras = limpiar_componentes(cv2.morphologyEx(letras, cv2.MORPH_CLOSE, np.ones((5, 5), np.uint8)), 300)
    letras = cv2.dilate(letras, np.ones((15, 15), np.uint8))   # incluye el pespunte blanco alrededor de cada letra
    # cursiva celeste con histéresis: semillas claras (B−R > 34) que crecen hacia lo menos saturado (B−R > 25) del bordado;
    # la tela a la sombra (luz de día nublado) llega a B−R ≈ 22, por eso no se usa un solo umbral bajo
    # relativo a la tela de alrededor: del lado en sombra la tela y la cursiva son menos azules
    br = x[..., 2] - x[..., 0]
    chico = cv2.resize(br, (br.shape[1] // 4, br.shape[0] // 4), interpolation=cv2.INTER_AREA)
    # apertura morfológica (kernel mayor que el trazo): saca la cursiva y deja el azul propio de la tela en cada zona
    ker = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (21, 21))
    fondo = cv2.morphologyEx(chico, cv2.MORPH_OPEN, ker)
    fondo = cv2.resize(cv2.GaussianBlur(fondo, (0, 0), 4), (br.shape[1], br.shape[0]), interpolation=cv2.INTER_LINEAR)
    dif = br - fondo
    fuerte = limpiar_componentes((((dif > 16) | (br > 34)) & (luma > 90)).astype(np.uint8) * 255, 400)
    debil = ((dif > 8) & (luma > 80)).astype(np.uint8) * 255
    cel = fuerte.copy()
    for _ in range(6): cel = cv2.bitwise_or(cel, cv2.dilate(cel, np.ones((5, 5), np.uint8)) & debil)
    cel = cv2.morphologyEx(cel, cv2.MORPH_CLOSE, np.ones((7, 7), np.uint8))
    cel[:700] = 0
    return Macro(img, [("rocce", letras), ("cursiva", cel)], (1650, 1950))


# ---------------------------------------------------------------- transiciones
def zoom_blur(a, fuerza, cx=W / 2, cy=H / 2, n=7):
    if fuerza <= 0.002: return a
    acc = np.zeros(a.shape, np.float32)
    for i in range(n):
        s = 1 + fuerza * i / (n - 1)
        M = cv2.getRotationMatrix2D((cx, cy), 0, s)
        acc += cv2.warpAffine(a, M, (W, H), borderMode=cv2.BORDER_REFLECT)
    return (acc / n).astype(np.uint8)


def barrido_h(a, dx, blur):
    M = np.float32([[1, 0, dx], [0, 1, 0]])
    b = cv2.warpAffine(a, M, (W, H), borderMode=cv2.BORDER_REFLECT)
    L = int(blur) | 1
    return cv2.blur(b, (L, 1)) if L > 2 else b


def interp(k0, k1, u):
    u = suave(u)
    return tuple(a + (b - a) * u for a, b in zip(k0, k1))


# ---------------------------------------------------------------- títulos del cierre de colección
def capa_titulos():
    roc = texto("ROCCÉ", fuente("garamond", 120, 500), NOCHE, tracking=38)
    col = texto("FOUNDERS PRIVÉE 2026", fuente("tight", 30, 600), NOCHE, tracking=8)
    est = texto("★", ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 34), (150, 196, 232))
    pre = texto(PRECIO, fuente("tight", 46, 700), NOCHE, tracking=1)
    ant = texto(ANTES, fuente("tight", 36, 500), (86, 94, 104), tracking=1)
    y = ant.shape[0] // 2 + 2
    ant[y - 1:y + 2, 4:-4, :3] = (86, 94, 104); ant[y - 1:y + 2, 4:-4, 3] = 255     # tachado
    return roc, col, est, pre, ant


def titulos(a, k, capas):
    roc, col, est, pre, ant = capas
    u = suave(k / 10)
    pegar(a, roc, 540, 350 + 14 * (1 - u), alfa=u)         # todo entre y 300 y 1200 (Roma, 10/12)
    u2 = suave((k - 6) / 10)
    pegar(a, col, 540, 432, alfa=u2)
    u3 = suave((k - 14) / 10)
    anchos = pre.shape[1] + 26 + ant.shape[1]
    pegar(a, pre, 540 - anchos / 2 + pre.shape[1] / 2, 500, alfa=u3)
    pegar(a, ant, 540 + anchos / 2 - ant.shape[1] / 2, 504, alfa=u3)
    return a


# ---------------------------------------------------------------- montaje
def render(salida):
    clip = cargar_clip(); pecho = PechoReal(); pecho.seguir(clip)
    MF, ME = macro_frente(), macro_espalda()
    enc = Codificador(salida, crf=16)
    caps = capa_titulos()
    ult = None
    N = f(10.52)
    # ventanas (cx, cy, ancho) en cada macro
    F_ROC0, F_ROC1 = (520, 1060, 760), (1130, 1040, 700)
    F_TAG0, F_TAG1 = (560, 1290, 820), (980, 1320, 760)
    F_EST0, F_EST1 = (600, 1330, 640), (600, 1325, 560)
    E_ROC0, E_ROC1 = (650, 900, 880), (1150, 890, 840)
    E_CUR0, E_CUR1 = (700, 1170, 880), (1150, 1200, 840)
    for i in range(N):
        t = i / FPS
        etiqueta = True
        if t < 0.43:                                          # A: la remera flota
            a = clip_t(clip, pecho, 0.5 + t)
            a = zoom_blur(a, 0.0)
        elif t < 0.53:                                        # W1: latigazo hacia el pecho
            u = (t - 0.43) / 0.10
            if u < 0.5:
                a = clip_t(clip, pecho, 0.93); a = zoom_blur(cv2.warpAffine(a, cv2.getRotationMatrix2D((690, 640), 0, 1 + 2.5 * u), (W, H)), 0.25 * u * 2, 540, 960)
            else:
                a = MF.cuadro({}, F_ROC0); a = zoom_blur(a, 0.25 * (1 - u) * 2)
        elif t < 2.40:                                        # B: ROCCÉ se cose
            u = (t - 0.53) / 1.87
            a = MF.cuadro({"rocce": 0.02 + u * 1.05}, interp(F_ROC0, F_ROC1, u))
        elif t < 3.40:                                        # C: la frase
            u = (t - 2.40) / 1.0
            a = MF.cuadro({"rocce": 1.2, "frase": 0.02 + u * 1.08}, interp(F_TAG0, F_TAG1, u))
        elif t < 4.37:                                        # D: la estrella celeste, al final
            u = (t - 3.40) / 0.97
            a = MF.cuadro({"rocce": 1.2, "frase": 1.2, "estrella": u * 1.15}, interp(F_EST0, F_EST1, u))
        elif t < 4.53:                                        # W2: latigazo hacia atrás
            u = (t - 4.37) / 0.16
            if u < 0.5:
                a = MF.cuadro({"rocce": 1.2, "frase": 1.2, "estrella": 1.2}, F_EST1, glint=False)
                a = zoom_blur(cv2.warpAffine(a, cv2.getRotationMatrix2D((540, 960), 0, 1 / (1 + 1.2 * u)), (W, H), borderMode=cv2.BORDER_REFLECT), 0.3 * u * 2)
            else:
                a = zoom_blur(clip_t(clip, pecho, 2.0), 0.3 * (1 - u) * 2)
        elif t < 5.50:                                        # E: flota, la cámara se acerca
            a = clip_t(clip, pecho, 2.0 + (t - 4.53))
        elif t < 5.70:                                        # W3: barrido hacia la espalda
            u = (t - 5.50) / 0.20
            if u < 0.5:
                a = barrido_h(clip_t(clip, pecho, 2.97), -W * 0.6 * u * 2, 120 * u * 2)
            else:
                a = barrido_h(ME.cuadro({}, E_ROC0), W * 0.6 * (1 - u) * 2, 120 * (1 - u) * 2)
        elif t < 7.10:                                        # F: ROCCÉ de la espalda
            u = (t - 5.70) / 1.40
            a = ME.cuadro({"rocce": 0.02 + u * 1.05}, interp(E_ROC0, E_ROC1, u))
        elif t < 8.70:                                        # G: la cursiva celeste
            u = (t - 7.10) / 1.60
            a = ME.cuadro({"rocce": 1.2, "cursiva": 0.02 + u * 1.06}, interp(E_CUR0, E_CUR1, u))
        elif t < 9.00:                                        # W4: alejamiento
            u = (t - 8.70) / 0.30
            if u < 0.5:
                a = ME.cuadro({"rocce": 1.2, "cursiva": 1.2}, (E_CUR1[0], E_CUR1[1], E_CUR1[2] * (1 + 0.6 * u)), glint=False)
                a = zoom_blur(a, 0.25 * u * 2)
            else:
                a = zoom_blur(clip_t(clip, pecho, 2.45), 0.25 * (1 - u) * 2)
        else:                                                 # H: cierre de colección con precio
            k = i - f(9.00)
            a = clip_t(clip, pecho, 2.45 - (t - 9.00)).copy()      # el clip al revés: la cámara se aleja
            a = cv2.copyMakeBorder(a[:H - 120], 120, 0, 0, 0, cv2.BORDER_REPLICATE)   # la remera baja 120 px: lugar para el título
            a = titulos(a, k, caps); etiqueta = False
        a = grano(a, 2.2, i)
        en_macro = 0.48 <= t < 4.45 or 5.60 <= t < 8.85              # en los macros la etiqueta tapaba las letras (Roma, 10/12)
        if etiqueta and not en_macro: a = etiqueta_album(a, TRACK, alfa=0.9, color=NOCHE)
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
    json.dump(dict(cuadros=NT, sonoridad=m, higgsfield=dict(estudio="gpt_image_2_6 (0,75 créd. c/u, 2 variantes)",
                   movimiento="minimax_hailuo 2.3 1080p 6 s (10 créd.)")), open(salida + ".json", "w"), indent=1)
    print("listo", salida, NT, m)


if __name__ == "__main__":
    if len(sys.argv) > 2 and sys.argv[2] == "prueba":           # hoja de prueba de las macros
        MF, ME = macro_frente(), macro_espalda()
        ims = [MF.cuadro({"rocce": 0.5}, (820, 1050, 760)), MF.cuadro({"rocce": 1.2, "frase": 1.2, "estrella": 0.5}, (600, 1330, 520)),
               ME.cuadro({"rocce": 0.5}, (900, 900, 880)), ME.cuadro({"rocce": 1.2, "cursiva": 0.5}, (900, 1170, 880)),
               ME.cuadro({}, (900, 1080, 1200))]
        Image.fromarray(np.hstack([cv2.resize(x, (324, 576)) for x in ims])).save(sys.argv[1])
    else:
        render(sys.argv[1])
