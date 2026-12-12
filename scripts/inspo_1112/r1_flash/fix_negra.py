# R1 · chico en el aire (k1.mp4). En la negra real, ROCCÉ de la espalda es tono sobre tono
# (apenas más claro que la remera); Kling lo dejó gris azulado y muy visible (52,65,92 sobre
# tela 27,29,42). Se oscurece hacia ~1,35 x la tela, conservando la textura de la letra.
# La cursiva (gris claro neutro) y el cielo (azul saturado) quedan afuera por color.
import subprocess, sys
import numpy as np, cv2

SRC = '/tmp/w/r1/vid/k1.mp4'; OUT = '/tmp/w/r1/vid/k1_fix.mp4'
W, H = 1080, 1912
E = lambda k: cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (k, k))
rd = subprocess.Popen(['ffmpeg', '-v', 'error', '-i', SRC, '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], stdout=subprocess.PIPE)
wr = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', '24', '-i', '-',
                       '-c:v', 'libx264', '-crf', '6', '-preset', 'slow', '-pix_fmt', 'yuv444p', OUT], stdin=subprocess.PIPE)
n = 0; stats = []
while True:
    b = rd.stdout.read(W * H * 3)
    if len(b) < W * H * 3: break
    im = np.frombuffer(b, np.uint8).reshape(H, W, 3).astype(np.float32)
    r, g, bl = im[..., 0], im[..., 1], im[..., 2]
    L = (r + g + bl) / 3; br = bl - r
    dark = ((L < 48) & (br < 40)).astype(np.uint8)
    dark = cv2.morphologyEx(dark, cv2.MORPH_CLOSE, E(41))
    cnts, _ = cv2.findContours(dark, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    inside = np.zeros_like(dark)
    if cnts:
        big = max(cnts, key=cv2.contourArea)
        cv2.drawContours(inside, [big], -1, 1, -1)
    inside = cv2.erode(inside, E(9)).astype(np.float32)
    # tela local (oscura) para el croma y el nivel
    teem = ((L < 45) & (inside > 0)).astype(np.float32)
    tw = cv2.GaussianBlur(teem, (0, 0), 15)
    tee = cv2.GaussianBlur(im * teem[..., None], (0, 0), 15) / np.maximum(tw, 1e-3)[..., None]
    Lt = tee.mean(-1); brt = tee[..., 2] - tee[..., 0]
    # cursiva (gris claro) protegida con su borde
    curs = cv2.dilate((L > 110).astype(np.uint8), E(9)).astype(np.float32)
    wgt = np.clip((br - brt - 10) / 10, 0, 1) * np.clip((60 - br) / 15, 0, 1) * np.clip((L - 42) / 12, 0, 1) * inside * (1 - curs)
    # zona de ROCCÉ: encima de la cursiva (los brillos del short negro quedan afuera)
    sat = im.max(-1) - im.min(-1)
    cm = ((L > 110) & (sat < 35) & (inside > 0)).astype(np.uint8)
    cm[1000:] = 0                       # la espuma del mar abajo queda afuera
    cm = cv2.dilate(cm, E(21))
    nc, lab, st, _ = cv2.connectedComponentsWithStats(cm)
    zone = np.zeros_like(L)
    if nc > 1:
        k = 1 + np.argmax(st[1:, cv2.CC_STAT_AREA])
        x0, y0, ww, hh = st[k, 0], st[k, 1], st[k, 2], st[k, 3]
        zone[max(y0 - 300, 0):y0 + 120, max(x0 - 40, 0):x0 + ww + 40] = 1
    zone = cv2.GaussianBlur(zone, (0, 0), 8)
    wgt = cv2.GaussianBlur(wgt * zone, (0, 0), 1.0)
    # letra: nivel 1,35 x tela, textura relativa comprimida, croma de la tela
    Lm = np.median(L[wgt > 0.5]) if (wgt > 0.5).sum() > 200 else 70.0
    newL = Lt * 1.35 * (np.maximum(L, 1) / Lm) ** 0.7
    tgt = tee / np.maximum(Lt, 1)[..., None] * newL[..., None]
    out = im * (1 - wgt[..., None]) + tgt * wgt[..., None]
    wr.stdin.write(np.clip(out, 0, 255).astype(np.uint8).tobytes())
    stats.append(int((wgt > 0.5).sum())); n += 1
wr.stdin.close(); wr.wait(); rd.wait()
print('cuadros', n, 'px letra (16..57):', stats[16:58:6])
