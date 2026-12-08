# Reel Roccé Life J07-A «Diez segundos» (jornada 07/12/2026). Guion de Fede (piezas/JORNADA_2026-12-07/02_fede_guiones.md)
# con los cambios de Roma (03). Voz oficial dirigida, modo natural (TRABAJO/j07/voz_a, scripts/jornada/voz_j07_a.tsv).
# Apuesta: el gol de Central que lo hacía campeón → Boca lo da vuelta en la última jugada (por un punto) → un mes después,
# otra vez Boca, en Rosario: ¿se la cobra? → penal de Di María → atajada de Werner → Central a la final → la frase de Di María
# («por 10 segundos le sacó la tabla anual») → reenganche: el sábado, la final contra River.
# Clips (cuentas oficiales de TikTok; marcas de agua intactas; sin crédito en pantalla, va en la descripción):
#   JF …186433 gol de Julián Fernández 07/11 (@ligaprofesional) · EV …750535 gol de Valencia 45+5' ST (@ligaprofesional)
#   BA …214792 túnel (de 2,3 en adelante solo Central) · DM …673672 penal de Di María · WE …071954 atajada de Werner
#   EM …263 Di María en la cancha después del partido (@ligaprofesional; desde 11,7 entra «City Center Online», juego online: se usa hasta 11,4) · TQ …576392 entrevista de TNT: SOLO el audio
#   (detrás hay Betano y Betwarrior: ninguna marca de apuestas puede leerse) · CO …204424 festejo de River (Correa).
# Marcas de apuestas: Boca lleva betsson en el pecho y la Bombonera lo tiene en la bandeja y en el LED. EV se usa solo hasta
# 8,4 (desde ≈9,0 entra el LED y desde 9,8 la bandeja y los pechos). El festejo de TNT (TF) no se usa: su zócalo tapa
# y 1165–1545 y la fuente es 576p.
# Uso: python3 scripts/jornada/diez_segundos.py SALIDA.mp4
import sys, os
sys.path.insert(0, os.path.dirname(__file__))
from historia import *

CL = os.path.join(RAIZ, "TRABAJO/j07/clips")
VOZ = os.path.join(RAIZ, "TRABAJO/j07/voz_a")
c_ = lambda i: os.path.join(CL, f"{i}.mp4")
JF, EV, BA = c_(7705545766651186433), c_(7705574506877750535), c_(7716354843480214792)
DM, WE, EM = c_(7716367506918673672), c_(7716377977424071954), c_(7716398522777472263)
TQ, CO = c_(7716397867094576392), c_(7716359589226204424)
salida = sys.argv[1]

# fila: (clave, fuente, desde, hasta en la salida)
T0 = dict(r1=0.0, r2=2.6, r3=3.4, r5=9.2, r6=11.6, r7=14.5, r8=17.1, r9=19.3, r10=24.7, r11=27.3)
DUR = 28.5
N = cs(DUR)
DESDE = dict(r1=(JF, 4.0), r2=(JF, 10.0), r3=(EV, 2.6), r5=(BA, 2.3), r6=(DM, 0.0), r7=(WE, 1.8), r8=(EM, 0.4),
             r9=(EM, 6.0), r10=(CO, 19.6))
orden = list(T0)
SEG = []
# EV: zoom 1,15 con el recorte desde y 240 → el marcador de la Bombonera (todavía «0-0», y 110–250) queda afuera.
# WE: zoom 1,09 desde arriba → el cartel naranja del fondo (y ≥ 1770) queda afuera.
ENC = dict(r3=dict(zoom=1.15, cy=0.56), r7=dict(zoom=1.09, cy=0.46))
for i, k in enumerate(orden[:-1]):
    src, t0 = DESDE[k]
    SEG.append(seg(T0[k], T0[orden[i + 1]], clip(k, src, t0, **ENC.get(k, {})), k))
SEG.append(seg(T0["r11"], N, negro))

T = []


def txt(a, b, capa, y=0, x=None, pop=1.0, entra=0, sale=True):
    d = dict(c0=cs(a), c1=cs(b), capa=capa, y=y, pop=pop, entra=entra, sale=sale)
    if x is not None: d["x"] = x
    T.append(d)


def chico(s, color=CEL, size=40):
    while fuente("disp_b", size).getlength(s) > 760: size -= 1
    return fondo_suave(capa_texto([s], "disp_b", size, color=color, sombra=0.85, radio_sombra=10), alfa=0.30, pad=14)


def grande(lineas, clave, size=100):
    return fondo_suave(titular(lineas, size=size, clave=clave, ancho=780), alfa=0.32, pad=22)


Y_S, Y_G = 540, 610            # debajo del sello de la LPF (x 905–1005, y 240–500)

# 1 · apuesta
txt(0.0, 2.6, chico("7/11 · ÚLTIMA FECHA DE LA TABLA ANUAL"), y=Y_S, sale=False)
txt(0.0, 2.6, grande(["ESTE GOL HACÍA", "CAMPEÓN A CENTRAL."], 1), y=Y_G, sale=False)
txt(2.6, 3.4, grande(["…HASTA QUE…"], None, size=110), y=Y_G + 40, pop=1.06, sale=False)
# 2 · la otra cancha
txt(3.4, 7.4, chico("BOCA–DEFENSA · 45+5'"), y=Y_S, sale=False)
txt(3.4, 7.4, grande(["ÚLTIMA JUGADA."], 0, size=110), y=Y_G, sale=False)
txt(7.4, 9.2, grande(["BOCA CAMPEÓN.", "POR UN PUNTO."], 1), y=Y_G, pop=1.08, sale=False)
# 3 · un mes después
txt(9.2, 11.6, chico("UN MES DESPUÉS · SEMIFINAL · EN ROSARIO"), y=Y_S, sale=False)
txt(9.2, 11.6, grande(["¿SE LA COBRA?"], 0, size=116), y=Y_G, pop=1.08, sale=False)
# 4 · evidencia
txt(11.6, 13.4, grande(["PENAL.", "DI MARÍA."], 1), y=Y_G, sale=False)
txt(13.4, 14.5, grande(["1-0."], 0, size=150), y=Y_G, pop=1.12, sale=False)
txt(14.8, 16.1, grande(["BOCA VA…"], None, size=116), y=Y_G, sale=False)
txt(16.1, 17.1, grande(["WERNER."], 0, size=140), y=Y_G, pop=1.12, sale=False)
# 5 · resolución
txt(17.1, 19.3, grande(["CENTRAL,", "A LA FINAL."], 1, size=110), y=Y_G, pop=1.08, sale=False)
# 6 · la frase (audio real de la entrevista de TNT; pregunta 0,00–3,14, respuesta 4,06–5,30)
txt(19.3, 24.7, chico("DESPUÉS DEL PARTIDO, A DI MARÍA:", color=(255, 255, 255), size=38), y=Y_S - 10, sale=False)
txt(19.3, 20.9, grande(["\"¿ES UN PLUS", "TAMBIÉN GANARLE", "A BOCA…"], None, size=84), y=Y_G, sale=False)
txt(20.9, 23.3, grande(["…QUE POR 10 SEGUNDOS", "LE SACÓ LA", "TABLA ANUAL?\""], 0, size=84), y=Y_G, sale=False)
txt(23.3, 24.7, grande(["\"SÍ, SÍ.", "DE VERDAD QUE SÍ.\""], 1, size=96), y=Y_G, pop=1.06, sale=False)
# 7 · reenganche
txt(24.7, 27.3, chico("SÁBADO 12/12 · ESTADIO ÚNICO DE LA PLATA"), y=Y_S, sale=False)
txt(24.7, 27.3, grande(["SÁBADO: LA FINAL.", "CONTRA RIVER."], 1), y=Y_G, pop=1.08, sale=False)
# 8 · firma
txt(27.3, DUR, placa_firma("GIVE HISTORY YOUR NAME."), y=0, x=0, sale=False, entra=2)


# ---------- voz ----------
def vz(k): return leer_wav(os.path.join(VOZ, f"{k}.wav"))


a6 = vz("a6"); corte6 = int(0.50 * SR)
VOCES = [(0.15, vz("a1")), (3.50, vz("a2")), (7.50, vz("a3")), (9.25, vz("a4")),
         (15.00, a6[:corte6]), (16.10, a6[corte6:]), (17.20, vz("a7")), (24.80, vz("a8"))]


# ---------- sonido ----------
def env(a, puntos):
    t = np.arange(len(a)) / SR
    xs, gs = zip(*puntos)
    return a * np.interp(t, xs, gs)


EXTRA = [
    (0.0, env(audio_clip(JF, 4.0, 2.6, gan=0.9, fade=0.02), [(0, 0.6), (1.6, 0.9), (2.6, 0.9)])),       # rugido en 1,7
    (2.6, env(audio_clip(JF, 10.0, 0.8, gan=0.9, fade=0.02), [(0, 0.5), (0.8, 0.05)])),                 # se apaga
    (3.4, env(audio_clip(EV, 2.6, 5.8, gan=1.0, fade=0.03), [(0, 0.35), (3.0, 0.6), (3.2, 1.0), (3.9, 0.9), (4.1, 0.45), (5.8, 0.45)])),  # rugido 6,6
    (9.2, audio_clip(BA, 2.3, 2.4, gan=0.35, fade=0.05)),
    (11.6, env(audio_clip(DM, 0.0, 2.9, gan=1.0, fade=0.02), [(0, 0.5), (1.6, 0.6), (1.8, 1.0), (2.9, 1.0)])),
    (14.5, env(audio_clip(WE, 1.8, 2.6, gan=0.9, fade=0.02), [(0, 1.0), (1.4, 0.8), (1.55, 0.35), (2.6, 0.35)])),
    (17.1, audio_clip(EM, 0.4, 2.2, gan=0.5, fade=0.03)),
    (19.3, audio_clip(EM, 6.0, 5.4, gan=0.18, fade=0.1)),                                               # cancha muy abajo
    (19.3, audio_clip(TQ, 0.0, 5.4, gan=1.0, fade=0.03)),                                               # la frase, real
    (24.7, audio_clip(CO, 19.6, 2.6, gan=0.7, fade=0.03)),
]


def sonido(x, dur):
    rng = np.random.default_rng(7)
    x += np.convolve(rng.normal(0, 1, len(x)), np.ones(80) / 80, "same") * 0.005
    dron(x, 0.0, 2.6, f=46, g=0.03)
    golpe(x, 2.6, 0.30, f0=42, caida=0.5)                                 # «…hasta que…»: corte seco
    dron(x, 2.6, 7.4, f=41, g=0.04)
    for j, t_ in enumerate(np.arange(4.4, 6.6, 0.36)): tic(x, t_, 0.05 + 0.01 * j)
    golpe(x, 7.4, 0.20, f0=46, caida=0.4)
    golpe(x, 9.2, 0.32, f0=44, caida=0.5); brillo(x, 9.22, 0.04)
    for j, t_ in enumerate(np.arange(9.4, 11.5, 0.5)): golpe(x, t_, 0.06 + 0.012 * j, f0=50, caida=0.15)
    barrido(x, 11.25, 0.33, 0.05, 300, 2400)
    golpe(x, 13.4, 0.30, f0=46, caida=0.4)
    for t_ in np.arange(14.5, 16.0, 0.25): golpe(x, t_, 0.08, f0=54, caida=0.09)
    golpe(x, 15.98, 0.20, f0=42, caida=0.35)
    golpe(x, 17.1, 0.22, f0=46, caida=0.4); brillo(x, 17.12, 0.04)
    colchon(x, 17.1, 19.3, [146.8, 185.0, 220.0, 293.7], 0.05, ataque=0.15, suelta=0.3)
    golpe(x, 24.7, 0.30, f0=46, caida=0.4)
    colchon(x, 24.7, 27.3, [130.8, 164.8, 196.0], 0.06, ataque=0.2, suelta=0.1)
    golpe(x, 27.3, 0.34, f0=46, caida=0.5); brillo(x, 27.35, 0.06)
    colchon(x, 27.3, dur - 0.05, [110.0, 164.8, 220.0, 277.2], 0.04, ataque=0.1, suelta=0.4)


print("duración", DUR, T0)
render(salida, N, SEG, T, sonido, VOCES, techo=0.8, extra_audio=EXTRA, corregir=True)
