# Álbum Roccé · Track 04 (09/12/2026): bordado que se cose solo sobre la foto REAL de la prenda (como la referencia
# DfpJtO0RrJ1, pero sin generar la prenda). Las letras salen de la foto: se arma la tela sin bordado (inpainting + textura
# de la misma tela), y el bordado real vuelve a aparecer puntada por puntada siguiendo el trazo de cada letra.
import numpy as np, cv2


def mascara(img, modo, umbral=None):
    x = img.astype(np.float32)
    luma = 0.2126 * x[..., 0] + 0.7152 * x[..., 1] + 0.0722 * x[..., 2]
    if modo == "oscuro":
        m = luma < (umbral or 110)
    elif modo == "claro":
        m = luma > (umbral or 150)
    elif modo == "celeste":
        m = ((x[..., 2] - x[..., 0]) > (umbral or 28)) & (luma > 110)
    m = m.astype(np.uint8) * 255
    m = cv2.morphologyEx(m, cv2.MORPH_OPEN, np.ones((3, 3), np.uint8))
    return m


def limpiar_componentes(m, area_min=120):
    n, lab, st, _ = cv2.connectedComponentsWithStats(m)
    out = np.zeros_like(m)
    for k in range(1, n):
        if st[k, cv2.CC_STAT_AREA] >= area_min: out[lab == k] = 255
    return out


def tela_sin_bordado(img, m, dil=21, zona_libre=None, sigma=18):
    """Tela sin el bordado: inpainting a media resolución + el grano de la misma tela, tomado de una franja sin bordado
    (zona_libre = (y0, y1)) y repetido; así no se cuelan bordes de otras letras."""
    md = cv2.dilate(m, np.ones((dil, dil), np.uint8))
    h, w = m.shape
    s = 0.5
    ch = cv2.resize(img, (int(w * s), int(h * s)), interpolation=cv2.INTER_AREA)
    mc = cv2.resize(md, (int(w * s), int(h * s)), interpolation=cv2.INTER_NEAREST)
    # luz de la tela por convolución normalizada: promedio borroso solo de la tela (sin letras), así no quedan fantasmas
    wgt = (mc == 0).astype(np.float32)
    lo = None
    for sg in (sigma, sigma * 3, sigma * 9):                 # varias escalas: las zonas anchas toman la escala mayor
        num = cv2.GaussianBlur(ch.astype(np.float32) * wgt[..., None], (0, 0), sg)
        den = cv2.GaussianBlur(wgt, (0, 0), sg)[..., None]
        est = num / np.maximum(den, 1e-6)
        ok = np.clip((den - 0.02) / 0.10, 0, 1)
        lo = est if lo is None else lo * ok_prev + est * (1 - ok_prev)
        ok_prev = np.maximum(ok_prev, ok) if lo is not None and sg != sigma else ok
    base = cv2.resize(lo, (w, h), interpolation=cv2.INTER_CUBIC).astype(np.float32)
    f = img.astype(np.float32)
    alto = f - cv2.GaussianBlur(f, (0, 0), 3)
    if zona_libre is None:
        filas = np.nonzero((md > 0).any(axis=1))[0]
        zona_libre = (0, max(40, filas.min() - 20)) if len(filas) and filas.min() > 200 else (h - 300, h)
    y0, y1 = zona_libre
    franja = alto[y0:y1]
    reps = int(np.ceil(h / franja.shape[0])) + 1
    grano = np.concatenate([franja if i % 2 == 0 else franja[::-1] for i in range(reps)], axis=0)[:h]
    a = cv2.GaussianBlur((md > 0).astype(np.float32), (0, 0), 7)[..., None]
    out = f * (1 - a) + (base + grano) * a
    return np.clip(out, 0, 255).astype(np.uint8), md


def geodesica(m, semilla, escala=0.25, paso=2):
    """Distancia por dentro de la máscara desde la semilla (frente de onda por dilataciones), en píxeles de la imagen."""
    h, w = m.shape
    mc = cv2.resize(m, (max(1, int(w * escala)), max(1, int(h * escala))), interpolation=cv2.INTER_NEAREST) > 0
    d = np.full(mc.shape, np.inf, np.float32)
    sy, sx = int(semilla[1] * escala), int(semilla[0] * escala)
    ys, xs = np.nonzero(mc)
    if len(ys) == 0: return cv2.resize(d, (w, h))
    k = np.argmin((ys - sy) ** 2 + (xs - sx) ** 2)
    frente = np.zeros(mc.shape, np.uint8); frente[ys[k], xs[k]] = 1
    vis = frente.copy(); d[frente > 0] = 0
    ker = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (3, 3))
    it = 0
    while True:
        it += 1
        nuevo = cv2.dilate(vis, ker) & mc.astype(np.uint8)
        add = (nuevo > 0) & (vis == 0)
        if not add.any(): break
        d[add] = it
        vis = nuevo
    d[~mc] = np.inf
    # lo inalcanzable dentro de la máscara (islas): distancia del propio componente desde su punto más a la izquierda
    resto = mc & ~np.isfinite(d)
    if resto.any():
        d[resto] = d[np.isfinite(d)].max() if np.isfinite(d).any() else 0
    big = cv2.resize(d / escala, (w, h), interpolation=cv2.INTER_NEAREST)
    return big


class Bordado:
    """Una pieza bordada (máscara) que se cose en orden: componentes de izquierda a derecha, cada uno siguiendo su trazo."""

    def __init__(self, img, m, solape=0.45, angulo=38, periodo=7.0):
        self.img = img.astype(np.float32)
        self.m = m
        n, lab, st, _ = cv2.connectedComponentsWithStats(m)
        comps = [(st[k, cv2.CC_STAT_LEFT], k) for k in range(1, n) if st[k, cv2.CC_STAT_AREA] > 40]
        comps.sort()
        orden = np.full(m.shape, np.inf, np.float32)
        t0 = 0.0
        largos = []
        for _, k in comps:
            cm = (lab == k).astype(np.uint8) * 255
            ys, xs = np.nonzero(cm)
            i = np.argmin(xs * 1.0 + ys * 0.35)          # arranca arriba a la izquierda del trazo
            g = geodesica(cm, (xs[i], ys[i]))
            g = np.where(cm > 0, g, np.inf)
            L = float(np.nanmax(np.where(np.isfinite(g), g, np.nan))) + 1
            orden = np.where(cm > 0, t0 + g, orden)
            largos.append(L)
            t0 += L * (1 - solape)
        self.total = t0 + (largos[-1] * solape if largos else 0)
        self.orden = orden / max(self.total, 1)          # 0..1
        h, w = m.shape
        yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
        ang = np.deg2rad(angulo)
        rng = np.random.default_rng(3)
        ruido = cv2.resize(rng.random((h // 16 + 1, w // 16 + 1)).astype(np.float32), (w, h))
        self.puntada = np.mod((xx * np.cos(ang) + yy * np.sin(ang)) / periodo + ruido * 0.6, 1.0)
        self.borde = cv2.morphologyEx(m, cv2.MORPH_GRADIENT, np.ones((3, 3), np.uint8)) > 0

    def alfa(self, p, banda=0.06):
        """Opacidad del bordado cuando la costura va por p (0..1): adelante del frente, puntadas que se van llenando."""
        u = np.clip((p - self.orden) / banda, 0, 1)            # 0 = sin coser, 1 = terminado
        u = np.where(np.isfinite(self.orden), u, 0)
        hilos = (self.puntada < u * 1.15).astype(np.float32)    # hilos sueltos que van cubriendo
        a = np.where(u >= 1, 1.0, hilos * np.clip(u * 1.6, 0, 1))
        # puntadas guía (contorno punteado) un poco antes de que llegue el frente, como en la referencia
        guia = self.borde & (self.orden > p) & (self.orden < p + 0.10)
        dash = (np.mod(self.puntada * 3.0, 1.0) < 0.45)
        a = np.maximum(a, (guia & dash).astype(np.float32) * 0.35)
        return (a * (self.m > 0)).astype(np.float32)

    def frente(self, p, banda=0.06):
        """Puntos donde está cosiendo ahora (para el brillo de la aguja)."""
        sel = np.isfinite(self.orden) & (np.abs(self.orden - p) < banda * 0.25)
        ys, xs = np.nonzero(sel)
        if len(ys) == 0: return []
        k = np.argsort(xs)[len(xs) // 2]
        return [(int(xs[k]), int(ys[k]))]


def destello(a, x, y, r=14, fuerza=1.0):
    """Brillo de aguja: cruz suave + halo, sobre a (float32 RGB)."""
    h, w = a.shape[:2]
    x0, x1, y0, y1 = max(0, x - r * 4), min(w, x + r * 4), max(0, y - r * 4), min(h, y + r * 4)
    if x1 <= x0 or y1 <= y0: return a
    yy, xx = np.mgrid[y0:y1, x0:x1].astype(np.float32)
    dx, dy = (xx - x) / r, (yy - y) / r
    halo = np.exp(-(dx ** 2 + dy ** 2) * 1.2)
    cruz = np.exp(-(dy ** 2) * 40) * np.exp(-np.abs(dx) * 0.9) + np.exp(-(dx ** 2) * 40) * np.exp(-np.abs(dy) * 0.9)
    k = np.clip(halo * 0.8 + cruz * 0.7, 0, 1)[..., None] * fuerza
    a[y0:y1, x0:x1] = a[y0:y1, x0:x1] + (255 - a[y0:y1, x0:x1]) * k
    return a
