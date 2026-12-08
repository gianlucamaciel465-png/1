# Reel Roccé Life «La bandera» (29/11/2026, final de la Libertadores). Guion de Fede A1 (04_fede_guiones.md) con los cambios
# v03 (29/11): CO de las filas 3 y 7 con recorte medido que deja afuera el escudo de River (Roma).
# de Roma (05_roma_revision_guiones.md): cartela literal de la bandera, CO con EDLP y el 4 al centro, cartela de la fila 8
# entre el mentón y las copas, reenganche B «¿VA POR LA CUARTA?».
# Apuesta: Abel Ferreira va por su tercera → la tribuna de Estudiantes muestra una frase (pista) → ¿de quién es? → Estudiantes
# tiene 4 (pista 2) → 52': Sosa, 1-0 → Palmeiras campeón, Abel su tercera (resolución esperada) → GIRO: la frase es de Osvaldo
# Zubeldía, DT de Estudiantes → 3 de esas 4 las ganó él (cobro) → Abel igualó a Zubeldía ganándole a Estudiantes → ¿va por
# la cuarta? → placa «GIVE HISTORY YOUR NAME.».
# Clips (© CONMEBOL, TikTok oficial @libertadores, marca de agua intacta):
#   AB …5863 Abel en el pitazo final, BA …6984 bandera (atribución de CONMEBOL: «La frase de Osvaldo Zubeldía hecha
#   bandera.»; globo de cerveza visible 2,6–3,3 y desde 5,4 → BA se usa 3,4–5,2 y 10,0–13,6), CO …0636 copas por club
#   (animación), GO …4760 el gol (cámara alta), PL …1992 placa «CAMPEÓN 2020 · 2021 · 2026».
# Sin voz (la bandera ya es texto). Audio: diseño sintetizado (tribuna, pulso, golpes, colchón); el audio de los clips no se usa.
# v04 (29/11): sin el descargo «Roccé no tiene relación con…» ni la placa negra que lo contenía (Gianluca: «No puedo subir
# un video que tenga eso»). DESCARGO=1 reproduce la v03.
# Uso: python3 scripts/jornada/bandera.py SALIDA.mp4   (SOLO_AUDIO=1 mide la mezcla sin renderizar)
import sys, os
sys.path.insert(0, os.path.dirname(__file__))
from historia import *

CL = os.path.join(RAIZ, "TRABAJO/jornada4/clips")
AB = os.path.join(CL, "7713364138533145863.mp4")
BA = os.path.join(CL, "7713313155673246984.mp4")
CO = os.path.join(CL, "7713350958293519636.mp4")
GO = os.path.join(CL, "7713354784480234760.mp4")
PL = os.path.join(CL, "7713351555214281992.mp4")
salida = sys.argv[1]
DESCARGO = os.environ.get("DESCARGO") == "1"   # v04: sin descargo por defecto
# v06 (30/11): margen derecho de la casa (Roma, doc 41): letras en reposo x ≤ 950; abajo (y > 1000), también en el pico
# del pop. La apuesta (y 1001–1208) llegaba a x 967 en reposo y 1001 con el pop; «¿DE QUIÉN ES ESTA FRASE?», a 981.
# A1_VERSION=v05 reproduce los tamaños anteriores (v05 = v04 sin el crédito; v04 además con CREDITO=1).
A1_VERSION = os.environ.get("A1_VERSION", "v06")
def _cabe(lineas, size, ancho, fk="disp_xb"):
    while max(fuente(fk, size).getlength(l) for l in lineas) > ancho: size -= 1
    return size

# medidas a 1080×1920 (med/: pl_3s_regla.jpg, pl_menton.jpg, ba_globo*.jpg, posición de la bandera por cuadro)
MENTON_PL = 450        # el mentón de Abel en PL termina en y≈444
COPAS_PL = 652         # las figuras de las copas de PL empiezan en y≈653
ANIOS_PL = 1290        # «2020 2021 2026» termina en y≈1290
ESCUDO_PL = (1318, 1525)   # estrella + escudo de Palmeiras
BANDERA_BA = 1443      # borde superior de la bandera en BA 10,0–13,6 (mínimo por cuadro)
MARCA_CONMEBOL = 360   # la marca de agua de CONMEBOL termina en y≈360 (arriba a la izquierda)

FILAS = [("r1", 0.90), ("r2", 3.60), ("r3", 1.30), ("r4", 2.50), ("r5", 1.80), ("r6", 2.80), ("r7", 2.20),
         ("r8", 2.60), ("r9", 1.20), ("r10", 1.30)]
T0 = {}
t = 0.0
for k, d in FILAS:
    T0[k] = round(t, 3); t += d
DUR = round(t, 3)
N = cs(DUR)
DD = dict(FILAS)

G_CARTELA = 1.60                       # la frase de la bandera entra en 1,6
G_QUIEN = 2.80                         # «¿DE QUIÉN ES ESTA FRASE?»
G_GOL = T0["r4"] + (4.15 - 2.40)       # la red se mueve en GO ≈4,15
G_GIRO = T0["r6"] + 0.20               # 0,2 s de casi silencio y entra la frase del giro

def co_edlp(nombre, t0, lento, z=1.4, y0=None):
    """CO con recorte que sigue el escudo de EDLP. v03: borde izquierdo del escudo de EDLP medido por color
    (`TRABAJO/jornada4/a1v03/co_rojos.json`): el ≈ 703 − 415·(t − 15,4) px. El escudo de River termina en el − 310
    y su pilar en el − 200, así que el recorte arranca en el − 260 (50 px de fuente de margen): River no entra
    (Roma, auditoría de la v02). Zoom z ≤ 1,5, recorte apoyado abajo."""
    import cv2
    cw, ch = int(W / z), int(H / z)
    y0 = H - ch if y0 is None else y0   # apoyado abajo salvo que se indique (fila 7: el escudo baja para no quedar bajo la cartela)
    assert 0 <= y0 <= H - ch
    def f(c, k):
        if k == 0 or nombre not in estado:
            if nombre in estado: estado[nombre].cerrar()
            pre = f"scale={W}:{H},setpts={lento}*PTS,framerate=fps=30"
            estado[nombre] = Lector(CO, t0, W, H, crop=None, uno_a_uno=False, vf_pre=pre)
        a = estado[nombre].cuadro()
        ts = t0 + (k / FPS) / lento
        el = 703 - 415 * (ts - 15.4)
        x0 = int(round(min(max(el - 260, 0), W - cw)))
        river = 268 - 401 * (ts - 15.70)          # borde derecho del escudo de River (plantilla, river_fuente.json)
        assert x0 >= river + 30, (nombre, k, ts, x0, river)   # River afuera con ≥ 30 px de fuente de margen
        X0_LOG.append((nombre, k, round(ts, 4), x0, cw))
        return cv2.resize(a[y0:y0 + ch, x0:x0 + cw], (W, H), interpolation=cv2.INTER_CUBIC)
    return f

X0_LOG = []
Y0_R7 = 585     # fila 7 (z 1,5): escudo arriba en (950−585)·1,5 = 547 (cartela hasta 515); el 4 abajo en ≤ (1510−585)·1,5 = 1387 (descargo desde 1440)


SEG = [
    seg(T0["r1"], T0["r2"], clip("r1", AB, 0.0), "r1"),
    seg(T0["r2"], T0["r3"], clip("r2", BA, 10.0), "r2"),
    seg(T0["r3"], T0["r4"], co_edlp("r3", 15.75, 2.0, z=1.4), "r3"),         # v03: EDLP y su 4, sin River (15,75–16,40)
    seg(T0["r4"], T0["r5"], clip("r4", GO, 2.40), "r4"),
    seg(T0["r5"], T0["r6"], clip("r5", AB, 11.40), "r5"),
    seg(T0["r6"], T0["r7"], clip("r6", BA, 3.40, lento=1.55), "r6"),          # humo y el final de la frase, sin globo (3,40–5,21)
    seg(T0["r7"], T0["r8"], co_edlp("r7", 15.60, 2.4, z=1.5, y0=Y0_R7), "r7"),          # v03: el mismo pedestal, más cerca, sin River (15,60–16,52)
    seg(T0["r8"], T0["r10"], clip("r8", PL, 2.00), "r8"),                     # placa 2,0–5,8, toma continua
    seg(T0["r10"], N, negro),
]

T = []


def txt(a, b, capa, y=0, x=None, pop=1.0, entra=0, sale=True):
    d = dict(c0=cs(a) if isinstance(a, float) else a, c1=cs(b) if isinstance(b, float) else b, capa=capa, y=y, pop=pop,
             entra=entra, sale=sale)
    if x is not None: d["x"] = x
    T.append(d)


def chico(s, color=CEL, size=40):
    while fuente("disp_b", size).getlength(s) > 840: size -= 1
    return capa_texto([s], "disp_b", size, color=color, sombra=0.85, radio_sombra=10)


Y_TOPE = 298   # cartelas de arriba: debajo del crédito «Video: …» (pastilla y 238–274), con 24 px de aire


def cartela(lineas, y0, encabezado=None, pad=30, alfa=0.93, max_alto=None, ancho=880):
    """cartela azul noche (radio 18) a todo el cuadro, con su borde superior en y0; lineas = [(texto, size, color)] en
    Inter Display ExtraBold (cada línea se achica hasta ≤ ancho − 2·pad). Devuelve (capa, y1 = borde inferior)."""
    fs = []
    for s, size, col in lineas:
        while fuente("disp_xb", size).getlength(s) > ancho - 2 * pad: size -= 2
        fs.append((s, fuente("disp_xb", size), size, col))
    fe = fuente("inter_sb", 28)
    alto_txt = (44 if encabezado else 0) + sum(int(sz * 1.12) for _, _, sz, _ in fs)
    bh = alto_txt + 2 * pad - 8
    if max_alto: assert bh <= max_alto, (lineas, bh, max_alto)
    bw = max(int(max(f.getlength(s) for s, f, _, _ in fs)) + 2 * pad,
             int(fe.getlength(encabezado) + 3 * len(encabezado)) + 2 * pad if encabezado else 0)
    bx = (W - bw) // 2
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    sh = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(sh).rounded_rectangle([bx, y0 + 8, bx + bw, y0 + bh + 8], radius=18, fill=(0, 0, 0, 110))
    img = Image.alpha_composite(img, sh.filter(ImageFilter.GaussianBlur(12)))
    d = ImageDraw.Draw(img)
    d.rounded_rectangle([bx, y0, bx + bw, y0 + bh], radius=18, fill=NOCHE + (int(255 * alfa),))
    y = y0 + pad - 10
    if encabezado:
        x = (W - (fe.getlength(encabezado) + 3 * (len(encabezado) - 1))) / 2
        for ch in encabezado:
            d.text((x, y), ch, font=fe, fill=CEL + (255,)); x += fe.getlength(ch) + 3
        y += 44
    for s, f, sz, col in fs:
        d.text(((W - f.getlength(s)) / 2, y - sz * 0.06), s, font=f, fill=col + (255,)); y += int(sz * 1.12)
    return img, y0 + bh


BL = (255, 255, 255)

# ---------- descargo (2 renglones de 40 px, x 60–≤950) ----------
LIN_DESC = ["Roccé no tiene relación con Abel Ferreira,", "Palmeiras, Estudiantes ni la CONMEBOL."]
assert max(fuente("inter_m", 40).getlength(s) for s in LIN_DESC) + 60 <= 950
DESC_T = capa_texto(LIN_DESC, "inter_m", 40, color=(236, 236, 236), sombra=0.9, radio_sombra=8, alinear="l", ancho=W,
                    interlinea=1.15)
_a = np.array(DESC_T)[..., 3]; _ys = np.nonzero((_a > 120).any(axis=1))[0]
DESC_Y0, DESC_Y1 = int(_ys.min()), int(_ys.max())
DESC = fondo_suave(DESC_T)
Y_DESC = 1300 - DESC_Y0                       # renglones de y 1300 a ≈1390
Y_DESC_BA = 1280 - DESC_Y0                    # BA: la placa difusa termina antes del borde de la bandera
assert 1280 + (DESC_Y1 - DESC_Y0) + 18 < BANDERA_BA
Y_DESC_CO = 1440 - DESC_Y0                    # CO recortado (z 1,2–1,32, apoyado abajo): el «4» termina en y≈1409
# PL: placa negra opaca (el fondo de la placa es negro) que tapa la estrella y el escudo, con el descargo centrado adentro
PX0, PY0, PX1, PY1 = 60, ANIOS_PL + 12, 1020, ESCUDO_PL[1] + 10
assert PY0 - ANIOS_PL >= 10, "≥ 10 px de aire con los años (control de Roma)"
PLACA_PL = Image.new("RGBA", (W, H), (0, 0, 0, 0))
_m = Image.new("L", (W, H), 0)
ImageDraw.Draw(_m).rounded_rectangle([PX0, PY0, PX1, PY1], radius=24, fill=255)
_m = _m.filter(ImageFilter.GaussianBlur(4))
PLACA_PL.putalpha(_m)
_yd = (PY0 + PY1) // 2 - (DESC_Y1 - DESC_Y0) // 2 - DESC_Y0
PLACA_PL.alpha_composite(DESC_T.crop((0, 0, W - 60, DESC_T.size[1])), (60, _yd))

# ---------- capas por fila ----------
# 1 · apuesta (cruza el corte hasta 1,6)
_L1 = ["ABEL FERREIRA", "VA POR SU TERCERA."]
txt(0, G_CARTELA, caja(_L1, 84 if A1_VERSION in ("v04", "v05") else _cabe(_L1, 84, int(2 * (950 - W / 2) / 1.08)),
                       rotulo="FINAL DE LA LIBERTADORES"), y=960, pop=1.08,
    sale=False)
if DESCARGO: txt(0, T0["r2"], DESC, y=Y_DESC, x=60, sale=False)
# 2 · pista + gran pregunta: la tribuna de Estudiantes
txt(T0["r2"], T0["r3"], chico("TRIBUNA DE ESTUDIANTES"), y=300)
CART2, Y1_C2 = cartela([("“A LA GLORIA", 78, BL), ("NO SE LLEGA POR UN", 78, BL), ("CAMINO DE ROSAS.”", 78, BL)], 420)
assert 420 > MARCA_CONMEBOL + 40
txt(G_CARTELA, T0["r3"], CART2, y=0, x=0, entra=3, sale=False)
txt(G_QUIEN, T0["r3"], fondo_suave(titular(["¿DE QUIÉN ES ESTA FRASE?"], size=78, clave=0, ancho=900 if A1_VERSION in ("v04", "v05") else 816), alfa=0.5), y=Y1_C2 + 26,
    pop=1.12, sale=False)
if DESCARGO: txt(T0["r2"], T0["r3"], DESC, y=Y_DESC_BA, x=60, sale=False)
# 3 · sube lo que está en juego · pista 2
C3, _ = cartela([("ESTUDIANTES TIENE 4.", 84, BL)], Y_TOPE)
txt(T0["r3"], T0["r4"], C3, y=0, x=0, sale=False)
if DESCARGO: txt(T0["r3"], T0["r4"], DESC, y=Y_DESC_CO, x=60, sale=False)
# 4 · evidencia: el gol
txt(T0["r4"], G_GOL, etiqueta("52'", 50), y=1160, sale=False)
txt(G_GOL, T0["r5"], caja(["SOSA. 1-0."], 100), y=1110, pop=1.15, sale=False)
if DESCARGO: txt(T0["r4"], T0["r5"], DESC, y=Y_DESC, x=60, sale=False)
# 5 · resolución esperada
C5, Y1_C5 = cartela([("PALMEIRAS CAMPEÓN.", 70, BL), ("ABEL, SU TERCERA.", 70, CEL)], Y_TOPE, pad=22)
assert Y1_C5 <= 492, Y1_C5            # el pelo de Abel empieza en y≈500
txt(T0["r5"], T0["r6"], C5, y=0, x=0, sale=False)
if DESCARGO: txt(T0["r5"], T0["r6"], DESC, y=Y_DESC, x=60, sale=False)
# 6 · giro
C6, _ = cartela([("ESA FRASE ES DE", 74, BL), ("OSVALDO ZUBELDÍA.", 86, CEL)], 420, encabezado="DT DE ESTUDIANTES")
txt(G_GIRO, T0["r7"], C6, y=0, x=0, entra=2, sale=False)
if DESCARGO: txt(T0["r6"], T0["r7"], DESC, y=Y_DESC_BA, x=60, sale=False)
# 7 · pista cobrada
C7, Y1_C7 = cartela([("3 DE ESAS 4 LAS GANÓ ÉL:", 66, BL), ("1968, 1969 Y 1970.", 84, CEL)], Y_TOPE)
assert (950 - Y0_R7) * 1.5 >= Y1_C7 + 25, Y1_C7      # el escudo de EDLP (borde de arriba y≈950 en la fuente) queda debajo de la cartela
txt(T0["r7"], T0["r8"], C7, y=0, x=0, sale=False)
if DESCARGO: txt(T0["r7"], T0["r8"], DESC, y=Y_DESC_CO, x=60, sale=False)
# 8 · cierra el giro: entre el mentón y las copas
C8, Y1_C8 = cartela([("ABEL IGUALÓ A ZUBELDÍA.", 56, BL), ("GANÁNDOLE A ESTUDIANTES.", 56, BL)], MENTON_PL + 28, pad=20,
                    max_alto=COPAS_PL - 10 - (MENTON_PL + 28))
txt(T0["r8"], T0["r9"], C8, y=0, x=0, sale=False)
# 9 · reenganche
C9, Y1_C9 = cartela([("¿VA POR LA CUARTA?", 80, CEL)], MENTON_PL + 40, pad=22, max_alto=COPAS_PL - 10 - (MENTON_PL + 40))
txt(T0["r9"], T0["r10"], C9, y=0, x=0, pop=1.1, sale=False)
if DESCARGO: txt(T0["r8"], T0["r10"], PLACA_PL, y=0, x=0, sale=False)
# 10 · firma
txt(T0["r10"], N, placa_firma("GIVE HISTORY YOUR NAME."), y=0, x=0, sale=False, entra=2)
if DESCARGO: txt(T0["r10"], N, DESC, y=Y_DESC, x=60, sale=False)
# crédito arriba a la izquierda (encima de la marca de agua de CONMEBOL), al final: queda sobre todo
def credito(t):
    """crédito en una pastilla azul noche translúcida: se lee sobre el cielo blanco de AB y queda arriba del trofeo de la
    marca de agua de CONMEBOL (x 130–200, desde y≈286)."""
    f = fuente("inter_sb", 28)
    tw = int(f.getlength(t))
    img = Image.new("RGBA", (W, 40), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    if os.environ.get("CREDITO") != "1":     # regla del 30/11: nunca créditos dentro del video (CREDITO=1 → v04)
        return img
    d.rounded_rectangle([48, 0, 48 + tw + 24, 36], radius=10, fill=NOCHE + (150,))
    d.text((60, 3), t, font=f, fill=(240, 240, 240, 255))
    return img


Y_CRED = 238   # pastilla y 238–274
txt(0, T0["r10"], credito("Video: CONMEBOL Libertadores"), y=Y_CRED, x=0, sale=False)


# ---------- sonido ----------
def tribuna(x, t0, t1, g, ataque=0.3, suelta=0.3, semilla=1):
    """murmullo de estadio sintetizado: ruido filtrado 180–2800 Hz con modulación lenta."""
    n0, n1 = int(t0 * SR), min(int(t1 * SR), len(x)); n = n1 - n0
    rng = np.random.default_rng(semilla)
    E = np.fft.rfft(rng.normal(0, 1, n)); f = np.fft.rfftfreq(n, 1 / SR)
    filtro = np.clip((f - 120) / 120, 0, 1) * np.clip((3600 - f) / 1600, 0, 1) / np.maximum(f, 60) ** 0.35
    y = np.fft.irfft(E * filtro, n); y /= np.sqrt((y ** 2).mean()) + 1e-12
    k = max(2, int(n / SR * 2.5))
    am = 1 + 0.35 * np.interp(np.arange(n), np.linspace(0, n, k), rng.normal(0, 1, k))
    env = np.ones(n)
    na, ns = int(ataque * SR), int(suelta * SR)
    if na: env[:na] = np.linspace(0, 1, na)
    if ns: env[-ns:] = np.minimum(env[-ns:], np.linspace(1, 0, ns))
    x[n0:n1] += g * y * np.clip(am, 0.2, 2) * env


def sonido(x, dur):
    rng = np.random.default_rng(28)
    x += np.convolve(rng.normal(0, 1, len(x)), np.ones(80) / 80, "same") * 0.008
    tribuna(x, 0.0, T0["r6"], 0.030, ataque=0.05, suelta=0.08, semilla=3)
    tribuna(x, T0["r2"], T0["r3"], 0.025, ataque=0.4, suelta=0.2, semilla=4)          # la tribuna de la bandera, más
    dron(x, 0.0, T0["r6"], f=44, g=0.04)
    for t_ in np.arange(0.0, T0["r3"], 0.5): golpe(x, t_, 0.16, f0=48, caida=0.18)       # pulso grave de la apuesta
    golpe(x, T0["r2"], 0.25, f0=46, caida=0.3)
    golpe(x, G_CARTELA, 0.22, f0=50, caida=0.25); brillo(x, G_CARTELA + 0.02, 0.03)
    golpe(x, G_QUIEN, 0.22, f0=52, caida=0.2)
    golpe(x, T0["r3"], 0.25, f0=48, caida=0.25); tic(x, T0["r3"] + 0.4, 0.12)
    for t_ in np.arange(T0["r4"], G_GOL - 0.05, 0.25): golpe(x, t_, 0.10 + 0.08 * (t_ - T0["r4"]) / (G_GOL - T0["r4"]), f0=54, caida=0.10)
    barrido(x, T0["r4"] + 0.4, G_GOL - T0["r4"] - 0.45, 0.05, 300, 2400)
    golpe(x, G_GOL, 0.42, f0=44, caida=0.5); brillo(x, G_GOL + 0.02, 0.06)
    tribuna(x, G_GOL, T0["r6"] - 0.05, 0.06, ataque=0.15, suelta=0.1, semilla=5)       # sube la tribuna con el gol y el festejo
    colchon(x, T0["r5"], T0["r6"] - 0.05, [146.8, 185.0, 220.0, 293.7], 0.07, ataque=0.15, suelta=0.05)
    # giro: 0,2 s de casi silencio, golpe grave, dron bajo
    i0, i1 = int((T0["r6"] - 0.05) * SR), int((G_GIRO - 0.01) * SR); x[i0:i1] *= 0.08
    golpe(x, G_GIRO, 0.40, f0=38, caida=0.7); brillo(x, G_GIRO + 0.03, 0.04)
    dron(x, G_GIRO, T0["r8"], f=41, g=0.08)
    tribuna(x, G_GIRO + 0.3, T0["r8"], 0.012, ataque=0.8, suelta=0.2, semilla=6)
    for t_ in np.arange(T0["r7"], T0["r8"], 0.5): golpe(x, t_, 0.13, f0=50, caida=0.15)
    tic(x, T0["r7"] + 0.9, 0.10)
    # entra la música
    golpe(x, T0["r8"], 0.35, f0=46, caida=0.4)
    colchon(x, T0["r8"], T0["r10"], [110.0, 138.6, 164.8, 220.0, 277.2], 0.09, ataque=0.25, suelta=0.1)
    for t_ in np.arange(T0["r8"], T0["r10"], 0.25): golpe(x, t_, 0.10, f0=52, caida=0.10)
    barrido(x, T0["r9"] - 0.6, 0.6, 0.05, 300, 2400)
    golpe(x, T0["r9"], 0.28, f0=46, caida=0.3)
    golpe(x, T0["r10"], 0.40, f0=46, caida=0.5); brillo(x, T0["r10"] + 0.05, 0.07)
    colchon(x, T0["r10"], dur, [110.0, 164.8, 220.0, 277.2], 0.05, ataque=0.1, suelta=0.4)


print("duración", DUR, T0)
if os.environ.get("SOLO_AUDIO"):
    dur = N / FPS; x = lienzo(dur); sonido(x, dur)
    nivel, _ = mezclar(x, [], dur, salida, techo=0.8)
    print("SOLO_AUDIO", nivel); sys.exit()
render(salida, N, SEG, T, sonido, [], techo=0.8)
import json as _json
_json.dump(X0_LOG, open(salida + ".recorte_co.json", "w"))
