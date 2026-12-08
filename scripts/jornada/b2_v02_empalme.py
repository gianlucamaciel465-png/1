# B2 «El peor lugar» v02 (29/11/2026, pedido de Roma, doc 17): cambia SOLO el color de la tela blanca en las tomas HLG:
# r2 (45–89, IMG_4531), la blanca al sol (162–197, 5353) y el CTA (324–413, 4625).
# En v01 la blanca a contraluz se ve con manchas crema: la tela quedó azulada y protegida como si fuera la cursiva celeste,
# y solo las zonas donde transparenta la gráfica de la espalda se neutralizaron (ver crema_a_neutro).
# Método: empalme a nivel de flujo. v01 tiene cuadros clave (IDR, GOP cerrado) en 0, 45, 90, 135, 205, 234 y 306:
#   - los GOP sin cuadros corregidos se copian tal cual del flujo de v01 (decodifican idénticos, diferencia 0);
#   - los GOP con cuadros corregidos (45–89, 135–204, 306–413) se decodifican de v01, se corrige solo el color de la tela
#     en los cuadros pedidos y se recodifican con los mismos parámetros de x264 que el motor (comun.Codificador). Los
#     cuadros sin corregir de esos GOP (135–161, 198–204, 306–323) pasan por una segunda codificación (diferencia mínima);
#   - el audio se copia de v01 (mismo flujo).
# Uso: python3 scripts/jornada/b2_v02_empalme.py V01.mp4 V02.mp4 TRABAJO_DIR
import sys, os, subprocess, json
import numpy as np, cv2

V01, V02, TMP = sys.argv[1], sys.argv[2], sys.argv[3]
os.makedirs(TMP, exist_ok=True)
W, H = 1080, 1920


def crema_a_neutro(f, y0=620):
    """tela de la blanca → gris neutro con su misma luminancia.
    Diagnóstico (cuadro 67 de v01): la tela «limpia» quedó azulada (B−R ≈ +26, G−(R+B)/2 ≈ −13) porque supera el umbral
    de protección de la cursiva celeste (B−R > 22) de nb_prot y no se neutralizó; las zonas donde transparenta la gráfica
    de la espalda tienen menos azul (B−R ≈ +7), se neutralizaron, y al lado de la tela azulada se leen crema. Lo mismo deja
    azulada la blanca al sol (B−R ≈ +12) y la del CTA (≈ +21).
    Arreglo: toda la tela (componente clara y poco saturada más grande, debajo de y0) va a neutro. Quedan fuera la piel
    (R−G alto), la cursiva celeste (B−R > 28, rampa hasta 38), las letras azul marino (croma alto) y todo lo que no es la
    remera. v02b: el estampado se protege por zona (croma alto, ensanchado 3 px), no con un umbral de B−R."""
    x = f.astype(np.float32)
    r, g, b = x[..., 0], x[..., 1], x[..., 2]
    lum = 0.2126 * r + 0.7152 * g + 0.0722 * b
    mx = x.max(2); mn = x.min(2); ch = (mx - mn) / np.maximum(mx, 1)
    m = ((lum > 130) & (ch < 0.25) & (np.abs(r - g) < 14)).astype(np.uint8); m[:y0] = 0
    n, lab, st, _ = cv2.connectedComponentsWithStats(m, 8)
    tela = np.zeros(m.shape, np.float32)
    if n > 1:
        k = 1 + int(np.argmax(st[1:, cv2.CC_STAT_AREA]))
        tela = cv2.morphologyEx((lab == k).astype(np.uint8), cv2.MORPH_CLOSE, np.ones((15, 15), np.uint8)).astype(np.float32)
    w = cv2.GaussianBlur(tela, (0, 0), 3.0)
    w *= np.clip((16 - np.abs(r - g)) / 8, 0, 1)                   # piel afuera
    # estampado afuera por zona, no por umbral de B−R: la sombra fría de la tela llega a B−R ≈ 46 con croma bajo y con
    # un umbral de color quedaba azulada (CTA a +13). La cursiva celeste y la estrella tienen croma > 0,24; las letras
    # azul marino, más. Esa zona, ensanchada 3 px y suavizada, no se toca.
    est = (((ch > 0.24) & (b - r > 20)) | (ch > 0.30)).astype(np.uint8)
    est = cv2.GaussianBlur(cv2.dilate(est, np.ones((7, 7), np.uint8)).astype(np.float32), (0, 0), 2.0)
    w *= 1 - np.clip(est, 0, 1)
    w *= np.clip((0.30 - ch) / 0.06, 0, 1)                          # nada saturado
    y = x + (lum[..., None] - x) * w[..., None]
    return np.clip(y + 0.5, 0, 255).astype(np.uint8), w


def run(cmd):
    subprocess.run(cmd, check=True)


CLAVES = [0, 45, 90, 135, 205, 234, 306, 414]                   # cuadros clave (IDR) de v01 + fin
CORREGIR = [(45, 89, 620), (162, 197, 300), (324, 413, 620)]   # r2 · la blanca al sol · CTA (desde, hasta, y0)
GOPS = list(zip(CLAVES[:-1], CLAVES[1:]))
ffprobe = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v", "-show_entries", "frame=key_frame", "-of", "csv=p=0", V01],
                         capture_output=True, text=True).stdout.split()
assert [i for i, k in enumerate(ffprobe) if k.strip(",") == "1"] == CLAVES[:-1], "los cuadros clave de v01 cambiaron"
segs, pesos = [], {}
for a, b in GOPS:
    seg = os.path.join(TMP, f"seg_{a:03d}.mp4"); segs.append(seg)
    corr = [(c0, c1, y0) for c0, c1, y0 in CORREGIR if c0 >= a and c1 < b]
    if not corr:                                                # copia del flujo de v01
        run(["ffmpeg", "-v", "error", "-y", "-ss", f"{a / 30:.6f}", "-i", V01, "-map", "0:v", "-c", "copy", "-frames:v", str(b - a), seg])
        continue
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", V01, "-vf", f"select='between(n\\,{a}\\,{b - 1})'", "-vsync", "0",
                          "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True, check=True).stdout
    fr = np.frombuffer(raw, np.uint8).reshape(-1, H, W, 3)
    assert len(fr) == b - a, (a, b, len(fr))
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", "30",
                          "-i", "-", "-c:v", "libx264", "-profile:v", "high", "-level:v", "4.0", "-maxrate", "20M", "-bufsize", "25M",
                          "-crf", "17", "-preset", "slow", "-pix_fmt", "yuv420p", "-vf", "scale=out_color_matrix=bt709:out_range=tv",
                          "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709", "-color_range", "tv", seg],
                         stdin=subprocess.PIPE)
    for i, f in enumerate(fr):
        k = a + i; c = f
        for c0, c1, y0 in corr:
            if c0 <= k <= c1:
                c, w = crema_a_neutro(f, y0); pesos[k] = round(float(w.mean()), 4)
        p.stdin.write(np.ascontiguousarray(c).tobytes())
    p.stdin.close(); p.wait()
# todos los tramos tienen el mismo avcC (SPS/PPS idénticos): se unen con el demuxer concat, que respeta los tiempos
lista = os.path.join(TMP, "lista.txt")
open(lista, "w").write("".join(f"file '{os.path.abspath(x)}'\n" for x in segs))
vid = os.path.join(TMP, "video.mp4")
run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", lista, "-c", "copy", vid])
run(["ffmpeg", "-v", "error", "-y", "-i", vid, "-i", V01, "-map", "0:v", "-map", "1:a", "-c", "copy",
     "-movflags", "+faststart", "-map_metadata", "-1", V02])
json.dump(dict(gops_recodificados=[g for g in GOPS if any(c0 >= g[0] and c1 < g[1] for c0, c1, _ in CORREGIR)], corregidos=CORREGIR, peso_medio_correccion=pesos), open(os.path.join(TMP, "empalme.json"), "w"), indent=1)
print("ok", V02)
