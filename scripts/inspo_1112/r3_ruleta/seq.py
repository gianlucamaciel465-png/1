# Simulación de destellos de la secuencia de tarjetas (mismo criterio que /tmp/w/destellos.py).
import numpy as np, json, sys
from PIL import Image
sys.path.insert(0, '/tmp/w/r3')
W, H = 54, 96
DUR = [2] * 25 + [3] * 9 + [4] * 5 + [5, 5, 6, 6, 7, 7, 8, 9, 10, 12, 14, 17, 20, 18]
assert sum(DUR) == 241 and len(DUR) == 53

def lumgrid(path):
    im = Image.open(path).convert('RGB').resize((W, H), Image.BOX)
    fr = np.asarray(im).astype(np.float32) / 255
    lin = np.where(fr <= 0.04045, fr / 12.92, ((fr + 0.055) / 1.055) ** 2.4)
    return lin[..., 0] * 0.2126 + lin[..., 1] * 0.7152 + lin[..., 2] * 0.0722

REG = {'pantalla': (slice(None), slice(None))}
for i, ys in enumerate([slice(0, 48), slice(24, 72), slice(48, 96)]):
    for j, xs in enumerate([slice(0, 27), slice(13, 40), slice(27, 54)]):
        REG[f'c{i}{j}'] = (ys, xs)

def regions(Y):
    return np.array([Y[ys, xs].mean() for ys, xs in REG.values()])

def flashes(series, fps=30):
    worst = (0, None, None)
    for r, name in enumerate(REG):
        s = series[:, r]
        ext = [0]; cand = 0; dirn = 0
        for k in range(1, len(s)):
            if dirn >= 0 and s[k] >= s[cand]:
                cand = k; dirn = dirn or (1 if s[k] - s[ext[-1]] > 0.01 else 0)
            elif dirn <= 0 and s[k] <= s[cand]:
                cand = k; dirn = dirn or (-1 if s[ext[-1]] - s[k] > 0.01 else 0)
            if dirn == 1 and s[cand] - s[k] > 0.01:
                ext.append(cand); cand = k; dirn = -1
            elif dirn == -1 and s[k] - s[cand] > 0.01:
                ext.append(cand); cand = k; dirn = 1
        ext.append(cand)
        tr = [b for a, b in zip(ext[:-1], ext[1:]) if abs(s[b] - s[a]) >= 0.10 and min(s[a], s[b]) < 0.80]
        for k in range(len(tr)):
            c = sum(1 for f in tr if tr[k] <= f < tr[k] + fps) / 2
            if c > worst[0]: worst = (c, name, tr[k])
    return worst

if __name__ == '__main__':
    import glob, os
    L = {os.path.basename(f)[:-4]: regions(lumgrid(f)) for f in glob.glob('/tmp/w/r3/cards/*.png')}
    for n, v in sorted(L.items(), key=lambda kv: kv[1][0]):
        print(f'{n:12s} pant {v[0]:.2f}  min {v[1:].min():.2f}  max {v[1:].max():.2f}')
    json.dump({k: v.tolist() for k, v in L.items()}, open('/tmp/w/r3/lum.json', 'w'))
