# Tramo de una toma HLG con la tela blanca lila llevada a gris, sin tocar lo celeste (placa, cursiva).
# Para H3 v03 (11/12/2026, dictamen de Roma v02): el balance global de IMG_5361 (gg 1,04 / bb 0,955) neutralizaba
# la blanca pero volvía verde agua la placa, que en IMG_5359 se ve celeste. Medido en la v02: interior de la placa
# G−B −10 (5359) contra +6 (5361 corregida); sin corrección, 5361 da −8. El lila de la blanca es de la tela
# (al sol la placa no corre hacia magenta), así que se corrige solo lo lila y casi neutro, por tono.
# Uso: python3 lila_tramo.py ENTRADA.mov DESDE HASTA SALIDA.mkv
#   SALIDA: FFV1 yuv444p BT.709 a 1080×1920 y 30 fps con el audio del mismo tramo en PCM float (sin pérdida), para la receta.
import sys, subprocess
import numpy as np

W, H, FPS = 1080, 1920, 30
HLG = ("zscale=t=linear:npl=203,format=gbrpf32le,zscale=p=bt709,tonemap=tonemap=mobius:desat=0,"
       "zscale=t=bt709:m=bt709:r=tv,format=yuv420p")


def blur(w, s=1.5):
    r = int(3 * s + 0.5); k = np.exp(-0.5 * (np.arange(-r, r + 1) / s) ** 2); k /= k.sum()
    p = np.pad(w, r, mode="edge")
    t =np.zeros((p.shape[0], w.shape[1]), np.float32)
    for i in range(2 * r + 1): t += k[i] * p[:, i:i + w.shape[1]]
    u = np.zeros(w.shape, np.float32)
    for i in range(2 * r + 1): u += k[i] * t[i:i + w.shape[0], :]
    return u


def lila_a_neutro(a, fuerza=1.0):
    """Misma regla que lila_a_neutro de scripts/jornada/marca_comun.py (rama 0xk1r6, H3 del 29/11):
    lo frío o lila (B ≥ R, o G bajo con B ≥ R), casi neutro y no oscuro → gris de su misma luminancia.
    v04 (Roma, dictamen H3 v03): sin el límite B ≥ R también llevaba a gris los ladrillos (≈ R −14, B +9).
    La cursiva celeste y la placa (G > R por 10 o más) quedan como están."""
    x = a.astype(np.float32)
    r, g, b = x[..., 0], x[..., 1], x[..., 2]
    lum = 0.2126 * r + 0.7152 * g + 0.0722 * b
    mx = x.max(2); mn = x.min(2); ch = (mx - mn) / np.maximum(mx, 1)
    frio = np.maximum(b - r, (r + b) / 2 - g)
    w = np.clip((frio - 1) / 4, 0, 1)
    w *= np.clip((b - r + 4) / 4, 0, 1)                   # v04: lo cálido (ladrillos, madera, piel; B < R) queda
    w *= np.clip((10 - (g - r)) / 6, 0, 1)
    w *= np.clip((0.35 - ch) / 0.08, 0, 1)
    w *= np.clip((lum - 60) / 20, 0, 1)
    w = blur(w) * fuerza
    y = x + (lum[..., None] - x) * w[..., None]
    return np.clip(y + 0.5, 0, 255).astype(np.uint8)


if __name__ == "__main__":
    src, ss, to, out = sys.argv[1], float(sys.argv[2]), float(sys.argv[3]), sys.argv[4]
    dec = subprocess.Popen(["ffmpeg", "-v", "error", "-ss", f"{ss:.3f}", "-to", f"{to:.3f}", "-i", src, "-vf",
                            f"{HLG},scale={W}:{H}:flags=lanczos:in_color_matrix=bt709,fps={FPS},format=rgb24",
                            "-f", "rawvideo", "-"], stdout=subprocess.PIPE)
    enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                            "-r", str(FPS), "-i", "-", "-ss", f"{ss:.3f}", "-to", f"{to:.3f}", "-i", src,
                            "-map", "0:v", "-map", "1:a", "-vf", "scale=out_color_matrix=bt709:out_range=tv,format=yuv444p",
                            "-c:v", "ffv1", "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709",
                            "-color_range", "tv", "-c:a", "pcm_f32le", out], stdin=subprocess.PIPE)
    n = 0
    while True:
        buf = dec.stdout.read(W * H * 3)
        if len(buf) < W * H * 3: break
        enc.stdin.write(lila_a_neutro(np.frombuffer(buf, np.uint8).reshape(H, W, 3)).tobytes()); n += 1
    enc.stdin.close(); enc.wait(); dec.wait()
    print(out, n, "cuadros")
