# Álbum Roccé (09/12/2026): extrae cuadros fijos nítidos de las tomas propias y prepara fotos de PRODUCTO/ en sRGB.
# Uso: python3 scripts/album/fotos.py SALIDA_DIR   (lista de tomas abajo)
import sys, os, subprocess, io
import numpy as np, cv2
from PIL import Image, ImageCms
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "ads"))
from comun_ads import V, pre_de
from marca_comun import neutro_blancos

RAIZ = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
TOMAS = {  # id: (toma, segundo)
    "a": ("7857", 1.7), "b": ("7857", 5.2), "c": ("7884", 3.9), "d": ("7885", 4.8), "e": ("8002", 0.9), "f": ("8002", 3.3),
    "g": ("8004", 3.2), "h": ("8008", 0.9), "i": ("8008", 1.9), "j": ("7996", 5.1), "k": ("4530", 1.3), "l": ("4625", 2.5),
    "m": ("4627", 8.0), "n": ("7859", 3.5), "o": ("5325", 1.5), "p": ("5325", 7.5), "q": ("7894", 1.4), "r": ("4631", 4.0),
    "s": ("7793", 4.9), "t": ("7824", 5.8), "u": ("3375", 0.6), "v": ("3453", 3.5), "w": ("4531", 1.9), "ag": ("5361", 2.7),
    "ai": ("5359", 8.9),
}
FOTOS = {"x": "blanca_espalda_estudio.jpg", "y": "blanca_espalda_roca_ola.jpg", "z": "blanca_espalda_rocas_espuma.jpg",
         "aa": "blanca_negra_espalda_playa_2.jpg", "ab": "blanca_puesta_espalda_balcon_playa.jpg",
         "ac": "blanca_frente_detalle_estampado.jpg", "ad": "negra_frente_detalle_estampado.jpg",
         "ae": "detras_escena_negra_puesta_fotografia_blanca_rocas.jpg"}


def cuadro(n, t):
    p = V(n)
    vf = ",".join(x for x in [pre_de(n)] if x)
    args = ["ffmpeg", "-v", "error", "-ss", f"{t:.3f}", "-i", p, "-frames:v", "1"]
    if vf: args += ["-vf", vf]
    b = subprocess.run(args + ["-f", "image2pipe", "-vcodec", "png", "-"], capture_output=True).stdout
    return np.array(Image.open(io.BytesIO(b)).convert("RGB"))


def nitidez(a):
    g = cv2.cvtColor(cv2.resize(a, (a.shape[1] // 4, a.shape[0] // 4)), cv2.COLOR_RGB2GRAY)
    return cv2.Laplacian(g, cv2.CV_64F).var()


def srgb(path):
    im = Image.open(path)
    icc = im.info.get("icc_profile")
    im = im.convert("RGB")
    if icc:
        src = ImageCms.ImageCmsProfile(io.BytesIO(icc)); dst = ImageCms.createProfile("sRGB")
        im = ImageCms.profileToProfile(im, src, dst, outputMode="RGB")
    return np.array(im)


if __name__ == "__main__":
    out = sys.argv[1]; os.makedirs(out, exist_ok=True)
    for k, (n, t) in TOMAS.items():
        if os.path.exists(f"{out}/{k}.png"): continue
        best = None
        for dt in (-0.2, -0.1, 0.0, 0.1, 0.2):
            try: a = cuadro(n, max(0, t + dt))
            except Exception: continue
            s = nitidez(a)
            if best is None or s > best[0]: best = (s, a, t + dt)
        a = neutro_blancos(best[1].copy())
        Image.fromarray(a).save(f"{out}/{k}.png"); print(k, n, f"{best[2]:.2f}", a.shape, int(best[0]))
    for k, f in FOTOS.items():
        a = srgb(os.path.join(RAIZ, "PRODUCTO", f)); Image.fromarray(a).save(f"{out}/{k}.png"); print(k, f, a.shape)
