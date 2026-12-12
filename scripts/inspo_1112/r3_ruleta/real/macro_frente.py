# Macro del pecho (blanca) desde la foto REAL de producto (PRODUCTO/blanca_frente_detalle_estampado.jpg).
# Retoque de estudio sin re-dibujar nada: P3 -> sRGB; reflectancia = imagen / luz local medida en la tela;
# en la tela se conserva solo el tejido fino (manchas y pliegues fuera), en la tinta la reflectancia real;
# luz pareja y blanco limpio; la tela se extiende arriba y abajo por reflejo (costillas verticales).
import io, numpy as np, cv2
from PIL import Image, ImageCms
src = '/home/user/1/PRODUCTO/blanca_frente_detalle_estampado.jpg'
im = Image.open(src)
icc = im.info.get('icc_profile')
if icc:
    im = ImageCms.profileToProfile(im, ImageCms.ImageCmsProfile(io.BytesIO(icc)), ImageCms.createProfile('sRGB'), outputMode='RGB')
a = np.asarray(im.convert('RGB')).astype(np.float32) / 255
lin = np.where(a <= 0.04045, a / 12.92, ((a + 0.055) / 1.055) ** 2.4)
Y = lin @ np.array([0.2126, 0.7152, 0.0722], np.float32)
# tinta: negro o celeste (la estrella)
sat = (a[..., 2] - a[..., 0])
ink = ((Y < 0.35 * np.median(Y)) | (sat > 0.08)).astype(np.uint8)
ink = cv2.dilate(ink, np.ones((5, 5), np.uint8))
fab = (1 - cv2.dilate(ink, np.ones((25, 25), np.uint8))).astype(np.float32)
def mblur(x, m, r):
    return cv2.GaussianBlur(x * m, (0, 0), r) / np.maximum(cv2.GaussianBlur(m, (0, 0), r), 1e-4)
ill = np.stack([mblur(lin[..., c], fab, 40) for c in range(3)], -1)
R = lin / np.maximum(ill, 1e-4)                          # reflectancia relativa a la tela (tela ≈ 1)
# tejido fino: lo que queda al sacar todo lo más grande que ~5 px (manchas, pliegues, sombras)
fab2 = (1 - cv2.dilate(ink, np.ones((7, 7), np.uint8))).astype(np.float32)
num = np.stack([cv2.GaussianBlur(R[..., c] * fab2, (0, 0), 5) for c in range(3)], -1)
den = cv2.GaussianBlur(fab2, (0, 0), 5)[..., None]
conf = np.clip(den / 0.25, 0, 1)                         # sin tela cerca (entre letras): textura neutra, sin dividir por ~0
Rf = (R / np.maximum(num / np.maximum(den, 1e-3), 1e-3)) * conf + (1 - conf)
Rf = np.clip(Rf, 0.7, 1.2)
Rf = 1 + 0.9 * (Rf.mean(2, keepdims=True) - 1)          # textura neutra (sin manchas de color)
w = cv2.GaussianBlur(cv2.dilate(ink, np.ones((3, 3), np.uint8)).astype(np.float32), (0, 0), 1.5)[..., None]
Rc = R * w + Rf * (1 - w)
tgt = np.array([0.83, 0.83, 0.815], np.float32)          # blanco limpio, un pelo cálido (lineal)
out = np.clip(Rc * tgt, 0, 1)
out = np.where(out <= 0.0031308, out * 12.92, 1.055 * out ** (1 / 2.4) - 0.055)
img = (np.clip(out, 0, 1) * 255 + 0.5).astype(np.uint8)
# el estampado centrado y con aire a los costados: la tela lisa de cada margen se repite en espejo
# (ida y vuelta) hacia afuera; las costillas del tejido son verticales, así que la unión no se nota
W, H = 1080, 1920
ysi, xsi = np.nonzero(ink[:, 10:-10]); x0i, x1i = xsi.min() + 10, xsi.max() + 10
s = (W - 2 * 95) / (x1i - x0i + 1)                       # ≈ 95 px de aire a cada lado en pantalla
need = int(np.ceil(W / s)); xc = (x0i + x1i) / 2
padl = int(round(need / 2 - xc)); padr = need - img.shape[1] - padl
def pingpong(strip, n, side):
    out = []; cur = strip[:, ::-1]; tot = 0
    while tot < n:
        out.append(cur); tot += cur.shape[1]; cur = cur[:, ::-1]
    seq = np.concatenate(out, 1)
    return seq[:, :n][:, ::-1] if side == 'l' else seq[:, :n]
L = img[:, :max(8, x0i - 12)]; Rr = img[:, x1i + 12:]
parts = []
if padl > 0: parts.append(pingpong(L, padl, 'l'))
parts.append(img if padl >= 0 else img[:, -padl:])
if padr > 0: parts.append(pingpong(Rr, padr, 'r'))
wide = np.concatenate(parts, 1)[:, :need]
img = cv2.resize(wide, (W, round(wide.shape[0] * W / wide.shape[1])), interpolation=cv2.INTER_LANCZOS4)
h = img.shape[0]; pt = (H - h) // 2 - 60; pb = H - h - pt          # el estampado un poco arriba del centro
dx = (padl, padr)
can = np.concatenate([img[:pt][::-1], img, img[h - pb:][::-1]], 0).astype(np.float32)
yy, xx = np.mgrid[0:H, 0:W]
v = 1 - 0.08 * (((xx - W / 2) / (W / 2)) ** 2 + ((yy - H / 2) / (H / 2)) ** 2)
can = can * v[..., None]
Image.fromarray(np.clip(can + 0.5, 0, 255).astype(np.uint8)).save('/tmp/w/r3/in_v04/macro_frente_real.png')
print('ok', 'escala', round(s, 3), 'alto', h, pt, pb, 'corrimiento', dx)
