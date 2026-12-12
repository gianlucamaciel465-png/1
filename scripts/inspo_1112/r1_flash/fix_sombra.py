# R1: borra la sombra de la cabeza (flash) que quedó como un óvalo gris liso sobre la espuma en k4b.
# Clona espuma de arriba (mismo cuadro, desplazamiento fijo) con seamlessClone sobre la máscara de la sombra.
# Corre con /tmp/rb/bin/python. Entrada y salida en la geometría de la fuente (1080x1912).
import cv2, numpy as np, subprocess, sys
SRC = '/tmp/w/r1/vid/k4b.mp4'; OUT = '/tmp/w/r1/vid/k4b_fix.mp4'
W, H = 1080, 1912
raw = subprocess.check_output(['ffmpeg', '-v', 'error', '-i', SRC, '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-'])
fr = np.frombuffer(raw, np.uint8).reshape(-1, H, W, 3)
X0, Y0, X1, Y1 = 60, 520, 560, 1060          # zona de búsqueda
DY = -200                                       # la espuma de arriba sirve de fuente
enc = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', '24', '-i', '-',
                        '-c:v', 'libx264', '-crf', '6', '-preset', 'medium', '-pix_fmt', 'yuv444p', OUT], stdin=subprocess.PIPE)
areas = []
for i, f in enumerate(fr):
    img = f.copy()
    roi = img[Y0:Y1, X0:X1].astype(np.float32)
    lum = roi.mean(2)
    # espuma: clara; sombra: gris azulado, lisa, más oscura que la espuma de alrededor; remera/piel: oscuras
    loc = cv2.GaussianBlur(cv2.dilate(lum, np.ones((41, 41), np.uint8)), (0, 0), 15)
    var = cv2.GaussianBlur((lum - cv2.GaussianBlur(lum, (0, 0), 3)) ** 2, (0, 0), 5)
    m = ((lum > 85) & (lum < 185) & (loc - lum > 30) & (var < 60)).astype(np.uint8)
    m = cv2.morphologyEx(m, cv2.MORPH_OPEN, np.ones((7, 7), np.uint8))
    n, lab, st, cen = cv2.connectedComponentsWithStats(m)
    best = 0; ba = 0
    for k in range(1, n):
        x, y, w, h, a = st[k]
        if a > ba and 40 < w < 260 and 60 < h < 300: best, ba = k, a
    if best:
        mask = (lab == best).astype(np.uint8)
        mask = cv2.morphologyEx(mask, cv2.MORPH_CLOSE, np.ones((25, 25), np.uint8))
        mask = cv2.dilate(mask, np.ones((15, 15), np.uint8))
        full = np.zeros((H, W), np.uint8); full[Y0:Y1, X0:X1] = mask
        # no tocar la remera ni la piel (oscuras)
        dark = cv2.dilate((img.mean(2) < 70).astype(np.uint8), np.ones((9, 9), np.uint8))
        full[dark > 0] = 0
        ys, xs = np.nonzero(full)
        cx, cy = int((xs.min() + xs.max()) / 2), int((ys.min() + ys.max()) / 2)
        srcimg = np.roll(img, -DY, axis=0)          # la fila y toma la de y+DY (espuma de arriba)
        try:
            img = cv2.seamlessClone(srcimg, img, full * 255, (cx, cy), cv2.NORMAL_CLONE)
        except cv2.error as e:
            print('falló', i, e, file=sys.stderr)
        areas.append((i, int(full.sum())))
    else:
        areas.append((i, 0))
    enc.stdin.write(img.tobytes())
enc.stdin.close(); enc.wait()
print('áreas', areas[::10], 'sin detectar', [a for a in areas if a[1] == 0][:20])
