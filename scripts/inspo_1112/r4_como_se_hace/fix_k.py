# R4 · plano de la placa (cuadros 217-252). La cara de la placa real es metal que refleja
# el cielo (en la foto de producto se ve celeste pálido, 176,201,243). Seedance la dejó
# crema, igual que la espuma. Se enfría la cara (no el dorado) hacia un celeste pálido de
# atardecer, sin cambiar su luminancia. Donde la espuma tapa la placa, no se tiñe:
# el peso baja cuando el píxel se aparta de la cara limpia de referencia (cuadro 217).
import os, json
import numpy as np, cv2

SRC = '/tmp/w/r4/K'; OUT = '/tmp/w/r4/Kfix'; os.makedirs(OUT, exist_ok=True)
TARGET = np.array([196., 203., 214.])  # RGB, misma luminancia que la cara original
CLEAN = [217, 218, 219, 220, 221, 222, 230, 235, 236, 240, 241, 242, 243, 244, 245, 246, 247, 248, 249]

def face_quad(im, seed):
    i = im.astype(np.int32); b, g, r = i[..., 0], i[..., 1], i[..., 2]; L = (r + g + b) / 3
    gold = ((r - b) > 55) & (r > 110) & (g > 70)
    cand = ((~gold) & (L > 120)).astype(np.uint8); cand[:820] = 0; cand[1300:] = 0
    n, lab, st, cen = cv2.connectedComponentsWithStats(cand)
    k = lab[seed[1], seed[0]]
    m = (lab == k).astype(np.uint8)
    m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (25, 25)))
    cnt = max(cv2.findContours(m, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)[0], key=cv2.contourArea)
    hull = cv2.convexHull(cnt)
    eps = 0.01 * cv2.arcLength(hull, True)
    for _ in range(40):
        ap = cv2.approxPolyDP(hull, eps, True)
        if len(ap) <= 4: break
        eps *= 1.2
    ap = ap.reshape(-1, 2).astype(np.float32)
    # ordenar esquinas: sup-izq, sup-der, inf-der, inf-izq
    s = ap.sum(1); d = ap[:, 0] - ap[:, 1]
    q = np.array([ap[s.argmin()], ap[d.argmax()], ap[s.argmax()], ap[d.argmin()]])
    return q

quads = {}
for n in CLEAN:
    quads[n] = face_quad(cv2.imread(f'{SRC}/k_{n}.png'), (554, 1042))
ks = sorted(quads)
def quad_at(n):
    if n in quads: return quads[n]
    lo = max([k for k in ks if k < n], default=None); hi = min([k for k in ks if k > n], default=None)
    if lo is None: return quads[hi]
    if hi is None: return quads[lo]
    t = (n - lo) / (hi - lo); return quads[lo] * (1 - t) + quads[hi] * t

ref = cv2.imread(f'{SRC}/k_217.png').astype(np.float32)
q0 = quads[217]
log = {}
for n in range(217, 253):
    im = cv2.imread(f'{SRC}/k_{n}.png').astype(np.float32)
    q = quad_at(n)
    H = cv2.getPerspectiveTransform(q0, q)
    refw = cv2.warpPerspective(ref, H, (1080, 1920), flags=cv2.INTER_LINEAR)
    m = np.zeros((1920, 1080), np.uint8); cv2.fillConvexPoly(m, np.round(q).astype(np.int32), 1)
    m = cv2.erode(m, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (7, 7)))
    b, g, r = im[..., 0], im[..., 1], im[..., 2]
    gold = np.clip(((r - b) - 30) / 30, 0, 1)            # letras y filete dorados: sin tinte
    dev = np.abs(im - refw).mean(-1)
    same = np.exp(-(dev / 28.0) ** 2)                    # espuma encima -> peso bajo
    w = m.astype(np.float32) * (1 - gold) * same
    w = cv2.GaussianBlur(w, (0, 0), 2.0)
    face = (m > 0) & (gold < 0.2) & (same > 0.8)
    med = np.median(im[face], 0)[::-1] if face.sum() > 500 else np.array([211., 201., 188.])
    T = (TARGET / np.array([211., 201., 188.]))[::-1]     # BGR, factor fijo (sin parpadeo)
    out = im * (1 - w[..., None]) + im * T[None, None, :] * w[..., None]
    cv2.imwrite(f'{OUT}/k_{n}.png', np.clip(out, 0, 255).astype(np.uint8))
    log[n] = dict(face_px=int(face.sum()), med_rgb=[round(float(v)) for v in med], wmean=round(float(w[m > 0].mean()), 3))
json.dump(log, open(f'{OUT}/log.json', 'w'), indent=0)
print({k: log[k]['wmean'] for k in (217, 226, 229, 232, 240, 252)})
