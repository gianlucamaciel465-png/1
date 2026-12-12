# Corrección de color del cuadro 4K real (IMG_7857, SDR BT.709): remera blanca neutra-cálida por tramos,
# cielo y mar más limpios, contraste suave. No se inventa nada: solo color y tono.
import sys, numpy as np
from PIL import Image, ImageFilter
src, msk, out = sys.argv[1], sys.argv[2], sys.argv[3]
a = np.asarray(Image.open(src).convert('RGB')).astype(np.float32) / 255
m = np.asarray(Image.open(msk).convert('L').filter(ImageFilter.GaussianBlur(3))).astype(np.float32) / 255
R, G, B = a[..., 0], a[..., 1], a[..., 2]
L = 0.2126 * R + 0.7152 * G + 0.0722 * B
# remera: dentro de la persona, clara y casi neutra con B >= R (la cursiva celeste y la piel quedan afuera)
brel = (B - R) / np.maximum(L, 1e-3)
neutral = np.clip((0.26 - brel) / 0.08, 0, 1) * np.clip((B - R + 0.01) / 0.02, 0, 1)
bright = np.clip((L - 0.42) / 0.12, 0, 1)
w = m * neutral * bright
w = np.asarray(Image.fromarray((w * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(2))).astype(np.float32) / 255
# balance por tramos de luminancia: llevar cada tramo a un blanco apenas cálido
tgt = np.array([0.98, 0.99, 1.0], np.float32)
edges = [0.42, 0.55, 0.65, 0.75, 1.01]
gain = np.ones_like(a)
sel_all = w > 0.6
for lo, hi in zip(edges[:-1], edges[1:]):
    s = sel_all & (L >= lo) & (L < hi)
    if s.sum() < 2000: continue
    mean = a[s].mean(0)
    g = tgt * mean.mean() / mean
    band = np.clip(1 - np.abs(L - (lo + hi) / 2) / ((hi - lo)), 0, 1)[..., None]
    gain = gain * (1 - band * 0.0) + 0  # placeholder
gain = None
# ganancia suave como función continua de L (interpolada entre tramos)
cent, gs = [], []
for lo, hi in zip(edges[:-1], edges[1:]):
    s = sel_all & (L >= lo) & (L < hi)
    if s.sum() < 2000: continue
    mean = a[s].mean(0); cent.append((lo + hi) / 2); gs.append(tgt * mean.mean() / mean)
cent = np.array(cent); gs = np.array(gs)
G3 = np.stack([np.interp(L, cent, gs[:, c]) for c in range(3)], -1)
lift = 1.15  # la remera estaba en sombra de día nublado: subirla un poco, sin quemar
corr = np.clip(a * G3 * lift, 0, 1)
b = a * (1 - w[..., None]) + corr * w[..., None]
# fondo (fuera de la persona): cielo y mar con un poco más de color, rocas un punto más cálidas
bg = 1 - m
Lb = 0.2126 * b[..., 0] + 0.7152 * b[..., 1] + 0.0722 * b[..., 2]
sat = 1 + 0.18 * bg
b = Lb[..., None] + (b - Lb[..., None]) * sat[..., None]
# contraste suave (curva S) y negros un poco más densos
def s_curve(x, k=0.10):
    return x + k * x * (1 - x) * (2 * x - 1) * -1 * -1
b = np.clip(b, 0, 1)
b = b + 0.10 * (b - 0.5) * (1 - np.abs(2 * b - 1))
b = np.clip((b - 0.015) / 0.985, 0, 1)
Image.fromarray((b * 255 + 0.5).astype(np.uint8)).save(out)
t = w > 0.8
print('tee antes', (a[t].mean(0) * 255).round(1), 'después', (b[t].mean(0) * 255).round(1), 'px', int(t.sum()))
