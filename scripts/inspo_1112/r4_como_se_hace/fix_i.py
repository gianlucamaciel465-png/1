# R4 · plano de la cursiva en relieve (cuadros 187-202). La cursiva real es celeste
# (184,201,220 sobre tela 250,250,247: R 0,74 · G 0,80 · B 0,89 de la tela). Seedance
# la dejó casi blanca en las caras iluminadas. Se separa la cursiva de la tela por su tono
# (la tela cálida tiene B-R ≈ -12; la cursiva, B-R ≥ -3) y se le da el croma celeste
# bajo la luz de la escena, bajando un poco su luminancia; sombras y relieve se conservan.
import os, glob
import numpy as np, cv2

SRC = '/tmp/w/r4/I'; OUT = '/tmp/w/r4/Ifix'; os.makedirs(OUT, exist_ok=True)
CEL = np.array([184., 201., 220.]); WHITE = np.array([250., 250., 247.])
STR = float(os.environ.get('STR', '1.0'))

for f in sorted(glob.glob(SRC + '/i_*.png')):
    im = cv2.imread(f).astype(np.float32)
    b, g, r = im[..., 0], im[..., 1], im[..., 2]
    L = 0.114 * b + 0.587 * g + 0.299 * r
    br = b - r
    fab = (br < -8) & (L > 120)
    Fc = np.median(im[fab], 0)[::-1]
    c = (CEL / (0.299 * CEL[0] + 0.587 * CEL[1] + 0.114 * CEL[2]))[::-1]   # croma celeste, BGR
    o = im / np.maximum(L, 1)[..., None]                                     # croma original
    brel_c = c[0] - c[2]; brel_o = o[..., 0] - o[..., 2]
    # solo se suma azul donde falta (las sombras azules del relieve ya lo tienen)
    s_ = np.clip((brel_c - brel_o) / 0.08, 0, 1)
    m = np.clip((br + 6) / 6, 0, 1)
    m = cv2.morphologyEx(m, cv2.MORPH_OPEN, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5)))
    m = cv2.GaussianBlur(m, (0, 0), 1.5) * STR
    k = np.where(L > Fc.mean(), 0.92, 1.0)
    newc = o + s_[..., None] * (c[None, None, :] - o)
    tgt = (L * k)[..., None] * newc
    out = im * (1 - m[..., None]) + tgt * m[..., None]
    cv2.imwrite(os.path.join(OUT, os.path.basename(f)), np.clip(out, 0, 255).astype(np.uint8))
print('ok', len(glob.glob(OUT + '/i_*.png')))
