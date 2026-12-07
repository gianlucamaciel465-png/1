# Reel Roccé Life J07-C «La promesa» (jornada 07/12/2026). Guion de Fede (piezas/JORNADA_2026-12-07/02_fede_guiones.md)
# con los cambios de Roma (03). Voz oficial dirigida, modo natural (TRABAJO/j07/voz_c, scripts/jornada/voz_j07_c.tsv).
# Apuesta: cuatro días antes murió su tío y le prometió a su familia ganar por él → larga quinto: ¿cumple? → cuatro
# sobrepasos (P5→P4→P3→P2→P1, el indicador oficial de posición queda a la vista) → gana por 1,6 s → giro: la radio de GP
# («What a beautiful fairytale, mate…»), era su última carrera juntos → remate con la voz real de Max («…our first race
# together and the last one… it's perfect») → placa.
# Clips (@f1 en TikTok; marcas oficiales intactas, sin crédito en pantalla):
#   TR …818838 Max con el casco del homenaje (leyenda «This one meant a lot», y 1374–1420: tapada)
#   PR …481494 entrevista (subtítulo inglés y 1352–1472: tapado) · VV …318358 sobrepasos («P5 to P1 in 16 laps», y 1004–1164
#   en 0–3,4: tapado) · FT …914326 llegada y radio (subtítulos de la radio y 458–602 desde 13,0: tapados)
#   MX …035094 Max en la conferencia, 37,6–41,65 (subtítulos y 926–992: tapados; desde 41,7 abajo aparece otro piloto).
# Sobrio: es un duelo, nada de festejo sobre la muerte.
# Uso: python3 scripts/jornada/la_promesa.py SALIDA.mp4
import sys, os
sys.path.insert(0, os.path.dirname(__file__))
from historia import *

CL = os.path.join(RAIZ, "TRABAJO/j07/clips")
VOZ = os.path.join(RAIZ, "TRABAJO/j07/voz_c")
c_ = lambda i: os.path.join(CL, f"{i}.mp4")
TR, PR, VV = c_(7716208370922818838), c_(7716210396809481494), c_(7716275870486318358)
FT, MX = c_(7716220308662914326), c_(7716284295568035094)
salida = sys.argv[1]

PASES = [7.3, 11.5, 24.2, 29.6]           # en VV: P5→P4 ≈8,0 · P4→P3 ≈12,5 · P3→P2 ≈24,9 · P2→P1 ≈30,0
DP = 1.25
T0 = dict(r1=0.0, r2=2.8, r3=5.4)
for i in range(4): T0[f"p{i + 1}"] = round(7.4 + i * DP, 3)
T0.update(r5=12.4, r6=20.2, r7=24.25)
DUR = 25.7
N = cs(DUR)
DESDE = dict(r1=(TR, 0.3), r2=(PR, 1.6), r3=(VV, 0.0), r5=(FT, 8.8), r6=(MX, 37.6))
for i, t in enumerate(PASES): DESDE[f"p{i + 1}"] = (VV, t)
orden = list(T0)
SEG = []
for i, k in enumerate(orden[:-1]):
    src, t0 = DESDE[k]
    SEG.append(seg(T0[k], T0[orden[i + 1]], clip(k, src, t0), k))
SEG.append(seg(T0["r7"], N, negro))

T = []


def txt(a, b, capa, y=0, x=None, pop=1.0, entra=0, sale=True):
    d = dict(c0=cs(a), c1=cs(b), capa=capa, y=y, pop=pop, entra=entra, sale=sale)
    if x is not None: d["x"] = x
    T.append(d)


def tapa(y0, y1, x0=110, x1=950, alfa=1.0):
    """placa azul noche que tapa un subtítulo incrustado (y0–y1 en el cuadro); se pega con x=0, y=y0."""
    img = Image.new("RGBA", (W, y1 - y0), (0, 0, 0, 0))
    ImageDraw.Draw(img).rounded_rectangle([x0, 0, x1, y1 - y0 - 1], radius=26, fill=NOCHE + (int(255 * alfa),))
    return img


def chico(s, color=CEL, size=44):
    while fuente("disp_b", size).getlength(s) > 760: size -= 1
    return capa_texto([s], "disp_b", size, color=color, sombra=0.6, radio_sombra=8)


def grande(lineas, clave, size=84, suave=False):
    c = titular(lineas, size=size, clave=clave, ancho=760)
    return fondo_suave(c, alfa=0.32, pad=22) if suave else c


def alto(capa):
    a = np.array(capa)[..., 3]; ys = np.nonzero(a.max(1) > 30)[0]
    return ys.min(), ys.max()


def centrar(capa, yc):
    """y de pegado para que las letras queden centradas en yc."""
    a, b = alto(capa); return int(yc - (a + b) / 2)


def bloque(a, b, y0, y1, pequeno, lineas, clave, size=84, pop=1.0, tapar=True):
    """placa + texto chico arriba + titular, centrados en la placa."""
    if tapar: txt(a, b, tapa(y0, y1), y=y0, x=0, sale=False)
    g = grande(lineas, clave, size)
    if pequeno:
        ch = chico(pequeno)
        ha = alto(ch); hb = alto(g)
        tot = (ha[1] - ha[0]) + 22 + (hb[1] - hb[0])
        ytop = (y0 + y1) / 2 - tot / 2
        txt(a, b, ch, y=int(ytop - ha[0]), sale=False)
        txt(a, b, g, y=int(ytop + (ha[1] - ha[0]) + 22 - hb[0]), pop=pop, sale=False)
    else:
        txt(a, b, g, y=centrar(g, (y0 + y1) / 2), pop=pop, sale=False)


# 1 · apuesta (tapa la leyenda «This one meant a lot», y 1374–1420)
bloque(0.0, 2.8, 1250, 1530, "ABU DABI · 06/12", ["CUATRO DÍAS ANTES,", "MURIÓ SU TÍO."], 1)
# 2 · la promesa (tapa el subtítulo de PR, y 1352–1472)
bloque(2.8, 5.4, 1270, 1560, None, ["LE PROMETIÓ", "A SU FAMILIA", "GANAR POR ÉL."], 2, size=80)
# 3 · la pregunta (tapa «P5 to P1 in 16 laps», y 1004–1164)
bloque(5.4, 7.4, 950, 1220, "VA QUINTO.", ["¿CUMPLE?"], 0, size=120, pop=1.06)
# 4 · evidencia: cuatro sobrepasos (sin rótulos que tapar)
for i, s in enumerate(["PASA A UNO.", "A OTRO.", "A OTRO.", "Y A OTRO."]):
    k = f"p{i + 1}"; k1 = f"p{i + 2}" if i < 3 else "r5"
    g = grande([s], 0 if i == 3 else None, size=104, suave=True)
    txt(T0[k], T0[k1], g, y=centrar(g, 1330), pop=1.10, sale=False)
# 5 · resolución y giro, arriba (los subtítulos de la radio de FT van en y 458–602 desde FT 13,0 = salida 16,6)
bloque(12.4, 15.8, 400, 690, None, ["GANA.", "POR 1,6 SEGUNDOS."], 1, size=96, pop=1.06)
bloque(15.8, 17.8, 400, 690, "SU INGENIERO DESDE HACE 11 AÑOS, POR RADIO:", ["\"QUÉ HERMOSO", "CUENTO, AMIGO.\""], 1, size=84)
bloque(17.8, 20.2, 400, 690, None, ["ERA SU ÚLTIMA", "CARRERA JUNTOS."], 0, size=92, pop=1.06)
# 6 · remate con la voz real de Max (tapa los subtítulos, y 926–992)
bloque(20.2, 22.3, 830, 1090, None, ["\"GANAMOS NUESTRA", "PRIMERA CARRERA", "JUNTOS…"], None, size=66)
bloque(22.3, 24.25, 840, 1080, None, ["…Y LA ÚLTIMA.", "ES PERFECTO.\""], 1, size=74, pop=1.04)
# 7 · firma
txt(24.25, DUR, placa_firma("GIVE HISTORY YOUR NAME."), y=0, x=0, sale=False, entra=2)


# ---------- voz ----------
def vz(k): return leer_wav(os.path.join(VOZ, f"{k}.wav"))


VOCES = [(0.05, vz("c1")), (2.95, vz("c2")), (5.50, vz("c3")),
         (7.95, vz("c4")), (9.60, vz("c5")), (10.50, vz("c5")), (11.40, vz("c6"))]


# ---------- sonido ----------
def env(a, puntos):
    t = np.arange(len(a)) / SR
    xs, gs = zip(*puntos)
    return a * np.interp(t, xs, gs)


EXTRA = [(T0["r3"], audio_clip(VV, 0.0, 2.0, gan=0.35, fade=0.05))]
for i, t in enumerate(PASES):
    EXTRA.append((T0[f"p{i + 1}"], audio_clip(VV, t, DP, gan=0.5, fade=0.03)))
EXTRA += [
    (T0["r5"], env(audio_clip(FT, 8.8, 7.8, gan=1.0, fade=0.03), [(0, 1.0), (7.5, 1.0), (7.8, 0.6)])),   # relato + radio reales
    (T0["r6"], audio_clip(MX, 37.6, 4.3, gan=1.0, fade=0.05)),                                          # Max, real
]


def sonido(x, dur):
    rng = np.random.default_rng(8)
    x += np.convolve(rng.normal(0, 1, len(x)), np.ones(80) / 80, "same") * 0.004
    colchon(x, 0.0, 5.4, [98.0, 146.8, 196.0, 233.1], 0.05, ataque=0.4, suelta=0.3)   # sol menor, grave y quieto
    golpe(x, 2.8, 0.16, f0=44, caida=0.5)
    golpe(x, 5.4, 0.24, f0=44, caida=0.5)
    dron(x, 5.4, 12.4, f=49, g=0.035)
    for i in range(4):
        golpe(x, T0[f"p{i + 1}"], 0.14 + 0.03 * i, f0=50, caida=0.25)
    barrido(x, 12.05, 0.34, 0.04, 300, 2400)
    golpe(x, 12.4, 0.26, f0=42, caida=0.6)
    colchon(x, 15.8, 24.25, [110.0, 164.8, 220.0, 277.2], 0.035, ataque=1.2, suelta=0.6)
    golpe(x, 24.25, 0.22, f0=44, caida=0.7)
    colchon(x, 24.25, dur - 0.05, [98.0, 146.8, 196.0, 246.9], 0.03, ataque=0.1, suelta=0.5)


print("duración", DUR, T0)
render(salida, N, SEG, T, sonido, VOCES, techo=0.8, extra_audio=EXTRA, corregir=True)
