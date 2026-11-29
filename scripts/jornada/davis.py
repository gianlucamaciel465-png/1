# Reel Roccé Life «¿Cuarta seguida?» (29/11/2026, Copa Davis). Guion de Fede A2 (04_fede_guiones.md) con los cambios de Roma
# (05_roma_revision_guiones.md): fila 5 acotada a la semi, giro «Y casi se queda afuera», firma «so f★cking close.».
# Cambio por verificación (Pepe, 29/11): las «más de 6 horas» de Italia tienen una sola fuente sin cifra → salen de la voz y del
# texto. Se reemplazan por hechos con dos fuentes: la serie iba 1-1, el dobles la definió y Musetti/Vavassori ganaron 3-6 6-1
# 7-6(4) (perdieron el primer set). Fila 10: «ESPAÑA: 4 SETS A 0. / ITALIA: SE SALVÓ EN EL TIE-BREAK.».
# Apuesta: Italia ganó las últimas 3 → ¿cuarta seguida? → enfrente España (semi 2-0, 4 sets a 0) → ¿y Italia? → festejo
# desmedido (pista) → la copa sigue en el pedestal: casi se queda afuera (giro) → 1-1, dobles, arrancaron perdiendo (cobro)
# → hoy 11:00 la final: ¿cuarta seguida? (reenganche) → placa «so f★cking close.».
# Clips (© Copa Davis, cuenta oficial de TikTok; marcas de agua oficiales intactas):
#   D1 …6423 ensaladera (leyenda 0–4,5), D2 …4822 Alcaraz (720p, «VAMOS!» todo el clip, corte en 1,83 y 6,30),
#   D3 …0118 Jódar (leyenda 0–3,5), D4 …4742 Alcaraz (leyenda 0–3,5; abrazo 15,73–18,70 con marca «World Tennis»),
#   D5 …2582 dobles + banco (leyenda en la franja media 0–5; cartel LED de apuestas arriba a la izquierda → se borra),
#   D6 …6135 Italia finalista (marca «World Tennis» hasta 6,2 y en 23–25).
# Voz oficial en modo natural (TRABAJO/jornada4/voz_davis). Audio: diseño sintetizado + voz (el audio de los clips no se usa).
# v02 (Roma, auditoría del máster v01): (a) capital.com (broker de CFD) en el cartel detrás de la red de D6 6,40–7,15:
#   la fila 6 dura 0,75 s (la voz d6 entra igual) y el texto se BORRA (sin_capital.py: seguimiento por plantilla cuadro a
#   cuadro, máscara de las letras y relleno con el color del cartel). El recorte ×1,25 que se probó primero cortaba la
#   marca oficial de arriba a la derecha, así que se descartó; (b) fila 9, segunda banda:
#   «ARRANCARON PERDIENDO: / 3-6, 6-1, 7-6 (4).»; (c) control de marcas en todos los cuadros: en D5, desde 3,10 aparece la marca
#   «World Tennis» y desde ≈3,37 la cámara se mueve y el cartel de betsson sale de la zona borrada → D5 se congela en 3,00
#   (el banco ya festeja) con un acercamiento lento hasta el final de la fila 9.
# Uso: python3 scripts/jornada/davis.py SALIDA.mp4   (SOLO_AUDIO=1 mide la mezcla sin renderizar)
import sys, os
sys.path.insert(0, os.path.dirname(__file__))
from historia import *
from sin_capital import BorraCapital, CAJA0
import cv2
REG_CAPITAL = []

CL = os.path.join(RAIZ, "TRABAJO/jornada4/clips")
D1 = os.path.join(CL, "7712960432218246423.mp4")
D2 = os.path.join(CL, "7713257215129324822.mp4")
D3 = os.path.join(CL, "7713211677579300118.mp4")
D4 = os.path.join(CL, "7713242546515774742.mp4")
D5 = os.path.join(CL, "7712994923200482582.mp4")
D6 = os.path.join(CL, "7712975489928826135.mp4")
VOZ = os.path.join(RAIZ, "TRABAJO/jornada4/voz_davis")
salida = sys.argv[1]

# rectángulos medidos a 1080×1920 (píxeles blancos fijos en ≥ 50 % de los cuadros a 10 fps; med/leyendas.py)
LEY_D1 = (52, 507, 890, 687)      # «Italian fans defending their trophy 🏆» 0–4,5
LEY_D3 = (264, 477, 815, 605)     # «JODAR TAKES THE FIRST MATCH 🔥» 0–3,5
LEY_D4 = (153, 483, 925, 628)     # «CARLOS TAKES SPAIN TO THE FINAL! 🙌» 0–3,5
LEY_D5 = (235, 862, 896, 1096)    # «WHAT. A. WIN. 🔥» 0–5
VAMOS = (314, 1337, 594, 1390)    # «VAMOS! 👏🇪🇸» todo D2 (el emoji llega a x≈780)
WT = (673, 278, 957, 329)         # marca de agua «World Tennis» (D4 16–18,7 y D6 23–25)
LED = (126, 0, 252, 50)           # cartel LED de apuestas en D5 (x 135–245, y 0–45 con el leve movimiento de cámara)

FILAS = [
    ("r1", 3.30, "d1", 0.08), ("r2", 1.45, "d2", 0.06), ("r3", 1.30, "d3", 0.06), ("r4", 1.85, "d4", 0.06),
    ("r5", 2.20, "d5", 0.08), ("r6", 0.75, "d6", 0.08), ("r7", 1.45, "d7", 0.10), ("r8", 3.40, "d8", 0.15),
    ("r9", 3.95, "d9", 0.08), ("r10", 2.85, "d10", 0.08), ("r11", 1.30, None, 0),
]
T0 = {}
t = 0.0
for k, d, _, _ in FILAS:
    T0[k] = round(t, 3); t += d
DUR = round(t, 3)
N = cs(DUR)
DD = {f[0]: f[1] for f in FILAS}
OFS = {f[0]: f[3] for f in FILAS}

# momentos de la voz (tiempos por palabra de voz.json)
G_CUARTA1 = T0["r1"] + OFS["r1"] + 2.03      # «¿Cuarta seguida?» (d1 2,058)
G_Y = T0["r8"] + OFS["r8"] + 1.58            # «Y casi se queda afuera» (d8 1,61)
G_AFUERA = T0["r8"] + OFS["r8"] + 2.50       # «afuera» (d8 2,517), el único énfasis
G_ARRANC = T0["r9"] + OFS["r9"] + 2.42       # «Arrancaron perdiendo» (d9 2,447)
G_CUARTA2 = T0["r10"] + OFS["r10"] + 1.57    # «¿Cuarta seguida?» (d10 1,594)


def sin_led(f):
    """borra el cartel LED de apuestas de D5 (interpolación horizontal entre las columnas vecinas del mismo cartel)."""
    x0, y0, x1, y1 = LED
    w = np.linspace(0, 1, x1 - x0)[None, :, None]
    def g(c, k):
        a = f(c, k)
        L = a[y0:y1, x0 - 1].astype(np.float32); R = a[y0:y1, x1].astype(np.float32)
        a[y0:y1, x0:x1] = (L[:, None, :] * (1 - w) + R[:, None, :] * w).astype(np.uint8)
        return a
    return g


CONG_D5 = 91   # D5 se congela en su cuadro de 3,00 s (el banco ya festeja): desde 3,10 entra la marca «World Tennis»
               # y desde ≈3,37 la cámara se mueve y el cartel LED de apuestas sale de la zona borrada.


def empuje(f, k0, n, z1):
    """desde el cuadro k0 del tramo, acercamiento lento y centrado de 1,0 a z1 (para que el congelado no quede muerto)."""
    def g(c, k):
        a = f(c, k)
        if k < k0: return a
        z = 1 + (z1 - 1) * min(1.0, (k - k0) / max(1, n - k0 - 1))
        h, w = a.shape[:2]; cw, ch = int(w / z) // 2 * 2, int(h / z) // 2 * 2
        x0, y0 = (w - cw) // 2, (h - ch) // 2
        return cv2.resize(a[y0:y0 + ch, x0:x0 + cw], (w, h), interpolation=cv2.INTER_CUBIC)
    return g


def sin_capital(f):
    """borra «capital.com» del cartel detrás de la red de D6 (ver sin_capital.py); la plantilla sale del primer cuadro."""
    est = {}
    def g(c, k):
        a = f(c, k)
        if k == 0 or "b" not in est:
            x0, y0, x1, y1 = CAJA0
            est["b"] = BorraCapital(a[y0:y1, x0:x1].copy())
        b = est["b"](a)
        REG_CAPITAL.append((c, *est["b"].registro[-1]))
        return b
    return g


SEG = [
    seg(T0["r1"], T0["r2"], clip("r1", D1, 0.0), "r1"),
    seg(T0["r2"], T0["r3"], clip("r2", D2, 0.0), "r2"),
    seg(T0["r3"], T0["r4"], clip("r3", D3, 0.8), "r3"),
    seg(T0["r4"], T0["r5"], clip("r4", D4, 0.0), "r4"),
    seg(T0["r5"], T0["r6"], clip("r5", D4, 16.0), "r5"),
    seg(T0["r6"], T0["r7"], sin_capital(clip("r6", D6, 6.4)), "r6"),   # v02: capital.com borrado
    seg(T0["r7"], T0["r8"], clip("r7", D6, 23.0), "r7"),
    seg(T0["r8"], T0["r9"], clip("r8", D1, 5.0), "r8"),
    seg(T0["r9"], T0["r10"], empuje(sin_led(clip("r9", D5, 0.0, congelar_en=CONG_D5)), CONG_D5, cs(T0["r10"]) - cs(T0["r9"]), 1.05), "r9"),
    seg(T0["r10"], T0["r11"], clip("r10", D2, 6.35), "r10"),
    seg(T0["r11"], N, negro),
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


def banda(y0, y1, lineas, tapa=None):
    """banda azul noche opaca a todo el ancho (y0–y1, bordes suaves de 30/24 px afuera); lineas = [(texto, size, color)],
    cada una se achica hasta ≤ 860 px. Si `tapa` = (x0, y0, x1, y1), comprueba ≥ 14 px de margen vertical."""
    if tapa: assert y0 <= tapa[1] - 14 and y1 >= tapa[3] + 14, (lineas, y0, y1, tapa)
    a = np.zeros((H, W, 4), np.uint8)
    a[..., :3] = NOCHE
    yy = np.arange(H)
    alfa = np.where((yy >= y0) & (yy <= y1), 255, 0).astype(np.float32)
    g = (yy >= y0 - 30) & (yy < y0); alfa[g] = 255 * (yy[g] - (y0 - 30)) / 30
    g = (yy > y1) & (yy <= y1 + 24); alfa[g] = 255 * (1 - (yy[g] - y1) / 24)
    a[..., 3] = alfa[:, None].astype(np.uint8)
    img = Image.fromarray(a, "RGBA")
    d = ImageDraw.Draw(img)
    fs = []
    for s, size, col in lineas:
        while fuente("disp_xb", size).getlength(s) > 860: size -= 2
        fs.append((s, fuente("disp_xb", size), size, col))
    alto = sum(int(sz * 1.12) for _, _, sz, _ in fs)
    assert alto <= y1 - y0 - 20, (lineas, alto, y1 - y0)
    y = (y0 + y1) / 2 - alto / 2
    for s, f, sz, col in fs:
        d.text(((W - f.getlength(s)) / 2, y - sz * 0.10), s, font=f, fill=col + (255,)); y += int(sz * 1.12)
    return img


BL = (255, 255, 255)

# ---------- descargo (3 renglones de 40 px, x 60–≤950) ----------
LIN_DESC = ["Roccé no tiene relación con los jugadores,", "las federaciones de España e Italia ni la",
            "Copa Davis (ITF)."]
assert max(fuente("inter_m", 40).getlength(s) for s in LIN_DESC) + 60 <= 950
DESC_T = capa_texto(LIN_DESC, "inter_m", 40, color=(236, 236, 236), sombra=0.9, radio_sombra=8, alinear="l", ancho=W,
                    interlinea=1.15)
_a = np.array(DESC_T)[..., 3]; _ys = np.nonzero((_a > 120).any(axis=1))[0]
DESC_Y0, DESC_Y1 = int(_ys.min()), int(_ys.max())          # renglones dentro de la capa
DESC = fondo_suave(DESC_T)                                   # placa difusa: se lee sobre canchas, tribunas y remeras
Y_DESC = 1300 - DESC_Y0                                      # texto de y 1300 a ≈1438
Y_DESC_ALTO = 1140 - DESC_Y0                                 # D1: por arriba de la ensaladera (la copa empieza en y≈1340)

# placa opaca del descargo en D2: tapa «VAMOS! 👏🇪🇸» entero
PX0, PY0, PX1, PY1 = 30, 1300 - 26, 1050, Y_DESC + DESC_Y1 + 26
assert PX0 <= VAMOS[0] - 14 and PX1 >= 780 + 14 and PY0 <= VAMOS[1] - 14 and PY1 >= VAMOS[3] + 14, (PY0, PY1)
PLACA = Image.new("RGBA", (W, H), (0, 0, 0, 0))
_sh = Image.new("RGBA", (W, H), (0, 0, 0, 0))
ImageDraw.Draw(_sh).rounded_rectangle([PX0, PY0 + 8, PX1, PY1 + 8], radius=18, fill=(0, 0, 0, 110))
PLACA = Image.alpha_composite(PLACA, _sh.filter(ImageFilter.GaussianBlur(12)))
ImageDraw.Draw(PLACA).rounded_rectangle([PX0, PY0, PX1, PY1], radius=18, fill=NOCHE + (255,))
PLACA.alpha_composite(DESC_T.crop((0, 0, W - 60, DESC_T.size[1])), (60, Y_DESC))   # mismo x que el descargo de las otras filas

# ---------- capas por fila ----------
# 1 · apuesta: la ensaladera con la tribuna italiana; la banda tapa la leyenda en inglés
txt(0, G_CUARTA1, banda(470, 720, [("COPA DAVIS · FINAL", 36, CEL), ("ITALIA GANÓ LAS ÚLTIMAS 3.", 80, BL)], LEY_D1),
    y=0, x=0, sale=False)
txt(G_CUARTA1, T0["r2"], banda(470, 720, [("COPA DAVIS · FINAL", 36, CEL), ("¿CUARTA SEGUIDA?", 100, CEL)], LEY_D1),
    y=0, x=0, sale=False)
txt(0, T0["r2"], DESC, y=Y_DESC_ALTO, x=60, sale=False)
# 2 · el rival
txt(T0["r2"], T0["r3"], titular(["ENFRENTE: ESPAÑA."], size=96), y=1075, pop=1.1)
txt(T0["r2"], T0["r3"], PLACA, y=0, x=0, sale=False)
# 3–4 · evidencia de España (la semi, sin nombrar al rival)
txt(T0["r3"], T0["r4"], banda(445, 640, [("JÓDAR: 6-2, 7-5.", 92, BL)], LEY_D3), y=0, x=0, sale=False)
txt(T0["r4"], T0["r5"], banda(452, 662, [("ALCARAZ: 6-2, 6-1.", 92, BL)], LEY_D4), y=0, x=0, sale=False)
# 5 · sube: la banda tapa también la marca «World Tennis»
txt(T0["r5"], T0["r6"], banda(262, 482, [("ESPAÑA, A LA FINAL.", 84, BL), ("EN LA SEMI, NI UN SET PERDIDO.", 54, CEL)], WT),
    y=0, x=0, sale=False)
# 6 · pregunta 2
txt(T0["r6"], T0["r7"], titular(["¿Y ITALIA?"], size=120, clave=0), y=420, pop=1.12)
# 7 · pista: el festejo desmedido (banda sobre la marca «World Tennis»)
txt(T0["r7"], T0["r8"], banda(262, 412, [("ASÍ FESTEJÓ.", 92, BL)], WT), y=0, x=0, sale=False)
# 8 · giro: la copa sigue en el pedestal
txt(T0["r8"], T0["r9"], fondo_suave(titular(["LA COPA SIGUE AHÍ."], size=92), alfa=0.45), y=760, pop=1.0, sale=False)
txt(G_Y, T0["r9"], fondo_suave(titular(["Y CASI SE QUEDA AFUERA."], size=84, clave=0), alfa=0.55), y=872, pop=1.15, sale=False)
txt(T0["r8"], T0["r9"], DESC, y=Y_DESC_ALTO, x=60, sale=False)
# 9 · cobro: el dobles definió la serie (banda sobre la leyenda de la franja media)
txt(T0["r9"], G_ARRANC, banda(830, 1126, [("IBA 1-1.", 84, BL), ("SE DEFINIÓ EN EL DOBLES.", 64, BL)], LEY_D5),
    y=0, x=0, sale=False)
txt(G_ARRANC, T0["r10"], banda(830, 1126, [("ARRANCARON PERDIENDO:", 58, BL), ("3-6, 6-1, 7-6 (4).", 92, CEL)],
                               LEY_D5), y=0, x=0, sale=False)
# 10 · reenganche
txt(T0["r10"], T0["r11"], chico("HOY · 11:00 (ARG) · LA FINAL"), y=286)
txt(T0["r10"], G_CUARTA2, titular(["ESPAÑA: 4 SETS A 0.", "ITALIA: SE SALVÓ EN EL TIE-BREAK."], size=64), y=336)
txt(G_CUARTA2, T0["r11"], titular(["¿CUARTA SEGUIDA?"], size=104, clave=0), y=340, pop=1.12)
txt(T0["r10"], T0["r11"], PLACA, y=0, x=0, sale=False)
# descargo con placa difusa en el resto de las filas con video
for k0, k1 in (("r3", "r8"), ("r9", "r10")):
    txt(T0[k0], T0[k1], DESC, y=Y_DESC, x=60, sale=False)
# 11 · firma
PL = placa_firma("so f★cking close.")
txt(T0["r11"], N, PL, y=0, x=0, sale=False, entra=2)
txt(T0["r11"], N, DESC, y=Y_DESC, x=60, sale=False)
# crédito arriba a la izquierda (la marca oficial de la Copa Davis está arriba a la derecha); va al final: queda sobre las bandas
txt(0, T0["r11"], rotulo_fuente("Video: Copa Davis"), y=252, x=60, sale=False)


# ---------- sonido ----------
def sonido(x, dur):
    rng = np.random.default_rng(29)
    x += np.convolve(rng.normal(0, 1, len(x)), np.ones(80) / 80, "same") * 0.010
    dron(x, 0.0, T0["r6"], f=46, g=0.035)
    colchon(x, 0.0, T0["r2"], [110.0, 138.6, 164.8], 0.08, ataque=0.3, suelta=0.1)
    for t_ in np.arange(0.0, T0["r2"], 0.5): golpe(x, t_, 0.15, f0=50, caida=0.17)       # pulso de la apuesta
    golpe(x, G_CUARTA1, 0.28, f0=46, caida=0.35); brillo(x, G_CUARTA1 + 0.02, 0.04)
    golpe(x, T0["r2"], 0.30, f0=48, caida=0.30)
    for t_ in np.arange(T0["r2"] + 0.5, T0["r3"], 0.5): golpe(x, t_, 0.12, f0=50, caida=0.15)
    golpe(x, T0["r3"] + 0.05, 0.26, f0=52, caida=0.22); tic(x, T0["r3"] + 0.35, 0.10)
    golpe(x, T0["r4"] + 0.05, 0.26, f0=52, caida=0.22); tic(x, T0["r4"] + 0.35, 0.10)
    for t_ in np.arange(T0["r4"] + 0.5, T0["r5"], 0.25): golpe(x, t_, 0.10, f0=54, caida=0.11)
    golpe(x, T0["r5"], 0.32, f0=46, caida=0.4)
    colchon(x, T0["r5"], T0["r6"], [146.8, 185.0, 220.0, 293.7], 0.14, ataque=0.2, suelta=0.15)
    # ¿y Italia?: sube
    barrido(x, T0["r6"] - 0.25, 0.30, 0.06, 2400, 300)
    golpe(x, T0["r6"], 0.30, f0=44, caida=0.30)
    for t_ in np.arange(T0["r6"], T0["r7"], 0.125): golpe(x, t_, 0.09 + 0.05 * (t_ - T0["r6"]) / DD["r6"], f0=56, caida=0.08)
    colchon(x, T0["r7"], T0["r8"] - 0.25, [164.8, 207.7, 246.9, 329.6], 0.08, ataque=0.15, suelta=0.1)
    golpe(x, T0["r7"], 0.30, f0=46, caida=0.30)
    # giro: casi silencio, después el golpe grave en «afuera»
    i0, i1 = int((T0["r8"] - 0.25) * SR), int((G_AFUERA - 0.01) * SR); x[i0:i1] *= 0.12
    dron(x, T0["r8"], T0["r9"], f=41, g=0.07)
    golpe(x, G_AFUERA, float(os.environ.get("G_AFUERA", 0.30)), f0=38, caida=0.6); brillo(x, G_AFUERA + 0.02, 0.04)
    # cobro
    golpe(x, T0["r9"], 0.30, f0=46, caida=0.35)
    for t_ in np.arange(T0["r9"] + 0.5, T0["r10"], 0.5): golpe(x, t_, 0.12, f0=50, caida=0.15)
    tic(x, G_ARRANC, 0.12)
    colchon(x, T0["r9"], T0["r10"], [130.8, 164.8, 196.0, 261.6], 0.15, ataque=0.25, suelta=0.1)
    # reenganche
    golpe(x, T0["r10"], 0.30, f0=46, caida=0.35)
    for t_ in np.arange(T0["r10"], T0["r11"], 0.25): golpe(x, t_, 0.10, f0=52, caida=0.10)
    barrido(x, T0["r10"] + 0.6, DD["r10"] - 0.65, 0.05, 300, 2400)
    golpe(x, G_CUARTA2, 0.26, f0=46, caida=0.3)
    colchon(x, T0["r10"], T0["r11"], [146.8, 185.0, 220.0], 0.09, ataque=0.2, suelta=0.1)
    golpe(x, T0["r11"], 0.4, f0=46, caida=0.5); brillo(x, T0["r11"] + 0.05, 0.07)
    colchon(x, T0["r11"], dur, [110.0, 164.8, 220.0, 277.2], 0.04, ataque=0.1, suelta=0.4)


voces = [(T0[k] + o, leer_wav(os.path.join(VOZ, f"{v}.wav"))) for k, _, v, o in FILAS if v]
for (k, d, v, o), (tv, va) in zip([f for f in FILAS if f[2]], voces):
    assert tv + len(va) / SR <= T0[k] + d + 1e-3, f"la voz {v} no entra en {k}"
print("duración", DUR, T0)
if os.environ.get("SOLO_AUDIO"):
    dur = N / FPS; x = lienzo(dur); sonido(x, dur)
    nivel, (vv, ff) = mezclar(x, voces, dur, salida, techo=0.8)
    rel = [round(20 * np.log10((np.sqrt((vv[int(t_ * SR):int(t_ * SR) + len(a_)] ** 2).mean()) + 1e-12) /
                               (np.sqrt((ff[int(t_ * SR):int(t_ * SR) + len(a_)] ** 2).mean()) + 1e-12)), 1) for t_, a_ in voces]
    print("SOLO_AUDIO", nivel, rel); sys.exit()
render(salida, N, SEG, T, sonido, voces, techo=0.8)
import json as _json
_json.dump({"capital_com": [{"cuadro": c, "puntaje": p, "x": x, "y": y} for c, p, x, y in REG_CAPITAL]},
           open(salida + ".capital.json", "w"), ensure_ascii=False)
