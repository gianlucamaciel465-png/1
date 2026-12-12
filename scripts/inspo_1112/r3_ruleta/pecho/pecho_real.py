# v04b: el estampado del pecho de los packshots de IA se reemplaza por el REAL, sacado de las fotos de detalle
# (PRODUCTO/*_detalle_estampado.jpg), con la misma posición y escala que la IA ya tenía (medida contra las
# fotos reales de la prenda entera). Así vuelven la estrella partida y la letra exacta.
import io, sys, numpy as np, cv2
from PIL import Image, ImageCms

def load_srgb(path):
    im = Image.open(path); icc = im.info.get('icc_profile')
    if icc:
        im = ImageCms.profileToProfile(im, ImageCms.ImageCmsProfile(io.BytesIO(icc)), ImageCms.createProfile('sRGB'), outputMode='RGB')
    return np.asarray(im.convert('RGB')).astype(np.float32) / 255

def to_lin(a): return np.where(a <= 0.04045, a / 12.92, ((a + 0.055) / 1.055) ** 2.4)
def to_srgb(l): l = np.clip(l, 0, 1); return np.where(l <= 0.0031308, l * 12.92, 1.055 * l ** (1 / 2.4) - 0.055)
def mblur(x, m, r): return cv2.GaussianBlur(x * m, (0, 0), r) / np.maximum(cv2.GaussianBlur(m, (0, 0), r), 1e-4)

def print_box(mask, ylim=None):
    n, lab, st, _ = cv2.connectedComponentsWithStats(mask.astype(np.uint8), 8)
    keep = [i for i in range(1, n) if 300 < st[i, 4] < 200000 and st[i, 3] < 400 and (ylim is None or st[i, 1] + st[i, 3] < ylim)]
    x0 = min(st[i, 0] for i in keep); x1 = max(st[i, 0] + st[i, 2] for i in keep)
    y0 = min(st[i, 1] for i in keep); y1 = max(st[i, 1] + st[i, 3] for i in keep)
    m = np.isin(lab, keep)
    return (x0, y0, x1, y1), m

def place(base_path, box_ai, real_path, dark_ink, out_path, ylim=None, ink_level=None, target=None):
    base = np.asarray(Image.open(base_path).convert('RGB')).astype(np.float32) / 255
    bl = to_lin(base); L = base.mean(2)
    X0, Y0, X1, Y1 = box_ai
    # 1) sacar el estampado de la IA (inpaint de la tela)
    sub = L[Y0 - 12:Y1 + 12, X0 - 12:X1 + 12]
    sat = (base[..., 2] - base[..., 0])[Y0 - 12:Y1 + 12, X0 - 12:X1 + 12]
    fab_med = np.median(sub)
    mk = (np.abs(sub - fab_med) > 0.06) | (np.abs(sat) > 0.06)
    mask = np.zeros(L.shape, np.uint8); mask[Y0 - 12:Y1 + 12, X0 - 12:X1 + 12] = mk
    mask = cv2.dilate(mask, np.ones((7, 7), np.uint8))
    # clonado de tela limpia del mismo packshot (150 px más abajo) con mezcla de Poisson: conserva el tejido
    # (un inpaint lo alisaba y dejaba una mancha)
    mask = cv2.dilate(mask, np.ones((11, 11), np.uint8))
    b8 = (base * 255 + 0.5).astype(np.uint8)
    src = np.roll(b8, -150, axis=0)
    ys_, xs_ = np.nonzero(mask); ctr = (int((xs_.min() + xs_.max()) / 2), int((ys_.min() + ys_.max()) / 2))
    clean = cv2.seamlessClone(src, b8, mask * 255, ctr, cv2.NORMAL_CLONE).astype(np.float32) / 255
    cl = to_lin(clean)
    # 2) capa del estampado real
    r = load_srgb(real_path); rl = to_lin(r); Lr = r.mean(2)
    ink = (Lr > 0.55) if not dark_ink else ((Lr < 0.32) | ((r[..., 2] - r[..., 0]) > 0.08))
    (x0, y0, x1, y1), comp = print_box(ink, ylim)
    pad = 20
    x0, y0, x1, y1 = max(0, x0 - pad), max(0, y0 - pad), min(r.shape[1], x1 + pad), min(r.shape[0], y1 + pad)
    inkm = cv2.dilate(comp.astype(np.uint8), np.ones((5, 5), np.uint8))
    fab = (1 - cv2.dilate(inkm, np.ones((25, 25), np.uint8))).astype(np.float32)
    ill = np.stack([mblur(rl[..., c], fab, 40) for c in range(3)], -1)
    tgt_w = target[2] if target else (X1 - X0)
    s = tgt_w / (x1 - x0 - 2 * pad)              # ancho del estampado: el medido en la foto real de la prenda entera
    tw, th = round((x1 - x0) * s), round((y1 - y0) * s)
    w = cv2.GaussianBlur(inkm.astype(np.float32), (0, 0), 1.2)[y0:y1, x0:x1]
    w = cv2.resize(w, (tw, th), interpolation=cv2.INTER_AREA)[..., None]
    if dark_ink:
        R = (rl / np.maximum(ill, 1e-4))[y0:y1, x0:x1]             # reflectancia de la tinta respecto de la tela
        R = cv2.resize(R, (tw, th), interpolation=cv2.INTER_AREA)
        layer = lambda bg: bg * (w * np.clip(R, 0, 1.1) + (1 - w))
    else:
        # tinta clara sobre negro: color de tinta real normalizado, llevado al nivel de la tinta de la IA
        ink_px = rl[y0:y1, x0:x1][comp[y0:y1, x0:x1]]
        ref = np.median(ink_px, 0)
        C = cv2.resize(rl[y0:y1, x0:x1] / ref, (tw, th), interpolation=cv2.INTER_AREA)
        tgt = ink_level * ref / ref.mean()
        layer = lambda bg: bg * (1 - w) + np.clip(C, 0, 1.3) * tgt * w
    # 3) ubicar: centro del estampado real sobre el centro del de la IA
    if target:
        cx, top = target[0], target[1]
        ox = round(cx - tw / 2); oy = round(top - pad * s)
    else:
        cx, cy = (X0 + X1) / 2, (Y0 + Y1) / 2
        ox = round(cx - tw / 2); oy = round(cy - th / 2)
    out = cl.copy()
    out[oy:oy + th, ox:ox + tw] = layer(cl[oy:oy + th, ox:ox + tw])
    Image.fromarray((to_srgb(out) * 255 + 0.5).astype(np.uint8)).save(out_path)
    print(out_path, 'escala', round(s, 4), 'caja real', (x0, y0, x1, y1), 'destino', (ox, oy, tw, th))

if __name__ == '__main__':
    sys.path.insert(0, '/tmp/w/r3/pecho')
    from medir import medir_silueta, medir
    # proporciones de la foto real (altura cuello→estampado, ancho y corrimiento, todo sobre el ancho del ruedo)
    rb = medir('/tmp/w/ref_hf/blanca_frente_estudio.jpg', True, (690, 560, 860, 660))
    rn = medir('/home/user/1/PRODUCTO/negra_frente_arena_F266ACD9.png', False, (1150, 650, 1700, 980))
    def target(base, r):
        hem, gcx, ctop = medir_silueta(base)
        return (gcx + r['corrimiento'] * hem, ctop + r['altura'] * hem, r['ancho'] * hem)
    place('/tmp/w/r3/hf/g0.png', (877, 1012, 1056, 1093), '/home/user/1/PRODUCTO/blanca_frente_detalle_estampado.jpg', True,
          '/tmp/w/r3/in_v04/tee_frente_estudio.png', target=target('/tmp/w/r3/hf/g0.png', rb))
    lvl = float(to_lin(np.array([0.70])).mean())   # tinta de la negra ≈ 0,70 sRGB (crema real 181,178,169)
    place('/tmp/w/r3/hf/g2.png', (897, 947, 1076, 1026), '/home/user/1/PRODUCTO/negra_frente_detalle_estampado.jpg', False,
          '/tmp/w/r3/in_v04/negra_estudio.png', ylim=1400, ink_level=lvl, target=target('/tmp/w/r3/hf/g2.png', rn))
