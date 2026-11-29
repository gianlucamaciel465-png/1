# Reel Roccé Life J30-C «El capitán» (jornada 30/11/2026, Copa Davis). Guion v02 de Fede (piezas/JORNADA_2026-11-30/
# 06_fede_guiones_v02.md) con la revisión de Roma (05) y las mediciones de Pedro (08). Sin voz.
# Apuesta desde el cuadro 0 (Musetti se va a caer en este punto: ¿quién va a ir a verlo?) → 5 golpes del mismo punto con
# saltos en el impacto → el 6.° sigue sin corte hasta la caída → piso, alguien de rojo: «¿SU RIVAL?» (pista: el rojo de
# España) → giro: «NO. DAVID FERRER. / EL CAPITÁN DE ESPAÑA.» → se levantó y le ganó a España → Alcaraz empata: se define en
# el dobles (reenganche hacia J30-A) → placa «GIVE HISTORY YOUR NAME.».
# Clips (© Copa Davis, cuenta oficial de TikTok; marcas oficiales intactas):
#   FE …687190 «David Ferrer checked in on Lorenzo Musetti after his fall» (leyenda 0–3: no se usa ese tramo)
#   MU …362710 (leyenda 0–3) · AL …934018 (720p, leyenda 0–5).
# v02 (doc 10 de Roma): giro en FE 27,7 y AL desde 9,68. Textos y tiempos de salida, iguales.
# Carteles: «betsson» en los LED de FE 22,2–32,5 (izquierda del cuadro; scripts/jornada/marca_apuestas.py). Corte de FE 21,90
# a 23,00 y piso + giro en la ventana x 301–1079, y 330–1716 de la fuente (≈1,39×), que lo deja afuera.
# Audio: el del clip FE (golpes reales y tribuna; espectrograma sin música) en las filas 1–4 y MU en la 5, más diseño
# sintetizado. AL va solo con diseño.
# Uso: python3 scripts/jornada/capitan.py SALIDA.mp4
import sys, os
sys.path.insert(0, os.path.dirname(__file__))
from historia import *

CL = os.path.join(RAIZ, "TRABAJO/jornada5/clips")
FE = os.path.join(CL, "7713654832107687190.mp4")
MU = os.path.join(CL, "7713651418313362710.mp4")
AL = os.path.join(CL, "7713682392610934018.mp4")
salida = sys.argv[1]

# golpes de Musetti (transitorios del audio de FE, confirmados en cuadro): cada salto muestra la preparación y el impacto
GOLPES = [4.62, 7.24, 10.27, 12.68, 15.10]
DG = 0.77
ZOOM, CX, CY = 1.385, 0.6389, 0.5328          # ventana x 301–1079, y 330–1716 (cartel en x < 290 en todo el tramo)
GIRO_FE = float(os.environ.get("GIRO_FE", 27.7))   # v02 (Roma, doc 10): en FE 28,0 (salida 10,70) el de rojo ya tiene cabeza
                                                    # y torso adentro de la ventana; la ventana termina en FE 30,3 y el cartel
                                                    # entra en ≈30,8
AL0 = 9.68                                          # v02: primer cuadro después del corte de AL (9,667); antes, Alcaraz detrás del camarógrafo

T0 = {"g1": 0.0}
for i in range(1, 5): T0[f"g{i + 1}"] = round(i * DG, 3)
T0["r2"] = round(5 * DG, 3)                   # 6.° golpe: FE 18,35 sin corte hasta 21,90 (caída)
T0["r3"] = 7.40                               # piso FE 23,0–26,0 (ventana)
T0["r4"] = 10.40                              # giro FE 27,7–30,3 (ventana)
T0["r5"] = 13.00                              # MU 4,6–6,2
T0["r6"] = 14.60                              # AL 9,68–12,48 (Alcaraz con el banco, sin tapar)
T0["r7"] = 17.40                              # placa
DUR = 18.60
N = cs(DUR)
FE6 = 18.35
assert abs((T0["r3"] - T0["r2"]) - (21.90 - FE6)) < 0.02

SEG = []
for i, h in enumerate(GOLPES):
    k = f"g{i + 1}"; k1 = f"g{i + 2}" if i < 4 else "r2"
    SEG.append(seg(T0[k], T0[k1], clip(k, FE, round(h - 0.62, 3)), k))
SEG += [
    seg(T0["r2"], T0["r3"], clip("r2", FE, FE6), "r2"),
    seg(T0["r3"], T0["r4"], clip("r3", FE, 23.0, zoom=ZOOM, cx=CX, cy=CY), "r3"),
    seg(T0["r4"], T0["r5"], clip("r4", FE, GIRO_FE, zoom=ZOOM, cx=CX, cy=CY), "r4"),
    seg(T0["r5"], T0["r6"], clip("r5", MU, 4.6), "r5"),
    seg(T0["r6"], T0["r7"], clip("r6", AL, AL0), "r6"),
    seg(T0["r7"], N, negro),
]

T = []


def txt(a, b, capa, y=0, x=None, pop=1.0, entra=0, sale=True):
    d = dict(c0=cs(a) if isinstance(a, float) else a, c1=cs(b) if isinstance(b, float) else b, capa=capa, y=y, pop=pop,
             entra=entra, sale=sale)
    if x is not None: d["x"] = x
    T.append(d)


def chico(s, color=CEL, size=40):
    while fuente("disp_b", size).getlength(s) > 860: size -= 1
    return capa_texto([s], "disp_b", size, color=color, sombra=0.85, radio_sombra=10)


def grande(lineas, clave, size=104):
    return fondo_suave(titular(lineas, size=size, clave=clave), alfa=0.30, pad=22)


G_PREG = 2.30
G_SU = 7.50
G_NO = T0["r4"] + 0.30
G_CAP = 11.70
G_DOB = 16.00
Y_G = 360                                     # titulares en el tercio de arriba (la jugada pasa abajo)

# 1–2 · apuesta y caída
txt(0.0, T0["r4"], chico("COPA DAVIS · FINAL · ITALIA–ESPAÑA"), y=300, sale=False)
txt(0.0, G_PREG, grande(["MUSETTI", "SE VA A CAER", "EN ESTE PUNTO."], 1), y=Y_G, sale=False)
txt(G_PREG, G_SU, grande(["¿QUIÉN VA A", "IR A VERLO?"], 1), y=Y_G, pop=1.08)
# 3 · pista: el rojo de España
txt(G_SU, T0["r4"], grande(["¿SU RIVAL?"], 0, size=124), y=Y_G + 30, pop=1.10)
# 4 · giro: 0,3 s sin ningún texto
txt(G_NO, T0["r5"], grande(["NO.", "DAVID FERRER."], 1, size=112), y=Y_G, pop=1.12, sale=False)
txt(G_CAP, T0["r5"], grande(["EL CAPITÁN DE ESPAÑA."], None, size=72), y=Y_G + 270, pop=1.06, sale=False)
# 5 · resultado
txt(T0["r5"], T0["r6"], grande(["SE LEVANTÓ…", "Y LE GANÓ A ESPAÑA."], 1, size=92), y=Y_G, sale=False)
txt(T0["r5"], T0["r6"], chico("6-7, 6-2, 6-1 · ITALIA 1-0", color=(255, 255, 255), size=44), y=Y_G + 250, sale=False)
# 6 · reenganche
txt(T0["r6"], G_DOB, grande(["AL RATO, ALCARAZ", "EMPATA: 1-1."], None, size=92), y=Y_G)
txt(G_DOB, T0["r7"], grande(["SE DEFINE", "EN EL DOBLES.", "¿QUIÉN LA CIERRA?"], 1, size=92), y=Y_G, pop=1.08, sale=False)
# 7 · firma
txt(T0["r7"], N, placa_firma("GIVE HISTORY YOUR NAME."), y=0, x=0, sale=False, entra=2)
# crédito arriba a la izquierda, en todas las filas con video
txt(0.0, T0["r7"], rotulo_fuente("Video: Copa Davis"), y=252, x=60, sale=False)


# ---------- sonido ----------
def env(a, puntos):
    """ganancia por tramos lineales sobre un arreglo de audio: puntos = [(s, g), ...] en segundos del arreglo."""
    t = np.arange(len(a)) / SR
    xs, gs = zip(*puntos)
    return a * np.interp(t, xs, gs)


EXTRA = []
for i, h in enumerate(GOLPES):
    EXTRA.append((T0[f"g{i + 1}"], audio_clip(FE, h - 0.62, DG, gan=1.0, fade=0.012)))
EXTRA.append((T0["r2"], audio_clip(FE, FE6, 21.90 - FE6, gan=1.0, fade=0.012)))
a3 = audio_clip(FE, 23.0, 3.0, gan=1.0, fade=0.02)
EXTRA.append((T0["r3"], env(a3, [(0, 0.9), (0.6, 0.45), (3.0, 0.40)])))           # la tribuna baja a murmullo
a4 = audio_clip(FE, GIRO_FE, 2.6, gan=1.0, fade=0.01)
EXTRA.append((T0["r4"], env(a4, [(0, 0.0), (0.30, 0.0), (0.32, 0.25), (1.2, 0.9), (2.6, 0.9)])))   # casi silencio → vuelve
EXTRA.append((T0["r5"], audio_clip(MU, 4.6, 1.6, gan=0.8, fade=0.05)))


def sonido(x, dur):
    rng = np.random.default_rng(30)
    x += np.convolve(rng.normal(0, 1, len(x)), np.ones(80) / 80, "same") * 0.006
    dron(x, 0.0, T0["r4"], f=46, g=0.03)
    # un pulso por golpe, cada vez más seguido
    for i in range(5):
        golpe(x, T0[f"g{i + 1}"] + 0.60, 0.20 + 0.03 * i, f0=50, caida=0.18)
        for t_ in np.arange(T0[f"g{i + 1}"], T0[f"g{i + 1}"] + DG, 0.38 - 0.05 * i): tic(x, t_, 0.05)
    golpe(x, G_PREG, 0.22, f0=48, caida=0.25)
    for t_ in np.arange(T0["r2"], T0["r2"] + 3.1, 0.25): golpe(x, t_, 0.09, f0=54, caida=0.09)
    golpe(x, T0["r2"] + 3.10, 0.34, f0=42, caida=0.45)                                 # la caída (FE 21,45)
    # pista: pulso grave que sube
    for j, t_ in enumerate(np.arange(T0["r3"], T0["r4"] - 0.25, 0.5)): golpe(x, t_, 0.10 + 0.025 * j, f0=46, caida=0.22)
    golpe(x, G_SU, 0.26, f0=48, caida=0.30)
    barrido(x, T0["r4"] - 0.45, 0.42, 0.05, 300, 2400)
    # giro: casi silencio 0,3 s y golpe grave suave
    i0, i1 = int(T0["r4"] * SR), int(G_NO * SR); x[i0:i1] *= 0.10
    golpe(x, G_NO, 0.30, f0=38, caida=0.6); brillo(x, G_NO + 0.02, 0.05)
    dron(x, G_NO, T0["r5"], f=41, g=0.05)                  # v02: el dron arranca con el nombre, no tapa el silencio
    golpe(x, G_CAP, 0.18, f0=44, caida=0.3)
    # resultado y reenganche
    golpe(x, T0["r5"], 0.30, f0=46, caida=0.35)
    colchon(x, T0["r5"], T0["r6"], [146.8, 185.0, 220.0, 293.7], 0.10, ataque=0.15, suelta=0.15)
    golpe(x, T0["r6"], 0.28, f0=46, caida=0.35)
    for t_ in np.arange(T0["r6"], T0["r7"], 0.25): golpe(x, t_, 0.09, f0=52, caida=0.10)
    barrido(x, G_DOB - 0.3, 0.32, 0.05, 300, 2400)
    golpe(x, G_DOB, 0.26, f0=46, caida=0.3)
    colchon(x, T0["r6"], T0["r7"], [130.8, 164.8, 196.0], 0.08, ataque=0.2, suelta=0.1)
    golpe(x, T0["r7"], 0.36, f0=46, caida=0.5); brillo(x, T0["r7"] + 0.05, 0.06)
    colchon(x, T0["r7"], dur - 0.05, [110.0, 164.8, 220.0, 277.2], 0.04, ataque=0.1, suelta=0.4)


print("duración", DUR, T0)
render(salida, N, SEG, T, sonido, [], techo=0.8, extra_audio=EXTRA)
