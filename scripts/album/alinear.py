# Lleva cada cuadro fijo a 1080×1920 con su «ROCCÉ» en el mismo lugar, ancho y horizontal (pieza «En todo»).
import json, numpy as np, cv2
from PIL import Image
W, H = 1080, 1920


def matriz(m, lock_w, cx=540, cy=960, extra=1.0, ang_extra=0.0):
    s = lock_w / m["ancho"] * extra
    M = cv2.getRotationMatrix2D((m["cx"], m["cy"]), m["ang"] + ang_extra, s)
    M[0, 2] += cx - m["cx"]; M[1, 2] += cy - m["cy"]
    return M


def alinear(a, m, lock_w, **kw):
    M = matriz(m, lock_w, **kw)
    out = cv2.warpAffine(a, M, (W, H), flags=cv2.INTER_AREA if lock_w < m["ancho"] else cv2.INTER_CUBIC,
                         borderMode=cv2.BORDER_CONSTANT, borderValue=(0, 0, 0))
    cob = cv2.warpAffine(np.full(a.shape[:2], 255, np.uint8), M, (W, H), flags=cv2.INTER_NEAREST, borderValue=0)
    return out, cob


def cobertura_min(a, m, cx=540, cy=960):
    """Ancho de ROCCÉ mínimo para que el cuadro cubra toda la pantalla (sin bordes vacíos)."""
    for lw in range(300, 2000, 20):
        _, c = alinear(a, m, lw, cx=cx, cy=cy)
        if c.min() > 0: return lw
    return None
