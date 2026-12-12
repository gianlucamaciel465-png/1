# Posición del estampado del pecho: tarjeta (packshot) contra foto real de la prenda entera, en píxeles.
# Referencias: silueta de la prenda (rembg isnet), ancho del ruedo (fila al 4 % del borde inferior), borde
# superior del cuello en el centro; estampado = componentes de tinta en la zona del pecho.
import sys, json, numpy as np, cv2
from PIL import Image
from rembg import remove, new_session
S = new_session('isnet-general-use')
def medir_silueta(path):
    im = Image.open(path).convert('RGB')
    mk = np.asarray(remove(im, session=S, only_mask=True)) > 128
    ys, xs = np.nonzero(mk); top, bot = ys.min(), ys.max()
    yh = int(bot - 0.04 * (bot - top)); row = np.nonzero(mk[yh])[0]
    gcx = (row.max() + row.min()) / 2; col = np.nonzero(mk[:, int(gcx)])[0]
    return float(row.max() - row.min()), float(gcx), float(col.min())

def medir(path, dark_ink, roi):
    im = Image.open(path).convert('RGB'); a = np.asarray(im).astype(np.float32); L = a.mean(2)
    m = np.asarray(remove(im, session=S, only_mask=True)) > 128
    ys, xs = np.nonzero(m); top, bot = ys.min(), ys.max()
    yh = int(bot - 0.04 * (bot - top)); row = np.nonzero(m[yh])[0]; hem = row.max() - row.min(); gcx = (row.max() + row.min()) / 2
    x0, y0, x1, y1 = roi
    sub = L[y0:y1, x0:x1]
    ink = (sub < 90) | ((a[y0:y1, x0:x1, 2] - a[y0:y1, x0:x1, 0]) > 25) if dark_ink else (sub > 120)
    n, lab, st, _ = cv2.connectedComponentsWithStats(ink.astype(np.uint8), 8)
    keep = [i for i in range(1, n) if st[i, 4] > 8]
    px0 = min(st[i, 0] for i in keep) + x0; px1 = max(st[i, 0] + st[i, 2] for i in keep) + x0
    py0 = min(st[i, 1] for i in keep) + y0
    colx = int(gcx); col = np.nonzero(m[:, colx])[0]; ctop = col.min()
    return dict(ruedo=int(hem), cuello_y=int(ctop), estampado=(int(px0), int(py0), int(px1)),
                altura=round((py0 - ctop) / hem, 3), ancho=round((px1 - px0) / hem, 3), corrimiento=round(((px0 + px1) / 2 - gcx) / hem, 3))
if __name__ == '__main__':
  R = {}
  R['blanca_real'] = medir('/tmp/w/ref_hf/blanca_frente_estudio.jpg', True, (690, 560, 860, 660))
  R['blanca_tarjeta'] = medir('/tmp/w/r3/in_v04/tee_frente_estudio.png', True, (900, 940, 1150, 1090))
  R['negra_real'] = medir('/home/user/1/PRODUCTO/negra_frente_arena_F266ACD9.png', False, (1150, 650, 1700, 980))
  R['negra_tarjeta'] = medir('/tmp/w/r3/in_v04/negra_estudio.png', False, (880, 890, 1150, 1040))
  for k, v in R.items(): print(k, v)
  json.dump(R, open('/tmp/w/r3/pecho/medidas.json', 'w'), indent=1)
