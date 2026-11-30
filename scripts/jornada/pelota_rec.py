# Reconstruye la pelota del saque en el clip 1 limpio de J30-A (doc 33 de Fede, punto (a).1).
# Donde la leyenda tapaba la pelota (o el borrado le comió un pedazo), se copia la pelota del cuadro
# vecino más cercano en que se ve entera y sin tocar la capa, en la posición medida (si en el original
# está entera) o interpolada de su trayectoria (si no). Mismo tamaño y desenfoque: es la misma pelota.
# Uso: python3 pelota_rec.py ORIGINAL.mp4 LIMPIO.mp4 CAPA.png SALIDA.mp4 [informe.json]
import sys, json, subprocess, numpy as np, cv2
W, H = 1080, 1920
orig_p, limp_p, capa_p, sal = sys.argv[1:5]
inf_p = sys.argv[5] if len(sys.argv) > 5 else None

def leer(src, n=None):
    cmd = ["ffmpeg", "-v", "error", "-i", src] + (["-frames:v", str(n)] if n else []) + ["-f", "rawvideo", "-pix_fmt", "rgb24", "-"]
    raw = subprocess.run(cmd, capture_output=True).stdout
    return np.frombuffer(raw, np.uint8).reshape(-1, H, W, 3)

L = leer(limp_p).copy()
L0 = {j: L[j].copy() for j in range(15, 66)}   # fondos sin tocar
O = leer(orig_p, 70)
capa = cv2.imread(capa_p, 0) > 127

def deteccion(f):
    a = f.astype(int); R, G, B = a[..., 0], a[..., 1], a[..., 2]
    m = ((R > 120) & (G > 130) & (B < 130) & (G - B > 50)).astype(np.uint8)
    m[:560] = 0; m[900:] = 0; m[:, :540] = 0; m[:, 660:] = 0
    n, lab, st, cen = cv2.connectedComponentsWithStats(m)
    c = [(st[i][4], cen[i][0], cen[i][1], lab == i) for i in range(1, n) if 4 <= st[i][4] <= 400]
    return max(c, key=lambda v: v[0]) if c else None

capa_d = cv2.dilate(capa.astype(np.uint8), np.ones((5, 5), np.uint8)) > 0
med = {}
for k in range(22, 56):
    d = deteccion(O[k])
    if d:
        area, x, y, mm = d
        med[k] = dict(x=float(x), y=float(y), area=int(area), toca=bool(capa_d[mm].any()))
# Entera = área de pelota libre (≥ 60 px). Pura = entera y sin tocar la capa (fuente de copia).
entera = {k: v for k, v in med.items() if v["area"] >= 60}
pura = sorted(k for k, v in entera.items() if not v["toca"])
# Trayectoria: cuadrática local en el tiempo con las 6 detecciones enteras más cercanas.
def tray(k):
    ks = sorted(entera, key=lambda j: abs(j - k))[:6]
    t = np.array(ks, float); xs = np.array([entera[j]["x"] for j in ks]); ys = np.array([entera[j]["y"] for j in ks])
    return float(np.polyval(np.polyfit(t, xs, 2), k)), float(np.polyval(np.polyfit(t, ys, 2), k))

# Cuadros a reconstruir: del lanzamiento al impacto, los que tocan la capa o no tienen pelota entera.
K0, K1 = 26, 54   # 0,867 s … 1,800 s (en 1,833 la pelota ya salió despedida y está entera)
R = 12
def parche(F, x, y):
    xi, yi = int(round(x)), int(round(y))
    return F[yi - R:yi + R + 1, xi - R:xi + R + 1].astype(np.float32), xi, yi

def libre(k, x, y, dist=28):
    """Cuadro limpio más cercano en el tiempo cuya pelota está a ≥ dist px de (x, y): fondo sin pelota."""
    for dk in range(1, 20):
        for j in (k + dk, k - dk):
            if j in med and abs(med[j]["y"] - y) >= dist and 20 <= j <= 60:
                return j
            if j not in med and 20 <= j <= 60 and j != k:
                # sin detección: puede estar tapada por la leyenda en el original; en el limpio no hay pelota ahí
                px, py = tray(j)
                if abs(py - y) >= dist: return j
    raise RuntimeError("sin fondo libre")

def sprite(s):
    """Pelota del cuadro puro s: alfa y color por píxel, contra el fondo del mismo lugar en otro cuadro."""
    x, y = med[s]["x"], med[s]["y"]
    P, xi, yi = parche(O[s], x, y)
    j = libre(s, x, y)
    B, _, _ = parche(O[j], xi, yi)
    D = P - B
    yel = (P[..., 1] - P[..., 2])
    C = P[yel >= np.percentile(yel, 96)].mean(0)
    a = np.clip((D * (C - B)).sum(-1) / np.maximum(((C - B) ** 2).sum(-1), 1.0), 0, 1)
    a[a < 0.10] = 0
    # Solo la pelota: disco de 7 px alrededor del centro medido (área ≈ 75 px → radio ≈ 5, más el halo del desenfoque).
    # Sin esto se cuela una luz roja de la tribuna que está al lado de la pelota en algunos cuadros fuente.
    yy, xx = np.mgrid[-R:R + 1, -R:R + 1]
    dd = np.hypot(xx - (x - xi), yy - (y - yi))
    a = a * np.clip(7.5 - dd, 0, 1)
    a = cv2.GaussianBlur(a, (3, 3), 0.6)
    Cp = np.clip((P - B * (1 - a[..., None])) / np.maximum(a, 0.35)[..., None], 0, 255)
    return a, Cp, x - xi, y - yi, j

inf = dict(medidas={str(k): v for k, v in med.items()}, puras=pura, cuadros={})
for k in range(K0, K1 + 1):
    v = med.get(k)
    necesita = (v is None) or v["toca"] or v["area"] < 60
    if not necesita: continue
    if v is not None and v["area"] >= 60: x, y, modo = v["x"], v["y"], "medida"
    else: x, y = tray(k); modo = "interpolada"
    s = min(pura, key=lambda j: (abs(j - k), j))
    a, Cp, fx, fy, js = sprite(s)
    # 1) Fondo sin pelota en el limpio: disco alrededor del destino y de los restos amarillos cercanos.
    j = libre(k, x, y)
    base = L[k].astype(np.float32)
    otro = L0[j].astype(np.float32)
    m = np.zeros((H, W), np.float32)
    cv2.circle(m, (int(round(x)), int(round(y))), 10, 1.0, -1)
    a_l = L[k].astype(int)
    rest = ((a_l[..., 1] > 120) & (a_l[..., 0] > 110) & (a_l[..., 2] < 140) & (a_l[..., 1] - a_l[..., 2] > 45)).astype(np.uint8)
    zona = np.zeros((H, W), np.uint8); cv2.circle(zona, (int(round(x)), int(round(y))), 24, 1, -1)
    rest = cv2.dilate(rest * zona, np.ones((7, 7), np.uint8)).astype(np.float32)
    m = np.maximum(m, rest)
    m = cv2.GaussianBlur(m, (7, 7), 1.5)
    base = base * (1 - m[..., None]) + otro * m[..., None]
    # 2) Pelota copiada, con corrimiento subpíxel al centro de destino.
    xi, yi = int(round(x)), int(round(y)); dx, dy = (x - xi) - fx, (y - yi) - fy
    M = np.float32([[1, 0, dx], [0, 1, dy]])
    a2 = cv2.warpAffine(a, M, a.shape[::-1], flags=cv2.INTER_LINEAR)
    C2 = cv2.warpAffine(Cp, M, a.shape[::-1], flags=cv2.INTER_LINEAR)
    sl = (slice(yi - R, yi + R + 1), slice(xi - R, xi + R + 1))
    base[sl] = base[sl] * (1 - a2[..., None]) + C2 * a2[..., None]
    L[k] = np.clip(base + 0.5, 0, 255).astype(np.uint8)
    inf["cuadros"][str(k)] = dict(t=round(k / 30, 3), x=round(x, 1), y=round(y, 1), modo=modo, fuente=s, fondo=j, alfa_suma=round(float(a.sum()), 1))
    print(k, round(k / 30, 3), modo, "x", round(x, 1), "y", round(y, 1), "fuente", s, "fondo", j, flush=True)

# Raqueta en 1,800 s (cuadro 54). Ningún cuadro la muestra entera en esa posición: en 1,767 está abajo, detrás de la
# espalda, y en 1,833 ya pasó el impacto (entera, pero en otra orientación). En 1,800 el original da el cuello (debajo
# de la leyenda) y el borde derecho y la punta del aro (en el hueco entre «E» y «A»); lo que estaba bajo las letras se
# completa con el aro como elipse sobre ese eje, con el color medido del cuello y el mismo desenfoque, solo en los
# píxeles de la capa (donde el original no tiene datos). Los demás cuadros de la raqueta quedan como en el original.
KR = 54
if KR in range(len(L)):
    I = O[KR].astype(np.float32); out = L[KR].astype(np.float32)
    P0 = np.array([615.0, 850.0]); d = np.array([663.0, 772.0]) - P0; d /= np.linalg.norm(d)
    nv = np.array([-d[1], d[0]]); nv = nv if nv[0] > 0 else -nv
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    U = (xx - P0[0]) * d[0] + (yy - P0[1]) * d[1]; V = (xx - P0[0]) * nv[0] + (yy - P0[1]) * nv[1]
    nucleo = (U > 32) & (U < 41) & (np.abs(V + 1) < 6) & ~capa
    Cr = I[nucleo].mean(0)
    uc, ea, eb, vc = 66.0, 27.0, 12.0, -1.0
    cuello = (U > 36) & (U < uc) & (np.abs(V - vc) < 9 + (U - 36) / (uc - 36) * (eb - 9))
    forma = ((((U - uc) / ea) ** 2 + ((V - vc) / eb) ** 2 <= 1) | cuello).astype(np.float32)
    alfa = cv2.GaussianBlur(forma, (0, 0), 2.4) * 0.70 * cv2.GaussianBlur(capa.astype(np.float32), (0, 0), 1.0)
    L[KR] = np.clip(out * (1 - alfa[..., None]) + Cr * alfa[..., None] + 0.5, 0, 255).astype(np.uint8)
    inf["raqueta"] = dict(cuadro=KR, t=round(KR / 30, 3), muñeca=[615, 850], hacia=[663, 772], aro_centro_u=uc, aro_semiejes=[ea, eb],
                          alfa=0.70, color=[round(float(c), 1) for c in Cr], nucleo_px=int(nucleo.sum()))
    print("raqueta", KR, "color", Cr.round(1), "px núcleo", int(nucleo.sum()))

p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", "30", "-i", "-",
                      "-vf", "scale=out_color_matrix=bt709:out_range=tv", "-c:v", "libx264", "-preset", "slow", "-crf", "8",
                      "-pix_fmt", "yuv420p", "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709", sal], stdin=subprocess.PIPE)
for f in L: p.stdin.write(f.tobytes())
p.stdin.close(); p.wait()
if inf_p: json.dump(inf, open(inf_p, "w"), indent=1, ensure_ascii=False)
print("ok", len(L), "cuadros")
