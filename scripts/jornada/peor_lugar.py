# Video de marca B2 «El peor lugar» para @rocce.ar (29/11/2026). Guion de Fede B2 (piezas/JORNADA_2026-11-29/04_fede_guiones.md)
# con los cambios de Roma (05_roma_revision_guiones.md, B2). Sin voz.
# Apuesta: «LOS 5 PEORES LUGARES PARA TU REMERA», ranking que se llena del 5 al 2 con la remera real en cada lugar; el 1 está
# tapado en oscuro desde el cuadro 0 → GIRO: negro con la raya de luz de una puerta: «1 · EL PLACARD.» → la puerta se abre:
# «SACALA.» → prueba de ropa (blanca frente al mar, negra de espaldas) → CTA «LA TUYA, AFUERA.» / «¿A DÓNDE LA SACÁS PRIMERO?».
# Cambios de Pedro sobre el guion (para Roma):
#  - fila 4: «2 · EL SOL» en lugar de «2 · LA PILETA». En 5353 0,0–1,5 el agua de la pileta es una franja oscura arriba a la
#    izquierda que no se lee a 360 px (punto 2 de Roma); lo que sí se ve en todo el tramo es el sol fuerte con sombras duras;
#  - 5353 0,00–1,47 y congelado en 1,47: los dedos del pie entran por abajo desde ≈1,67 (hoja s5353_fin);
#  - fila 5 de 0,8 a 0,6 s y fila 7 de 0,9 a 0,6 s, para que los cortes desde el giro caigan en la grilla de 0,6 s (100 BPM);
#  - fila 7: 7857 0,30–0,90. ROCCÉ entra entero desde ≈0,80 (punto 3 de Roma) y Marca A v04 usa 7857 desde 0,90: no se pisan;
#  - fila 8: 7859 3,6–5,4 en ventana (la toma es horizontal: un recorte 9:16 corta las mangas y la cursiva) y 7793 4,1–4,7.
# Color: blancos neutros con la cursiva celeste protegida; 4531, 5353 y 4625 son HLG → SDR (TM de marca_comun).
# Uso: python3 scripts/jornada/peor_lugar.py SALIDA.mp4
import sys, os, json, math
sys.path.insert(0, os.path.dirname(__file__))
from marca_comun import *
from marca_comun import TM
import cv2

OR = os.path.join(RAIZ, "ORIGINALES")
M26 = "/mnt/project-files/material_gianluca/2026-11-26"
V7895 = os.path.join(OR, "IMG_7895.mov")
V4531 = os.path.join(OR, "IMG_4531.mov")
V8002 = os.path.join(OR, "IMG_8002.mov")
V5353 = os.path.join(M26, "IMG_5353.mov")
V7857 = os.path.join(OR, "IMG_7857.mov")
V7859 = os.path.join(OR, "IMG_7859.mov")
V7793 = os.path.join(OR, "IMG_7793.mov")
V4625 = os.path.join(OR, "IMG_4625.mov")
LOGO = os.path.join(RAIZ, "LOGO/rocce_logo.png")
salida = sys.argv[1]

BEAT = 0.6
FILAS = [("r1", 45), ("r2", 45), ("r3", 45), ("r4", 45), ("r5", 18), ("giro", 36), ("r7", 18), ("r8a", 54), ("r8b", 18),
         ("cta", 90)]
C0, c = {}, 0
for k, n in FILAS:
    C0[k] = c; c += n
N = c
DUR = N / FPS
T0 = {k: v / FPS for k, v in C0.items()}
for k in ("r8a", "r8b", "cta"):                  # desde «SACALA.» los cortes caen en la grilla de la música
    b = (T0[k] - T0["r7"]) / BEAT
    assert abs(b - round(b)) < 1e-6, (k, b)
assert abs((DUR - T0["r7"]) / BEAT - round((DUR - T0["r7"]) / BEAT)) < 1e-6


# ---------- color ----------
def nb_prot(a):
    """blancos neutros (neutro_blancos) sin tocar la cursiva celeste ni el cielo azul: máscara suave por B−R."""
    ai = a.astype(np.int16)
    cur = ((ai[..., 2] - ai[..., 0] > 22) & (ai[..., 2] > 130)).astype(np.float32)
    w = cv2.GaussianBlur(cv2.dilate(cur, np.ones((7, 7), np.uint8)), (0, 0), 2.5)[..., None]
    y = neutro_blancos(a).astype(np.float32)
    return np.clip(y * (1 - w) + a.astype(np.float32) * w + 0.5, 0, 255).astype(np.uint8)


def aplicar_zoom(a, z, cx, cy):
    if z == 1.0: return a
    M_ = np.float32([[z, 0, cx - z * cx], [0, z, cy - z * cy]])
    return cv2.warpAffine(a, M_, (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT)


# ---------- filas 4 y 5: 5353 y el congelado ----------
CONG = {}


_f4 = clip_src("r4", V5353, 0.0, post=[nb_prot], vf=TM)


def fila4(c, k):
    a = _f4(c, k)
    CONG["a"] = a
    return a


Z5 = 1.07
C5 = (540.0, 900.0)                               # empuje alrededor de la remera blanca (ROCCÉ en y ≈ 620)


def fila5(c, k):
    u = k / (C0["giro"] - C0["r5"] - 1); u = u * u * (3 - 2 * u)
    return aplicar_zoom(CONG["a"], 1.0 + (Z5 - 1.0) * u, *C5)


# ---------- giro: adentro del placard ----------
X_RAYA = 985                                      # rendija a la derecha: el texto «1 · EL PLACARD.» ocupa x 157–918 con su sombra


def giro(c, k):
    n = C0["r7"] - C0["giro"]
    img = np.zeros((H, W, 3), np.float32)
    xx = np.arange(W, dtype=np.float32)[None, :]
    yy = np.arange(H, dtype=np.float32)[:, None]
    if k < 2:                                         # 2 cuadros de negro puro: la puerta se cierra
        return img.astype(np.uint8)
    # raya de luz cálida por la rendija; se abre en los últimos 6 cuadros y termina en destello
    abre = float(np.clip((k - (n - 6)) / 5.0, 0, 1)); abre = abre * abre
    ancho = 3.0 + abre * 700.0
    titila = 1.0 + 0.06 * math.sin(k * 1.7) + 0.04 * math.sin(k * 3.1)
    perfil_y = np.clip(1.0 - ((yy - 900) / 1150) ** 2, 0, 1) ** 0.6     # más luz en el medio de la puerta
    nucleo = np.exp(-((xx - X_RAYA) / ancho) ** 2)
    halo = np.exp(-((xx - X_RAYA) / (ancho * 6 + 40)) ** 2) * 0.22
    luz = (nucleo + halo) * perfil_y * titila
    piso = np.exp(-((yy - 1750) / 120) ** 2) * np.exp(-((xx - X_RAYA) / 260) ** 2) * 0.10   # reflejo en el piso
    m = np.clip(luz + piso, 0, 1.4)
    col = np.array([255, 222, 178], np.float32)
    img = m[..., None] * col
    if abre > 0:
        img = img * (1 - abre) + 255.0 * abre * np.clip(m[..., None] * 1.6 + abre * 0.7, 0, 1)
    return np.clip(img, 0, 255).astype(np.uint8)


# ---------- fila 8a: 7859 horizontal en ventana ----------
class Ventana7859:
    """ventana 1080×1080 (fuente x 780–2940, la remera entra entera de 3,6 a 5,4) sobre la misma toma: el mar de la izquierda
    (x 0–700 de la fuente, sin persona) ampliado, desenfocado y oscurecido."""

    def __init__(self, t0):
        self.L = Lector(V7859, t0, 1920, 1080, uno_a_uno=False)

    def cuadro(self):
        f = self.L.cuadro()
        win = f[:, 390:1470]
        izq = Image.fromarray(np.ascontiguousarray(f[:, 0:350]))
        fondo = fill_cover(izq, W // 8, H // 8).filter(ImageFilter.GaussianBlur(3)).resize((W, H), Image.BILINEAR)
        a = (np.asarray(fondo).astype(np.float32) * 0.55).astype(np.uint8).copy()
        y0 = (H - 1080) // 2
        a[y0:y0 + 1080] = win
        # borde suave de 24 px entre la ventana y el fondo
        for i in range(24):
            t = (i + 1) / 25.0
            a[y0 + i] = (a[y0 + i].astype(np.float32) * t + np.asarray(fondo)[y0 + i].astype(np.float32) * 0.55 * (1 - t)).astype(np.uint8)
            j = y0 + 1079 - i
            a[j] = (a[j].astype(np.float32) * t + np.asarray(fondo)[j].astype(np.float32) * 0.55 * (1 - t)).astype(np.uint8)
        return a

    def cerrar(self):
        self.L.cerrar()


def fila8a(c, k):
    if k == 0 or "r8a" not in estado:
        if "r8a" in estado: estado["r8a"].cerrar()
        estado["r8a"] = Ventana7859(3.6)
    a = estado["r8a"].cuadro()
    return nb_prot(neutro_remera(a))


def grad_cta(a):                                  # oscurece la espuma de arriba para los textos; se apaga antes de la remera
    yy = np.arange(H, dtype=np.float32)[:, None, None]
    m = 1 - 0.62 * np.clip((760 - yy) / 260, 0, 1)
    return (a.astype(np.float32) * m).astype(np.uint8)


SEG = [
    seg(C0["r1"], C0["r2"], clip_src("r1", V7895, 0.0, post=[nb_prot]), "r1"),
    seg(C0["r2"], C0["r3"], clip_src("r2", V4531, 4.0, post=[nb_prot], vf=TM), "r2"),
    seg(C0["r3"], C0["r4"], clip_src("r3", V8002, 0.0, post=[nb_prot]), "r3"),
    seg(C0["r4"], C0["r5"], fila4, "r4"),
    dict(c0=C0["r5"], c1=C0["giro"], fuente=fila5),
    dict(c0=C0["giro"], c1=C0["r7"], fuente=giro),
    seg(C0["r7"], C0["r8a"], clip_src("r7", V7857, 0.30, post=[neutro_remera, nb_prot]), "r7"),
    seg(C0["r8a"], C0["r8b"], fila8a, "r8a"),
    seg(C0["r8b"], C0["cta"], clip_src("r8b", V7793, 4.10, post=[neutro_oscuros]), "r8b"),
    seg(C0["cta"], N, clip_src("cta", V4625, 0.50, post=[nb_prot, grad_cta], vf=TM), "cta"),
]

# ---------- textos ----------
T = []


def txt(a, b, capa, y=0, x=None, pop=1.0, entra=0, sale=True):
    d = dict(c0=a, c1=b, capa=capa, y=y, pop=pop, entra=entra, sale=sale)
    if x is not None: d["x"] = x
    T.append(d)


# título fijo desde el cuadro 0 (la apuesta)
TIT = titular(["LOS 5 PEORES LUGARES", "PARA TU REMERA"], size=66)
Y_TIT = 150
# ranking: el 1 arriba, tapado en oscuro desde el cuadro 0; se llena del 5 al 2
LUGARES = {5: "LAS OLAS", 4: "EL VIENTO", 3: "EL MÉDANO", 2: "EL SOL"}
ACTIVO = {"r1": 5, "r2": 4, "r3": 3, "r4": 2, "r5": 1}
Y_LISTA = Y_TIT + TIT.size[1] + 6
LH = 70
X_NUM, X_TXT = 150, 232
FN = fuente("disp_xb", 56)
BARRA = (X_TXT, 360)                              # x y largo de la barra que tapa el 1


def lista(activo, k, temblor=0.0):
    img = Image.new("RGBA", (W, LH * 5 + 40), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    rng = np.random.default_rng(1000 + k)
    for i, n in enumerate((1, 2, 3, 4, 5)):
        y = 20 + i * LH
        dx = dy = 0
        if n == 1 and temblor > 0:
            dx, dy = rng.uniform(-1, 1, 2) * temblor
        hecho = n > activo
        if n == activo:
            cn, ct = CEL + (255,), (255, 255, 255, 255)
        elif hecho:
            cn, ct = (255, 255, 255, 150), (255, 255, 255, 150)
        else:
            cn, ct = (255, 255, 255, 150), None
        if n == 1:
            cn = CEL + (255,) if activo == 1 else (255, 255, 255, 235)
        d.text((X_NUM + dx, y + dy), f"{n}", font=FN, fill=cn)
        d.text((X_NUM + 44 + dx, y + dy), "·", font=FN, fill=cn)
        if n == 1:
            x0, y0 = BARRA[0] + dx, y + 8 + dy
            d.rounded_rectangle([x0, y0, x0 + BARRA[1], y0 + 52], radius=10, fill=(6, 8, 12, 245),
                                outline=(255, 255, 255, 70), width=2)
        elif hecho or n == activo:
            d.text((X_TXT, y), LUGARES[n], font=FN, fill=ct)
        else:
            d.line([(X_TXT, y + 46), (X_TXT + 220, y + 46)], fill=(255, 255, 255, 90), width=4)
    return img


PANEL_H = Y_LISTA + LH * 5 + 100 - Y_TIT
# v01b: en 5353 (filas 4 y 5) la remera negra y después la blanca quedan en la mitad de arriba. Desde la fila 4 el título
# (ya leído) se apaga y el ranking sube hasta el lugar del título, para no tapar la prenda. v01c: la subida termina
# en el último cuadro de r3, así el primer cuadro de r4 ya muestra la remera negra entera debajo de la placa.
SUBE = 8
_a = np.asarray(TIT)[..., 3]; _xs = np.nonzero(_a.max(0) > 30)[0]
PX0, PX1 = int(_xs.min()) - 30, int(_xs.max()) + 30         # la placa tiene siempre el ancho del título
_al = np.asarray(lista(5, 0))[..., 3]; _ys = np.nonzero(_al.max(1) > 30)[0]
LISTA_Y1 = int(_ys.max())                                       # último renglón del ranking, dentro de su capa
PLACA_INFO = {}
for cc in range(C0["giro"]):
    fila = [k for k, _ in FILAS if C0[k] <= cc][-1]
    act = ACTIVO[fila]
    k = cc - C0[fila]
    tem = 0.0
    if fila == "r5":
        tem = 2.0 + 7.0 * (k / 17.0) ** 1.5
    u = float(np.clip((cc - (C0["r4"] - SUBE)) / SUBE, 0, 1)); u = u * u * (3 - 2 * u)   # v01c: sube en los últimos 8 cuadros de r3
    dy = int(round((Y_LISTA - Y_TIT) * (1 - u)))
    pan = Image.new("RGBA", (W, PANEL_H), (0, 0, 0, 0))
    y1 = dy + LISTA_Y1 + 30
    pl = Image.new("RGBA", (W, PANEL_H), (0, 0, 0, 0))
    ImageDraw.Draw(pl).rounded_rectangle([PX0, 0, PX1, y1], radius=28, fill=(0, 0, 0, int(255 * 0.40)))
    pan.alpha_composite(pl.filter(ImageFilter.GaussianBlur(10)))
    if u < 1:
        t_ = np.asarray(TIT).copy(); t_[..., 3] = (t_[..., 3].astype(np.float32) * (1 - u)).astype(np.uint8)
        pan.alpha_composite(Image.fromarray(t_), (0, 30))
    pan.alpha_composite(lista(act, cc, tem), (0, dy + 30))
    PLACA_INFO[cc] = Y_TIT - 30 + y1
    # placa oscura difusa detrás del ranking (espuma, cielo y remera blanca de fondo)
    txt(cc, cc + 1, pan, y=Y_TIT - 30, x=0, entra=0, sale=False)

# giro
G = C0["giro"]
GIRO_TXT = titular(["1 · EL PLACARD."], size=104, clave=None)
txt(G + 5, C0["r7"] - 4, GIRO_TXT, y=840, pop=1.12, entra=3)
# reenganche
SAC = fondo_suave(titular(["SACALA."], size=132), alfa=0.36, pad=28)
txt(C0["r7"], C0["r8a"] - 1, SAC, y=250, pop=1.15, entra=2)

# CTA: ficha del logo + «LA TUYA, AFUERA.» + pregunta para comentar
lg = Image.open(LOGO).convert("RGB")
LS = 150
lg = lg.resize((LS, LS), Image.LANCZOS)
ficha = Image.new("RGBA", (W, LS + 30), (0, 0, 0, 0))
m_ = Image.new("L", (LS, LS), 0); ImageDraw.Draw(m_).rounded_rectangle([0, 0, LS - 1, LS - 1], radius=int(LS * 0.12), fill=255)
sh = Image.new("RGBA", ficha.size, (0, 0, 0, 0))
ImageDraw.Draw(sh).rounded_rectangle([(W - LS) // 2, 12, (W + LS) // 2, 12 + LS], radius=int(LS * 0.12), fill=(0, 0, 0, 120))
ficha = Image.alpha_composite(ficha, sh.filter(ImageFilter.GaussianBlur(10)))
ficha.paste(lg, ((W - LS) // 2, 4), m_)
txt(C0["cta"], N, ficha, y=200, x=0, entra=4, sale=False)
L1 = titular(["LA TUYA, AFUERA."], size=92)
txt(C0["cta"] + 4, N, L1, y=380, pop=1.1, entra=3, sale=False)
L2 = titular(["¿A DÓNDE LA SACÁS PRIMERO?", "COMENTALO."], size=56, clave=1)
txt(C0["cta"] + 16, N, L2, y=500, pop=1.06, entra=4, sale=False)


# ---------- audio ----------
def filtrar(n, f1, f2):
    F = np.fft.rfft(n); fr = np.fft.rfftfreq(len(n), 1 / SR)
    F[(fr < f1) | (fr > f2)] = 0
    return np.fft.irfft(F, len(n))


def viento(x, t0, t1, g):
    i0, i1 = int(t0 * SR), int(t1 * SR)
    rng = np.random.default_rng(11)
    n = filtrar(rng.normal(0, 1, i1 - i0), 150, 1400)
    tt = np.arange(i1 - i0) / SR
    rafaga = 0.35 + 0.65 * np.clip(np.sin(2 * np.pi * tt / 1.3 + 0.4), 0, 1) ** 1.5
    env = np.minimum(1, np.minimum(tt / 0.08, (tt[-1] - tt) / 0.12))
    x[i0:i1] += n / (np.abs(n).max() + 1e-9) * rafaga * env * g


def arena(x, t0, dur, g):
    i0, i1 = int(t0 * SR), int((t0 + dur) * SR)
    rng = np.random.default_rng(13)
    n = filtrar(rng.normal(0, 1, i1 - i0), 2500, 9000)
    tt = np.arange(i1 - i0) / SR
    env = np.exp(-tt / (dur * 0.45)) * np.minimum(1, tt / 0.03)
    x[i0:i1] += n / (np.abs(n).max() + 1e-9) * env * g


def ahogar(x, t0, t1, fc=500):
    i0, i1 = int(t0 * SR), int(t1 * SR)
    x[i0:i1] = filtrar(x[i0:i1], 20, fc)


def sonido(x, dur):
    # pulso que empuja el ranking (fila 1 a 4) y un tic + golpe suave cada vez que entra un lugar
    for b in np.arange(0.0, T0["r5"] - 1e-6, 0.5):
        golpe(x, b, 0.10, f0=48, caida=0.18)
    for k in ("r2", "r3", "r4"):
        tic(x, T0[k], 0.16, 2400); golpe(x, T0[k], 0.22, f0=52, caida=0.25)
    viento(x, T0["r2"], T0["r3"], 0.16)
    arena(x, T0["r3"], 0.6, 0.10); barrido(x, T0["r3"] - 0.12, 0.3, 0.05, 600, 5000)
    brillo(x, T0["r4"] + 0.05, 0.05, 1.4)
    # v01d: colchón de tensión que sube del ranking al giro. En v01c el tramo 2,0–6,4 s medía −27/−28 dB, 13 dB debajo
    # de la ola de apertura: casi silencio durante 4,4 s. Un solo dron con rampa (+8 dB de r2 a r5), viento y arena más arriba.
    y = np.zeros_like(x); dron(y, T0["r2"], T0["giro"], f=110, g=1.0)   # 110 Hz: los armónicos 3–7 se oyen en el teléfono
    i0, i1 = int(T0["r2"] * SR), int(T0["giro"] * SR)
    x[i0:i1] += y[i0:i1] * np.geomspace(0.07, 0.18, i1 - i0)
    # fila 5: tics que se aceleran y subida
    t_, paso = T0["r5"], 0.12
    while t_ < T0["giro"] - 0.02:
        tic(x, t_, 0.14, 2100); t_ += paso; paso = max(0.03, paso * 0.78)
    barrido(x, T0["r5"], T0["giro"] - T0["r5"], 0.11, 400, 6000)
    # giro: corte a casi silencio, golpe ahogado (la puerta del placard) y clic; zumbido grave adentro
    gi = T0["giro"]
    i0 = int(gi * SR); x[i0:int(T0["r7"] * SR)] *= 0.04
    golpe(x, gi, 0.6, f0=40, caida=0.5); tic(x, gi + 0.03, 0.10, 900)
    ahogar(x, gi, gi + 0.8, 420)
    dron(x, gi + 0.1, T0["r7"], f=46, g=0.03)
    golpe(x, gi + 5 / FPS, 0.28, f0=46, caida=0.3)                     # entra «1 · EL PLACARD.»
    barrido(x, T0["r7"] - 0.2, 0.2, 0.06, 300, 3000)                  # se abre la puerta
    # «SACALA.»: golpe, destello y música de 100 BPM hasta el final
    golpe(x, T0["r7"], 0.6, f0=42, caida=0.55); brillo(x, T0["r7"] + 0.02, 0.09, 1.6)
    acordes = [[220.0, 261.6, 329.6], [174.6, 220.0, 261.6], [130.8, 196.0, 261.6], [196.0, 246.9, 293.7]]
    t_ = T0["r7"]; i = 0
    while t_ < DUR - 1e-6:
        colchon(x, t_, min(DUR, t_ + 2 * BEAT), acordes[i % 4], 0.05, ataque=0.03, suelta=0.25); i += 1; t_ += 2 * BEAT
    for b in np.arange(T0["r7"], DUR - 1e-6, BEAT):
        golpe(x, b, 0.32, f0=50, caida=0.22); tic(x, b + BEAT / 2, 0.06, 6000)
    barrido(x, T0["cta"] - 0.18, 0.18, 0.05, 2500, 500)
    golpe(x, T0["cta"], 0.35, f0=46, caida=0.5); brillo(x, T0["cta"] + 0.05, 0.06, 1.2)
    i0 = int((DUR - 0.45) * SR); x[i0:] *= np.linspace(1, 0, len(x) - i0)               # fundido final ≤ 0,5 s


REAL = [
    (0.0, audio_clip(V7895, 0.0, T0["r2"] + 0.1, gan=0.9, fade=0.08)),          # la ola real
    (T0["r7"], audio_clip(V7859, 3.0, T0["cta"] - T0["r7"], gan=0.45, fade=0.15)),   # mar de fondo bajo la música
    (T0["cta"], audio_clip(V4625, 0.5, DUR - T0["cta"], gan=1.6, fade=0.2)),
]

print("duración", round(DUR, 3), {k: round(v, 3) for k, v in T0.items()})
if os.environ.get("PREVIEW"):                      # hoja rápida: primer cuadro de cada fila (+ 10) con sus textos
    hoja = []
    for sg in SEG:
        for off in (0, 10):
            cc = sg["c0"] + off
            if cc >= sg["c1"]: continue
            if sg["fuente"] is fila5: CONG["a"] = _f4(C0["r4"], 0)
            img = np.ascontiguousarray(sg["fuente"](cc, off), np.uint8).copy()
            for t in T:
                if t["c0"] <= cc < t["c1"]:
                    if t.get("x") is not None: pegar(img, t["capa"], t["x"], t["y"], 1.0)
                    else: pegar_esc(img, t["capa"], t["y"], 1.0, 1.0)
            if "cerrar" in sg: sg["cerrar"]()
            im = Image.fromarray(img).resize((360, 640), Image.LANCZOS)
            ImageDraw.Draw(im).text((6, 6), str(cc), fill=(255, 255, 0))
            hoja.append(im)
    out = Image.new("RGB", (360 * 10, 640 * ((len(hoja) + 9) // 10)))
    for i, im in enumerate(hoja): out.paste(im, ((i % 10) * 360, (i // 10) * 640))
    out.save(os.environ["PREVIEW"], quality=85)
    sys.exit(0)
render(salida, N, SEG, T, sonido, [], techo=0.82, extra_audio=REAL)   # v01d: 0,86 daba −0,8 dBTP después del AAC
json.dump(dict(T0=T0, C0=C0, borde_inferior_placa=PLACA_INFO), open(salida + ".b2.json", "w"))
