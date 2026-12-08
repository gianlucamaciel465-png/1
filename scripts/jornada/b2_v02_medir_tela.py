# Medición de la tela blanca en B2 v01/v02 (pedido de Roma, doc 17). Máscara declarada: píxeles claros (lum > 140),
# poco saturados (croma < 0,25), sin piel (|R−G| < 14), componente conexa más grande por debajo de y = 700 (debajo del
# ranking), erosionada 5 px. «Mancha» = dentro de la máscara, B−R < 14 en v01 (se lee crema); «limpia» = B−R > 20 en v01 (la tela azulada).
import subprocess, json, sys
import numpy as np, cv2
from PIL import Image, ImageDraw
W, H = 1080, 1920
V1 = "/home/user/1/TRABAJO/jornada4/out/ROCCE_MARCA_EL_PEOR_LUGAR_v01.mp4"
V2 = "/home/user/1/TRABAJO/jornada4/out/ROCCE_MARCA_EL_PEOR_LUGAR_v02.mp4"
def dec(p):
    pr = subprocess.Popen(["ffmpeg", "-v", "error", "-i", p, "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
    while True:
        b = pr.stdout.read(W * H * 3)
        if len(b) < W * H * 3: break
        yield np.frombuffer(b, np.uint8).reshape(H, W, 3)
def mascara(f, y0=700):
    x = f.astype(np.float32); r, g, b = x[..., 0], x[..., 1], x[..., 2]
    lum = 0.2126 * r + 0.7152 * g + 0.0722 * b
    mx = x.max(2); mn = x.min(2); ch = (mx - mn) / np.maximum(mx, 1)
    m = ((lum > 140) & (ch < 0.25) & (np.abs(r - g) < 14)).astype(np.uint8); m[:y0] = 0
    n, lab, st, _ = cv2.connectedComponentsWithStats(m, 8)
    if n < 2: return np.zeros_like(m, bool)
    k = 1 + int(np.argmax(st[1:, cv2.CC_STAT_AREA]))
    return cv2.erode((lab == k).astype(np.uint8), np.ones((11, 11), np.uint8)) > 0
def ejes(f, m):
    x = f.astype(np.float32)[m]
    if len(x) < 200: return None
    r, g, b = x[:, 0], x[:, 1], x[:, 2]
    return [round(float((b - r).mean()), 2), round(float((g - (r + b) / 2).mean()), 2), int(len(x))]
COPIA = [(0, 45), (90, 135), (205, 306)]; RECOD = [(45, 90), (135, 205), (306, 414)]
CORR = [(45, 89, 620), (162, 197, 300), (324, 413, 620)]
def clase(k):
    if any(a <= k < b for a, b in COPIA): return "copiado"
    if any(a <= k <= b for a, b, _ in CORR): return "corregido"
    return "recodificado_sin_corregir"
dif = {"copiado": 0.0, "recodificado_sin_corregir": [0.0, 0.0], "corregido_fuera_de_la_tela": [0.0, 0.0]}
res = {"r2": {}, "sol_162_197": {}, "cta_324_413": {}, "estampado_celeste": {}}
keep = {}
for k, (a, c) in enumerate(zip(dec(V1), dec(V2))):
    dd = np.abs(a.astype(np.int16) - c.astype(np.int16)); cl = clase(k)
    if cl == "copiado": dif["copiado"] = max(dif["copiado"], float(dd.max()))
    elif cl == "recodificado_sin_corregir":
        dif[cl][0] = max(dif[cl][0], float(dd.max())); dif[cl][1] = max(dif[cl][1], float(dd.mean()))
    else:
        y0 = [y for a0, b0, y in CORR if a0 <= k <= b0][0]
        m = mascara(a, y0)  # tela en v01; fuera de ella (dilatada 41 px) solo debería haber ruido de recodificación
        lejos = ~cv2.dilate(m.astype(np.uint8), np.ones((41, 41), np.uint8)).astype(bool)
        e = dd.max(2)[lejos]; dif["corregido_fuera_de_la_tela"][0] = max(dif["corregido_fuera_de_la_tela"][0], float(np.percentile(e, 99.9)))
        dif["corregido_fuera_de_la_tela"][1] = max(dif["corregido_fuera_de_la_tela"][1], float(e.mean()))
    if 45 <= k <= 89:
        m = mascara(a); x = a.astype(np.float32)
        bm = x[..., 2] - x[..., 0]; man, lim = m & (bm < 14), m & (bm > 20)
        res["r2"][k] = dict(v01_mancha=ejes(a, man), v01_limpia=ejes(a, lim), v02_mancha=ejes(c, man), v02_limpia=ejes(c, lim),
                            v01_tela=ejes(a, m), v02_tela=ejes(c, m))
        if k in (45, 67, 89): keep[k] = (a.copy(), c.copy())
    elif 162 <= k <= 197 and k % 5 == 2:
        m = mascara(a, 400); res["sol_162_197"][k] = dict(v01=ejes(a, m), v02=ejes(c, m))
    elif 324 <= k <= 413 and k % 10 == 4:
        m = mascara(a, 600); res["cta_324_413"][k] = dict(v01=ejes(a, m), v02=ejes(c, m))
    if k in (67, 187, 368):
        # estampado celeste (cursiva, estrella): píxeles azulados y saturados en v01; se mide cuánto se movió su color
        x = a.astype(np.float32); ch = (x.max(2) - x.min(2)) / np.maximum(x.max(2), 1)
        cel = ((x[..., 2] - x[..., 0]) > 40) & (ch > 0.25); cel[:300] = 0
        if cel.sum() > 50:
            res["estampado_celeste"][k] = dict(px=int(cel.sum()), v01_rgb=[round(float(v), 1) for v in x[cel].mean(0)],
                                               v02_rgb=[round(float(v), 1) for v in c.astype(np.float32)[cel].mean(0)])
        if k in (187, 368): keep[k] = (a.copy(), c.copy())
def rango(vals, i):
    v = [x[i] for x in vals if x]; return [min(v), max(v)] if v else None
r2 = res["r2"].values()
res["resumen"] = dict(
    dif_por_clase=dif,
    r2_v01_mancha_menos_limpia_BR=rango([[m["v01_mancha"][0] - m["v01_limpia"][0]] for m in r2 if m["v01_mancha"] and m["v01_limpia"]], 0),
    r2_v02_mancha_menos_limpia_BR=rango([[m["v02_mancha"][0] - m["v02_limpia"][0]] for m in r2 if m["v02_mancha"] and m["v02_limpia"]], 0),
    r2_v02_mancha_menos_limpia_G=rango([[m["v02_mancha"][1] - m["v02_limpia"][1]] for m in r2 if m["v02_mancha"] and m["v02_limpia"]], 0),
    r2_v01_tela_BR=rango([m["v01_tela"] for m in r2], 0), r2_v01_tela_G=rango([m["v01_tela"] for m in r2], 1),
    r2_v02_tela_BR=rango([m["v02_tela"] for m in r2], 0), r2_v02_tela_G=rango([m["v02_tela"] for m in r2], 1),
    sol_v01_BR=rango([v["v01"] for v in res["sol_162_197"].values()], 0), sol_v01_G=rango([v["v01"] for v in res["sol_162_197"].values()], 1),
    sol_v02_BR=rango([v["v02"] for v in res["sol_162_197"].values()], 0), sol_v02_G=rango([v["v02"] for v in res["sol_162_197"].values()], 1),
    cta_v01_BR=rango([v["v01"] for v in res["cta_324_413"].values()], 0), cta_v01_G=rango([v["v01"] for v in res["cta_324_413"].values()], 1),
    cta_v02_BR=rango([v["v02"] for v in res["cta_324_413"].values()], 0), cta_v02_G=rango([v["v02"] for v in res["cta_324_413"].values()], 1),
    estampado_celeste=res["estampado_celeste"])
json.dump(res, open("b2v02_tela.json", "w"), indent=1)
print(json.dumps(res["resumen"], indent=1))
for k, (a, c) in keep.items():
    Image.fromarray(np.hstack([a, c])).resize((1080, 960), Image.LANCZOS).save(f"b2_v01_v02_c{k}.jpg", quality=88)
    Image.fromarray(c).save(f"b2v02_c{k}_1080.jpg", quality=90)
    if k == 67:
        mm = mascara(a); vis = a.copy(); vis[mm] = (vis[mm] * 0.5 + np.array([0, 120, 255]) * 0.5).astype(np.uint8)
        Image.fromarray(vis).resize((540, 960)).save("b2v01_c67_mascara.jpg", quality=85)
