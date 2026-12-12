# R4 v03 · el plano del perchero (Mfix2, 29 cuadros) se estira a 34 cuadros (×1,17) para
# ocupar el lugar que deja la red. Interpolación por flujo óptico DIS entre cuadros vecinos
# (el plano es un acercamiento lento: ≤ ~1,5 px por cuadro). Salida: Mstr/m_000..033.png
import os, glob
import numpy as np, cv2

SRC = sorted(glob.glob('/tmp/w/r4/Mfix2/m_*.png'), key=lambda p: int(p.split('_')[-1][:-4]))
OUT = '/tmp/w/r4/Mstr'; os.makedirs(OUT, exist_ok=True)
N_OUT = int(os.environ.get('N_OUT', '34'))
F = [cv2.imread(p) for p in SRC]
G = [cv2.cvtColor(f, cv2.COLOR_BGR2GRAY) for f in F]
dis = cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM)
h, w = G[0].shape
yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
cache = {}
def flows(i):
    if i not in cache:
        cache[i] = (dis.calc(G[i], G[i + 1], None), dis.calc(G[i + 1], G[i], None))
    return cache[i]
mags = []
for k in range(N_OUT):
    t = k * (len(F) - 1) / (N_OUT - 1)
    i = min(int(np.floor(t)), len(F) - 2); a = t - i
    if a < 1e-4:
        out = F[i]
    elif a > 1 - 1e-4:
        out = F[i + 1]
    else:
        f01, f10 = flows(i)
        mags.append(float(np.percentile(np.hypot(f01[..., 0], f01[..., 1]), 99)))
        # muestreo hacia atrás aproximado: I0(x - a·F01), I1(x - (1-a)·F10)
        w0 = cv2.remap(F[i], xx - a * f01[..., 0], yy - a * f01[..., 1], cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
        w1 = cv2.remap(F[i + 1], xx - (1 - a) * f10[..., 0], yy - (1 - a) * f10[..., 1], cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
        out = np.clip((1 - a) * w0.astype(np.float32) + a * w1.astype(np.float32), 0, 255).astype(np.uint8)
    cv2.imwrite(f'{OUT}/m_{k:03d}.png', out)
print('cuadros', N_OUT, 'flujo p99 px (máx):', round(max(mags), 2) if mags else 0)
