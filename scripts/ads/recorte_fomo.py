# Meta Ads v02 (08/12/2026): versión de anuncio de FOMO_04 «¿En qué intento lo logra?» (la que a Gianluca le encantó)
# y FOMO_06 «¿Llega a 200?» (misma línea). Se conserva el máster aprobado hasta el CTA; se saca «Black Friday» (la voz
# y la placa) y se arma un cierre nuevo con el precio vigente: $65.000 tachado → $48.750, −25 %, remera + placa, envío gratis.
# El audio del cierre es el del máster desde «Veinticinco por ciento menos» (se corta la palabra «Black Friday»).
# 9:16 = máster + cierre 9:16. 4:5 = máster recortado (ventana y0..y0+1350) + cierre armado para 4:5.
# Uso: PIEZA=F4|F6 python3 scripts/ads/recorte_fomo.py CARPETA_SALIDA NOMBRE_BASE
import sys, os, subprocess
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "fomo"))
sys.path.insert(0, os.path.dirname(__file__))
from comun import W, H, FPS, SR, RAIZ, fuente, capa_texto, pegar, suave, fill_cover, CELESTE

FOMO = "/mnt/project-files/piezas/FOMO_placa"
TR = os.path.join(RAIZ, "TRABAJO/ads2")
PIEZA = os.environ.get("PIEZA", "F4")
dst, base = sys.argv[1], sys.argv[2]
os.makedirs(dst, exist_ok=True)

# n_cta: primer cuadro del CTA viejo (medido por diferencia de cuadros); a_fin: fin del audio del cuerpo (silencio previo);
# a_cta: desde dónde sigue el audio del máster en el cierre (después de «Black Friday»); a_fin_cta: final del máster.
CONF = {
    "F4": dict(src="ROCCE_FOMO_04_INTENTO_v02.mp4", n_cta=644, a_fin=21.40, a_cta=22.40, a_fin_cta=24.50,
               foto="f8002.png", y45_cuerpo=90),
    "F6": dict(src="ROCCE_FOMO_06_LLEGA_A_200_v01.mp4", n_cta=742, a_fin=24.66, a_cta=25.12, a_fin_cta=27.40,
               foto="f5361_0.png", y45_cuerpo=90),
}[PIEZA]
SRC = os.path.join(FOMO, CONF["src"])
N_CTA = CONF["n_cta"]
COLA = 0.40                                   # silencio final (≤ 0,5 s)
D_CTA = (CONF["a_fin_cta"] - CONF["a_cta"]) + COLA
N_FIN = int(round(D_CTA * FPS))
N_TOT = N_CTA + N_FIN

from cierre_precio import *   # textos y bloque de precio comunes


# ---------- placa real (foto de rocce.shop) flotando, como en FOMO_04 ----------
pl = Image.open(os.path.join(TR, "rcs-placa.jpg")).convert("RGB")


def placa_rgba(pw):
    ph = int(pw * pl.height / pl.width)
    p = pl.resize((pw, ph), Image.LANCZOS)
    m = Image.new("L", (pw, ph), 0); ImageDraw.Draw(m).rounded_rectangle([0, 0, pw - 1, ph - 1], 8, fill=255)
    p = p.convert("RGBA"); p.putalpha(m)
    return p


def placa_k(base_rgba, k):
    a = np.asarray(base_rgba).astype(np.float32).copy()
    ph, pw = a.shape[:2]
    xx, yy = np.meshgrid(np.arange(pw), np.arange(ph))
    c = -0.3 + 1.7 * suave((k - 3) / 16)
    d = (xx / pw + yy / ph * 0.4) - c
    a[..., :3] = 255 - (255 - a[..., :3]) * (1 - 0.4 * np.exp(-(d / 0.07) ** 2)[..., None])
    return Image.fromarray(a.astype(np.uint8), "RGBA").rotate(-3, resample=Image.BICUBIC, expand=True)


def sombra_placa(a, cx, cy, ancho, fuerza):
    sh = Image.new("L", (ancho + 200, 160), 0)
    ImageDraw.Draw(sh).ellipse([100, 60, ancho + 100, 110], fill=255)
    sh = sh.filter(ImageFilter.GaussianBlur(20))
    s = np.asarray(sh).astype(np.float32) / 255 * fuerza
    x0 = int(cx - (ancho + 200) / 2); y0 = int(cy)
    hh, ww = a.shape[:2]
    xa, ya, xb, yb = max(0, x0), max(0, y0), min(ww, x0 + s.shape[1]), min(hh, y0 + s.shape[0])
    if xb > xa and yb > ya:
        r = a[ya:yb, xa:xb].astype(np.float32) * (1 - s[ya - y0:yb - y0, xa - x0:xb - x0])[..., None]
        a[ya:yb, xa:xb] = r.astype(np.uint8)


foto = Image.open(os.path.join(TR, CONF["foto"])).convert("RGB")
PL_916 = placa_rgba(600)
PL_45 = placa_rgba(420)


def cierre(k, formato):
    t = k / FPS
    z = 1.0 + 0.035 * k / max(1, N_FIN)
    if PIEZA == "F4":
        if formato == "916":
            a = np.asarray(fill_cover(foto, W, H, 0.5, 0.5, z))
            a = oscurecer(a, 0, 1000, 0.40)
            bloque(a, k, 228)
            pw, pcy, sy = PL_916, 1610, 1690
        else:  # 4:5 = misma foto a la misma escala, ventana 200–1550
            a = np.asarray(fill_cover(foto, W, H, 0.5, 0.5, z))[200:1550].copy()
            a = oscurecer(a, 0, 700, 0.40)
            bloque(a, k, 34, compacto=True)
            pw, pcy, sy = PL_45, 1240, 1300
        ent = suave(k / 9)
        bob = 6 * np.sin(2 * np.pi * t / 2.4)
        sombra_placa(a, W / 2, sy, int(pw.size[0] * 0.8), 0.40 * ent)
        p = placa_k(pw, k)
        esc = 0.92 + 0.08 * ent
        p = p.resize((int(p.size[0] * esc), int(p.size[1] * esc)), Image.LANCZOS)
        pegar(a, p, (W - p.size[0]) / 2, pcy + bob + (1 - ent) * 80 - p.size[1] / 2, alfa=ent)
        return a
    # F6: foto real de la placa con las dos remeras (IMG_5361, primer cuadro)
    if formato == "916":
        a = np.asarray(fill_cover(foto, W, H, 0.5, 0.5, z)).copy()
        a = oscurecer(a, 0, 980, 0.45)
        bloque(a, k, 210)
    else:  # ventana 380–1730 de la foto: arriba el deck para el texto, abajo las dos espaldas y la placa
        a = np.asarray(fill_cover(foto, W, H, 0.5, 0.5, z))[380:1730].copy()
        a = oscurecer(a, 0, 560, 0.50)
        bloque(a, k, 18, compacto=True)
    return a


# ---------- audio: cuerpo del máster hasta el silencio previo al CTA + cierre desde «Veinticinco por ciento menos» ----------
wav = os.path.join(TR, f"{PIEZA}_audio.wav")
t_cta = N_CTA / FPS
af = (f"[0:a]atrim=0:{CONF['a_fin']},afade=t=out:st={CONF['a_fin'] - 0.02}:d=0.02,apad=whole_dur={t_cta}[a1];"
      f"[0:a]atrim={CONF['a_cta']}:{CONF['a_fin_cta']},asetpts=PTS-STARTPTS,afade=t=in:d=0.015,"
      f"apad=whole_dur={D_CTA},afade=t=out:st={D_CTA - COLA - 0.25}:d=0.25[a2];"
      f"[a1][a2]concat=n=2:v=0:a=1,alimiter=limit=0.79:level=false:attack=1:release=50[a]")
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", SRC, "-filter_complex", af, "-map", "[a]", "-ar", str(SR), "-ac", "2",
                "-c:a", "pcm_s16le", wav], check=True)


def codificador(path, w, h):
    return subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{w}x{h}", "-r", str(FPS),
                             "-i", "-", "-i", wav, "-map", "0:v", "-map", "1:a",
                             "-c:v", "libx264", "-profile:v", "high", "-level:v", "4.0", "-preset", "slow", "-crf", "20",
                             "-maxrate", "12M", "-bufsize", "16M", "-pix_fmt", "yuv420p",
                             "-vf", "scale=out_color_matrix=bt709:out_range=tv", "-color_primaries", "bt709",
                             "-color_trc", "bt709", "-colorspace", "bt709", "-color_range", "tv",
                             "-c:a", "aac", "-b:a", "192k", "-ar", str(SR), "-ac", "2", "-t", f"{N_TOT / FPS:.6f}",
                             "-movflags", "+faststart", "-map_metadata", "-1", path], stdin=subprocess.PIPE)


def a_45(fr):
    """4:5 del cuerpo (Roma, dictamen 2): los textos quemados arriba (y≈140) y lo que se apuesta abajo (tabla, rampa, placa,
    hasta y≈1640) no entran juntos en un recorte de 1350. Ventana y 80–1640 reducida a 934×1350, centrada sobre la misma
    imagen ampliada, desenfocada y oscurecida (franjas de 73 px a cada lado)."""
    import cv2
    win = cv2.resize(np.ascontiguousarray(fr[80:1640]), (934, 1350), interpolation=cv2.INTER_AREA)
    fondo = cv2.resize(np.ascontiguousarray(fr[285:1635]), (108, 135), interpolation=cv2.INTER_AREA)
    fondo = cv2.GaussianBlur(fondo, (0, 0), 3)
    fondo = cv2.resize(fondo, (W, 1350), interpolation=cv2.INTER_CUBIC).astype(np.float32) * 0.55
    out = fondo.astype(np.uint8)
    out[:, 73:73 + 934] = win
    return out


o916 = os.path.join(dst, f"{base}_9x16_v02.mp4")
o45 = os.path.join(dst, f"{base}_4x5_v02.mp4")
c1 = codificador(o916, W, H)
c2 = codificador(o45, W, 1350)
y45 = CONF["y45_cuerpo"]
dec = subprocess.Popen(["ffmpeg", "-v", "error", "-i", SRC, "-frames:v", str(N_CTA), "-f", "rawvideo", "-pix_fmt", "rgb24", "-"],
                       stdout=subprocess.PIPE)
n = 0
while n < N_CTA:
    b = dec.stdout.read(W * H * 3)
    if len(b) < W * H * 3:
        break
    fr = np.frombuffer(b, np.uint8).reshape(H, W, 3)
    c1.stdin.write(fr.tobytes())
    c2.stdin.write(np.ascontiguousarray(a_45(fr)).tobytes())
    n += 1
assert n == N_CTA, f"cuerpo incompleto: {n} de {N_CTA}"
for k in range(N_FIN):
    c1.stdin.write(np.ascontiguousarray(cierre(k, "916"), np.uint8).tobytes())
    c2.stdin.write(np.ascontiguousarray(cierre(k, "45"), np.uint8).tobytes())
for c in (c1, c2):
    c.stdin.close(); c.wait()
print(PIEZA, "cuadros", N_TOT, "cierre desde", N_CTA, f"({D_CTA:.2f} s)", o916, o45)
