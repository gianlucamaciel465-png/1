# Reels de marca para @rocce.ar, jornada 07/12/2026. Guiones de Fede (piezas/JORNADA_2026-12-07/02_fede_guiones.md) con los
# cambios de Roma (03). Voz oficial dirigida, modo natural (TRABAJO/j07/voz_m, scripts/jornada/voz_j07_m.tsv).
#   PIEZA=M1 «¿Qué es esto?»: juego (macro del bordado + 3 opciones + cuenta) → pista → giro «C · NINGUNA» (es una remera,
#     letras bordadas en tela de jean: ficha vigente de rocce.shop, 07/12) → fit check de 5 planos → rótulo «¿ACERTASTE? COMENTÁ A, B O C.».
#     v03: la explicación del giro va abajo, en lugar de las pastillas (en v02 tapaba ROCCÉ).
#   PIEZA=M2 «Opinión impopular»: el logo grande va en la espalda → ¿por qué? → adelante algo chico (IMG_3375: ROCCÉ y
#     «so f★cking close.» chicos, sin el «1») → atrás el nombre → blanca a negra → fit check de 4 planos de 0,6 s con la
#     prenda puesta (7793 y 7859, que no están en M1 ni en el carrusel) → rótulo «¿ESTÁS DE ACUERDO? COMENTÁ SÍ O NO.».
# Tomas propias: /mnt/project-files/material_gianluca/2026-11-26 (HLG → SDR con TM) y ORIGINALES (4K verticales; 7859 es
# horizontal: en M2 va con toma_ancha, ventana de 1600×2160 escalada a 1080 de ancho y relleno arriba/abajo).
# Sin música de terceros: diseño sintetizado.
# Uso: PIEZA=M1 python3 scripts/jornada/marca_j07.py SALIDA.mp4
import sys, os
sys.path.insert(0, os.path.dirname(__file__))
from historia import *
from marca_comun import TM, neutro_blancos

PIEZA = os.environ.get("PIEZA", "M1")
OR = os.path.join(RAIZ, "ORIGINALES")
M26 = "/mnt/project-files/material_gianluca/2026-11-26"
VOZ = os.path.join(RAIZ, "TRABAJO/j07/voz_m")
LOGO = os.path.join(RAIZ, "LOGO/rocce_logo.png")
HLG = {"5325", "5326", "5327", "5333", "5359", "5361", "3375", "4530", "4625", "4627", "4631"}
salida = sys.argv[1]


def V(n):
    p = os.path.join(OR, f"IMG_{n}.mov")
    return p if os.path.exists(p) else os.path.join(M26, f"IMG_{n}.mov")


def balance_blanco(a):
    """IMG_3375 (interior, luz cálida): la remera blanca sale durazno. Ganancia por canal medida sobre la tela (claros de poco
    croma) para llevarla a neutro; tope ±25 %."""
    x = a.astype(np.float32)
    lum = 0.2126 * x[..., 0] + 0.7152 * x[..., 1] + 0.0722 * x[..., 2]
    ch = (x.max(2) - x.min(2)) / np.maximum(x.max(2), 1)
    m = (lum > 150) & (ch < 0.35)
    if m.sum() < 5000: return a
    med = x[m].mean(0); g = np.clip(med.mean() / med, 0.8, 1.25)
    return np.clip(x * g, 0, 255).astype(np.uint8)


def toma(nombre, n, t0, zoom=1.0, cx=0.5, cy=0.5, lento=1.0, blancos=True):
    def f(c, k):
        if k == 0 or nombre not in estado:
            if nombre in estado: estado[nombre].cerrar()
            pre = TM if n in HLG else ""
            crop = None
            if n == "7859":                                   # horizontal 3840×2160: ventana vertical sin ampliar
                crop = f"1215:2160:{int(cx * 3840 - 607)}:0"
            elif zoom != 1.0:
                pre = (pre + "," if pre else "") + f"scale={W}:{H}"
                cw, ch = int(W / zoom) // 2 * 2, int(H / zoom) // 2 * 2
                x = int(max(0, min(W - cw, cx * W - cw / 2))); y = int(max(0, min(H - ch, cy * H - ch / 2)))
                crop = f"{cw}:{ch}:{x}:{y}"
            if lento != 1.0:
                pre = (pre + "," if pre else "") + f"setpts={lento}*PTS,framerate=fps=30"
            estado[nombre] = Lector(V(n), t0, W, H, crop=crop, uno_a_uno=False, vf_pre=pre)
        a = estado[nombre].cuadro().copy()
        if n == "3375": a = balance_blanco(a)
        return neutro_blancos(a) if blancos else a
    return f


def toma_ancha(nombre, n, t0, cx, zona, ancho=1600, arriba=None):
    """Toma horizontal 4K (7859): ventana más ancha que 9:16 para que entre la remera entera, escalada a 1080 de ancho.
    Arriba: la misma toma ampliada y desenfocada desde una zona sin persona (zona = recorte ffmpeg, p. ej. "1140:2160:2700:0").
    Abajo: espejo desenfocado y oscurecido de las últimas filas de la imagen (la zona sin persona daba una franja oscura que
    no seguía a la remera). Roma lo aceptó solo para M2 v04 (doc 08): no es precedente; CLAUDE.md pide zona sin persona.
    arriba=0: imagen pegada arriba y relleno solo abajo (cuando la cabeza ya toca el borde de la toma)."""
    h2 = int(round(2160 * W / ancho)) // 2 * 2
    y0 = (H - h2) // 2 if arriba is None else arriba         # arriba=0: la cabeza ya toca el borde de la toma (7859 desde 6,4 s)
    rampa = np.ones((h2, 1, 1), np.float32)
    r = np.linspace(0, 1, 28, dtype=np.float32)[:, None, None]
    if y0 > 0: rampa[:28] = r
    rampa[-28:] = r[::-1]

    def f(c, k):
        if k == 0 or nombre not in estado:
            for s_ in (nombre, nombre + "_f"):
                if s_ in estado: estado[s_].cerrar()
            x = int(max(0, min(3840 - ancho, cx * 3840 - ancho / 2)))
            estado[nombre] = Lector(V(n), t0, W, h2, crop=f"{ancho}:2160:{x}:0", uno_a_uno=False)
            estado[nombre + "_f"] = Lector(V(n), t0, 108, 192, crop=zona, uno_a_uno=False)
        a = estado[nombre].cuadro().astype(np.float32)
        b = Image.fromarray(estado[nombre + "_f"].cuadro()).filter(ImageFilter.GaussianBlur(3))
        fondo = np.asarray(b.resize((W, H), Image.BICUBIC), np.float32) * 0.82
        # abajo, la zona sin persona da una franja oscura que no sigue a la remera: espejo desenfocado de las últimas filas
        abajo = np.concatenate([a[h2 - 28:], a[h2 - (H - y0 - h2):][::-1]], 0)
        hb = abajo.shape[0]
        ab = Image.fromarray(np.clip(abajo, 0, 255).astype(np.uint8)).resize((W // 8, max(4, hb // 8)), Image.BILINEAR)
        ab = np.asarray(ab.filter(ImageFilter.GaussianBlur(max(2.5, hb / 80))).resize((W, hb), Image.BICUBIC), np.float32)
        osc = np.linspace(0.92, 0.62 if hb < 300 else 0.48, hb, dtype=np.float32)[:, None, None]   # franja alta: más blanda y oscura
        fondo[y0 + h2 - 28:] = ab * osc
        out = fondo.copy()
        out[y0:y0 + h2] = a * rampa + fondo[y0:y0 + h2] * (1 - rampa)
        return neutro_blancos(np.clip(out, 0, 255).astype(np.uint8))
    return f


T = []


def txt(a, b, capa, y=0, x=None, pop=1.0, entra=0, sale=True):
    d = dict(c0=cs(a), c1=cs(b), capa=capa, y=y, pop=pop, entra=entra, sale=sale)
    if x is not None: d["x"] = x
    T.append(d)


def chico(s, color=CEL, size=42):
    while fuente("disp_b", size).getlength(s) > 760: size -= 1
    return fondo_suave(capa_texto([s], "disp_b", size, color=color, sombra=0.85, radio_sombra=10), alfa=0.30, pad=14)


def grande(lineas, clave, size=96):
    return fondo_suave(titular(lineas, size=size, clave=clave, ancho=780), alfa=0.34, pad=22)


def pastilla(texto, size=58, activa=False, apagada=False):
    f = fuente("disp_xb", size)
    tw = f.getlength(texto)
    bw, bh = int(tw + 80), int(size * 1.8)
    img = Image.new("RGBA", (W, bh + 24), (0, 0, 0, 0))
    x0 = (W - bw) // 2
    sh = Image.new("RGBA", img.size, (0, 0, 0, 0))
    ImageDraw.Draw(sh).rounded_rectangle([x0, 14, x0 + bw, 14 + bh], radius=bh // 2, fill=(0, 0, 0, 120))
    img = Image.alpha_composite(img, sh.filter(ImageFilter.GaussianBlur(8)))
    d = ImageDraw.Draw(img)
    fondo = CEL if activa else NOCHE
    tinta = NOCHE if activa else (255, 255, 255)
    al = 110 if apagada else 236
    d.rounded_rectangle([x0, 10, x0 + bw, 10 + bh], radius=bh // 2, fill=fondo + (al,), outline=(255, 255, 255, 70), width=2)
    asc, desc = f.getmetrics()
    d.text(((W - tw) / 2, 10 + (bh - (asc + desc)) / 2 + 2), texto, font=f, fill=tinta + ((120 if apagada else 255),))
    return img


def ficha_logo(LS=150):
    lg = Image.open(LOGO).convert("RGB").resize((LS, LS), Image.LANCZOS)
    img = Image.new("RGBA", (W, LS + 30), (0, 0, 0, 0))
    m_ = Image.new("L", (LS, LS), 0); ImageDraw.Draw(m_).rounded_rectangle([0, 0, LS - 1, LS - 1], radius=int(LS * 0.12), fill=255)
    img.paste(lg, ((W - LS) // 2, 4), m_)
    return img


def rotulo(c0, fin, pregunta, accion):
    """fondo azul noche, ficha del logo, pregunta y acción; «DROP FOUNDERS PRIVÉE» en mayúsculas chicas espaciadas."""
    txt(c0, fin, ficha_logo(), y=560, x=0, entra=4, sale=False)
    txt(c0 + 0.15, fin, titular([pregunta], size=96, clave=0, ancho=800), y=780, pop=1.08, entra=3, sale=False)
    txt(c0 + 0.45, fin, capa_texto([accion], "disp_b", 56, sombra=0.6, radio_sombra=10), y=920, pop=1.04, entra=4, sale=False)
    s = "DROP FOUNDERS PRIVÉE"
    fr = fuente("inter_sb", 34); tw = fr.getlength(s) + 10 * (len(s) - 1)
    img = Image.new("RGBA", (W, 60), (0, 0, 0, 0)); d = ImageDraw.Draw(img); x = (W - tw) / 2
    for ch in s:
        d.text((x, 8), ch, font=fr, fill=(225, 232, 242, 255)); x += fr.getlength(ch) + 10
    txt(c0 + 0.7, fin, img, y=1040, x=0, entra=5, sale=False)


def fondo_noche(c, k):
    a = np.zeros((H, W, 3), np.uint8); a[:] = NOCHE
    return a


def vz(k): return leer_wav(os.path.join(VOZ, f"{k}.wav"))


if PIEZA == "M1":
    T0 = dict(r1=0.0, r2=2.0, r3=4.0, r4=6.0, f1=9.0, f2=10.0, f3=11.0, f4=12.0, f5=13.0, cta=14.0)
    DUR = 16.4
    FUENTES = dict(
        r1=toma("r1", "5325", 9.35, zoom=1.25, cy=0.32), r2=toma("r2", "5325", 13.35, zoom=1.25, cy=0.32),
        r3=toma("r3", "5327", 1.9), r4=toma("r4", "5325", 15.0),
        f1=toma("f1", "5333", 1.0), f2=toma("f2", "5361", 1.8), f3=toma("f3", "7857", 0.6), f4=toma("f4", "7887", 2.2),
        f5=toma("f5", "5326", 2.0), cta=fondo_noche)
    # juego
    txt(0.0, 6.0, grande(["¿QUÉ ES ESTO?"], None, size=116), y=330, pop=1.08, sale=False)
    OPC = ["A · UN JEAN", "B · UNA ALFOMBRA", "C · NINGUNA"]
    for i, o in enumerate(OPC):
        txt(0.25 + 0.15 * i, 6.0, pastilla(o), y=1120 + 136 * i, pop=1.04, entra=3, sale=False)
    for j, n in enumerate("321"):
        txt(1.0 + j, 2.0 + j, titular([n], size=150, clave=0), y=480, pop=1.18, entra=1, sale=False)
    txt(4.0, 6.0, grande(["PISTA: SE USA."], None, size=76), y=490, pop=1.06, sale=False)
    # giro
    for i, o in enumerate(OPC):
        txt(6.0, 6.9, pastilla(o, activa=(i == 2), apagada=(i != 2)), y=1120 + 136 * i, sale=True)   # v03: se van para dejar lugar a la explicación
    txt(6.0, 9.0, grande(["C · NINGUNA."], 0, size=116), y=330, pop=1.12, sale=False)
    # v03: la explicación baja adonde estaban las pastillas: arriba tapaba ROCCÉ (en 6,6–9,0 la toma se abre y las letras
    # quedan entre y ≈ 550 y 1000). Texto de Roma (doc 03); «bordadas en tela de jean» sale de la ficha vigente de rocce.shop (07/12).
    txt(6.9, 9.0, grande(["ES UNA REMERA.", "LAS LETRAS, BORDADAS", "EN TELA DE JEAN."], 2, size=70), y=1130, pop=1.04, sale=False)
    rotulo(14.0, DUR, "¿ACERTASTE?", "Comentá A, B o C.")
    VOCES = [(0.05, vz("m1")), (4.05, vz("m2")), (6.05, vz("m3")), (14.1, vz("m4"))]
    FIT = ["f1", "f2", "f3", "f4", "f5"]

    def sonido(x, dur):
        rng = np.random.default_rng(71)
        x += np.convolve(rng.normal(0, 1, len(x)), np.ones(80) / 80, "same") * 0.004
        dron(x, 0.0, 6.0, f=55, g=0.03)
        for t_ in np.arange(1.0, 4.0, 0.25): tic(x, t_, 0.07 if abs(t_ % 1) < 0.01 else 0.035)
        for t_ in (1.0, 2.0, 3.0): golpe(x, t_, 0.14, f0=56, caida=0.18)
        golpe(x, 4.0, 0.18, f0=50, caida=0.3)
        barrido(x, 5.65, 0.35, 0.05, 300, 3000)
        golpe(x, 6.0, 0.34, f0=44, caida=0.6); brillo(x, 6.02, 0.06)
        colchon(x, 6.0, 9.0, [146.8, 220.0, 293.7, 370.0], 0.05, ataque=0.3, suelta=0.2)
        for i in range(5): golpe(x, 9.0 + i, 0.22, f0=52, caida=0.22); tic(x, 9.5 + i, 0.05)
        colchon(x, 9.0, 14.0, [110.0, 164.8, 220.0, 329.6], 0.05, ataque=0.2, suelta=0.1)
        golpe(x, 14.0, 0.30, f0=46, caida=0.5); brillo(x, 14.05, 0.05)
        colchon(x, 14.0, dur - 0.05, [130.8, 196.0, 261.6, 329.6], 0.04, ataque=0.1, suelta=0.4)
else:
    T0 = dict(r1=0.0, r2=2.8, r3=4.0, r4=6.9, r5=10.1, f1=12.5, f2=13.1, f3=13.7, f4=14.3, cta=14.9)
    DUR = 17.4
    FUENTES = dict(
        r1=toma("r1", "7857", 3.6), r2=toma("r2", "5326", 1.2), r3=toma("r3", "3375", 0.0, lento=1.27),
        r4=toma("r4", "7887", 0.4), r5=toma("r5", "5333", 0.4),
        f1=toma("f1", "7793", 3.15), f2=toma_ancha("f2", "7859", 0.3, cx=0.59, zona="1100:2160:0:0"),
        f3=toma("f3", "7793", 3.8), f4=toma_ancha("f4", "7859", 6.8, cx=0.465, zona="1140:2160:2700:0", arriba=0), cta=fondo_noche)
    # v04 (Roma doc 05, fit check): 7793 solo entre 3,15 y 4,4 s (antes, «Privée» toca el borde y en 3,0 la manga sale; desde 4,75 la «F»).
    # 7859 con ventana de 1600 px (la remera mide ≈1430 px en 4K): gráfica y prenda enteras; relleno desenfocado arriba (zona
    # sin persona) y abajo (espejo de la remera). En f4 la cabeza toca el borde de la toma: imagen arriba de todo y relleno solo abajo.
    # v03 (Roma doc 05): f2 y f4 con la cursiva entera en la ventana de 1215 px (medida por color: 0,9–1,5 s entre x 1592 y 2556,
    # 2,0–2,6 s entre 1380 y 2388; ventanas 1466–2681 y 1293–2508). La v02 usaba 7859 5,2 (zoom de cámara: la gráfica salía cortada).
    # v03 (Roma doc 05): en 0,0–0,9 s la cámara sube y ROCCÉ llega a y ≈ 600: el titular sube 80 px (termina en y ≈ 540).
    # «¿POR QUÉ?» baja a la parte lisa de la remera (en 5326 ROCCÉ sube hasta y ≈ 450 en 2,8–4,0 s).
    txt(0.0, 2.8, chico("OPINIÓN IMPOPULAR:"), y=220, sale=False)
    txt(0.0, 2.8, grande(["EL LOGO GRANDE", "VA EN LA ESPALDA."], 1), y=290, pop=1.06, sale=False)
    txt(2.8, 4.0, grande(["¿POR QUÉ?"], 0, size=124), y=1300, pop=1.12, sale=False)
    txt(4.0, 5.55, grande(["ADELANTE,", "ALGO CHICO."], 1), y=370, pop=1.06, sale=False)
    txt(5.55, 6.9, grande(["PARA EL QUE", "SE ACERCA."], 1), y=370, pop=1.04, sale=False)
    txt(6.9, 8.3, grande(["ATRÁS,", "EL NOMBRE."], 1, size=110), y=370, pop=1.06, sale=False)
    txt(8.3, 10.1, grande(["PARA LOS QUE", "VIENEN DETRÁS."], 1), y=370, pop=1.04, sale=False)
    rotulo(14.9, DUR, "¿ESTÁS DE ACUERDO?", "Comentá sí o no.")
    VOCES = [(0.05, vz("n1")), (2.85, vz("n2")), (4.05, vz("n3")), (6.95, vz("n4")), (15.0, vz("n5"))]
    FIT = ["f1", "f2", "f3", "f4"]

    def sonido(x, dur):
        rng = np.random.default_rng(72)
        x += np.convolve(rng.normal(0, 1, len(x)), np.ones(80) / 80, "same") * 0.004
        colchon(x, 0.0, 10.1, [110.0, 164.8, 220.0, 277.2], 0.04, ataque=0.3, suelta=0.2)
        golpe(x, 2.8, 0.20, f0=50, caida=0.25)
        golpe(x, 4.0, 0.18, f0=48, caida=0.3)
        golpe(x, 6.9, 0.20, f0=46, caida=0.4)
        barrido(x, 10.1, 0.6, 0.07, 300, 3500)                     # la blanca pasa a la negra
        golpe(x, 11.3, 0.22, f0=46, caida=0.4)
        colchon(x, 10.1, 12.5, [146.8, 220.0, 293.7], 0.04, ataque=0.4, suelta=0.1)
        for i in range(4): golpe(x, 12.5 + 0.6 * i, 0.24, f0=52, caida=0.18); tic(x, 12.8 + 0.6 * i, 0.05)
        golpe(x, 14.9, 0.30, f0=46, caida=0.5); brillo(x, 14.95, 0.05)
        colchon(x, 14.9, dur - 0.05, [130.8, 196.0, 261.6, 329.6], 0.04, ataque=0.1, suelta=0.4)

# ---------- sonido (ya definido arriba, por pieza) y montaje
N = cs(DUR)
orden = list(T0)
SEG = []
for i, k in enumerate(orden):
    fin = T0[orden[i + 1]] if i + 1 < len(orden) else N
    SEG.append(seg(T0[k], fin if isinstance(fin, int) else fin, FUENTES[k], None if k == "cta" else k))

print(PIEZA, "duración", DUR, T0)
render(salida, N, SEG, T, sonido, VOCES, techo=0.8, extra_audio=[], corregir=True)
