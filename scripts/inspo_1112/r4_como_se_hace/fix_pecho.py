# Reemplaza la frase del pecho generada (dice «tn f cking close.») por el estampado real
# de la blanca, con seguimiento por cuadro. Corre con /tmp/rb/bin/python.
import cv2, numpy as np, glob, os, sys
SRC = '/tmp/w/ref_hf/blanca_frente_detalle_estampado.jpg'
FR = sorted(glob.glob('/tmp/w/r4/M/m_*.png'))
OUT = '/tmp/w/r4/Mfix'; os.makedirs(OUT, exist_ok=True)
X0, Y0, X1, Y1 = 560, 640, 860, 860  # zona del pecho en 1080x1920

# --- A. estampado real: tinta negra (alfa) + estrella celeste (alfa y color)
im = cv2.imread(SRC).astype(np.float32)
im = im[840:1456, 168:1478]
lum = im.mean(2)
bg = cv2.GaussianBlur(cv2.dilate(lum, np.ones((61, 61), np.uint8)), (0, 0), 25)
d = 1 - lum / np.maximum(bg, 1)
b, g, r = im[..., 0], im[..., 1], im[..., 2]
star = ((b - r) > 18) & (d > 0.05)
star = cv2.morphologyEx(star.astype(np.uint8), cv2.MORPH_OPEN, np.ones((3, 3), np.uint8))
a_s = cv2.GaussianBlur(star.astype(np.float32), (0, 0), 1.2)
star_col = np.median(im[star > 0], axis=0)  # BGR
a_k = np.clip((d - 0.24) / (0.62 - 0.24), 0, 1) * (1 - np.clip(a_s * 1.5, 0, 1))
core = cv2.dilate((a_k > 0.5).astype(np.uint8), np.ones((9, 9), np.uint8))
a_k = a_k * core
ys, xs = np.nonzero(a_k > 0.5)
real_pts = np.stack([xs, ys], 1).astype(np.float32)

def extents(pts):
    c = pts.mean(0); u, s, vt = np.linalg.svd(pts - c, full_matrices=False)
    ax = vt[0] if vt[0][0] > 0 else -vt[0]
    ang = np.arctan2(ax[1], ax[0])
    R = np.array([[np.cos(ang), np.sin(ang)], [-np.sin(ang), np.cos(ang)]])
    q = (pts - c) @ R.T
    lo, hi = np.percentile(q, 1, 0), np.percentile(q, 99, 0)
    return c, ang, lo, hi

# --- B. tinta generada en el cuadro de referencia
def ink_mask(fr):
    roi = fr[Y0:Y1, X0:X1].astype(np.float32)
    l = roi.mean(2)
    bgl = cv2.medianBlur(l.astype(np.uint8), 31).astype(np.float32)
    m = (bgl - l) > 16
    m = cv2.morphologyEx(m.astype(np.uint8), cv2.MORPH_OPEN, np.ones((2, 2), np.uint8))
    return m

f0 = cv2.imread(FR[0])
m0 = ink_mask(f0)
ys, xs = np.nonzero(m0)
gen_pts = np.stack([xs, ys], 1).astype(np.float32)
cg, ag, lg, hg = extents(gen_pts)
cr, ar, lr, hr = extents(real_pts)
s = (hg[0] - lg[0]) / (hr[0] - lr[0])
print('escala', s, 'ang gen', np.degrees(ag), 'ang real', np.degrees(ar), 'alto gen/real', (hg[1]-lg[1]), (hr[1]-lr[1])*s)
# semejanza real -> cuadro 0 (coordenadas de la zona)
da = ag - ar
mid_r = cr + np.array([[np.cos(ar), -np.sin(ar)], [np.sin(ar), np.cos(ar)]]) @ ((lr + hr) / 2)
mid_g = cg + np.array([[np.cos(ag), -np.sin(ag)], [np.sin(ag), np.cos(ag)]]) @ ((lg + hg) / 2)
Rm = s * np.array([[np.cos(da), -np.sin(da)], [np.sin(da), np.cos(da)]])
S0 = np.hstack([Rm, (mid_g - Rm @ mid_r)[:, None]])

# refinar S0 con ECC: estampado real (borroso) contra la oscuridad de la frase generada
l0 = roi_l = f0[Y0:Y1, X0:X1].astype(np.float32).mean(2)
bg0 = cv2.GaussianBlur(cv2.dilate(l0, np.ones((15, 15), np.uint8)), (0, 0), 6)
Dg = np.clip(1 - l0 / bg0, 0, 1).astype(np.float32)
tmpl = cv2.GaussianBlur(a_k.astype(np.float32), (0, 0), 0.8 / s)
Si = cv2.invertAffineTransform(S0.astype(np.float32))  # cuadro -> real
# ECC: input(W(x)) ~ template(x), x en coords del real; W = real -> cuadro = S0
Wm = S0.astype(np.float32)
Dg_n = Dg / (Dg.max() + 1e-6); tm_n = tmpl / (tmpl.max() + 1e-6)
cc, Wm = cv2.findTransformECC(tm_n, Dg_n, Wm, cv2.MOTION_AFFINE,
                              (cv2.TERM_CRITERIA_EPS | cv2.TERM_CRITERIA_COUNT, 300, 1e-7), None, 1)
print('ECC cc', cc, 'S0', np.round(S0, 4).tolist(), 'W', np.round(Wm, 4).tolist())
S0 = Wm.astype(np.float64)
# color de tinta generada (luz cálida de la toma)
roi0 = f0[Y0:Y1, X0:X1].astype(np.float32)
ink_bgr = np.median(roi0[m0 > 0], axis=0)
paper = np.median(roi0[cv2.dilate(m0, np.ones((9, 9), np.uint8)) == 0], axis=0)
k_ratio = np.clip(ink_bgr / paper, 0, 1) * 0.70  # un poco más oscura: la generada está lavada por el desenfoque
print('tinta', ink_bgr, 'papel', paper)

rr0 = f0[Y0:Y1, X0:X1].astype(np.int16)
blu0 = ((rr0[..., 0] - rr0[..., 2]) > 4) & (cv2.dilate(m0, np.ones((25, 25), np.uint8)) > 0)
M0 = cv2.dilate((m0 | blu0).astype(np.uint8), np.ones((9, 9), np.uint8))
g0 = cv2.GaussianBlur(Dg, (0, 0), 1.0)
W, H = X1 - X0, Y1 - Y0
for i, fpath in enumerate(FR):
    fr = cv2.imread(fpath)
    li = fr[Y0:Y1, X0:X1].astype(np.float32).mean(2)
    gi = np.clip(1 - li / cv2.GaussianBlur(cv2.dilate(li, np.ones((15, 15), np.uint8)), (0, 0), 6), 0, 1).astype(np.float32)
    gi = cv2.GaussianBlur(gi, (0, 0), 1.0)
    A = np.eye(2, 3, dtype=np.float32)
    if i:
        _, A = cv2.findTransformECC(g0, gi, A, cv2.MOTION_AFFINE,
                                    (cv2.TERM_CRITERIA_EPS | cv2.TERM_CRITERIA_COUNT, 200, 1e-6), None, 5)
    # A lleva coordenadas del cuadro 0 al cuadro i (warp de g0 -> gi usa inverso), ECC devuelve i->0
    Ai = A  # ECC: input(W(x)) ~ template(x) => W lleva coords del cuadro 0 al cuadro i
    T = np.vstack([Ai, [0, 0, 1]]) @ np.vstack([S0, [0, 0, 1]])
    T = T[:2]
    # borrar la frase generada
    m = ink_mask(fr)
    rr = fr[Y0:Y1, X0:X1].astype(np.int16)
    blu = ((rr[..., 0] - rr[..., 2]) > 4) & (cv2.dilate(m, np.ones((25, 25), np.uint8)) > 0)
    m = cv2.dilate((m | blu).astype(np.uint8), np.ones((7, 7), np.uint8))
    mt = cv2.warpAffine(M0.astype(np.float32), Ai, (W, H)) > 0.3
    m = (m | mt).astype(np.uint8)
    roi = fr[Y0:Y1, X0:X1].copy()
    clean = cv2.inpaint(roi, m * 255, 6, cv2.INPAINT_TELEA).astype(np.float32)
    # grano para que el borrado no quede liso
    rng = np.random.default_rng(i)
    nz = cv2.GaussianBlur(rng.normal(0, 1.6, (H, W)).astype(np.float32), (0, 0), 0.6)
    mm = cv2.GaussianBlur(m.astype(np.float32), (0, 0), 1.5)[..., None]
    clean = clean + nz[..., None] * mm
    # estampado real deformado
    ak = cv2.warpAffine(a_k.astype(np.float32), T, (W, H), flags=cv2.INTER_AREA if s < 1 else cv2.INTER_LINEAR)
    asw = cv2.warpAffine(a_s.astype(np.float32), T, (W, H), flags=cv2.INTER_LINEAR)
    ak = cv2.GaussianBlur(ak, (0, 0), 0.6)[..., None]
    asw = cv2.GaussianBlur(asw, (0, 0), 0.7)[..., None] * 0.85
    out = clean * (1 - ak * (1 - k_ratio))
    lit = clean / paper  # luz local
    sc = star_col * 0.8 + star_col.mean() * 0.2
    out = out * (1 - asw) + asw * sc * lit
    res = fr.copy(); res[Y0:Y1, X0:X1] = np.clip(out, 0, 255).astype(np.uint8)
    cv2.imwrite(os.path.join(OUT, os.path.basename(fpath)), res)
    if i in (0, 14, 28):
        print(i, 'A', np.round(A, 3).tolist())
print('ok', len(FR))
