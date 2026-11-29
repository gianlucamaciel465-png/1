# Helpers comunes de las piezas de marca del 29/11/2026 (B2 en adelante): blancos neutros, negros neutros, mate de persona
# (MODNet, Apache-2.0), remera blanca neutra dentro de la persona y lector de tomas con posproceso. Copiados de casi.py (B1),
# que a su vez los copia de marca_a_v04.py: casi.py no se toca para poder reproducir su máster.
import os
from historia import *
import cv2

MODNET = os.path.join(RAIZ, "TRABAJO/modelos/modnet/model.onnx")
TM = ("zscale=t=linear:npl=203,format=gbrpf32le,zscale=p=bt709,tonemap=tonemap=mobius:desat=0,"
      "zscale=t=bt709:m=bt709:r=tv,format=yuv420p")      # HLG → SDR BT.709 (CLAUDE.md)


# ---------- color ----------
def neutro_blancos(a, l0=0.45, l1=0.65, c0=0.10, c1=0.20):
    x = a.astype(np.float32) / 255.0
    lum = (0.2126 * x[..., 0] + 0.7152 * x[..., 1] + 0.0722 * x[..., 2])[..., None]
    mx = x.max(2, keepdims=True); mn = x.min(2, keepdims=True)
    ch = (mx - mn) / np.maximum(mx, 1e-3)
    w = np.clip((lum - l0) / (l1 - l0), 0, 1); w = w * w * (3 - 2 * w)
    w = w * np.clip((c1 - ch) / (c1 - c0), 0, 1)
    return np.clip((x + (lum - x) * w) * 255 + 0.5, 0, 255).astype(np.uint8)


def neutro_oscuros(a, umbral=0.42, ancho_=0.22):
    x = a.astype(np.float32) / 255.0
    lum = (0.2126 * x[..., 0] + 0.7152 * x[..., 1] + 0.0722 * x[..., 2])[..., None]
    w = np.clip((umbral - lum) / ancho_, 0, 1)
    return np.clip((x + (lum - x) * w) * 255, 0, 255).astype(np.uint8)


_SES = None


def mate_persona(a):
    global _SES
    if _SES is None:
        import onnxruntime as ort
        _SES = ort.InferenceSession(MODNET, providers=["CPUExecutionProvider"])
    x = cv2.resize(a, (512, 896), interpolation=cv2.INTER_AREA).astype(np.float32) / 127.5 - 1.0
    m = _SES.run(None, {"input": np.ascontiguousarray(x.transpose(2, 0, 1)[None])})[0][0, 0]
    return np.clip(cv2.resize(m, (a.shape[1], a.shape[0]), interpolation=cv2.INTER_LINEAR), 0, 1)


def neutro_remera(a):
    x = a.astype(np.float32) / 255.0
    r, g, b = x[..., 0], x[..., 1], x[..., 2]
    lum = 0.2126 * r + 0.7152 * g + 0.0722 * b
    mx, mn = x.max(2), x.min(2); ch = (mx - mn) / np.maximum(mx, 1e-3)
    wl = np.clip((lum - 0.28) / 0.12, 0, 1); wl = wl * wl * (3 - 2 * wl)
    wc = np.clip((0.32 - ch) / 0.08, 0, 1)
    wh = np.clip((b - r + 0.02) / 0.04, 0, 1)
    ai = a.astype(np.int16)
    cur = ((ai[..., 2] - ai[..., 0] > 35) & (ai[..., 2] > 140) & (ai[..., 1] > ai[..., 0] + 12)).astype(np.uint8)
    jean = ((ai.max(2) < 95) & (ai[..., 2] - ai[..., 0] >= 8)).astype(np.uint8)
    prot = cv2.dilate(cur | jean, np.ones((9, 9), np.uint8)) > 0
    w = mate_persona(a) * wl * wc * wh
    w[prot] = 0
    w = cv2.GaussianBlur(w, (0, 0), 1.5)[..., None]
    y = x + (lum[..., None] - x) * w
    return np.clip(y * 255 + 0.5, 0, 255).astype(np.uint8)


def clip_src(nombre, src, t0, post=None, vf=""):
    def f(c, k):
        if k == 0 or nombre not in estado:
            if nombre in estado: estado[nombre].cerrar()
            estado[nombre] = Lector(src, t0, W, H, crop=None, uno_a_uno=False, vf_pre=vf)
        a = estado[nombre].cuadro().copy()
        for p in (post or []): a = p(a)
        return a
    return f




def lila_a_neutro(a, y0=0, fuerza=1.0):
    """sombras lila de la remera blanca (luz de cielo: B alto y G bajo) → gris con su misma luminancia.
    Separa por tono: la sombra lila tiene G ≤ R; la cursiva celeste del estampado tiene G > R (+10 o más), así que no se
    toca. Afuera: lo cálido (madera, piel), lo saturado (letras azul marino, madera) y todo lo que está arriba de y0.
    Hecho para H3 del 29/11 (IMG_5326, Roma doc 17: G−(R+B)/2 ≥ −3 en las sombras de la tela)."""
    x = a.astype(np.float32)
    r, g, b = x[..., 0], x[..., 1], x[..., 2]
    lum = 0.2126 * r + 0.7152 * g + 0.0722 * b
    mx = x.max(2); mn = x.min(2); ch = (mx - mn) / np.maximum(mx, 1)
    frio = np.maximum(b - r, (r + b) / 2 - g)
    w = np.clip((frio - 1) / 4, 0, 1)                     # solo lo frío o lila
    w *= np.clip((10 - (g - r)) / 6, 0, 1)                # la cursiva celeste (G > R) queda
    w *= np.clip((0.35 - ch) / 0.08, 0, 1)                # nada saturado
    w *= np.clip((lum - 60) / 20, 0, 1)                   # los negros quedan
    w[:y0] = 0
    w = cv2.GaussianBlur(w, (0, 0), 1.5) * fuerza
    y = x + (lum[..., None] - x) * w[..., None]
    return np.clip(y + 0.5, 0, 255).astype(np.uint8)
