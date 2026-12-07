# Reel Roccé Life J07-B «A los 84» (jornada 07/12/2026). Guion de Fede (piezas/JORNADA_2026-12-07/02_fede_guiones.md)
# con los cambios de Roma (03). Voz oficial dirigida, modo natural (TRABAJO/j07/voz_b, scripts/jornada/voz_j07_b.tsv).
# Apuesta: River gana la final 2-1 hasta el 84: ¿la cierra? → rebobinado (1-0, 1-1, 2-1) → 84' penal, 2-2 → 87' 3-2 →
# Belgrano campeón en tres minutos → reenganche: seis meses después, otra final; el sábado, Central: ¿esta vez la cierra?
# Clips (@ligaprofesional en TikTok; marcas de agua intactas; sin crédito en pantalla):
#   GA …808455 Galván 2-1 · CO …179080 Colidio 1-0 · MO …485205 Morales 1-1 · PE …675860 penal de Uvita 2-2
#   UV …144149 Uvita 3-2 · CA …030087 Belgrano levanta la copa · SF …786568 River–Independiente 06/12 (detrás del arco)
#   DM …673672 Central festeja el 1-0 a Boca.
# Marcas de apuestas: la camiseta de River lleva Betano en el pecho y el LED del Kempes también la pasa (MO desde ≈6
# con el festejo de Belgrano). Solo van tramos lejanos, de espaldas o detrás del arco: GA 2,4–5,0 y 6,4–9,2 (de espaldas),
# CO 3,2–6,2 (hasta antes del primer plano de Colidio, 6,4), MO 3,0–5,2, PE 3,2–6,2, UV 0,8–3,8 (antes del LED «Loto»,
# ≈6,6), SF 9,6–11,6. Control: /tmp/naranja.py (blanco sobre naranja) da 27–45 mil px en MO 8–11 y nada en estos tramos.
# v03 (07/12, Roma doc 05): el rótulo «24/05 · FINAL DEL APERTURA» lleva placa de alfa 0,78 (las banderas de la tribuna lo pisaban).
# Uso: python3 scripts/jornada/a_los_84.py SALIDA.mp4
import sys, os
sys.path.insert(0, os.path.dirname(__file__))
from historia import *

CL = os.path.join(RAIZ, "TRABAJO/j07/clips")
VOZ = os.path.join(RAIZ, "TRABAJO/j07/voz_b")
c_ = lambda i: os.path.join(CL, f"{i}.mp4")
GA, CO, MO = c_(7643551037948808455), c_(7643534467990179080), c_(7643546342815485205)
PE, UV, CA = c_(7643557038420675860), c_(7643579529000144149), c_(7643587756270030087)
SF, DM = c_(7716338552098786568), c_(7716367506918673672)
salida = sys.argv[1]

T0 = dict(r1=0.0, r2=2.6, r3=5.4, r4=8.4, r5=10.6, r6=11.4, r7=14.4, r8=17.4, r9=19.4, r10=21.4, r11=24.4)
DUR = 25.6
N = cs(DUR)
DESDE = dict(r1=(GA, 2.4), r2=(GA, 6.4), r3=(CO, 3.2), r4=(MO, 3.0), r5=(GA, 4.1), r6=(PE, 3.2), r7=(UV, 0.8),
             r8=(CA, 14.2), r9=(SF, 9.6), r10=(DM, 4.8))
orden = list(T0)
SEG = []
for i, k in enumerate(orden[:-1]):
    src, t0 = DESDE[k]
    SEG.append(seg(T0[k], T0[orden[i + 1]], clip(k, src, t0), k))
SEG.append(seg(T0["r11"], N, negro))

T = []


def txt(a, b, capa, y=0, x=None, pop=1.0, entra=0, sale=True):
    d = dict(c0=cs(a), c1=cs(b), capa=capa, y=y, pop=pop, entra=entra, sale=sale)
    if x is not None: d["x"] = x
    T.append(d)


def chico(s, color=CEL, size=40, alfa=0.30):
    while fuente("disp_b", size).getlength(s) > 760: size -= 1
    return fondo_suave(capa_texto([s], "disp_b", size, color=color, sombra=0.85, radio_sombra=10), alfa=alfa, pad=14)


def grande(lineas, clave, size=100):
    return fondo_suave(titular(lineas, size=size, clave=clave, ancho=780), alfa=0.32, pad=22)


Y_S, Y_G = 540, 610            # debajo del sello de la LPF (x 905–1005, y 240–500)

# 1 · apuesta
txt(0.0, 2.6, chico("24/05 · FINAL DEL APERTURA", alfa=0.78), y=Y_S, sale=False)   # v03 (Roma doc 05): placa más opaca, las banderas de la tribuna pisaban el rótulo
txt(0.0, 2.6, grande(["RIVER GANA", "LA FINAL 2-1."], 1), y=Y_G, sale=False)
txt(2.6, 4.0, grande(["2-1 HASTA", "EL 84."], 1, size=110), y=Y_G, pop=1.06, sale=False)
txt(4.0, 5.4, grande(["¿LA CIERRA?"], 0, size=120), y=Y_G, pop=1.10, sale=False)
# 2 · rebobinado: la evidencia
txt(5.4, 8.4, chico("REBOBINEMOS", color=(255, 255, 255)), y=Y_S, sale=False)
txt(5.4, 8.4, grande(["18' · 1-0"], None, size=120), y=Y_G, pop=1.06, sale=False)
txt(8.4, 10.6, grande(["26' · 1-1"], None, size=120), y=Y_G, pop=1.06, sale=False)
txt(10.6, 11.4, grande(["59' · 2-1"], None, size=120), y=Y_G, pop=1.06, sale=False)
# 3 · giro
txt(11.4, 14.4, grande(["84' · PENAL.", "2-2."], 1, size=110), y=Y_G, pop=1.08, sale=False)
txt(14.4, 17.4, grande(["87' · 3-2."], 0, size=124), y=Y_G, pop=1.12, sale=False)
txt(17.4, 19.4, grande(["BELGRANO CAMPEÓN.", "EN TRES MINUTOS."], 1, size=96), y=Y_G, pop=1.06, sale=False)
# 4 · reenganche
txt(19.4, 21.4, chico("06/12 · SEMIFINAL"), y=Y_S, sale=False)
txt(19.4, 21.4, grande(["SEIS MESES DESPUÉS,", "OTRA FINAL."], 1, size=96), y=Y_G, pop=1.06, sale=False)
txt(21.4, 22.9, grande(["SÁBADO:", "CENTRAL."], 1, size=110), y=Y_G, pop=1.06, sale=False)
txt(22.9, 24.4, grande(["¿ESTA VEZ", "LA CIERRA?"], 1, size=110), y=Y_G, pop=1.10, sale=False)
# 5 · firma
txt(24.4, DUR, placa_firma("GIVE HISTORY YOUR NAME."), y=0, x=0, sale=False, entra=2)


# ---------- voz ----------
def vz(k): return leer_wav(os.path.join(VOZ, f"{k}.wav"))


VOCES = [(0.10, vz("b1")), (2.65, vz("b2")), (4.65, vz("b3")), (5.50, vz("b4")), (8.50, vz("b5")), (10.60, vz("b6")),
         (11.80, vz("b7")), (15.30, vz("b8")), (17.45, vz("b9")), (19.55, vz("b10")), (21.45, vz("b11"))]


# ---------- sonido ----------
def env(a, puntos):
    t = np.arange(len(a)) / SR
    xs, gs = zip(*puntos)
    return a * np.interp(t, xs, gs)


EXTRA = [
    (0.0, env(audio_clip(GA, 2.4, 2.6, gan=0.9, fade=0.02), [(0, 0.6), (2.1, 0.9), (2.6, 0.9)])),       # rugido en 2,2
    (2.6, env(audio_clip(GA, 6.4, 2.8, gan=0.8, fade=0.03), [(0, 0.8), (2.0, 0.5), (2.8, 0.15)])),
    (5.4, audio_clip(CO, 3.2, 3.0, gan=0.25, fade=0.05)),                                               # el clip trae música: bajo
    (8.4, audio_clip(MO, 3.0, 2.2, gan=0.7, fade=0.03)),
    (10.6, audio_clip(GA, 4.1, 0.8, gan=0.6, fade=0.02)),
    (11.4, env(audio_clip(PE, 3.2, 3.0, gan=1.0, fade=0.03), [(0, 0.45), (2.0, 0.45), (2.5, 1.0), (3.0, 1.0)])),   # rugido en 2,6
    (14.4, env(audio_clip(UV, 0.8, 3.0, gan=1.0, fade=0.03), [(0, 0.5), (2.2, 0.5), (2.35, 1.0), (3.0, 1.0)])),   # rugido en 2,4
    (17.4, audio_clip(CA, 14.2, 2.0, gan=0.4, fade=0.05)),
    (19.4, audio_clip(SF, 9.6, 2.0, gan=0.6, fade=0.05)),
    (21.4, audio_clip(DM, 4.8, 3.0, gan=0.5, fade=0.05)),
]


def sonido(x, dur):
    rng = np.random.default_rng(84)
    x += np.convolve(rng.normal(0, 1, len(x)), np.ones(80) / 80, "same") * 0.005
    dron(x, 2.6, 5.4, f=46, g=0.035)
    for j, t_ in enumerate(np.arange(4.0, 5.3, 0.33)): tic(x, t_, 0.05 + 0.012 * j)
    barrido(x, 5.05, 0.35, 0.06, 4000, 300)                  # rebobinado (de agudo a grave)
    golpe(x, 5.4, 0.24, f0=46, caida=0.4)
    for t_ in (8.4, 10.6): golpe(x, t_, 0.20, f0=48, caida=0.3)
    dron(x, 11.4, 17.4, f=41, g=0.04)
    golpe(x, 11.4, 0.28, f0=42, caida=0.5)
    for j, t_ in enumerate(np.arange(14.4, 16.4, 0.4)): golpe(x, t_, 0.07 + 0.015 * j, f0=52, caida=0.12)
    golpe(x, 17.4, 0.30, f0=40, caida=0.6)
    colchon(x, 17.4, 19.4, [110.0, 130.8, 164.8, 220.0], 0.05, ataque=0.2, suelta=0.3)
    barrido(x, 19.1, 0.3, 0.05, 300, 2400)
    golpe(x, 19.4, 0.28, f0=46, caida=0.4); brillo(x, 19.42, 0.04)
    colchon(x, 19.4, 24.4, [146.8, 185.0, 220.0, 293.7], 0.05, ataque=0.2, suelta=0.2)
    golpe(x, 22.9, 0.20, f0=46, caida=0.3)
    golpe(x, 24.4, 0.32, f0=46, caida=0.5); brillo(x, 24.45, 0.05)
    colchon(x, 24.4, dur - 0.05, [110.0, 164.8, 220.0, 277.2], 0.04, ataque=0.1, suelta=0.4)


print("duración", DUR, T0)
render(salida, N, SEG, T, sonido, VOCES, techo=0.8, extra_audio=EXTRA, corregir=True)
