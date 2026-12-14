# Utilidades comunes de los dos videos del 14/12/2026 (comunidad_1412): decodificar tomas, textos, logo,
# codificar el máster (H.264 High 4.0, yuv420p, BT.709, AAC 48 kHz, faststart) y sintetizar el sonido.
# Todo el sonido es propio (sintetizado con numpy): sin música de terceros.
import os, subprocess, json, re, math
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
ORIG = os.path.join(REPO, "ORIGINALES")
MAT = "/mnt/project-files/material_gianluca/2026-11-26"
W, H, FPS, SR = 1080, 1920, 30, 48000
FD = "/usr/share/fonts/opentype/inter/"
F_BOLD, F_XB, F_BLACK, F_SEMI, F_MED = (FD + n for n in ("InterDisplay-Bold.otf", "InterDisplay-ExtraBold.otf",
                                                        "InterDisplay-Black.otf", "InterDisplay-SemiBold.otf",
                                                        "InterDisplay-Medium.otf"))
CELESTE = (156, 203, 240)
NAVY = (11, 20, 34)
HLG = ("zscale=t=linear:npl=203,format=gbrpf32le,zscale=p=bt709,tonemap=tonemap=mobius:desat=0,"
       "zscale=t=bt709:m=bt709:r=tv,format=yuv420p")
_fonts = {}


def font(path, size):
    k = (path, size)
    if k not in _fonts: _fonts[k] = ImageFont.truetype(path, size)
    return _fonts[k]


def tomar(path, ss, to, hdr=False, color=None, crop=None):
    """Cuadros RGB 1080×1920 de un tramo (lista de arrays uint8). crop = filtro ffmpeg previo al escalado."""
    vf = (HLG + "," if hdr else "") + (f"format=gbrp,{color}," if color else "") + (f"{crop}," if crop else "") + \
         f"scale={W}:{H}:flags=lanczos:force_original_aspect_ratio=increase,crop={W}:{H},setsar=1,fps={FPS},format=rgb24"
    p = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{ss:.3f}", "-to", f"{to:.3f}", "-i", path, "-vf", vf,
                        "-f", "rawvideo", "-"], capture_output=True, check=True)
    a = np.frombuffer(p.stdout, np.uint8)
    n = len(a) // (W * H * 3)
    return [a[i * W * H * 3:(i + 1) * W * H * 3].reshape(H, W, 3) for i in range(n)]


def ease(u):
    u = min(max(u, 0.0), 1.0); return u * u * (3 - 2 * u)


def ease_out(u):
    u = min(max(u, 0.0), 1.0); return 1 - (1 - u) ** 3


def texto(img, s, y, size=72, f=F_BOLD, fill=(255, 255, 255), sombra=True, anchor="mm", x=W / 2,
          alpha=1.0, fondo=None, pad=(26, 14), radio=18, escala=1.0):
    """Texto centrado en (x, y). fondo = color RGB de una píldora detrás. Devuelve la caja (x0, y0, x1, y1)."""
    if alpha <= 0: return None
    size = max(4, int(round(size * escala)))
    ft = font(f, size)
    capa = Image.new("RGBA", img.size, (0, 0, 0, 0)); d = ImageDraw.Draw(capa)
    x0, y0, x1, y1 = d.textbbox((x, y), s, font=ft, anchor=anchor)
    a = int(255 * alpha)
    if fondo is not None:
        bx = (x0 - pad[0], y0 - pad[1], x1 + pad[0], y1 + pad[1])
        d.rounded_rectangle(bx, radius=radio, fill=fondo + (a,))
    elif sombra:
        sh = Image.new("RGBA", img.size, (0, 0, 0, 0)); ds = ImageDraw.Draw(sh)
        ds.text((x, y + max(2, size // 22)), s, font=ft, fill=(0, 0, 0, int(150 * alpha)), anchor=anchor)
        sh = sh.filter(ImageFilter.GaussianBlur(max(2, size // 14)))
        capa = Image.alpha_composite(capa, sh); d = ImageDraw.Draw(capa)
    d.text((x, y), s, font=ft, fill=tuple(fill) + (a,), anchor=anchor)
    img.alpha_composite(capa)
    return (x0, y0, x1, y1) if fondo is None else bx


def logo_chip(lado=150, radio_frac=0.12):
    """Logo original (LOGO/rocce_logo.png) sobre su propio fondo #FEFEFE, como ficha de esquinas redondeadas
    (CLAUDE.md: radio ≤ 12 %; el dibujo empieza a 182 px de 1254, solo se recorta fondo)."""
    lg = Image.open(os.path.join(REPO, "LOGO", "rocce_logo.png")).convert("RGB").resize((lado, lado), Image.LANCZOS)
    m = Image.new("L", (lado, lado), 0)
    ImageDraw.Draw(m).rounded_rectangle((0, 0, lado - 1, lado - 1), radius=int(lado * radio_frac), fill=255)
    out = Image.new("RGBA", (lado, lado), (0, 0, 0, 0)); out.paste(lg, (0, 0), m)
    return out


def a_img(arr):
    return Image.fromarray(arr).convert("RGBA")


class Encoder:
    def __init__(self, out_video):
        self.p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                                   "-r", str(FPS), "-i", "-", "-vf", "scale=out_color_matrix=bt709:out_range=tv,format=yuv444p",
                                   "-c:v", "ffv1", "-color_primaries", "bt709", "-color_trc", "bt709",
                                   "-colorspace", "bt709", "-color_range", "tv", out_video], stdin=subprocess.PIPE)
        self.n = 0

    def put(self, img):
        if isinstance(img, Image.Image): img = np.asarray(img.convert("RGB"))
        self.p.stdin.write(np.ascontiguousarray(img, dtype=np.uint8).tobytes()); self.n += 1

    def close(self):
        self.p.stdin.close(); self.p.wait()


def masterizar(video_mkv, audio_wav, mp4, lufs=-14.0, techo_db=-2.2):
    """Normaliza el audio a ≈ −14 LUFS (medido con ebur128), limita picos y codifica el máster."""
    r = subprocess.run(["ffmpeg", "-nostats", "-i", audio_wav, "-af", "ebur128", "-f", "null", "-"],
                       capture_output=True, text=True).stderr
    i = float(re.findall(r"I:\s+(-?[\d.]+) LUFS", r)[-1])
    g = lufs - i
    af = f"volume={g:.2f}dB,alimiter=limit={10 ** (techo_db / 20):.4f}:level=false:attack=3:release=60"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", video_mkv, "-i", audio_wav, "-map", "0:v", "-map", "1:a",
                    "-af", af, "-shortest", "-map_metadata", "-1", "-map_chapters", "-1",
                    "-c:v", "libx264", "-profile:v", "high", "-level:v", "4.0", "-preset", "slow", "-crf", "18",
                    "-maxrate", "20M", "-bufsize", "25M", "-pix_fmt", "yuv420p", "-r", str(FPS),
                    "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709", "-color_range", "tv",
                    "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-ac", "2", "-movflags", "+faststart", mp4], check=True)
    return i, g


def solo_audio(mp4_in, audio_wav, mp4_out, lufs=-14.0, techo_db=-2.2):
    """Rehace solo el audio de un máster (video copiado tal cual): para bajar el pico sin recodificar imagen."""
    r = subprocess.run(["ffmpeg", "-nostats", "-i", audio_wav, "-af", "ebur128", "-f", "null", "-"],
                       capture_output=True, text=True).stderr
    i = float(re.findall(r"I:\s+(-?[\d.]+) LUFS", r)[-1])
    af = f"volume={lufs - i:.2f}dB,alimiter=limit={10 ** (techo_db / 20):.4f}:level=false:attack=3:release=60"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", mp4_in, "-i", audio_wav, "-map", "0:v", "-map", "1:a",
                    "-af", af, "-shortest", "-map_metadata", "-1", "-c:v", "copy",
                    "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-ac", "2", "-movflags", "+faststart", mp4_out], check=True)


# ---------------------------------------------------------------- sonido sintetizado
rng = np.random.default_rng(14)


class Mezcla:
    def __init__(self, dur):
        self.N = int(dur * SR) + SR; self.buf = np.zeros((self.N, 2), np.float32)

    def put(self, sig, t0, g_db=0.0, pan=0.0):
        sig = np.asarray(sig, np.float32)
        if sig.ndim == 1:
            sig = np.stack([sig * math.sqrt(0.5 * (1 - pan)), sig * math.sqrt(0.5 * (1 + pan))], 1)
        g = 10 ** (g_db / 20); i = int(round(t0 * SR)); j = min(self.N, i + len(sig))
        if j > max(i, 0): self.buf[max(i, 0):j] += g * sig[max(0, -i):j - i]

    def guardar(self, path, dur):
        import wave
        x = self.buf[:int(dur * SR)]
        pk = np.abs(x).max() + 1e-9; x = x / pk * 0.89
        n = int(0.03 * SR); x[-n:] *= np.linspace(1, 0, n)[:, None]
        with wave.open(path, "wb") as w:
            w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
            w.writeframes((x * 32767).astype(np.int16).tobytes())


def t_(d): return np.arange(int(d * SR)) / SR


def lp(x, fc):
    """Pasa bajos suave por FFT (respuesta de 2 polos)."""
    n = len(x); X = np.fft.rfft(x); f = np.fft.rfftfreq(n, 1 / SR)
    return np.fft.irfft(X / (1 + (f / fc) ** 4) ** 0.5, n)


def hp(x, fc):
    n = len(x); X = np.fft.rfft(x); f = np.fft.rfftfreq(n, 1 / SR)
    return np.fft.irfft(X * (1 - 1 / (1 + (f / fc) ** 4) ** 0.5), n)


def env(n, a=0.005, d=0.3):
    t = np.arange(n) / SR; return np.minimum(1, t / max(a, 1e-4)) * np.exp(-t / d)


def kick(f0=120, f1=45, dec=0.25, d=0.5):
    t = t_(d); f = f1 + (f0 - f1) * np.exp(-t / 0.03); ph = 2 * np.pi * np.cumsum(f) / SR
    return np.sin(ph) * np.exp(-t / dec) * np.minimum(1, t / 0.002) + 0.15 * rng.standard_normal(len(t)) * np.exp(-t / 0.003)


def boom(d=2.2):
    s = kick(70, 30, 0.9, d) * 1.2; t = t_(d)
    return s + lp(rng.standard_normal(len(t)), 900) * np.exp(-t / 0.5) * 0.5


def tick(f=2600, d=0.04):
    t = t_(d); return np.sin(2 * np.pi * f * t) * np.exp(-t / 0.006) + 0.3 * rng.standard_normal(len(t)) * np.exp(-t / 0.002)


def whoosh(d=0.35, f_ini=400, f_fin=4000):
    n = int(d * SR); x = rng.standard_normal(n)
    u = np.linspace(0, 1, n); e = np.sin(np.pi * u) ** 2
    # barrido de pasa banda aproximado: mezcla de dos pasa bajos
    a = lp(x, f_ini); b = lp(x, f_fin)
    return (a * (1 - u) + b * u) * e


def campana(f=1320, d=0.9):
    t = t_(d); return (np.sin(2 * np.pi * f * t) + 0.35 * np.sin(2 * np.pi * 2.76 * f * t) * np.exp(-t / 0.08)) * \
                      np.exp(-t / 0.35) * np.minimum(1, t / 0.002)


def latido(d=0.9):
    s = np.zeros(int(d * SR)); a = kick(70, 40, 0.12, 0.3); b = kick(62, 38, 0.10, 0.3) * 0.7
    s[:len(a)] += a; i = int(0.24 * SR); s[i:i + len(b)] += b[:len(s) - i]
    return lp(s, 180)


def glitch(d=0.5):
    n = int(d * SR); x = np.zeros(n); i = 0
    while i < n:
        L = int(rng.uniform(0.01, 0.05) * SR); f = rng.uniform(200, 3000)
        seg = np.sign(np.sin(2 * np.pi * f * np.arange(L) / SR)) * rng.uniform(0.3, 1.0)
        if rng.random() < 0.4: seg = rng.standard_normal(L) * 0.8
        x[i:i + L] = seg[:n - i]; i += L + int(rng.uniform(0, 0.01) * SR)
    return x * np.linspace(1, 0.3, n)


def nota(m): return 440 * 2 ** ((m - 69) / 12)


def pad(notas, d, ataque=0.4, cola=0.8, brillo=1800):
    t = t_(d); s = np.zeros(len(t))
    for m in notas:
        for det in (-0.12, 0.0, 0.11):
            ph = rng.uniform(0, 2 * np.pi)
            s += np.sin(2 * np.pi * nota(m + det) * t + ph) + 0.33 * np.sin(2 * np.pi * 2 * nota(m + det) * t + ph)
    e = np.minimum(1, t / ataque) * np.minimum(1, (d - t) / cola)
    return lp(s * np.clip(e, 0, 1), brillo) / (len(notas) * 3)


def dron(nota_base, d, pulso_hz=0.0, brillo=500):
    t = t_(d); f = nota(nota_base)
    s = np.sin(2 * np.pi * f * t) + 0.6 * np.sin(2 * np.pi * f * 1.5 * t + 0.3) + 0.4 * np.sin(2 * np.pi * f * 2 * t)
    s = lp(s + 0.2 * rng.standard_normal(len(t)), brillo)
    if pulso_hz: s *= 0.65 + 0.35 * np.sin(2 * np.pi * pulso_hz * t) ** 2
    return s * np.minimum(1, t / 0.3) * np.minimum(1, (d - t) / 0.3)


def subida(d=1.2):
    n = int(d * SR); u = np.linspace(0, 1, n); x = rng.standard_normal(n)
    return (lp(x, 600) * (1 - u) + lp(x, 6000) * u) * u ** 2
