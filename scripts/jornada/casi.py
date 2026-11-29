# Video de marca B1 «Casi» para @rocce.ar (29/11/2026). Guion de Fede B1 (piezas/JORNADA_2026-11-29/04_fede_guiones.md) con los
# cambios de Roma (05_roma_revision_guiones.md, B1). Sin voz.
# Apuesta: una remera blanca cae a la arena (IMG_7999) y un contador de cuadros reales baja hasta el contacto, cada vez más lento
# (casi impacto, R7). Pista: «CAE CON EL PECHO PARA ARRIBA.». En el 001 aparece «so f★cking close.» como si fuera un rótulo
# → GIRO: la frase se achica y se apoya sobre la del pecho en la foto de producto (es el estampado) → ¿y la espalda? → la blanca y
# la negra de espaldas → CTA con las dos remeras en las rocas.
# Medido por Pedro: el contacto con la arena es el cuadro 68 de 7999 (30 fps); el contador es 68 − cuadro.
# Cambios de Pedro sobre el guion (para Roma):
#  - arranca en el cuadro 33 y no en el 18: del 18 al 30 la remera no está en cuadro (arena vacía), y el primer cuadro tiene que
#    mostrarla. El contador arranca en 035 y no en 050; la fila 1 dura 0,5 s;
#  - fila 2 (48–57) a 2 cuadros por cuadro: entre 44 y 56 el ruedo baja hasta el borde de la arena (punto 4 de Roma);
#  - filas 8–10 sobre una grilla de 0,6 s (100 BPM), para que los cortes caigan en el golpe: 7857 4,53–5,73 y 5,73–6,93 (la toma
#    termina en 6,965), 7793 2,60–3,20 en la v02 (B2 usa 4,1–4,7). Marca A v04 usa 7857 0,90–2,40 y 3,00–4,50: no se pisan.
# Color: 7999 y 7857 con neutro_blancos (y neutro_remera en 7857, como en Marca A v04); 7793 con neutro_oscuros; la foto es
# PRODUCTO/ y no se toca.
# v02 (Roma, auditoría de la v01): foto P3→sRGB y blanco neutro en el máster; 7793 2,60–3,20.
# Uso: python3 scripts/jornada/casi.py SALIDA.mp4
import sys, os, json, math
sys.path.insert(0, os.path.dirname(__file__))
from historia import *
from historia import _partes
import cv2

OR = os.path.join(RAIZ, "ORIGINALES")
B1 = os.path.join(RAIZ, "TRABAJO/jornada4/b1")        # f_NNN.png = cuadro NNN+15 de IMG_7999 a 1080×1920
V7857 = os.path.join(OR, "IMG_7857.mov")
V7793 = os.path.join(OR, "IMG_7793.mov")
V7894 = os.path.join(OR, "IMG_7894.mov")
FOTO = os.path.join(RAIZ, "PRODUCTO/blanca_puesta_frente_detalle_mar.jpg")
LOGO = os.path.join(RAIZ, "LOGO/rocce_logo.png")
MODNET = os.path.join(RAIZ, "TRABAJO/modelos/modnet/model.onnx")
salida = sys.argv[1]

CONTACTO = 68
BEAT = 0.6
# (fila, cuadros de 7999 o None, repeticiones por cuadro, duración en cuadros de salida)
FILAS = [("r1", 15), ("r2", 20), ("r3", 50), ("r4", 60), ("r5", 21), ("r6", 48),
         ("giro", 36), ("r8", 36), ("r9a", 36), ("r9b", 18), ("cta", 72)]
C0 = {}
c = 0
for k, n in FILAS:
    C0[k] = c; c += n
N = c
DUR = N / FPS
T0 = {k: C0[k] / FPS for k in C0}
G = T0["giro"]
assert abs(G - 7.1333) < 1e-3 and abs(DUR - 13.7333) < 1e-3
for k in ("r8", "r9a", "r9b", "cta"):           # los cortes después del giro caen en la grilla
    assert abs(((T0[k] - G) / BEAT) - round((T0[k] - G) / BEAT)) < 1e-6, k

# cuadro de 7999 que se ve en cada cuadro de salida de las filas 1–6
SEC = []
SEC += list(range(33, 48))                       # r1: 1 a 1
SEC += [f for f in range(48, 58) for _ in range(2)]   # r2: 2 a 1
SEC += [f for f in range(58, 63) for _ in range(10)]  # r3: 10 a 1
SEC += [f for f in range(63, 66) for _ in range(20)]  # r4: 20 a 1
SEC += [66] * 21                                 # r5
SEC += [67] * 48                                 # r6: el 001, el último cuadro antes del contacto
assert len(SEC) == C0["giro"]


# ---------- color ----------
def neutro_blancos(a, l0=0.45, l1=0.65, c0=0.10, c1=0.20):
    x = a.astype(np.float32) / 255.0
    lum = (0.2126 * x[..., 0] + 0.7152 * x[..., 1] + 0.0722 * x[..., 2])[..., None]
    mx = x.max(2, keepdims=True); mn = x.min(2, keepdims=True)
    ch = (mx - mn) / np.maximum(mx, 1e-3)
    w = np.clip((lum - l0) / (l1 - l0), 0, 1); w = w * w * (3 - 2 * w)
    w = w * np.clip((c1 - ch) / (c1 - c0), 0, 1)
    return np.clip((x + (lum - x) * w) * 255 + 0.5, 0, 255).astype(np.uint8)


def neutro_oscuros(a, umbral=0.42, ancho_=0.22):
    x = a.astype(np.float32) / 255.0
    lum = (0.2126 * x[..., 0] + 0.7152 * x[..., 1] + 0.0722 * x[..., 2])[..., None]
    w = np.clip((umbral - lum) / ancho_, 0, 1)
    return np.clip((x + (lum - x) * w) * 255, 0, 255).astype(np.uint8)


_SES = None


def mate_persona(a):
    global _SES
    if _SES is None:
        import onnxruntime as ort
        _SES = ort.InferenceSession(MODNET, providers=["CPUExecutionProvider"])
    x = cv2.resize(a, (512, 896), interpolation=cv2.INTER_AREA).astype(np.float32) / 127.5 - 1.0
    m = _SES.run(None, {"input": np.ascontiguousarray(x.transpose(2, 0, 1)[None])})[0][0, 0]
    return np.clip(cv2.resize(m, (a.shape[1], a.shape[0]), interpolation=cv2.INTER_LINEAR), 0, 1)


def neutro_remera(a):
    x = a.astype(np.float32) / 255.0
    r, g, b = x[..., 0], x[..., 1], x[..., 2]
    lum = 0.2126 * r + 0.7152 * g + 0.0722 * b
    mx, mn = x.max(2), x.min(2); ch = (mx - mn) / np.maximum(mx, 1e-3)
    wl = np.clip((lum - 0.28) / 0.12, 0, 1); wl = wl * wl * (3 - 2 * wl)
    wc = np.clip((0.32 - ch) / 0.08, 0, 1)
    wh = np.clip((b - r + 0.02) / 0.04, 0, 1)
    ai = a.astype(np.int16)
    cur = ((ai[..., 2] - ai[..., 0] > 35) & (ai[..., 2] > 140) & (ai[..., 1] > ai[..., 0] + 12)).astype(np.uint8)
    jean = ((ai.max(2) < 95) & (ai[..., 2] - ai[..., 0] >= 8)).astype(np.uint8)
    prot = cv2.dilate(cur | jean, np.ones((9, 9), np.uint8)) > 0
    w = mate_persona(a) * wl * wc * wh
    w[prot] = 0
    w = cv2.GaussianBlur(w, (0, 0), 1.5)[..., None]
    y = x + (lum[..., None] - x) * w
    return np.clip(y * 255 + 0.5, 0, 255).astype(np.uint8)


def clip_src(nombre, src, t0, post=None, vf=""):
    def f(c, k):
        if k == 0 or nombre not in estado:
            if nombre in estado: estado[nombre].cerrar()
            estado[nombre] = Lector(src, t0, W, H, crop=None, uno_a_uno=False, vf_pre=vf)
        a = estado[nombre].cuadro().copy()
        for p in (post or []): a = p(a)
        return a
    return f


# ---------- filas 1–6: 7999 cuadro a cuadro, con el empuje de la fila 4 ----------
_cache7999 = {}


def c7999(fr):
    if fr not in _cache7999:
        _cache7999.clear() if len(_cache7999) > 4 else None
        _cache7999[fr] = neutro_blancos(np.asarray(Image.open(os.path.join(B1, f"f_{fr - 15:03d}.png")).convert("RGB")))
    return _cache7999[fr]


EMP_C = (520, 1560)          # hacia el hueco entre la remera y la arena (borde de abajo de la remera y su sombra, cuadros 63–67)
Z_MAX = 1.12


def zoom_en(fr):
    """1,0 hasta la fila 4; sube a 1,12 durante la fila 4 (suave) y queda en 1,12 en las filas 5 y 6."""
    c_ = fr
    if c_ < C0["r4"]: return 1.0
    if c_ >= C0["r5"]: return Z_MAX
    u = (c_ - C0["r4"]) / (C0["r5"] - C0["r4"]); u = u * u * (3 - 2 * u)
    return 1.0 + (Z_MAX - 1.0) * u


def aplicar_zoom(a, z, cx, cy):
    if z == 1.0: return a
    M_ = np.float32([[z, 0, cx - z * cx], [0, z, cy - z * cy]])
    return cv2.warpAffine(a, M_, (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT)


ZOOMS = []


def fila_7999(c, k):
    z = zoom_en(c)
    ZOOMS.append((c, SEC[c], round(z, 4)))
    return aplicar_zoom(c7999(SEC[c]), z, *EMP_C)


# ---------- giro: la frase de pantalla se apoya sobre la del pecho ----------
def foto_srgb_neutra():
    """v02 (Roma): la foto es Display P3 → sRGB (ImageCms); después se neutraliza el blanco solo en el máster (ganancias por
    canal medidas sobre los blancos poco saturados, aplicadas con peso por blancura: la estrella celeste y la tinta no cambian).
    Medido: B−R de +20,0 a +2,0; la estrella queda en (131, 158, 187), como el celeste de 7857 (130, 155, 184)."""
    import io
    from PIL import ImageCms
    im = Image.open(FOTO)
    prof = ImageCms.ImageCmsProfile(io.BytesIO(im.info["icc_profile"]))
    a = np.asarray(ImageCms.profileToProfile(im, prof, ImageCms.createProfile("sRGB"), renderingIntent=0, outputMode="RGB"))
    x = a[:, 1316:2403].astype(np.float32)
    r = x.reshape(-1, 3); l = r.mean(1); mx = r.max(1); mn = r.min(1); ch = (mx - mn) / np.maximum(mx, 1)
    med = r[(l > 165) & (ch < 0.15)].mean(0); g = med.mean() / med
    lum = x.mean(2, keepdims=True) / 255; chh = (x.max(2, keepdims=True) - x.min(2, keepdims=True)) / np.maximum(x.max(2, keepdims=True), 1)
    w = np.clip((lum - 0.30) / 0.25, 0, 1) * np.clip((0.22 - chh) / 0.08, 0, 1)
    y = np.clip(x * (1 + (g - 1) * w) + 0.5, 0, 255).astype(np.uint8)
    return np.asarray(Image.fromarray(y).resize((W, H), Image.LANCZOS))


FV = foto_srgb_neutra()
# estampado del pecho en la foto vertical (medido a 1080): «so f★cking close.» de x 310 a 760, línea de base de (330, 1105) a
# (740, 1140): baja 4,9° hacia la derecha; centro de la tinta ≈ (535, 1093)
PECHO_C, PECHO_ANCHO, PECHO_ANG = (538.0, 1110.0), 470.0, -4.9   # v01b: 17 px más abajo y 20 px más ancha (control de superposición)
FRASE = "so f★cking close."
_fs = 150
_fr = Image.new("RGBA", (int(ancho_mixto(FRASE, "serif", _fs)) + 40, int(_fs * 1.5)), (0, 0, 0, 0))
_d = ImageDraw.Draw(_fr)
_x = 20
for t_, e in _partes(FRASE):          # la estrella va celeste, como en el estampado
    f_ = fuente("disp_xb", int(_fs * 0.62)) if e else fuente("serif", _fs)
    asc = fuente("serif", _fs).getmetrics()[0]; asc_s = fuente("disp_xb", int(_fs * 0.62)).getmetrics()[0]
    yy = 10 + (asc - asc_s - _fs * 0.12 if e else 0)
    _d.text((_x, yy), t_, font=f_, fill=(CEL if e else (255, 255, 255)) + (255,))
    _x += f_.getlength(t_)
FRASE_IMG = _fr.crop(_fr.getbbox())
F_INI_ANCHO = 800.0
F_INI_C = (540.0, 700.0)


def frase_capa(ancho, ang, oscuro, alfa):
    """la frase a un ancho dado, girada `ang` grados; oscuro 0→1 lleva el blanco a la tinta del estampado (20, 20, 22)."""
    e = ancho / FRASE_IMG.size[0]
    im = FRASE_IMG.resize((max(1, int(FRASE_IMG.size[0] * e)), max(1, int(FRASE_IMG.size[1] * e))), Image.LANCZOS)
    a = np.asarray(im).astype(np.float32)
    blanco = (a[..., 0] > 200) & (a[..., 2] > 200) & (np.abs(a[..., 0] - a[..., 2]) < 30)
    tinta = np.array([20, 20, 22], np.float32)
    a[..., :3] = np.where(blanco[..., None], a[..., :3] * (1 - oscuro) + tinta * oscuro, a[..., :3])
    a[..., 3] *= alfa
    im = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).rotate(ang, resample=Image.BICUBIC, expand=True)
    return im


def sombra_de(capa, alfa=0.55, radio=10):
    a = np.asarray(capa)[..., 3].astype(np.float32) / 255.0
    sm = cv2.GaussianBlur(a, (0, 0), radio) * alfa
    out = np.zeros(a.shape + (4,), np.uint8); out[..., 3] = (sm * 255).astype(np.uint8)
    return Image.alpha_composite(Image.fromarray(out), capa)


def pegar_centro(img, capa, cx, cy):
    pegar(img, capa, int(round(cx - capa.size[0] / 2)), int(round(cy - capa.size[1] / 2)), 1.0)


Z_FOTO = 1.06                            # empuje lento de la foto (≤ 1,08)
FOTO_C = (540.0, 1000.0)


def giro(c, k):
    n = C0["r8"] - C0["giro"]
    z = 1.0 + (Z_FOTO - 1.0) * (k / (n - 1))
    img = aplicar_zoom(FV, z, *FOTO_C).copy()
    # destino: el estampado después del empuje
    tx = FOTO_C[0] + (PECHO_C[0] - FOTO_C[0]) * z; ty = FOTO_C[1] + (PECHO_C[1] - FOTO_C[1]) * z
    u = min(1.0, k / 14.0); u = u * u * (3 - 2 * u)               # 0,47 s de viaje
    cx = F_INI_C[0] + (tx - F_INI_C[0]) * u; cy = F_INI_C[1] + (ty - F_INI_C[1]) * u
    ancho = F_INI_ANCHO + (PECHO_ANCHO * z - F_INI_ANCHO) * u
    ang = PECHO_ANG * u
    oscuro = float(np.clip((k - 6) / 8.0, 0, 1))
    alfa = 1.0 - float(np.clip((k - 12) / 6.0, 0, 1))             # se funde en el estampado real (cuadros 12–18)
    if alfa > 0:
        capa = frase_capa(ancho, ang, oscuro, alfa)
        if oscuro < 1: capa = sombra_de(capa, 0.55 * (1 - oscuro))
        pegar_centro(img, capa, cx, cy)
    return img


# ---------- textos ----------
T = []


def txt(a, b, capa, y=0, x=None, pop=1.0, entra=0, sale=True):
    d = dict(c0=cs(a) if isinstance(a, float) else a, c1=cs(b) if isinstance(b, float) else b, capa=capa, y=y, pop=pop,
             entra=entra, sale=sale)
    if x is not None: d["x"] = x
    T.append(d)


# contador: caja azul noche fija arriba; el número cambia con el cuadro real (68 − cuadro)
ROT = "CUADROS HASTA LA ARENA"
_ancho_caja = 0
CAJAS = {}
for v in range(1, 36):
    CAJAS[v] = caja([f"{v:03d}"], size=116, chico=ROT, size_chico=44, alfa=0.9)   # rótulo de 44 px: legible a 360 px
Y_CONT = 236
for cc in range(C0["giro"]):
    v = CONTACTO - SEC[cc]
    txt(cc, cc + 1, CAJAS[v], y=Y_CONT, pop=1.0, entra=0, sale=False)
Y1_CONT = Y_CONT + CAJAS[1].size[1]
txt(C0["r3"], C0["r4"], titular(["SE ABRE."], size=84), y=Y1_CONT + 30, pop=1.12, entra=3)
txt(C0["r4"], C0["r5"], titular(["CAE CON EL PECHO", "PARA ARRIBA."], size=76, clave=None), y=Y1_CONT + 30, pop=1.08, entra=3)
# «so f★cking close.» en el 001, como un rótulo de pantalla (placa oscura difusa: el fondo es arena clara)
G_FRASE = T0["r6"] + 0.6
_fi = sombra_de(frase_capa(F_INI_ANCHO, 0.0, 0.0, 1.0))
_lien = Image.new("RGBA", (W, _fi.size[1] + 60), (0, 0, 0, 0))
_lien.alpha_composite(_fi, ((W - _fi.size[0]) // 2, 30))
FRASE_PANT = fondo_suave(_lien, alfa=0.38, pad=26)
Y_FRASE = int(F_INI_C[1] - _lien.size[1] / 2)
txt(G_FRASE, C0["giro"], FRASE_PANT, y=Y_FRASE, x=0, entra=3, sale=False)
# fila 8
txt(C0["r8"], C0["r9a"], titular(["¿Y LA ESPALDA?"], size=72), y=128, pop=1.1, entra=3)

# cierre: ficha del logo + producto + link (sobre el degradé de arriba de 7894)
lg = Image.open(LOGO).convert("RGB")
LS = 150
lg = lg.resize((LS, LS), Image.LANCZOS)
ficha = Image.new("RGBA", (W, LS + 30), (0, 0, 0, 0))
m_ = Image.new("L", (LS, LS), 0); ImageDraw.Draw(m_).rounded_rectangle([0, 0, LS - 1, LS - 1], radius=int(LS * 0.12), fill=255)
sh = Image.new("RGBA", ficha.size, (0, 0, 0, 0))
ImageDraw.Draw(sh).rounded_rectangle([(W - LS) // 2, 12, (W + LS) // 2, 12 + LS], radius=int(LS * 0.12), fill=(0, 0, 0, 120))
ficha = Image.alpha_composite(ficha, sh.filter(ImageFilter.GaussianBlur(10)))
ficha.paste(lg, ((W - LS) // 2, 4), m_)
txt(C0["cta"], N, ficha, y=236, x=0, entra=4, sale=False)
sub = capa_texto(["Remera Founders Privée · blanca y negra"], "serif_i", 54, color=(240, 245, 252), sombra=0.85, radio_sombra=10)
txt(C0["cta"] + 5, N, sub, y=418, entra=4, sale=False)
lk = capa_texto(["LINK EN LA BIO · rocce.shop"], "disp_b", 46, color=(255, 255, 255), sombra=0.8, radio_sombra=8, track=2)
txt(C0["cta"] + 10, N, lk, y=506, x=0, entra=4, sale=False)


def grad_cta(a):                                  # oscurece el agua de arriba para los textos; se apaga antes de las remeras
    yy = np.arange(H, dtype=np.float32)[:, None, None]
    m = 1 - 0.58 * np.clip((680 - yy) / 200, 0, 1)
    return (a.astype(np.float32) * m).astype(np.uint8)


SEG = [
    dict(c0=0, c1=C0["giro"], fuente=fila_7999),
    dict(c0=C0["giro"], c1=C0["r8"], fuente=giro),
    seg(C0["r8"], C0["r9a"], clip_src("r8", V7857, 4.53, post=[neutro_remera, neutro_blancos]), "r8"),
    seg(C0["r9a"], C0["r9b"], clip_src("r9a", V7857, 5.73, post=[neutro_remera, neutro_blancos]), "r9a"),
    seg(C0["r9b"], C0["cta"], clip_src("r9b", V7793, 2.60, post=[neutro_oscuros]), "r9b"),   # v02: 2,60–3,20 (3,5 y 4,0 son fotos del C02)
    seg(C0["cta"], N, clip_src("cta", V7894, 0.0, post=[neutro_blancos, grad_cta]), "cta"),
]


# ---------- audio ----------
def mar(x, t0, t1, g):
    rng = np.random.default_rng(7)
    i0, i1 = int(t0 * SR), int(t1 * SR)
    n = rng.normal(0, 1, i1 - i0)
    n = np.convolve(n, np.ones(60) / 60, "same")                     # rumor grave
    tt = np.arange(i1 - i0) / SR
    ola = 0.55 + 0.45 * np.sin(2 * np.pi * tt / 3.1 - 1.2) ** 2     # vaivén lento
    x[i0:i1] += n * ola * g


def sonido(x, dur):
    mar(x, 0.0, G + 0.6, 0.05)
    # un tic por cada número del contador
    prev = None
    for cc in range(C0["giro"]):
        v = CONTACTO - SEC[cc]
        if v != prev:
            t_ = cc / FPS
            lento = cc >= C0["r3"]
            tic(x, t_, 0.10 if not lento else 0.16, 2600 if not lento else 2000)
            prev = v
    # pulso que sube en la fila 4
    t_, paso = T0["r4"], 0.5
    while t_ < T0["r5"] - 0.05:
        golpe(x, t_, 0.10 + 0.08 * (t_ - T0["r4"]) / 2.0, f0=46, caida=0.16); t_ += paso; paso = max(0.22, paso * 0.86)
    golpe(x, T0["r5"], 0.16, f0=44, caida=0.2)
    # 0,4 s de casi silencio y golpe seco con la frase
    i0, i1 = int((G_FRASE - 0.4) * SR), int((G_FRASE - 0.005) * SR); x[i0:i1] *= 0.06
    golpe(x, G_FRASE, 0.5, f0=40, caida=0.45); tic(x, G_FRASE, 0.12, 900)
    dron(x, G_FRASE, G, f=49, g=0.025)
    # giro: entra la música (100 BPM)
    barrido(x, G - 0.25, 0.25, 0.06, 500, 3500)
    golpe(x, G, 0.55, f0=42, caida=0.6); brillo(x, G + 0.02, 0.09, 1.6)
    acordes = [[220.0, 261.6, 329.6], [174.6, 220.0, 261.6], [130.8, 196.0, 261.6], [196.0, 246.9, 293.7]]
    t_ = G; i = 0
    while t_ < DUR - 1e-6:
        colchon(x, t_, min(DUR, t_ + 2 * BEAT), acordes[i % 4], 0.05, ataque=0.03, suelta=0.25); i += 1; t_ += 2 * BEAT
    for b in np.arange(G, DUR - 1e-6, BEAT):
        golpe(x, b, 0.32, f0=50, caida=0.22); tic(x, b + BEAT / 2, 0.06, 6000)
    barrido(x, T0["cta"] - 0.18, 0.18, 0.05, 2500, 500)
    golpe(x, T0["cta"], 0.35, f0=46, caida=0.5); brillo(x, T0["cta"] + 0.05, 0.06, 1.2)
    i0 = int((DUR - 0.45) * SR); x[i0:] *= np.linspace(1, 0, len(x) - i0)               # fundido final ≤ 0,5 s


MAR_REAL = [(T0["cta"], audio_clip(V7894, 0.0, DUR - T0["cta"], gan=1.4, fade=0.2))]

print("duración", round(DUR, 3), {k: round(v, 3) for k, v in T0.items()})
render(salida, N, SEG, T, sonido, [], techo=0.86, extra_audio=MAR_REAL)
json.dump(dict(secuencia_7999=SEC, zoom=ZOOMS, T0=T0), open(salida + ".b1.json", "w"))
