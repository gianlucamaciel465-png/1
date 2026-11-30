# Borra la leyenda incrustada en inglés de un clip oficial con paneo (J30-A, clip 1 «FOUR IN A ROW»), sin banda.
# La leyenda es una capa fija de pantalla: letras blancas opacas + contorno/sombra negra opaca de 10–16 px.
# 1) máscara exacta de la capa: píxeles que no cambian mientras la tribuna se mueve (1,9–4,7 s, paneo de ≈650 px):
#    blanco (mín > 200) o negro (máx < 9) o desvío temporal bajo, a ≤ 24 px de una letra; + 1 px de borde;
# 2) alineación de la escena entre cuadros: homografía por ORB + RANSAC fuera de la máscara (tribuna);
# 3) cada píxel de la capa se rellena con el mismo punto de la escena en el cuadro más cercano en que estaba a la vista.
#    Lo que no es capa (la pelota entre letras, la raqueta) queda con los píxeles originales. Las fuentes son cuadros desde
#    1,93 s (sin pelota ni raqueta en la franja); hasta 2,5 s la tribuna todavía está quieta.
# v5 (30/11, doc 33 de Fede): el relleno era un mosaico (cada píxel del cuadro fuente más cercano que lo tenía a la vista):
#    dejaba rayitas verticales cortas (pedazos angostos de cuadros distintos) y titilaba con la cámara quieta (2,0 niveles
#    por cuadro contra 0,4 de la tribuna real). Ahora cada píxel es el promedio ponderado de las 40 fuentes más cercanas
#    (peso exp(−|j−k|/8) × confianza de la homografía): sin costuras y estable, porque con la cámara quieta las fuentes y sus
#    pesos relativos son los mismos en todos los cuadros. MODO=cercano reproduce la v4.
# Uso: python3 borrar_leyenda.py CLIP.mp4 T_FIN SALIDA.mp4 [informe.json] [T_TOTAL]
# (codifica con la misma matriz BT.709 que el motor, si no el color se corre al volver a leerlo)
import sys, os, json, subprocess, numpy as np, cv2
MODO = os.environ.get('MODO', 'promedio'); NFUENTES, TAU = 40, 8.0
src, t_fin, salida = sys.argv[1], float(sys.argv[2]), sys.argv[3]
inf = sys.argv[4] if len(sys.argv) > 4 else None
t_total = float(sys.argv[5]) if len(sys.argv) > 5 else None   # sigue con el original sin tocar hasta t_total
W, H, FPS = 1080, 1920, 30
Y0, Y1 = 450, 1050
n = int(round(t_fin * FPS))
RECT = [(876, 754, 934, 813)]           # 🇮🇹 al final de la leyenda (x 882–928, y 760–807 con desvío temporal < 3) + 6 px
J_MIN = int(round(1.93 * FPS))          # fuentes desde 1,93 s: la pelota ya salió por la izquierda y el que saca está abajo
                                        # (antes se copiaban pedazos de pelota y de raqueta de los cuadros vecinos)
raw = subprocess.run(["ffmpeg", "-v", "error", "-i", src, "-frames:v", str(n), "-f", "rawvideo", "-pix_fmt", "rgb24", "-"],
                     capture_output=True).stdout
F = np.frombuffer(raw, np.uint8).reshape(-1, H, W, 3)[:n]
B = np.ascontiguousarray(F[:, Y0:Y1])
G = np.array([cv2.cvtColor(b, cv2.COLOR_RGB2GRAY) for b in B])
h = Y1 - Y0
# --- 1) máscara exacta
a0, a1 = int(1.9 * FPS), min(n, int(4.7 * FPS))
mn, mx = G[a0:a1].min(axis=0), G[a0:a1].max(axis=0)
sd = G[a0:a1].astype(np.float32).std(axis=0)
letra = (mn > 200).astype(np.uint8)
letra[:236 - 0] = 0; letra[370:] = 0                          # filas 686–820 de la imagen
cerca = cv2.dilate(letra, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (49, 49))) > 0
capa = cerca & ((mn > 200) | (mx < 9) | (sd < 3.0))
for (x0, y0_, x1, y1_) in RECT:                                # zonas fijas que no son blanco ni negro (emoji de la bandera)
    capa[y0_ - Y0:y1_ - Y0, x0:x1] = True
capa = cv2.dilate(capa.astype(np.uint8), np.ones((3, 3), np.uint8)) > 0
ys, xs = np.nonzero(capa)
print("capa filas", ys.min() + Y0, ys.max() + Y0, "cols", xs.min(), xs.max(), "px", int(capa.sum()))
# --- 2) rasgos por cuadro
orb = cv2.ORB_create(3000)
mrasgos = (~cv2.dilate(capa.astype(np.uint8), np.ones((15, 15), np.uint8)).astype(bool)).astype(np.uint8) * 255
KD = [orb.detectAndCompute(g, mrasgos) for g in G]
bf = cv2.BFMatcher(cv2.NORM_HAMMING)
cache = {}
def homog(k, j):
    if (k, j) in cache: return cache[(k, j)]
    kk, dk = KD[k]; kj, dj = KD[j]
    m = bf.knnMatch(dj, dk, k=2)
    bue = [a for a, b in (p for p in m if len(p) == 2) if a.distance < 0.75 * b.distance]
    if len(bue) < 30: cache[(k, j)] = None; return None
    pj = np.float32([kj[a.queryIdx].pt for a in bue]); pk = np.float32([kk[a.trainIdx].pt for a in bue])
    Hm, inl = cv2.findHomography(pj, pk, cv2.RANSAC, 2.0)
    r = (Hm, int(inl.sum())) if Hm is not None and inl.sum() >= 25 else None
    cache[(k, j)] = r
    return r
cf = capa.astype(np.float32)
out = F.copy()
reg = []
for k in range(n):
    hueco = capa.copy()
    rel = np.zeros_like(B[k])
    usados = []
    acc = np.zeros((h, W, 3), np.float32); wsum = np.zeros((h, W), np.float32)
    cand = [j for j in sorted(range(n), key=lambda j: (abs(j - k), j)) if j != k and j >= J_MIN]
    if MODO != "cercano": cand = cand[:NFUENTES]
    for j in cand:
        r = homog(k, j)
        if r is None: continue
        Hm, ni = r
        gj = cv2.warpPerspective(B[j], Hm, (W, h), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=0)
        vj = cv2.warpPerspective(np.ones((h, W), np.uint8), Hm, (W, h), flags=cv2.INTER_NEAREST, borderValue=0) > 0
        mj = cv2.warpPerspective(cf, Hm, (W, h), flags=cv2.INTER_LINEAR, borderValue=1) > 0.01
        if MODO == "cercano":
            ok = hueco & vj & ~mj
            if ok.any():
                rel[ok] = gj[ok]; hueco &= ~ok; usados.append((j, int(ok.sum()), ni))
            if not hueco.any(): break
        else:
            ok = capa & vj & ~mj
            if ok.any():
                w = float(np.exp(-abs(j - k) / TAU) * ni / (ni + 50.0))
                acc[ok] += w * gj[ok].astype(np.float32); wsum[ok] += w; usados.append((j, int(ok.sum()), ni))
    if MODO != "cercano":
        llen = wsum > 0
        rel[llen] = np.clip(acc[llen] / wsum[llen][:, None] + 0.5, 0, 255).astype(np.uint8)
        hueco = capa & ~llen
        # lo que ninguna de las 40 fuentes ve: fuente más cercana que lo tenga, más allá de las 40
        resto = [j for j in sorted(range(n), key=lambda j: (abs(j - k), j)) if j != k and j >= J_MIN][NFUENTES:]
        for j in resto:
            if not hueco.any(): break
            r = homog(k, j)
            if r is None: continue
            Hm, ni = r
            gj = cv2.warpPerspective(B[j], Hm, (W, h), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=0)
            vj = cv2.warpPerspective(np.ones((h, W), np.uint8), Hm, (W, h), flags=cv2.INTER_NEAREST, borderValue=0) > 0
            mj = cv2.warpPerspective(cf, Hm, (W, h), flags=cv2.INTER_LINEAR, borderValue=1) > 0.01
            ok = hueco & vj & ~mj
            if ok.any(): rel[ok] = gj[ok]; hueco &= ~ok; usados.append((j, int(ok.sum()), ni))
    comp = B[k].copy()
    comp[capa] = rel[capa]
    comp[hueco] = B[k][hueco]
    out[k, Y0:Y1] = comp
    reg.append(dict(c=k, fuentes=usados[:6], sin_fuente=int(hueco.sum())))
    if k % 20 == 0: print(k, usados[:4], "sin fuente", int(hueco.sum()), flush=True)
p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", "30", "-i", "-",
                      "-c:v", "libx264", "-crf", "8", "-preset", "medium", "-pix_fmt", "yuv420p",
                      "-vf", "scale=out_color_matrix=bt709:out_range=tv", "-color_primaries", "bt709",
                      "-color_trc", "bt709", "-colorspace", "bt709", salida], stdin=subprocess.PIPE)
p.stdin.write(out.tobytes())
if t_total:
    m = int(round(t_total * FPS))
    raw2 = subprocess.run(["ffmpeg", "-v", "error", "-i", src, "-frames:v", str(m), "-f", "rawvideo", "-pix_fmt", "rgb24", "-"],
                          capture_output=True).stdout
    p.stdin.write(np.frombuffer(raw2, np.uint8).reshape(-1, H, W, 3)[n:m].tobytes())
p.stdin.close(); p.wait()
full = np.zeros((H, W), np.uint8); full[Y0:Y1] = capa * 255
cv2.imwrite(salida + ".capa.png", full)
if inf: json.dump(dict(capa_filas=[int(ys.min() + Y0), int(ys.max() + Y0)], capa_cols=[int(xs.min()), int(xs.max())], cuadros=reg), open(inf, "w"))
print("listo", salida)
