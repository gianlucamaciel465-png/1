#!/usr/bin/env python3
"""Control de destellos (criterio WCAG 2.x «general flash»): cuenta pares de cambios opuestos de
luminancia relativa >= 0,10 donde la imagen más oscura queda < 0,80, sobre el promedio de la
pantalla y de la peor ventana de 1/4 de pantalla. Falla si hay más de 3 destellos en 1 s.
Uso: destellos.py VIDEO"""
import sys, subprocess, numpy as np
v = sys.argv[1]
fps = float(eval(subprocess.check_output(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries',
      'stream=r_frame_rate', '-of', 'csv=p=0', v]).decode().strip()))
w, h = 54, 96
raw = subprocess.check_output(['ffmpeg', '-v', 'error', '-i', v, '-vf', f'scale={w}:{h}:flags=area,format=rgb24', '-f', 'rawvideo', '-'])
fr = np.frombuffer(raw, np.uint8).reshape(-1, h, w, 3).astype(np.float32) / 255
lin = np.where(fr <= 0.04045, fr / 12.92, ((fr + 0.055) / 1.055) ** 2.4)
Y = lin[..., 0] * 0.2126 + lin[..., 1] * 0.7152 + lin[..., 2] * 0.0722
regions = {'pantalla': (slice(None), slice(None))}
for i, ys in enumerate([slice(0, 48), slice(24, 72), slice(48, 96)]):
    for j, xs in enumerate([slice(0, 27), slice(13, 40), slice(27, 54)]):
        regions[f'cuarto_{i}{j}'] = (ys, xs)
worst = (0, None, None)
for name, (ys, xs) in regions.items():
    s = Y[:, ys, xs].mean(axis=(1, 2))
    # extremos con histéresis: ignora mesetas y ruido < 0,01 (la versión 1 no veía extremos en mesetas)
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
    trans = []
    for a, b in zip(ext[:-1], ext[1:]):
        d = s[b] - s[a]
        if abs(d) >= 0.10 and min(s[a], s[b]) < 0.80:
            trans.append((b, np.sign(d)))
    # destello = par de transiciones opuestas
    flashes = [t[0] for t in trans]
    n = int(fps)
    mx = 0; at = None
    for k in range(len(flashes)):
        c = sum(1 for f in flashes if flashes[k] <= f < flashes[k] + n) / 2.0
        if c > mx:
            mx, at = c, flashes[k]
    if mx > worst[0]:
        worst = (mx, name, at)
print(f'{v}: máximo {worst[0]:.1f} destellos/s ({worst[1]}, desde el cuadro {worst[2]}) -> {"FALLA" if worst[0] > 3 else "PASA"}')
