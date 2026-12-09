# Mide el «ROCCÉ» de cada cuadro fijo (centro, ancho y giro) para fijarlo en el mismo lugar de la pantalla (pieza «En todo»).
# ROI aproximada a ojo sobre hojas con grilla (fracciones del ancho y del alto); el ajuste fino es automático:
# máscara de letras dentro de la ROI (oscuras, claras o distintas del fondo de la placa) y rectángulo mínimo de esas letras.
import sys, json, numpy as np, cv2
from PIL import Image

ROI = {  # id: (x0, y0, x1, y1, modo)
    "a": (0.07, 0.37, 0.65, 0.51, "osc"), "b": (0.25, 0.37, 0.74, 0.51, "osc"), "c": (0.38, 0.49, 0.83, 0.56, "osc"),
    "f": (0.0, 0.34, 0.79, 0.50, "osc"), "g": (0.0, 0.48, 0.81, 0.62, "osc"), 
    "k": (0.20, 0.39, 0.80, 0.54, "osc"),
    "l": (0.30, 0.40, 0.70, 0.48, "osc"), "m": (0.25, 0.50, 0.62, 0.56, "osc"), "n": (0.32, 0.36, 0.62, 0.52, "osc"),
    "o": (0.22, 0.24, 0.92, 0.39, "osc"), "p": (0.32, 0.36, 0.92, 0.48, "osc"), "u": (0.29, 0.32, 0.90, 0.455, "osc"),
    "x": (0.30, 0.40, 0.72, 0.49, "osc"), "y": (0.32, 0.57, 0.53, 0.63, "osc"), "z": (0.25, 0.32, 0.65, 0.41, "osc"),
    "aa": (0.20, 0.30, 0.53, 0.43, "osc"), "ab": (0.31, 0.44, 0.53, 0.53, "osc"), "ac": (0.07, 0.42, 0.99, 0.555, "osc"),
    "ad": (0.18, 0.44, 0.83, 0.56, "cla"), "ae": (0.18, 0.29, 0.46, 0.37, "osc"), "af": (0.13, 0.03, 0.45, 0.08, "osc"),
    "ag": (0.14, 0.55, 0.83, 0.65, "pla"), "ah": (0.22, 0.17, 0.80, 0.44, "pla"), "ai": (0.27, 0.50, 0.81, 0.60, "pla"),
    "a2": (0.15, 0.37, 0.62, 0.49, "osc"), "a3": (0.11, 0.36, 0.60, 0.47, "osc"), "c2": (0.40, 0.48, 0.80, 0.555, "osc"), "k2": (0.22, 0.38, 0.84, 0.53, "osc"), "x2": (0.22, 0.54, 0.58, 0.615, "osc"),
    "p2": (0.18, 0.34, 0.89, 0.46, "osc"),
}
MANUAL = {"s2": ((0.144, 0.384), (0.783, 0.395)), "s3": ((0.194, 0.427), (0.711, 0.435)), "t2": ((0.339, 0.464), (0.767, 0.48)),
          "t3": ((0.258, 0.455), (0.739, 0.45)), "t5": ((0.206, 0.437), (0.767, 0.434)), "s": ((0.12, 0.385), (0.90, 0.38)), "i": ((0.33, 0.43), (0.70, 0.60)), "j": ((0.335, 0.44), (0.885, 0.475)), "t": ((0.21, 0.36), (0.78, 0.36))}  # extremos de la palabra (oscuro sobre negro)


def medir(k, a):
    h, w = a.shape[:2]
    if k in MANUAL:
        (x0, y0), (x1, y1) = MANUAL[k]
        p0, p1 = np.array([x0 * w, y0 * h]), np.array([x1 * w, y1 * h])
        c = (p0 + p1) / 2; d = p1 - p0
        return dict(cx=float(c[0]), cy=float(c[1]), ancho=float(np.hypot(*d)), ang=float(np.degrees(np.arctan2(d[1], d[0]))), alto=0.0)
    x0, y0, x1, y1, modo = ROI[k]
    X0, Y0, X1, Y1 = int(x0 * w), int(y0 * h), int(x1 * w), int(y1 * h)
    r = a[Y0:Y1, X0:X1].astype(np.float32)
    if modo == "pla":
        med = np.median(r.reshape(-1, 3), axis=0)
        dist = np.linalg.norm(r - med, axis=2).astype(np.float32)
        g = np.clip(dist * 2, 0, 255).astype(np.uint8)
        _, m = cv2.threshold(g, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
    else:
        g = cv2.cvtColor(r.astype(np.uint8), cv2.COLOR_RGB2GRAY)
        tipo = cv2.THRESH_BINARY_INV if modo == "osc" else cv2.THRESH_BINARY
        _, m = cv2.threshold(g, 0, 255, tipo + cv2.THRESH_OTSU)
    m = cv2.morphologyEx(m, cv2.MORPH_OPEN, np.ones((3, 3), np.uint8))
    n, lab, st, _ = cv2.connectedComponentsWithStats(m)
    area_min = max(30, 0.002 * m.size)
    keep = np.zeros_like(m)
    for i in range(1, n):
        x, y, ww, hh, ar = st[i]
        toca = x == 0 or y == 0 or x + ww >= m.shape[1] or y + hh >= m.shape[0]
        if ar >= area_min and not (toca and ar > 0.25 * m.size):
            keep[lab == i] = 255
    pts = cv2.findNonZero(keep)
    (cx, cy), (rw, rh), ang = cv2.minAreaRect(pts)
    if rh > rw: rw, rh = rh, rw; ang += 90
    if ang > 45: ang -= 180
    if ang < -45: ang += 180
    return dict(cx=float(cx + X0), cy=float(cy + Y0), ancho=float(rw), alto=float(rh), ang=float(ang), mascara=keep, roi=(X0, Y0, X1, Y1))


if __name__ == "__main__":
    src, salida = sys.argv[1], sys.argv[2]
    res = {}
    for k in list(ROI) + list(MANUAL):
        a = np.array(Image.open(f"{src}/{k}.png").convert("RGB"))
        m = medir(k, a)
        res[k] = {q: v for q, v in m.items() if q not in ("mascara", "roi")}
        print(k, {q: round(v, 1) for q, v in res[k].items()})
    json.dump(res, open(salida, "w"), indent=1)
