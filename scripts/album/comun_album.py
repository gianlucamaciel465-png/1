# Álbum Roccé «Founders Privée 2026» (09/12/2026). Gianluca: piezas profesionales y correlativas, como un álbum de músico,
# todas atadas al mundo Roccé, para hypear la placa y el FOMO de no tenerla. Sistema común a todos los tracks:
# - tipografía y colores de rocce.shop (EB Garamond + Inter Tight; azul noche, blanco roto, celeste gris), medidos el 09/12;
# - cierre con la placa real (foto de rocce.shop) y una línea verdadera de la ficha vigente, distinta en cada track;
# - número de track chico, como en el lanzamiento de un disco.
import os, sys, subprocess
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "fomo"))
from comun import W, H, FPS, SR, Codificador, suave, grano, golpe, tic, barrido, brillo, colchon, medir

RAIZ = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
F_DIR = os.path.join(RAIZ, "scripts/fuentes")
NOCHE, NOCHE2 = (12, 22, 34), (17, 31, 48)          # fondos oscuros de rocce.shop
BLANCO_ROTO, CELESTE, GRIS_CEL = (250, 250, 247), (222, 231, 238), (165, 178, 187)
PLACA = os.path.join(RAIZ, "TRABAJO/ads2/rcs-placa.jpg")  # rocce.shop/cdn/shop/t/15/assets/rcs-placa.webp
# Línea de cierre por track (todas salen de la ficha de rocce.shop del 09/12 o de lo confirmado por Gianluca).
LINEAS = {1: "La placa Founders.", 2: "Give history your name.", 3: "Viene con cada remera.",
          4: "Tu número, en El Registro.", 5: "Desde el comienzo.", 6: "Elegí la tuya.",
          7: "En El Registro:\nnúmero, nombre y proyecto.",
          8: "so f★cking close.", 9: "La primera remera de Roccé."}
# 10/12: 08 «Costa» y 09 «Forma». Las dos líneas salen de la ficha de Shopify leída el 10/12 («Frente: ROCCÉ y
# «so f★cking close.»» y «La primera remera de Roccé.»).
# 10/12 (Roma): «Tu número, para siempre.» y «Número, nombre y proyecto.» debajo de una placa sin número se leían como placa
# numerada o grabada. El número, el nombre y el proyecto viven en El Registro (rocce.shop: «TU NÚMERO · Permanente, en El
# Registro», «TU LUGAR EN EL REGISTRO · Opcional · número, nombre y proyecto»). Orden nuevo: 05 Frases, 06 Del scroll.
_fc = {}
_PL = {}


def fuente(nombre, size, peso=None):
    k = (nombre, size, peso)
    if k not in _fc:
        ruta = {"garamond": "EBGaramond[wght].ttf", "garamond_i": "EBGaramond-Italic[wght].ttf",
                "tight": "InterTight[wght].ttf", "anton": "Anton-Regular.ttf"}[nombre]
        f = ImageFont.truetype(os.path.join(F_DIR, ruta), size)
        if peso is not None:
            try: f.set_variation_by_axes([peso])
            except Exception: pass
        _fc[k] = f
    return _fc[k]


def texto(t, f, color=(255, 255, 255), tracking=0, alfa=255):
    """Capa RGBA justa para el texto, con espaciado entre letras (px)."""
    tmp = ImageDraw.Draw(Image.new("L", (1, 1)))
    anchos = [tmp.textlength(c, font=f) for c in t]
    w = int(sum(anchos) + tracking * max(0, len(t) - 1)) + 8
    asc, desc = f.getmetrics()
    im = Image.new("RGBA", (max(w, 1), asc + desc + 8), (0, 0, 0, 0))
    d = ImageDraw.Draw(im); x = 4
    for c, aw in zip(t, anchos):
        d.text((x, 4), c, font=f, fill=color + (alfa,)); x += aw + tracking
    return np.array(im)


def pegar(base, rgba, cx, cy, alfa=1.0, escala=1.0):
    """Pega una capa RGBA centrada en (cx, cy) sobre base (uint8 RGB), con opacidad y escala."""
    if escala != 1.0:
        h, w = rgba.shape[:2]
        rgba = cv2.resize(rgba, (max(1, int(w * escala)), max(1, int(h * escala))), interpolation=cv2.INTER_AREA)
    h, w = rgba.shape[:2]
    x0, y0 = int(round(cx - w / 2)), int(round(cy - h / 2))
    X0, Y0, X1, Y1 = max(0, x0), max(0, y0), min(base.shape[1], x0 + w), min(base.shape[0], y0 + h)
    if X1 <= X0 or Y1 <= Y0: return base
    c = rgba[Y0 - y0:Y1 - y0, X0 - x0:X1 - x0].astype(np.float32)
    a = c[..., 3:4] / 255.0 * alfa
    b = base[Y0:Y1, X0:X1].astype(np.float32)
    base[Y0:Y1, X0:X1] = (b * (1 - a) + c[..., :3] * a).astype(np.uint8)
    return base


def placa_frente():
    """Frente de la placa enderezado: la foto de rocce.shop viene en leve perspectiva, cortada a la izquierda y con una
    mancha violeta abajo a la derecha. Se lleva el celeste a un rectángulo (homografía por sus 4 esquinas), se recorta
    adentro del marco y se borra la mancha con inpainting. Letras y proporciones quedan como en la foto."""
    im = np.array(Image.open(PLACA).convert("RGB"))
    esq = np.float32([[26, 0], [1799, 68], [1755, 870], [0, 919]])      # medidas el 09/12 sobre rcs-placa.jpg
    ww, hh = 1780, 860
    M = cv2.getPerspectiveTransform(esq, np.float32([[0, 0], [ww, 0], [ww, hh], [0, hh]]))
    r = cv2.warpPerspective(im, M, (ww, hh), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
    m = int(0.022 * ww); r = r[m:hh - m, m:ww - m]
    hsv = cv2.cvtColor(r, cv2.COLOR_RGB2HSV)
    h2, w2 = r.shape[:2]
    mancha = np.zeros((h2, w2), np.uint8)
    zona = (slice(int(h2 * 0.75), h2), slice(int(w2 * 0.70), w2))
    sub = hsv[zona]
    mancha[zona] = (((sub[..., 0] > 125) | (sub[..., 0] < 8)) & (sub[..., 1] > 25)).astype(np.uint8) * 255
    mancha = cv2.dilate(mancha, np.ones((9, 9), np.uint8))
    if mancha.any(): r = cv2.inpaint(r, mancha, 9, cv2.INPAINT_TELEA)
    return r


def placa_rgba(ancho=900, radio=0.025):
    """Frente de la placa con esquinas apenas redondeadas y máscara de lo espejado (para el brillo que pasa)."""
    if "frente" not in _PL: _PL["frente"] = placa_frente()
    im = _PL["frente"]
    s = ancho / im.shape[1]
    im = cv2.resize(im, (ancho, int(im.shape[0] * s)), interpolation=cv2.INTER_AREA)
    hh, ww = im.shape[:2]
    alfa = np.zeros((hh * 4, ww * 4), np.uint8); rr = int(radio * ww * 4)
    cv2.rectangle(alfa, (rr, 0), (ww * 4 - rr, hh * 4), 255, -1); cv2.rectangle(alfa, (0, rr), (ww * 4, hh * 4 - rr), 255, -1)
    for cx, cy in ((rr, rr), (ww * 4 - rr, rr), (rr, hh * 4 - rr), (ww * 4 - rr, hh * 4 - rr)):
        cv2.circle(alfa, (cx, cy), rr, 255, -1)
    alfa = cv2.resize(alfa, (ww, hh), interpolation=cv2.INTER_AREA)
    med = np.median(im.reshape(-1, 3), axis=0)
    esp = np.clip(np.linalg.norm(im.astype(np.float32) - med, axis=2) / 90.0, 0, 1)
    return np.dstack([im, alfa]), esp


def con_brillo(placa, esp, u):
    """Franja de luz diagonal que cruza la placa (u de 0 a 1) y solo enciende lo espejado."""
    h, w = esp.shape
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    pos = (-0.3 + 1.6 * u) * (w + h)
    banda = np.exp(-((xx + yy * 0.6 - pos) / (0.07 * w)) ** 2)
    out = placa.copy().astype(np.float32)
    k = (banda * (0.35 + 0.65 * esp))[..., None]
    out[..., :3] = out[..., :3] + (255 - out[..., :3]) * k * 0.85
    return out.astype(np.uint8)


def etiqueta_album(a, track, alfa=1.0, y=316, color=(255, 255, 255)):   # v07: centro 316, así el tope queda en y ≥ 300
    """«FOUNDERS PRIVÉE 2026» chico a la izquierda, como en un lanzamiento. Sin número de track (Gianluca, 10/12: el orden
    lo llevamos nosotros en el documento, no va en pantalla)."""
    f = fuente("tight", 26, 600)
    izq = texto("FOUNDERS PRIVÉE 2026", f, color, tracking=6)
    if sum(color) > 600:                       # sombra suave solo para texto claro sobre foto
        sombra = np.zeros_like(izq); sombra[..., 3] = (izq[..., 3] * 0.45).astype(np.uint8)
        pegar(a, cv2.GaussianBlur(sombra, (0, 0), 4), 72 + izq.shape[1] / 2, y + 2, alfa)
    pegar(a, izq, 72 + izq.shape[1] / 2, y, alfa)
    return a


def neutralizar(img):
    """Balance de blancos por zona clara (la remera blanca tiene que verse blanca, no crema: Roma, 10/12)."""
    x = img.astype(np.float32); l = x.mean(2); m = l > np.percentile(l, 85)
    med = np.array([x[..., i][m].mean() for i in range(3)])
    return np.clip(x * (med.mean() / med), 0, 255).astype(np.uint8)


NEUTRO_SRC = {"u"}                                   # cuadros con dominante cálida medida (R−B ≈ 30 en la zona clara)


def velo_superior(a, fuerza=0.34, alto=560):
    """Degradé oscuro suave arriba para que la etiqueta blanca se lea sobre cielo o tela clara."""
    g = (np.linspace(1, 0, alto) ** 1.6 * fuerza)[:, None, None]
    a = a.astype(np.float32); a[:alto] *= (1 - g)
    return a.astype(np.uint8)


def linea_con_estrella(t, size, color, estrella=(150, 196, 232)):
    """Línea en Garamond itálica. EB Garamond no tiene «★»: la estrella va en DejaVu y celeste, como en el bordado.
    Sin estrella da exactamente lo mismo que texto(t, garamond_i) (tracks 01–07 sin cambios)."""
    f = fuente("garamond_i", size, 400)
    if "★" not in t: return texto(t, f, color)
    a, b = t.split("★", 1)
    fe = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", int(size * 0.62))
    partes = [texto(a, f, color), texto("★", fe, estrella), texto(b, f, color)]
    h = max(p.shape[0] for p in partes); w = sum(p.shape[1] for p in partes) - 16
    out = np.zeros((h, w, 4), np.uint8); x = 0
    for i, p in enumerate(partes):
        dy = int(h * 0.30) if i == 1 else 0
        hh, ww = p.shape[:2]; hh = min(hh, h - dy)
        sub = out[dy:dy + hh, x:x + ww]; al = p[:hh, ..., 3:4] / 255.0
        sub[..., :3] = (sub[..., :3] * (1 - al) + p[:hh, ..., :3] * al).astype(np.uint8)
        sub[..., 3] = np.maximum(sub[..., 3], p[:hh, ..., 3]); x += ww - 8
    return out


def cierre(k, track, n=78, fondo=NOCHE, desde=None):
    """Cuadro k del cierre común: placa real que entra, brillo que la cruza, etiqueta arriba y la línea del track abajo.
    desde: cuadro previo (RGB) para fundir los 6 primeros cuadros."""
    if "p" not in _PL: _PL["p"] = placa_rgba(900)
    placa, esp = _PL["p"]
    a = np.empty((H, W, 3), np.uint8); a[:] = fondo
    # luz suave detrás de la placa
    yy, xx = np.mgrid[0:H:8, 0:W:8].astype(np.float32)
    halo = np.exp(-(((xx - 540) / 520) ** 2 + ((yy - 700) / 420) ** 2))
    halo = cv2.resize(halo, (W, H))[..., None]
    a = np.clip(a + halo * np.array([20, 30, 42]), 0, 255).astype(np.uint8)
    u = suave(k / 18)
    esc = 1.06 - 0.06 * u
    p = con_brillo(placa, esp, min(1, max(0, (k - 12) / 26))) if 12 <= k <= 40 else placa
    sh = np.zeros((p.shape[0] + 80, p.shape[1] + 80, 4), np.uint8); sh[40:-40, 40:-40, 3] = 150
    sh = cv2.GaussianBlur(sh, (0, 0), 22)
    pegar(a, sh, 540, 712, alfa=u, escala=esc)
    pegar(a, p, 540, 700, alfa=min(1, k / 6), escala=esc)
    eti = texto("FOUNDERS PRIVÉE 2026", fuente("tight", 28, 600), GRIS_CEL, tracking=7)
    pegar(a, eti, 540, 410 - 10 * (1 - suave((k - 6) / 12)), alfa=suave((k - 6) / 12))
    renglones = LINEAS[track].split("\n")
    y0 = 1030 - 22 * (len(renglones) - 1)
    for i, r in enumerate(renglones):
        lin = linea_con_estrella(r, 76, BLANCO_ROTO)
        pegar(a, lin, 540, y0 + 86 * i + 14 * (1 - suave((k - 16) / 14)), alfa=suave((k - 16) / 14))
    if desde is not None and k < 6:
        t = k / 6
        a = (desde.astype(np.float32) * (1 - t) + a.astype(np.float32) * t).astype(np.uint8)
    return a


def audio_ref(ruta, t0=0.0, dur=None):
    """Audio de un Reel de referencia (permiso de Gianluca, 09/12) como arreglo estéreo float a 48 kHz."""
    args = ["ffmpeg", "-v", "error", "-ss", f"{t0:.3f}", "-i", ruta]
    if dur: args += ["-t", f"{dur:.3f}"]
    b = subprocess.run(args + ["-vn", "-ac", "2", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True, check=True).stdout
    return np.frombuffer(b, np.float32).reshape(-1, 2).astype(np.float64)


def masterizar(est, salida, lufs=-14.0, techo=0.79):
    """Estéreo float → WAV a −14 LUFS con limitador sin auto-nivel (techo 0,79 para que el AAC no pase −1 dBTP)."""
    tmp = salida + ".pre.wav"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", "-", tmp],
                   input=est.astype(np.float32).tobytes(), check=True)
    gan = lufs - medir(tmp)["I"]
    for _ in range(3):
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", tmp, "-af",
                        f"volume={gan:.2f}dB,alimiter=limit={techo}:level=false:attack=1:release=60", "-ar", str(SR),
                        "-c:a", "pcm_s24le", salida], check=True)
        d = lufs - medir(salida)["I"]
        if abs(d) < 0.2: break
        gan += d
    os.remove(tmp)
    return medir(salida)
