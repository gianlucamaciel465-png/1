# Historias de Navidad para @rocce.ar (25/12/2026) · serie «La pregunta de la mesa».
# Versiones: H1 v01 · H2 v02 · H3 v02. v02 (dictamen de Roma v01 + control sobre el MP4):
#   H2: «las fotos, las saco yo.» → «las fotos.» (la frase no tenía fuente); sin regla por tono sobre la piel.
#   H3: la corrección por tono dejaba manchas en bloque sobre la blanca → balance global parejo; entra en 1,17 s de la
#   toma (antes el estampado de la negra salía cortado a la derecha) y termina antes de que la cámara baje a las rocas.
# Pedido de Gianluca (25/12 18:30 UTC): 2 o 3 historias de IG (las de 24 h) que tengan que ver con la Navidad.
# Formato de la casa para historias (11/12 y 14/12): video en mano, texto nativo de IG en renglones con fondo,
# una idea y como máximo un sticker nativo por historia (lo pone él en la app), cadena provocar → pista → revelar → pedir.
# Mecánica fija: una apuesta abierta desde el primer cuadro, evidencia rápida y la resolución lo más tarde posible.
#   H1 PREGUNTA  «la pregunta que no falla en la mesa de navidad»: dos candidatas tachadas → «¿y? ¿cómo va lo tuyo?».
#                Fondo: luces de arbolito desenfocadas generadas por código (no hay tomas navideñas). Encuesta.
#   H2 RESPUESTA la respuesta con evidencia real, un plano por dato: las fotos (IMG_7887, él), la blanca, la negra,
#                la placa → «de a poco. pero va.». Sin sticker.
#   H3 GIRO      «la navidad que viene, que la pregunta sea otra:» → «¿cómo hiciste?» en el golpe de la ola (IMG_4631).
#                Pregunta abierta: es el reenganche (las respuestas son la próxima tanda).
# Uso: python3 navidad.py SALIDA [H1|H2|H3 ...] [--preview]
#   --preview deja una hoja de contacto (cada 0,25 s, 270×480) por historia y no codifica.
#   Sin --preview: ROCCE_HISTORIA_NAV_0N_<NOMBRE>_vNN.mp4 (1080×1920, 30 fps, H.264 High 4.0, AAC 48 kHz),
#   guía de sticker JPG, tira cada 0,5 s y control_textos.json.
import os, sys, json, subprocess, math
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
ORIG = os.path.join(REPO, "ORIGINALES")
MAT = "/mnt/project-files/material_gianluca/2026-11-26"
W, H, FPS, SR = 1080, 1920, 30, 48000
F_TXT = "/usr/share/fonts/opentype/inter/InterDisplay-SemiBold.otf"
F_BOLD = "/usr/share/fonts/opentype/inter/InterDisplay-Bold.otf"
F_EMOJI = "/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf"
HLG = ("zscale=t=linear:npl=203,format=gbrpf32le,zscale=p=bt709,tonemap=tonemap=mobius:desat=0,"
       "zscale=t=bt709:m=bt709:r=tv,format=yuv420p")
VER = {"H1": "v01", "H2": "v02", "H3": "v02"}
WB_ROCAS = "colorchannelmixer=rr=1.02:bb=0.975"     # IMG_7887: blanca B−R +16 → ≈ +6
# 26/11: la tela sale lila y la reposera no; un balance global completo ponía verde la reposera. Va la mitad en global
# (devuelve el celeste a la cursiva) y el resto lo termina lila_a_neutro solo sobre la tela.
WB_5326 = "colorchannelmixer=rr=0.985:gg=1.013:bb=0.97"    # blanca (228,216,234)
WB_5333 = "colorchannelmixer=rr=0.970:gg=1.010:bb=0.985"    # blanca (236,222,234)
WB_4631 = "colorchannelmixer=rr=1.05:gg=1.025:bb=0.94"     # nublado: blanca (212,219,245) → B−R ≈ +7

BLANCO = ((255, 255, 255), (0, 0, 0))               # fondo, letra («Clásica con fondo» de IG)
NEGRO = ((0, 0, 0), (255, 255, 255))
CELESTE = ((169, 214, 245), (11, 27, 54))           # celeste claro de marca, letra azul noche


# ───────────────────────────── texto nativo ─────────────────────────────
def emoji_img(ch, alto):
    f = ImageFont.truetype(F_EMOJI, 109)
    im = Image.new("RGBA", (160, 160), (0, 0, 0, 0))
    ImageDraw.Draw(im).text((10, 10), ch, font=f, embedded_color=True)
    im = im.crop(im.getbbox())
    return im.resize((round(im.width * alto / im.height), alto), Image.LANCZOS)


def bloque(renglones, estilo, y0, size=52, bold=False):
    """Renglones centrados con fondo redondeado (se tocan entre sí, como en IG). Devuelve capa RGBA recortada,
    su posición y las cajas de cada renglón. Un renglón puede terminar en emoji: ('texto', '🎄')."""
    ft = ImageFont.truetype(F_BOLD if bold else F_TXT, size)
    lh = int(size * 1.42); padx, rad = int(size * 0.46), int(size * 0.31)
    fondo, letra = estilo
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(img)
    y = y0; cajas = []
    for r in renglones:
        txt, emo = (r, None) if isinstance(r, str) else r
        tw = ft.getlength(txt); ei = None
        if emo:
            ei = emoji_img(emo, int(size * 0.95)); tw += size * 0.22 + ei.width
        x0 = (W - tw) / 2 - padx; x1 = (W + tw) / 2 + padx
        d.rounded_rectangle((x0, y, x1, y + lh), radius=rad, fill=fondo + (255,))
        tx = (W - tw) / 2
        d.text((tx, y + lh / 2), txt, font=ft, fill=letra + (255,), anchor="lm")
        if ei is not None:
            img.alpha_composite(ei, (int(tx + ft.getlength(txt) + size * 0.22), int(y + (lh - ei.height) / 2)))
        cajas.append(dict(texto=txt + (" " + emo if emo else ""), x0=int(x0), y0=int(y), x1=int(math.ceil(x1)), y1=int(y + lh),
                          tx0=int(tx), tx1=int(tx + ft.getlength(txt))))
        y += lh - 2
    bb = img.getbbox()
    return Capa(np.asarray(img.crop(bb)), bb[0], bb[1]), cajas


class Capa:
    def __init__(self, rgba, x, y):
        self.rgb = rgba[..., :3].astype(np.float32); self.a = rgba[..., 3:4].astype(np.float32) / 255
        self.x, self.y = x, y; self.h, self.w = rgba.shape[:2]

    def escalada(self, s):
        im = Image.fromarray(np.concatenate([self.rgb, self.a * 255], 2).astype(np.uint8), "RGBA")
        nw, nh = max(1, round(self.w * s)), max(1, round(self.h * s))
        im = im.resize((nw, nh), Image.LANCZOS)
        return Capa(np.asarray(im), int(self.x + (self.w - nw) / 2), int(self.y + (self.h - nh) / 2))


def poner(fr, c, op=1.0):
    x0, y0 = max(0, c.x), max(0, c.y); x1, y1 = min(W, c.x + c.w), min(H, c.y + c.h)
    if x1 <= x0 or y1 <= y0 or op <= 0: return
    a = c.a[y0 - c.y:y1 - c.y, x0 - c.x:x1 - c.x] * op
    reg = fr[y0:y1, x0:x1].astype(np.float32)
    fr[y0:y1, x0:x1] = (reg * (1 - a) + c.rgb[y0 - c.y:y1 - c.y, x0 - c.x:x1 - c.x] * a + 0.5).astype(np.uint8)


def tachar(fr, caja, u, color=(255, 255, 255), grosor=6):
    """Raya que tacha el texto de un renglón, de izquierda a derecha (u = 0…1)."""
    if u <= 0: return
    xa, xb = caja["tx0"] - 10, caja["tx1"] + 10
    xm = int(xa + (xb - xa) * min(1, u)); yc = (caja["y0"] + caja["y1"]) // 2 + 2
    fr[yc - grosor // 2:yc + grosor - grosor // 2, xa:xm] = color


# ───────────────────────────── fondo de luces (H1) ─────────────────────────────
class Luces:
    """Luces de arbolito fuera de foco, como un celular que filma el árbol de noche sin enfocar. Media resolución,
    suma aditiva de discos con borde suave y aro apenas más brillante, titileo lento, pulso de mano; grano a tamaño real."""
    def __init__(self, seed=25):
        rng = np.random.default_rng(seed); self.w, self.h = W // 2, H // 2
        yy = np.linspace(0, 1, self.h, dtype=np.float32)[:, None]
        bg = np.zeros((self.h, self.w, 3), np.float32)
        bg[:] = (np.array([0.020, 0.032, 0.070]) * (1 - yy[..., None]) + np.array([0.040, 0.060, 0.120]) * yy[..., None])
        gx, gy = np.meshgrid(np.arange(self.w), np.arange(self.h))
        glow = np.exp(-(((gx - self.w * 0.5) / 230) ** 2 + ((gy - self.h * 0.85) / 300) ** 2))[..., None]
        self.bg = bg + glow * np.array([0.07, 0.05, 0.03], np.float32)
        pal = [((1.00, 0.74, 0.42), 0.55), ((0.55, 0.80, 1.00), 0.27), ((1.00, 0.97, 0.92), 0.18)]
        cols = [p[0] for p in pal]; pw = np.array([p[1] for p in pal])
        self.L = []
        for k in range(58):
            arbol = k < 40
            if arbol:                                   # cono del árbol en la mitad de abajo (arriba queda oscuro para el texto)
                y = rng.uniform(560, 990); ancho = 40 + (y - 560) * 0.55
                x = self.w / 2 + rng.uniform(-1, 1) * ancho; r = rng.uniform(16, 42); inten = rng.uniform(0.22, 0.46)
            else:                                       # luces lejanas sueltas, más chicas y tenues
                y = rng.uniform(0, self.h); x = rng.uniform(0, self.w); r = rng.uniform(8, 20); inten = rng.uniform(0.05, 0.13)
            c = np.array(cols[rng.choice(3, p=pw)], np.float32)
            n = int(r + 3); d = np.hypot(*np.meshgrid(np.arange(-n, n + 1), np.arange(-n, n + 1)))
            spr = np.clip((r - d) / 1.8, 0, 1) * (0.74 + 0.26 * np.clip(d / r, 0, 1) ** 5)
            self.L.append(dict(x=x, y=y, n=n, spr=(spr[..., None] * c).astype(np.float32), inten=inten,
                               f=rng.uniform(0.25, 0.9), ph=rng.uniform(0, 6.3), amp=rng.uniform(0.15, 0.35) if rng.random() > 0.12 else 0.75,
                               prof=rng.uniform(0.85, 1.15)))
        self.grano = [rng.integers(-5, 6, (H, W, 1), dtype=np.int16) for _ in range(6)]

    def cuadro(self, i):
        t = i / FPS
        dx = 7 * math.sin(2 * math.pi * 0.21 * t) + 3 * math.sin(2 * math.pi * 0.57 * t + 1.1)
        dy = 5 * math.sin(2 * math.pi * 0.17 * t + 0.4) + 2.5 * math.sin(2 * math.pi * 0.71 * t + 2.0)
        c = np.zeros_like(self.bg)
        for l in self.L:
            k = l["inten"] * (1 - l["amp"] + l["amp"] * (0.5 + 0.5 * math.sin(2 * math.pi * l["f"] * t + l["ph"])))
            cx, cy = int(round(l["x"] + dx * l["prof"])), int(round(l["y"] + dy * l["prof"])); n = l["n"]
            x0, y0, x1, y1 = cx - n, cy - n, cx + n + 1, cy + n + 1
            sx0, sy0 = max(0, -x0), max(0, -y0); x0, y0 = max(0, x0), max(0, y0); x1, y1 = min(self.w, x1), min(self.h, y1)
            if x1 > x0 and y1 > y0:
                c[y0:y1, x0:x1] += l["spr"][sy0:sy0 + y1 - y0, sx0:sx0 + x1 - x0] * k
        halo = np.asarray(Image.fromarray(np.clip(c * 255, 0, 255).astype(np.uint8)).resize((self.w // 4, self.h // 4), Image.BILINEAR)
                          .filter(ImageFilter.GaussianBlur(5)).resize((self.w, self.h), Image.BILINEAR), np.float32) / 255
        c = 1 - np.exp(-1.7 * (self.bg + c + 0.55 * halo))
        im = Image.fromarray((np.clip(c, 0, 1) * 255 + 0.5).astype(np.uint8)).resize((W, H), Image.BILINEAR)
        a = np.asarray(im).astype(np.int16) + self.grano[i % 6]
        return np.clip(a, 0, 255).astype(np.uint8)


# ───────────────────────────── tomas reales ─────────────────────────────
def lila_a_neutro(a, ch_lim=0.35):
    """De scripts/historias/lila_tramo.py (11/12, aprobado por Roma): lo frío o lila, casi neutro y no oscuro pasa
    a gris de su misma luminancia; lo celeste (placa, cursiva: G > R por 10 o más) y lo cálido (B < R: madera, piel)
    quedan. No se usa en IMG_5359 (ya es neutra y está la mano). v02: entra también la sombra violeta de la tela
    (mucho B sobre G y casi nada de G sobre R), que con el límite fijo dejaba un borde duro; la cursiva sigue afuera
    porque su G − R es más de la mitad de su B − G. ch_lim: croma máximo que entra."""
    x = a.astype(np.float32); r, g, b = x[..., 0], x[..., 1], x[..., 2]
    lum = 0.2126 * r + 0.7152 * g + 0.0722 * b
    mx = x.max(2); mn = x.min(2); ch = (mx - mn) / np.maximum(mx, 1)
    frio = np.maximum(b - r, (r + b) / 2 - g)
    w = np.clip((frio - 1) / 4, 0, 1) * np.clip((b - r + 4) / 4, 0, 1) * np.clip((np.maximum(10, 0.4 * (b - g)) - (g - r)) / 6, 0, 1)
    w *= np.clip((ch_lim - ch) / 0.08, 0, 1) * np.clip((lum - 60) / 20, 0, 1)
    w = np.asarray(Image.fromarray((w * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(1.5)), np.float32) / 255
    return np.clip(x + (lum[..., None] - x) * w[..., None] + 0.5, 0, 255).astype(np.uint8)


def decodificar(src, ss, n, hdr, mixer=None):
    vf = (HLG + "," if hdr else "") + (f"format=gbrp,{mixer}," if mixer else "") + \
         f"scale={W}:{H}:flags=lanczos:in_color_matrix=bt709,fps={FPS},format=rgb24"
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-ss", f"{ss:.3f}", "-i", src, "-vf", vf, "-frames:v", str(n),
                          "-f", "rawvideo", "-"], stdout=subprocess.PIPE)
    k = 0
    while k < n:
        buf = p.stdout.read(W * H * 3)
        if len(buf) < W * H * 3: break
        yield np.frombuffer(buf, np.uint8).reshape(H, W, 3).copy(); k += 1
    p.stdout.close(); p.wait()
    if k < n: raise RuntimeError(f"{src}: {k}/{n} cuadros")


def audio_tramo(src, ss, n):
    p = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{ss:.3f}", "-i", src, "-t", f"{n / FPS:.4f}", "-vn",
                        "-ac", "2", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True, check=True)
    a = np.frombuffer(p.stdout, np.float32).reshape(-1, 2)
    m = int(round(n / FPS * SR)); out = np.zeros((m, 2), np.float32); out[:min(m, len(a))] = a[:m]
    return out


# ───────────────────────────── sonido sintetizado ─────────────────────────────
def _env(n, a, d):
    t = np.arange(n) / SR; return np.minimum(1, t / a) * np.exp(-t / d)


def pop(db=-20):
    n = int(0.09 * SR); t = np.arange(n) / SR
    f = 620 + 520 * np.exp(-t / 0.012); s = np.sin(2 * np.pi * np.cumsum(f) / SR) * _env(n, 0.001, 0.022)
    return s / np.abs(s).max() * 10 ** (db / 20)


def raya(db=-24, dur=0.24, seed=1):
    rng = np.random.default_rng(seed); n = int(dur * SR); t = np.arange(n) / SR
    x = rng.standard_normal(n).astype(np.float32)
    y = np.zeros(n, np.float32); s = 0.0; a = math.exp(-2 * math.pi * 2400 / SR)
    for k in range(n): s = (1 - a) * x[k] + a * s; y[k] = s
    y = y - np.convolve(y, np.ones(24) / 24, "same")          # banda media (marcador sobre papel)
    env = np.sin(np.pi * np.clip(t / dur, 0, 1)) ** 0.6 * (1 + 0.35 * np.sin(2 * np.pi * 38 * t))
    s = y * env; return s / np.abs(s).max() * 10 ** (db / 20)


def campana(db=-14, notas=(1318.5, 1975.5), sep=0.085):
    """Dos golpes de campanita (parciales de glockenspiel): el motivo de cada revelación de la serie."""
    n = int(1.9 * SR); out = np.zeros(n, np.float32)
    for j, f0 in enumerate(notas):
        t = np.arange(n) / SR; s = np.zeros(n)
        for ratio, amp, dec in ((1, 1, 1.1), (2.756, 0.45, 0.45), (5.404, 0.2, 0.2), (8.933, 0.08, 0.1)):
            s += amp * np.sin(2 * np.pi * f0 * ratio * t) * np.exp(-t / dec)
        s *= np.minimum(1, t / 0.0015) * (0.8 if j else 1.0)
        i = int(j * sep * SR); out[i:] += s[:n - i]
    return out / np.abs(out).max() * 10 ** (db / 20)


def ambiente(m, db=-44, seed=11):
    """Tono de ambiente de una habitación de noche: ruido rosado suave, abajo de 1,2 kHz, estéreo decorrelacionado."""
    rng = np.random.default_rng(seed); out = np.zeros((m, 2), np.float32)
    for ch in range(2):
        x = rng.standard_normal(m).astype(np.float32)
        X = np.fft.rfft(x); f = np.fft.rfftfreq(m, 1 / SR)
        X *= 1 / np.sqrt(np.maximum(f, 20)) / (1 + (f / 1200) ** 2)
        y = np.fft.irfft(X, m); out[:, ch] = y / np.sqrt(np.mean(y ** 2)) * 10 ** (db / 20)
    return out


def pegar(mix, sig, t):
    i = int(round(t * SR)); j = min(len(mix), i + len(sig))
    if i < len(mix): mix[i:j] += sig[:j - i, None] if sig.ndim == 1 else sig[:j - i]


# ───────────────────────────── las tres historias ─────────────────────────────
def historia(clave):
    """Devuelve dict con: n (cuadros), fuente(i) → generador de cuadros base, capas animadas (función dibujar(fr, i)),
    textos (para control), sticker (zona) y audio(n) → array estéreo."""
    if clave == "H1":
        n = 240
        A, cA = bloque(["la pregunta que no falla", ("en la mesa de navidad", "🎄")], BLANCO, 400, 58)
        B1, cB1 = bloque(["¿y los noviecitos?"], NEGRO, 690, 56)
        B2, cB2 = bloque(["¿y la facu?"], NEGRO, 800, 56)
        C, cC = bloque(["«¿y? ¿cómo va lo tuyo?»"], CELESTE, 945, 68, bold=True)
        pops = [C.escalada(s) for s in (0.82, 0.94, 1.05, 1.02)]
        T = dict(b1=45, r1=(66, 73), b2=90, r2=(108, 115), c=135)     # cuadros
        def dibujar(fr, i):
            poner(fr, A)
            if i >= T["b1"]:
                poner(fr, B1, 0.55 if i >= T["r1"][1] + 4 else 1.0); tachar(fr, cB1[0], (i - T["r1"][0]) / (T["r1"][1] - T["r1"][0]))
            if i >= T["b2"]:
                poner(fr, B2, 0.55 if i >= T["r2"][1] + 4 else 1.0); tachar(fr, cB2[0], (i - T["r2"][0]) / (T["r2"][1] - T["r2"][0]))
            if i >= T["c"]:
                k = i - T["c"]; poner(fr, pops[k] if k < len(pops) else C)
        luces = Luces()
        def fuente():
            for i in range(n): yield luces.cuadro(i)
        textos = [dict(c, desde=0.0) for c in cA] + [dict(c, desde=T["b1"] / FPS, tachado=T["r1"][0] / FPS) for c in cB1] + \
                 [dict(c, desde=T["b2"] / FPS, tachado=T["r2"][0] / FPS) for c in cB2] + [dict(c, desde=T["c"] / FPS) for c in cC]
        def audio():
            mix = np.zeros((int(n / FPS * SR), 2), np.float32)
            mix += ambiente(len(mix), -44)                    # sin silencio digital desde el primer cuadro
            rng = np.random.default_rng(7)                    # destellos suaves de las luces (no tapan las revelaciones)
            for t in (0.35, 1.05, 2.75, 3.3, 5.6, 6.4, 7.2):
                pegar(mix, campana(-33 + rng.uniform(-3, 2), notas=(rng.choice([2637.0, 3136.0, 3520.0]),), sep=0), t)
            pegar(mix, pop(-17), 0.02)
            pegar(mix, pop(-15), T["b1"] / FPS); pegar(mix, raya(-18, seed=1), T["r1"][0] / FPS)
            pegar(mix, pop(-15), T["b2"] / FPS); pegar(mix, raya(-18, seed=2), T["r2"][0] / FPS)
            pegar(mix, campana(-8), T["c"] / FPS)
            return mix
        return dict(nombre="PREGUNTA", n=n, fuente=fuente, dibujar=dibujar, textos=textos, audio=audio,
                    sticker=[("ENCUESTA", "¿te la hicieron anoche?  ·  sí 😮‍💨 / zafé 🙌", 1180, 1450, 200, 880)])

    if clave == "H2":
        # (archivo, desde, cuadros, hdr, mixer, lila, ganancia de audio en dB)
        tr = [(f"{ORIG}/IMG_7887.mov", 1.90, 53, False, WB_ROCAS, False, -4),     # él fotografía la blanca en las rocas
              (f"{MAT}/IMG_5326.mov", 1.75, 42, True, WB_5326, True, 8),           # la blanca en la reposera, espalda entera
              (f"{MAT}/IMG_5333.mov", 0.85, 66, True, WB_5333, True, 8),           # sacan la blanca: aparece la negra (≈1,45 s)
              (f"{MAT}/IMG_5361.mov", 0.15, 36, True, None, True, 8),           # las dos remeras con la placa en el medio
              (f"{MAT}/IMG_5359.mov", 6.80, 60, True, None, False, 8)]           # la placa en su mano entra en foco (≈7,1 s)
        n = sum(t[2] for t in tr); cortes = np.cumsum([0] + [t[2] for t in tr])
        Hd, cH = bloque(["«¿y? ¿cómo va lo tuyo?»"], CELESTE, 250, 56, bold=True)
        caps = [(8, "las fotos.", NEGRO), (int(cortes[1]), "la blanca.", NEGRO),
                (int(cortes[2]) + 21, "la negra.", NEGRO), (int(cortes[3]) + 3, "y la placa.", NEGRO),
                (int(cortes[4]) + 9, "de a poco. pero va.", BLANCO)]
        capas = []
        for k, (f0, txt, est) in enumerate(caps):
            c, cj = bloque([txt], est, 340, 64 if k == 4 else 52, bold=(k == 4))
            f1 = caps[k + 1][0] if k + 1 < len(caps) else n
            capas.append((f0, f1, c, cj))
        def dibujar(fr, i):
            poner(fr, Hd)
            for f0, f1, c, _ in capas:
                if f0 <= i < f1: poner(fr, c)
        def fuente():
            for (src, ss, m, hdr, mixer, lila, _) in tr:
                for fr in decodificar(src, ss, m, hdr, mixer):
                    yield lila_a_neutro(fr, 0.60) if lila else fr
        textos = [dict(c, desde=0.0) for c in cH] + [dict(cj[0], desde=round(f0 / FPS, 3), hasta=round(f1 / FPS, 3)) for f0, f1, _, cj in capas]
        def audio():
            partes = []
            for (src, ss, m, *_r, gdb) in tr:
                a = audio_tramo(src, ss, m) * 10 ** (gdb / 20); f = int(0.02 * SR)
                a[:f] *= np.linspace(0, 1, f)[:, None]; a[-f:] *= np.linspace(1, 0, f)[:, None]; partes.append(a)
            mix = np.concatenate(partes)
            for k, (f0, *_r) in enumerate(caps[:4]): pegar(mix, pop(-21), f0 / FPS)
            pegar(mix, campana(-15), caps[4][0] / FPS)
            return mix * 10 ** (6 / 20)                        # +6 dB: las tomas del 26/11 son casi mudas
        return dict(nombre="RESPUESTA", n=n, fuente=fuente, dibujar=dibujar, textos=textos, audio=audio, sticker=[],
                    cortes=[round(c / FPS, 3) for c in cortes[1:-1]])

    if clave == "H3":
        src, ss, n = f"{ORIG}/IMG_4631.mov", 35 / 30, 146              # cuadros 35–180 de la toma: antes el estampado sale cortado; después la cámara baja
        A1, cA1 = bloque(["la navidad que viene,"], NEGRO, 290, 54)
        A2, cA2 = bloque(["que la pregunta sea otra:"], NEGRO, 290 + int(54 * 1.42) - 2, 54)
        R, cR = bloque(["«¿cómo hiciste?»"], CELESTE, 470, 80, bold=True)
        pops = [R.escalada(s) for s in (0.8, 0.93, 1.06, 1.02)]
        T = dict(a2=24, r=70)                                             # golpe de la ola: pico de audio 3,5–3,9 s
        def dibujar(fr, i):
            poner(fr, A1)
            if i >= T["a2"]: poner(fr, A2)
            if i >= T["r"]:
                k = i - T["r"]; poner(fr, pops[k] if k < len(pops) else R)
        def fuente():
            for fr in decodificar(src, ss, n, True, WB_4631):
                yield fr
        textos = [dict(c, desde=0.0) for c in cA1] + [dict(c, desde=T["a2"] / FPS) for c in cA2] + [dict(c, desde=T["r"] / FPS) for c in cR]
        def audio():
            a = audio_tramo(src, ss, n) * 10 ** (2 / 20)
            pegar(a, pop(-22), T["a2"] / FPS); pegar(a, campana(-14), T["r"] / FPS)
            return a
        return dict(nombre="GIRO", n=n, fuente=fuente, dibujar=dibujar, textos=textos, audio=audio,
                    sticker=[("PREGUNTA", "¿qué querés que te pregunten la navidad que viene?", 615, 915, 380, 1010)])


# ───────────────────────────── salida ─────────────────────────────
def guia(fr, h, out):
    im = Image.fromarray(fr).convert("RGBA"); ov = Image.new("RGBA", im.size, (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
    fg = ImageFont.truetype(F_BOLD, 34); fs = ImageFont.truetype(F_BOLD, 26)
    for tipo, txt, y0, y1, x0, x1 in h["sticker"]:
        d.rounded_rectangle((x0, y0, x1, y1), radius=28, fill=(255, 255, 255, 150), outline=(255, 214, 0, 255), width=5)
        d.text(((x0 + x1) / 2, (y0 + y1) / 2 - 24), tipo, font=fg, fill=(0, 0, 0, 255), anchor="mm")
        t = txt.replace("😮‍💨", "").replace("🙌", "")
        if fs.getlength(t) > x1 - x0 - 30 and "  ·  " not in t and len(t) > 30:
            m = t.rfind(" ", 0, len(t) // 2 + 6); t = t[:m] + "\n" + t[m + 1:]
        d.multiline_text(((x0 + x1) / 2, (y0 + y1) / 2 + 30), t.replace("  ·  ", "\n"), font=fs, fill=(0, 0, 0, 255), anchor="mm", align="center")
    d.rectangle((0, 0, W, 230), fill=(255, 0, 0, 60)); d.rectangle((0, 1700, W, H), fill=(255, 0, 0, 60))
    Image.alpha_composite(im, ov).convert("RGB").save(out, quality=86)


def render(clave, outdir, preview=False):
    h = historia(clave); n = h["n"]
    base = os.path.join(outdir, f"ROCCE_HISTORIA_NAV_0{clave[1]}_{h['nombre']}_{VER[clave]}")
    paso_prev = 8                                                  # 0,27 s
    prev, tira, gfr = [], [], None
    enc = None
    if not preview and not ("--audio" in sys.argv and os.path.exists(base + ".mp4")):
        enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS),
                                "-i", "-", "-vf", "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p",
                                "-c:v", "libx264", "-profile:v", "high", "-level:v", "4.0", "-preset", "slow", "-crf", "18",
                                "-maxrate", "14M", "-bufsize", "20M", "-pix_fmt", "yuv420p", "-color_primaries", "bt709",
                                "-color_trc", "bt709", "-colorspace", "bt709", "-color_range", "tv", "-an", base + "_video.mp4"],
                               stdin=subprocess.PIPE)
    solo_audio = "--audio" in sys.argv and os.path.exists(base + ".mp4")
    if solo_audio:
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", base + ".mp4", "-map", "0:v", "-c:v", "copy", base + "_video.mp4"], check=True)
    for i, fr in enumerate(() if solo_audio else h["fuente"]()):
        h["dibujar"](fr, i)
        if enc: enc.stdin.write(fr.tobytes())
        if preview and i % paso_prev == 0: prev.append((i, Image.fromarray(fr).resize((270, 480), Image.BILINEAR)))
        if not preview and i % 15 == 0: tira.append((i, Image.fromarray(fr).resize((216, 384), Image.BILINEAR)))
        if i == int(n * 0.85): gfr = fr.copy()
    if preview:
        cols = 10; rows = math.ceil(len(prev) / cols)
        sh = Image.new("RGB", (cols * 270, rows * 500), "black"); d = ImageDraw.Draw(sh)
        for k, (i, im) in enumerate(prev):
            x, y = (k % cols) * 270, (k // cols) * 500; sh.paste(im, (x, y + 20)); d.text((x + 4, y + 3), f"{i / FPS:.2f}s", fill="yellow")
        sh.save(base + "_PREVIEW.jpg", quality=85); return base + "_PREVIEW.jpg"
    if enc: enc.stdin.close(); enc.wait()
    # sonido: tomas reales + efectos; picos por debajo de −1,5 dBFS de muestra (control de pico verdadero aparte)
    a = h["audio"](); m = int(round(n / FPS * SR)); a = a[:m] if len(a) >= m else np.pad(a, ((0, m - len(a)), (0, 0)))
    f = int(0.05 * SR); a[:f] *= np.linspace(0, 1, f)[:, None]; f = int(0.25 * SR); a[-f:] *= np.linspace(1, 0, f)[:, None]
    pk = np.abs(a).max()
    if pk > 10 ** (-2.0 / 20): a *= 10 ** (-2.0 / 20) / pk
    wav = base + "_audio.wav"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", "-", "-c:a", "pcm_f32le", wav],
                   input=a.astype(np.float32).tobytes(), check=True)
    mp4 = base + ".mp4"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", base + "_video.mp4", "-i", wav, "-map", "0:v", "-map", "1:a",
                    "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-ar", str(SR), "-ac", "2", "-shortest",
                    "-map_metadata", "-1", "-map_chapters", "-1", "-movflags", "+faststart", mp4], check=True)
    os.remove(base + "_video.mp4"); os.remove(wav)
    if solo_audio: return mp4, h
    cols = 6; rows = math.ceil(len(tira) / cols)
    sh = Image.new("RGB", (cols * 216, rows * 404), "black"); d = ImageDraw.Draw(sh)
    for k, (i, im) in enumerate(tira):
        x, y = (k % cols) * 216, (k // cols) * 404; sh.paste(im, (x, y + 20)); d.text((x + 4, y + 3), f"{i / FPS:.1f}s", fill="yellow")
    sh.save(base + "_TIRA_cada0.5s.jpg", quality=84)
    if h["sticker"]: guia(gfr, h, base + "_GUIA_STICKER.jpg")
    return mp4, h


if __name__ == "__main__":
    args = [x for x in sys.argv[1:] if not x.startswith("--")]; preview = "--preview" in sys.argv
    out = args[0]; os.makedirs(out, exist_ok=True)
    claves = args[1:] or ["H1", "H2", "H3"]
    jp = os.path.join(out, "control_textos.json")
    info = json.load(open(jp)) if os.path.exists(jp) else {}
    for c in claves:
        r = render(c, out, preview)
        if preview: print(r); continue
        mp4, h = r
        info[c] = dict(archivo=os.path.basename(mp4), textos=h["textos"], sticker=h["sticker"], cortes=h.get("cortes", []))
        print(mp4)
    if not preview:
        with open(jp, "w") as f: json.dump(info, f, ensure_ascii=False, indent=1)
