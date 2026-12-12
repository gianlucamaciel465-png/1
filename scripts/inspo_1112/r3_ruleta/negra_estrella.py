# Negra v04: en la prenda real la estrella y las letras del pecho son color crema (sin celeste).
# Re-tiñe solo el estampado del pecho del packshot: luminancia intacta, tono crema medido en la foto real.
import numpy as np
from PIL import Image
src, out = '/tmp/w/r3/hf/g2.png', '/tmp/w/r3/in_v04/negra_estudio.png'
a = np.asarray(Image.open(src).convert('RGB')).astype(np.float32)
y0, y1, x0, x1 = 860, 1200, 780, 1240
c = a[y0:y1, x0:x1]
L = 0.2126 * c[..., 0] + 0.7152 * c[..., 1] + 0.0722 * c[..., 2]
cream = np.array([181.1, 177.8, 168.9]); cream = cream / (0.2126 * cream[0] + 0.7152 * cream[1] + 0.0722 * cream[2])
w = np.clip((L - 45) / 50, 0, 1)[..., None]           # solo el estampado (claro sobre tela negra)
c2 = c * (1 - w) + (L[..., None] * cream) * w
a[y0:y1, x0:x1] = c2
Image.fromarray(np.clip(a + 0.5, 0, 255).astype(np.uint8)).save(out)
b = (c[..., 2] - c[..., 0] > 25) & (L > 80)
print('estrella px', int(b.sum()), 'antes', c[b].mean(0).round(1), 'después', c2[b].mean(0).round(1))
