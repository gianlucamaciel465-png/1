# Álbum Roccé (09/12/2026): recorta la remera de las fotos de estudio de PRODUCTO/ (sobre piso claro) con GrabCut.
# Devuelve PNG RGBA en sRGB. Uso: python3 scripts/album/recorte_prenda.py FOTO.jpg SALIDA.png
import sys, os
import numpy as np, cv2
sys.path.insert(0, os.path.dirname(__file__))
from fotos import srgb

CORTES = {"blanca_frente_estudio.jpg": [(20, 545, 120, 770)]}


def recortar(ruta):
    im = np.ascontiguousarray(srgb(ruta)[..., :3])
    h, w = im.shape[:2]
    s = 900 / max(h, w)
    chico = cv2.resize(im, (int(w * s), int(h * s)), interpolation=cv2.INTER_AREA)
    hh, ww = chico.shape[:2]
    # semilla: remera = píxeles claros y poco saturados en el centro; fondo = bordes del cuadro
    mask = np.full((hh, ww), cv2.GC_PR_BGD, np.uint8)
    hsv = cv2.cvtColor(chico, cv2.COLOR_RGB2HSV)
    lab = cv2.cvtColor(chico, cv2.COLOR_RGB2LAB)
    borde = 6
    mask[:borde] = mask[-borde:] = cv2.GC_BGD; mask[:, :borde] = mask[:, -borde:] = cv2.GC_BGD
    cy0, cy1, cx0, cx1 = int(hh * 0.35), int(hh * 0.80), int(ww * 0.25), int(ww * 0.75)
    mask[cy0:cy1, cx0:cx1] = cv2.GC_PR_FGD
    mask[int(hh * 0.45):int(hh * 0.70), int(ww * 0.38):int(ww * 0.62)] = cv2.GC_FGD
    bgd, fgd = np.zeros((1, 65)), np.zeros((1, 65))
    cv2.grabCut(chico, mask, None, bgd, fgd, 8, cv2.GC_INIT_WITH_MASK)
    m = np.where((mask == cv2.GC_FGD) | (mask == cv2.GC_PR_FGD), 255, 0).astype(np.uint8)
    n, lab_, st, _ = cv2.connectedComponentsWithStats(m)
    if n > 1:
        k = 1 + np.argmax(st[1:, cv2.CC_STAT_AREA]); m = np.where(lab_ == k, 255, 0).astype(np.uint8)
    m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, np.ones((7, 7), np.uint8))
    cnts, _ = cv2.findContours(m, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
    m2 = np.zeros_like(m); cv2.drawContours(m2, cnts, -1, 255, -1)
    grande = cv2.resize(m2, (w, h), interpolation=cv2.INTER_LINEAR)
    # correcciones medidas a mano (09/12): semiplanos de fondo que GrabCut pega a la prenda por el reflejo del sol
    for (xa, ya, xb, yb) in CORTES.get(os.path.basename(ruta), []):
        yy, xx = np.mgrid[0:h, 0:w]
        lado = (xb - xa) * (yy - ya) - (yb - ya) * (xx - xa)       # > 0: a la izquierda de la recta a→b (hacia abajo)
        grande[(lado > 0) & (yy >= min(ya, yb) - 40) & (yy <= max(ya, yb) + 40)] = 0
    grande = cv2.GaussianBlur(grande, (0, 0), 1.6)
    return np.dstack([im, grande])

if __name__ == "__main__":
    from PIL import Image
    Image.fromarray(recortar(sys.argv[1])).save(sys.argv[2])
