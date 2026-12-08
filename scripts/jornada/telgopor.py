# Reel Roccé Life J30-B «Telgopor» (jornada 30/11/2026, GP de Qatar). Guion v02 de Fede (piezas/JORNADA_2026-11-30/
# 06_fede_guiones_v02.md, rama original) con las mediciones de Pedro (08 y 09). Sin voz. Se produce, pero no se libera sin el
# ok de FOM.
# Apuesta (mismo equipo, una sola punta) → largada rueda con rueda → parada en boxes: ¿sale adelante? → algo no sale →
# giro: lo que le costó la punta fue un pedazo de telgopor → la radio de Russell lo cobra («first lap… polystyrene
# everywhere») → Antonelli gana, Russell 2° → reenganche: ¿se desquita en Abu Dabi? → placa.
# Cambios de Pedro sobre el guion (para Roma):
#   - fila 4 («RUSSELL, ADELANTE.») sale: ninguna toma muestra a Russell 1° de forma identificable (rama prevista por Fede);
#   - fila 3 sale y la 2 pasa a LA 11,8–13,2: ahí van rueda con rueda (12,5–12,8) y no hay restos en cuadro (solo chispas),
#     así que la fila 3 sin texto repetía la misma cámara a bordo sin dar pista;
#   - fila 5 arranca en TE 2,80 (la leyenda «This cost George P1» dura hasta 2,72);
#   - fila 8 se estira a 3,2 s: la frase de la radio va de RA 9,2 («First») a ≈12,2 («everywhere.»); en RA 8,6–11,2 no
#     entraba «polystyrene».
# Clips (@f1, TikTok oficial; marca F1 intacta arriba a la izquierda):
#   LA …239446 largada (leyenda 144,408–936,558 hasta 6,18) · TE …265814 telgopor (leyenda 191,1316–855,1383 hasta 2,72)
#   RA …384451 radio y corralito (subtítulos de la otra voz en ≈170,430–900,640 en 21–23,6) · PO …737238 podio.
# Audio: el de LA y TE trae relato en inglés de punta a punta (qc/transcr_f1.txt) y el del podio tiene armónicos que pueden ser
# música: van solo diseño sintetizado (con un motor sintetizado en las filas 1–2) y la radio real de Russell (RA 9,1–12,3).
# v03 (30/11): fila 2 sin «LARGADA:» (doc 31, cambio 2, y doc 32). B_VERSION=v02 reproduce la v02.
# Uso: python3 scripts/jornada/telgopor.py SALIDA.mp4
import sys, os, json
sys.path.insert(0, os.path.dirname(__file__))
from historia import *

CL = os.path.join(RAIZ, "TRABAJO/jornada5/clips")
LA = os.path.join(CL, "7713633702047239446.mp4")
TE = os.path.join(CL, "7713645751779265814.mp4")
RA = os.path.join(CL, "7713682416149384451.mp4")
PO = os.path.join(CL, "7713687579341737238.mp4")
salida = sys.argv[1]

LEY_LA = (144, 408, 936, 558)
SUB_RA = (170, 430, 900, 640)
BL = (255, 255, 255)

FILAS = [("r1", 1.60), ("r2", 1.40), ("r5", 1.40), ("r6", 2.20), ("r7", 2.40), ("r8", 3.20), ("r9", 2.40), ("r10", 2.60),
         ("r11", 1.20)]
T0 = {}
t = 0.0
for k, d in FILAS:
    T0[k] = round(t, 3); t += d
DUR = round(t, 3)
N = cs(DUR)
RA0 = 9.10                                    # radio: RA 9,10 cae en T0["r8"]
SEG = [
    seg(T0["r1"], T0["r2"], clip("r1", LA, 2.0), "r1"),
    seg(T0["r2"], T0["r5"], clip("r2", LA, 11.8), "r2"),
    seg(T0["r5"], T0["r6"], clip("r5", TE, 2.80), "r5"),
    seg(T0["r6"], T0["r7"], clip("r6", TE, 7.1), "r6"),
    seg(T0["r7"], T0["r9"], clip("r7", TE, 11.8), "r7"),       # filas 7 y 8: la misma toma sin corte (TE 11,8–17,4)
    seg(T0["r9"], T0["r10"], clip("r9", PO, 4.1), "r9"),
    seg(T0["r10"], T0["r11"], clip("r10", RA, 21.0), "r10"),
    seg(T0["r11"], N, negro),
]

T = []


def txt(a, b, capa, y=0, x=None, pop=1.0, entra=0, sale=True):
    d = dict(c0=cs(a) if isinstance(a, float) else a, c1=cs(b) if isinstance(b, float) else b, capa=capa, y=y, pop=pop,
             entra=entra, sale=sale)
    if x is not None: d["x"] = x
    T.append(d)


def recolor(img, f, x, y, sub, linea):
    """pinta en celeste la subcadena `sub` de `linea` (dibujada en x, y con la fuente f) sobre la capa RGBA img."""
    i = linea.index(sub)
    m = Image.new("L", img.size, 0)
    ImageDraw.Draw(m).text((x + f.getlength(linea[:i]), y), sub, font=f, fill=255)
    a = np.array(img); mm = np.array(m) > 0
    a[mm, :3] = CEL
    return Image.fromarray(a, "RGBA")


# v04 (30/11): letras en x ≤ 950 (regla de la casa del doc 04: a la derecha, desde ≈ y 1000, van los botones de Instagram).
# Con ancho 900 centrado, seis textos llegaban a x 965–985, cuatro de ellos en y 1308–1500. B_VERSION=v02/v03 reproduce esas.
B_VERSION = os.environ.get("B_VERSION", "v04")
ANCHO_T = 900 if B_VERSION in ("v02", "v03") else 816


def titular_c(lineas, size=96, celeste=None, ancho=None):
    """como titular(), pero `celeste` = {índice de línea: subcadena} pinta solo esa parte en celeste."""
    fk = "disp_xb"
    ancho = ancho or ANCHO_T
    while max(fuente(fk, size).getlength(l) for l in lineas) > ancho: size -= 2
    img = capa_texto(lineas, fk, size, sombra=0.8, radio_sombra=14)
    f = fuente(fk, size); lh = int(size * 1.08)
    for i, sub in (celeste or {}).items():
        img = recolor(img, f, (W - f.getlength(lineas[i])) / 2, 14 + i * lh, sub, lineas[i])
    return img


def grande(lineas, celeste=None, size=96):
    return fondo_suave(titular_c(lineas, size=size, celeste=celeste), alfa=0.30, pad=22)


def banda(y0, y1, lineas, tapa=None):
    """banda azul noche opaca a todo el ancho (como davis.py): lineas = [(texto, size, color, subcadena celeste o None)].
    Si `tapa` = (x0, y0, x1, y1), comprueba ≥ 14 px de margen vertical."""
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
    for s, size, col, sub in lineas:
        while fuente("disp_xb", size).getlength(s) > min(860, ANCHO_T): size -= 2
        fs.append((s, fuente("disp_xb", size), size, col, sub))
    alto = sum(int(sz * 1.12) for _, _, sz, _, _ in fs)
    assert alto <= y1 - y0 - 20, (lineas, alto, y1 - y0)
    y = (y0 + y1) / 2 - alto / 2
    for s, f, sz, col, sub in fs:
        x = (W - f.getlength(s)) / 2
        d.text((x, y - sz * 0.10), s, font=f, fill=col + (255,))
        if sub:
            img = recolor(img, f, x, y - sz * 0.10, sub, s); d = ImageDraw.Draw(img)
        y += int(sz * 1.12)
    return img


def credito_derecha(s):
    c = rotulo_fuente(s)
    bb = c.getbbox()
    if bb is None:                            # sin crédito (regla del 30/11): capa vacía con el ancho que tenía
        bb = capa_texto([s], "inter_sb", 28, color=(235, 235, 235), sombra=0.7, radio_sombra=6, alinear="l", ancho=600).getbbox()
    return c.crop((0, 0, bb[2] + 2, c.size[1]))


Y_G = 360                                     # titulares arriba
Y_CAB = 1290                                  # filas a bordo: el texto va sobre el habitáculo (la acción está arriba)
G_PUNTA = 0.70
G_SALE = T0["r5"] + 0.70
G_LO = T0["r7"] + 0.30
G_TEL = T0["r7"] + 1.30
G_V1 = T0["r8"] + (9.15 - RA0)                # «First» ≈ RA 9,15 (subtítulo oficial en 9,2)
G_POLI = T0["r8"] + (11.32 - RA0)             # «polystyrene» ≈ RA 11,32 (subtítulo en 11,4)

# 1 · apuesta: la banda tapa «Close call between the Mercedes duo!»
CAB = ("GP DE QATAR · RUSSELL VS. ANTONELLI", 36, CEL, None)
txt(0.0, G_PUNTA, banda(380, 600, [CAB, ("MISMO EQUIPO.", 100, BL, None)], LEY_LA), y=0, x=0, sale=False)
txt(G_PUNTA, T0["r2"], banda(380, 600, [CAB, ("UNA SOLA PUNTA.", 100, CEL, None)], LEY_LA), y=0, x=0, sale=False)
# 2 · largada
if B_VERSION == "v02":
    txt(T0["r2"], T0["r5"], grande(["LARGADA:", "RUEDA CON RUEDA."], {1: "RUEDA CON RUEDA."}), y=Y_CAB, pop=1.08)
else:
    # v03 (Roma, doc 31, cambio 2; Pepe, doc 32: ninguna fuente pone la pelea en la largada ni en la vuelta 1): sale
    # «LARGADA:» y «RUEDA CON RUEDA.» queda solo, en el mismo renglón (y + una línea) y con los mismos tiempos
    _sz = 96
    while max(fuente("disp_xb", _sz).getlength(l) for l in ["LARGADA:", "RUEDA CON RUEDA."]) > ANCHO_T: _sz -= 2
    txt(T0["r2"], T0["r5"], grande(["RUEDA CON RUEDA."], {0: "RUEDA CON RUEDA."}, size=_sz), y=Y_CAB + int(_sz * 1.08), pop=1.08)
# 5 · gran pregunta
txt(T0["r5"], G_SALE, grande(["PARADA EN BOXES."]), y=Y_CAB, pop=1.08)
txt(G_SALE, T0["r6"], grande(["¿SALE ADELANTE?"], {0: "¿SALE ADELANTE?"}, size=104), y=Y_CAB, pop=1.10)
# 6 · en contra
txt(T0["r6"], T0["r7"], grande(["ALGO NO SALE."], {0: "NO SALE."}, size=104), y=Y_G, pop=1.08)
# 7 · giro: 0,3 s sin texto
txt(G_LO, G_TEL, grande(["LO QUE LE COSTÓ", "LA PUNTA:"], size=100), y=Y_G, pop=1.08)
txt(G_TEL, T0["r8"], grande(["UN PEDAZO DE", "TELGOPOR."], {1: "TELGOPOR."}, size=112), y=Y_G, pop=1.14, sale=False)
# 8 · pista cobrada: la radio
txt(T0["r8"], T0["r9"], fondo_suave(capa_texto(["RADIO DE RUSSELL"], "disp_b", 40, color=CEL, sombra=0.85,
                                               radio_sombra=10), alfa=0.30, pad=16), y=Y_G - 30, sale=False)
txt(G_V1, G_POLI, grande(["“VUELTA 1…”"], size=104), y=Y_G + 40, pop=1.08)
txt(G_POLI, T0["r9"], grande(["“…TELGOPOR", "POR TODOS LADOS.”"], {0: "TELGOPOR"}, size=96), y=Y_G + 40, pop=1.10,
    sale=False)
# 9 · resolución
# v02 (Roma, doc 14): el bloque baja de y≈1450–1620 a un borde inferior ≤ 1500; sigue debajo de las caras (≤ 720)
C_POD = grande(["ANTONELLI GANA.", "RUSSELL, 2°."], {1: "2°"}, size=96)
_al = np.asarray(C_POD)[..., 3] if C_POD.mode == "RGBA" else None
_filas = np.where((_al > 200).any(1))[0] if _al is not None else np.array([C_POD.size[1] - 1])
Y_POD = 1496 - int(_filas[-1])                 # última fila de letra opaca en y = 1496
print("podio: capa", C_POD.size, "letras", int(_filas[0]), "-", int(_filas[-1]), "→ y", Y_POD, "visible", Y_POD + int(_filas[0]), "-", Y_POD + int(_filas[-1]))
txt(T0["r9"], T0["r10"], C_POD, y=Y_POD, sale=False)   # abajo: arriba tapa las caras al empezar el plano
# 10 · reenganche: la banda tapa los subtítulos de la otra voz
txt(T0["r10"], T0["r11"], banda(390, 700, [("ÚLTIMA CARRERA · DOM 06/12", 36, CEL, None),
                                            ("¿SE DESQUITA", 100, BL, "¿SE DESQUITA"), ("EN ABU DABI?", 100, BL, None)],
                                 SUB_RA), y=0, x=0, sale=False)
# 11 · firma
txt(T0["r11"], N, placa_firma("GIVE HISTORY YOUR NAME."), y=0, x=0, sale=False, entra=2)
# crédito arriba a la derecha (la marca F1 está arriba a la izquierda), en todas las filas con video
CRED = credito_derecha("Video: Formula 1")
txt(0.0, T0["r11"], CRED, y=252, x=W - 60 - CRED.size[0], sale=False)


# ---------- sonido ----------
def env(a, puntos):
    t = np.arange(len(a)) / SR
    xs, gs = zip(*puntos)
    return a * np.interp(t, xs, gs)


def motor(x, t0, t1, curva, g=0.05):
    """motor sintetizado: serie armónica (1/k) sobre una f0 que sigue `curva` = [(s, Hz), ...] en segundos absolutos,
    con ruido filtrado y saturación suave. Bajo, de fondo: es textura, no protagonista."""
    i0, i1 = int(t0 * SR), int(t1 * SR)
    tt = np.arange(i0, i1) / SR
    f0 = np.interp(tt, *zip(*curva))
    fase = 2 * np.pi * np.cumsum(f0) / SR
    s = sum(np.sin(k * fase) / k for k in range(1, 13))
    rng = np.random.default_rng(int(t0 * 100))
    s += np.convolve(rng.normal(0, 1, len(s)), np.ones(12) / 12, "same") * 0.35
    s = np.tanh(1.6 * s) / 1.6
    n = int(0.06 * SR)
    e = np.ones(len(s)); e[:n] = np.linspace(0, 1, n); e[-n:] = np.linspace(1, 0, n)
    x[i0:i1] += s * e * g


# v02: la radio pasa a «voz» para que el diseño baje solo debajo de ella (v01: radio/fondo 5,2 dB en 9,0–12,2; Roma pide 10–15)
RADIO = [(T0["r8"], env(audio_clip(RA, RA0, 3.20, gan=1.0, fade=0.02), [(0, 1.0), (3.0, 1.0), (3.2, 0.0)]))]
EXTRA = [(T0["r10"], audio_clip(RA, 21.0, 2.60, gan=0.30, fade=0.08))]
DUCK = float(os.environ.get("DUCK", 8)); ANTICIPO = float(os.environ.get("ANTICIPO", 0.03))


def sonido(x, dur):
    rng = np.random.default_rng(31)
    x += np.convolve(rng.normal(0, 1, len(x)), np.ones(80) / 80, "same") * 0.006
    # 1–2 · motores: pasada (doppler) en la apuesta y a bordo con cambios de marcha
    motor(x, 0.0, T0["r2"], [(0.0, 600), (0.55, 640), (0.85, 520), (1.6, 500)], g=0.05)
    motor(x, T0["r2"], T0["r5"] + 0.15, [(T0["r2"], 560), (T0["r2"] + 0.55, 660), (T0["r2"] + 0.57, 540),
                                          (T0["r2"] + 1.15, 650), (T0["r2"] + 1.17, 545), (T0["r5"] + 0.15, 600)], g=0.06)
    dron(x, 0.0, T0["r7"], f=46, g=0.03)
    golpe(x, 0.0, 0.30, f0=48, caida=0.35)
    golpe(x, G_PUNTA, 0.26, f0=46, caida=0.30)
    for t_ in np.arange(0.0, T0["r2"], 0.40): tic(x, t_, 0.05)
    golpe(x, T0["r2"], 0.24, f0=50, caida=0.25)
    golpe(x, T0["r2"] + 1.25, 0.30, f0=44, caida=0.35)                   # el roce y las chispas (LA 13,05)
    # 5 · la pregunta: el pulso sube
    barrido(x, T0["r5"] - 0.30, 0.30, 0.05, 300, 2400)
    golpe(x, T0["r5"], 0.26, f0=48, caida=0.30)
    for j, t_ in enumerate(np.arange(T0["r5"], T0["r6"], 0.35)): golpe(x, t_, 0.09 + 0.015 * j, f0=52, caida=0.12)
    golpe(x, G_SALE, 0.28, f0=46, caida=0.30)
    # 6 · en contra: tics que se aceleran
    golpe(x, T0["r6"], 0.26, f0=46, caida=0.30)
    dron(x, T0["r6"], T0["r7"], f=49, g=0.05)
    barrido(x, T0["r6"] + 0.2, T0["r7"] - T0["r6"] - 0.5, 0.035, 200, 1800)        # sube la tensión hasta el giro
    t_, paso = T0["r6"], 0.40
    while t_ < T0["r7"] - 0.30:
        tic(x, t_, 0.10); golpe(x, t_, 0.12, f0=56, caida=0.09); t_ += paso; paso = max(0.12, paso * 0.86)
    barrido(x, T0["r7"] - 0.45, 0.42, 0.05, 300, 2600)
    # 7 · giro: casi silencio 0,3 s y golpe grave
    i0, i1 = int(T0["r7"] * SR), int(G_LO * SR); x[i0:i1] *= 0.10
    golpe(x, G_LO, 0.30, f0=38, caida=0.6); brillo(x, G_LO + 0.02, 0.05)
    golpe(x, G_TEL, 0.30, f0=40, caida=0.5)
    dron(x, G_LO, T0["r9"], f=41, g=0.04)
    # 8 · la radio manda: casi nada debajo
    golpe(x, G_POLI, 0.14, f0=44, caida=0.3)
    # 9 · resolución
    golpe(x, T0["r9"], 0.30, f0=46, caida=0.35)
    colchon(x, T0["r9"], T0["r10"], [146.8, 185.0, 220.0, 293.7], 0.10, ataque=0.15, suelta=0.15)
    # 10 · reenganche
    golpe(x, T0["r10"], 0.28, f0=46, caida=0.35)
    for t_ in np.arange(T0["r10"], T0["r11"], 0.25): golpe(x, t_, 0.09, f0=52, caida=0.10)
    colchon(x, T0["r10"], T0["r11"], [130.8, 164.8, 196.0], 0.08, ataque=0.2, suelta=0.1)
    golpe(x, T0["r11"], 0.36, f0=46, caida=0.5); brillo(x, T0["r11"] + 0.05, 0.06)
    colchon(x, T0["r11"], dur - 0.05, [110.0, 164.8, 220.0, 277.2], 0.04, ataque=0.1, suelta=0.4)


print("duración", DUR, T0)
if os.environ.get("SOLO_AUDIO"):                   # ajustar la mezcla sin componer el video
    from reel import mezcla
    print(json.dumps(mezcla(sonido, RADIO, DUR, os.environ["SOLO_AUDIO"], 0.8, EXTRA, DUCK, 1.0, ANTICIPO, True)))
    sys.exit(0)
render(salida, N, SEG, T, sonido, RADIO, techo=0.8, extra_audio=EXTRA, duck_db=DUCK, anticipo=ANTICIPO, corregir=True)
