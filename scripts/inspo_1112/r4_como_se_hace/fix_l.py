# R4 · plano de espaldas (cuadros 253-280). En la foto real la cursiva «Founders Privée»
# es celeste claro y se lee; Seedance la dejó gris lila oscura. Dentro del recuadro del
# estampado, los píxeles de la tela que son más fríos que la tela de alrededor (la cursiva)
# se llevan al color real: tela local x (0,74, 0,80, 0,89), con peso continuo.
# Se excluye la tinta azul marino de ROCCÉ y el borde de la remera (mar).
import os, glob
import numpy as np, cv2

SRC = '/tmp/w/r4/L'; OUT = '/tmp/w/r4/Lfix'; os.makedirs(OUT, exist_ok=True)
REL = np.array([184/250, 201/250, 220/247])   # RGB
STR = float(os.environ.get('STR', '0.85'))
E = lambda k: cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (k, k))

for f in sorted(glob.glob(SRC + '/l_*.png')):
    bgr = cv2.imread(f).astype(np.float32)
    im = bgr[..., ::-1]
    r, g, b = im[..., 0], im[..., 1], im[..., 2]
    L = (r + g + b) / 3
    tee = ((r > 100) & (r > g) & (r - b > -5) & (L > 80)).astype(np.uint8)
    tee = cv2.morphologyEx(tee, cv2.MORPH_OPEN, E(5))
    tee = cv2.morphologyEx(tee, cv2.MORPH_CLOSE, E(25))
    tee = cv2.erode(tee, E(9))
    ink = cv2.dilate((L < 85).astype(np.uint8), E(7))
    # recuadro de la cursiva, relativo al centro de la tinta de ROCCÉ (se mueve ±4 px)
    sub = L[1080:1200, 440:700] < 85; ys, xs = np.nonzero(sub)
    cx, cy = xs.mean() + 440, ys.mean() + 1080
    box = np.zeros(tee.shape, np.float32)
    box[int(cy + 35):int(cy + 122), int(cx - 135):int(cx + 75)] = 1
    box = cv2.GaussianBlur(box, (0, 0), 5)
    wr = r - b
    loc = cv2.dilate(wr, E(21))
    cool = np.clip((loc - wr - 8) / 14, 0, 1)
    warm = ((loc - wr) < 6) & (tee > 0)
    wf = cv2.GaussianBlur(warm.astype(np.float32), (0, 0), 9)
    fab = cv2.GaussianBlur(im * warm[..., None], (0, 0), 9) / np.maximum(wf, 1e-3)[..., None]
    tgt = fab * REL[None, None, :]
    w = cool * tee * (1 - ink) * box
    w = cv2.GaussianBlur(w.astype(np.float32), (0, 0), 1.2) * STR
    out = im * (1 - w[..., None]) + tgt * w[..., None]
    cv2.imwrite(os.path.join(OUT, os.path.basename(f)), np.clip(out[..., ::-1], 0, 255).astype(np.uint8))
print('ok', len(glob.glob(OUT + '/l_*.png')))
