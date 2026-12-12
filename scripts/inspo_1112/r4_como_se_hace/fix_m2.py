# R4 · plano del perchero (cuadros 281-309, ya con el estampado real en Mfix/).
# 1) Etiqueta del cuello: la generada copia el diseño real (rombo R + ROCCÉ + M) pero
#    sale azul marino casi negra. La real es gris carbón neutro: en la foto de estudio
#    etiqueta (64,67,69) sobre tela (154,158,163) -> 0,42 de la tela. Se re-tiñe la
#    etiqueta como 0,42 x la luz local de la tela (la tela blanca hace de carta de gris),
#    conservando el contraste de las letras.
# 2) Fantasma de las letras de la espalda: se rebaja (FACT) contra un fondo estimado por
#    cierre morfológico, protegiendo el estampado del pecho y la etiqueta.
import os, sys, glob
import numpy as np, cv2

SRC = '/tmp/w/r4/Mfix'; OUT = '/tmp/w/r4/Mfix2'; os.makedirs(OUT, exist_ok=True)
FACT = float(os.environ.get('FACT', '0.6'))
RATIO = np.array([64/154, 67/158, 69/163])  # BGR order handled below

def lum(b):
    return 0.114*b[..., 0] + 0.587*b[..., 1] + 0.299*b[..., 2]

def label_fix(img):
    x0, y0, x1, y1 = 470, 470, 680, 600
    roi = img[y0:y1, x0:x1].astype(np.float32)
    L = lum(roi)
    dark = (L < 70).astype(np.uint8)
    n, lab, st, _ = cv2.connectedComponentsWithStats(dark)
    if n < 2:
        return img, None
    k = 1 + np.argmax(st[1:, cv2.CC_STAT_AREA])
    m = (lab == k).astype(np.uint8)
    # rellenar letras (más claras) dentro del rectángulo
    m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (15, 15)))
    cnts, _ = cv2.findContours(m, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
    mf = np.zeros_like(m); cv2.drawContours(mf, cnts, -1, 1, -1)
    mf = cv2.dilate(mf, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5)))
    soft = cv2.GaussianBlur(mf.astype(np.float32), (0, 0), 1.2)
    # luz local de la tela: anillo alrededor de la etiqueta, solo tela clara
    ring = cv2.dilate(mf, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (31, 31))) - cv2.dilate(mf, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (11, 11)))
    fab = roi[(ring > 0) & (L > 120)]
    F = np.percentile(fab, 75, axis=0) if len(fab) > 50 else np.array([180, 190, 205.])
    # mapa lineal de luminancia: cuerpo de la etiqueta (mediana) -> 0,42 de la tela;
    # tela (borde suavizado) -> queda igual. Así el borde no hace halo y las letras
    # quedan en gris claro proporcional.
    FL = float(0.114*F[0] + 0.587*F[1] + 0.299*F[2])
    body = L[mf > 0]
    med = float(np.median(body))
    rmean = float(RATIO.mean())
    t = np.clip((L - med) / max(FL - med, 1), -0.5, 1.0)
    newL = FL * (rmean + (1 - rmean) * np.sign(t) * np.abs(t) ** 0.85)
    tgt = (F / FL)[None, None, :] * newL[..., None]
    out = roi * (1 - soft[..., None]) + tgt * soft[..., None]
    img = img.copy(); img[y0:y1, x0:x1] = np.clip(out, 0, 255).astype(np.uint8)
    full = np.zeros(img.shape[:2], np.uint8); full[y0:y1, x0:x1] = mf
    return img, full

def ghost_fix(img, lab_mask):
    x0, y0, x1, y1 = 260, 560, 860, 900
    roi = img[y0:y1, x0:x1].astype(np.float32)
    L = lum(roi)
    K = int(os.environ.get('KER', '71'))
    ker = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (K, K))
    bgL = cv2.GaussianBlur(cv2.morphologyEx(L, cv2.MORPH_CLOSE, ker), (0, 0), 12)
    d = bgL - L
    # La sombra de la espalda multiplica la luz que pasa: se corrige con una ganancia
    # 1/(1 - FACT*d/bg) aplicada a TODO (también a la tinta del pecho), con la
    # profundidad del fantasma bajo la tinta interpolada desde alrededor (inpaint).
    # Así no queda halo oscuro alrededor del estampado.
    b, r = roi[..., 0], roi[..., 2]
    ink = ((d > 60) | ((b - r) > 4)).astype(np.uint8)
    ink = cv2.dilate(ink, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (7, 7)))
    d8 = np.clip(d * 3, 0, 255).astype(np.uint8)
    dg = cv2.inpaint(d8, ink, 9, cv2.INPAINT_TELEA).astype(np.float32) / 3
    dg = cv2.GaussianBlur(dg, (0, 0), 2)
    t = np.clip(dg - 3, 0, None) / np.maximum(bgL, 1)
    h, w = L.shape
    yy, xx = np.mgrid[0:h, 0:w]
    edge = np.clip(np.minimum.reduce([xx, w - 1 - xx, yy, h - 1 - yy]) / 40.0, 0, 1)
    prot = np.zeros_like(L)
    if lab_mask is not None:
        prot = cv2.GaussianBlur(cv2.dilate(lab_mask[y0:y1, x0:x1], cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (31, 31))).astype(np.float32), (0, 0), 6)
    wgt = FACT * edge * (1 - prot)
    gain = 1.0 / np.maximum(1 - wgt * t, 0.3)
    out = roi * gain[..., None]
    img = img.copy(); img[y0:y1, x0:x1] = np.clip(out, 0, 255).astype(np.uint8)
    return img

for f in sorted(glob.glob(SRC + '/m_*.png')):
    im = cv2.imread(f)
    im, lm = label_fix(im)
    im = ghost_fix(im, lm)
    cv2.imwrite(os.path.join(OUT, os.path.basename(f)), im)
print('ok', len(glob.glob(OUT + '/m_*.png')))
