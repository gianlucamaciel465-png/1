# Reel Roccé Life J30-A «Dos veces» (jornada 30/11/2026, final de la Copa Davis, Italia–España).
# Guion v03 de Fede (piezas/JORNADA_2026-11-30/27_fede_A_decision_v03.md) con el cambio 1 de Roma (31) y los ajustes de
# Fede del doc 33 (clip 1 sin banda, zona A arriba, giro en dos tiempos, 9B con banda).
# Apuesta en c0 (Musetti y Alcaraz ya ganaron su single y vuelven a entrar) → pregunta (D1: el dobles, uno de cada lado)
# → evidencia en contra y a favor (Musetti perdió el primer set y lo dio vuelta; Alcaraz, sin perder un set) → sube (saca
# Vavassori, un punto para la Copa) → resolución (ace, Italia campeona) → giro (el que perdió el primer set ganó dos veces:
# Musetti) → reenganche (cuarta seguida, ¿y la quinta?) → firma.
# Clips (© Copa Davis, cuentas oficiales; marcas oficiales intactas):
#   MU …362710 (leyenda 0–3 s, no se usa ese tramo) · AL …934018 (720p, leyenda 0–5) · JO …893142
#   D1 = Instagram @daviscup DgVyC7xMpsk (720×1280, 25 fps; 5,04–7,04: los cuatro en cuadro, ver doc de Pedro)
#   clip 1 …335766 «FOUR IN A ROW» con la leyenda borrada (borrar_leyenda.py v5 + pelota_rec.py) · clip 2 …210838
#   clip 4 …737366 (1080, entrega de la Copa; la leyenda «This moment» queda bajo la banda 470–625)
# Audio: real del clip 1 (0–7,0) en las filas 6–8 y un tramo de su tribuna (3,3–5,45) debajo del clip 2; el resto, diseño
# sintetizado. D1, clip 2 y clip 4 van sin su audio (Roma, doc 31).
# Uso: python3 scripts/jornada/dos_veces.py SALIDA.mp4   (PREVIEW=hoja.jpg [CUADROS=…] → cuadros exactos;
#      SOLO_AUDIO=x.wav → solo la mezcla)
import sys, os, json
sys.path.insert(0, os.path.dirname(__file__))
from historia import *

J5 = os.path.join(RAIZ, "TRABAJO/jornada5")
CL = os.path.join(J5, "clips")
D30 = os.path.join(J5, "davis_30")
MU = os.path.join(CL, "7713651418313362710.mp4")
AL = os.path.join(CL, "7713682392610934018.mp4")
JO = os.path.join(CL, "7713674637929893142.mp4")
D1 = os.path.join(D30, "ig_DgVyC7xMpsk.mp4")
C1O = os.path.join(D30, "7713736170630335766.mp4")              # original (solo para el audio)
C1 = os.path.join(D30, "limpio/c1_rec5_0_9.mp4")                # sin leyenda, con pelota y raqueta reconstruidas
C2 = os.path.join(D30, "7713743670310210838.mp4")
C4 = os.path.join(D30, "7713753225563737366_1080.mp4")
VOZ = os.path.join(J5, "voz_a")
VOZ2 = os.path.join(J5, "voz_a2")
salida = sys.argv[1] if len(sys.argv) > 1 else "/dev/null"
PREV = bool(os.environ.get("PREVIEW"))

# ---------- tiempos (s en la pieza) ----------
T0 = dict(r1=0.0, r2=cs(2.667) / 30, r3=cs(4.667) / 30, r4=cs(6.20) / 30, r5=cs(7.20) / 30, r6=cs(8.867) / 30,
          r7=cs(11.40) / 30, r8=cs(14.933) / 30, corte=cs(15.733) / 30, r9=cs(17.733) / 30, r10=cs(19.80) / 30)
DUR = 21.0
N = cs(DUR)
C1_T0 = 0.0                                 # clip 1 desde 0,00 sin cortes hasta 6,87 (corte = G + 0,8)
C2_T0 = 7.033                               # clip 2 7,03–9,03
C4_T0 = 60.45                               # clip 4 60,45–62,52 (la copa arriba en 61,05 → 18,33 en la pieza)
assert abs((T0["corte"] - T0["r6"]) - 6.867) < 0.02
TV = dict(a1=0.10, a2=2.72, a3=4.76, a4=6.26, a5s=7.26, a6=8.92, a7=11.45, a8=15.78, a9b=17.78)
VJ = json.load(open(os.path.join(VOZ, "voz.json")))


def palabra(frase, pal):
    """inicio (s) de la palabra `pal` en la frase `frase` según voz.json."""
    for tr in VJ["frases"][frase]["tramos"]:
        for t_, w_ in tr.get("palabras", []):
            if w_.strip("¿?¡!.,").lower() == pal.lower(): return max(0.0, t_)
    raise KeyError((frase, pal))


T_Y1 = cs(TV["a1"] + palabra("a1", "Y")) / 30          # «Y LOS DOS VUELVEN A ENTRAR.» con el «Y» de la voz
T_PREG = cs(3.567) / 30                                  # «¿QUIÉN GANA…?» (fila 2 + 0,9, doc 06)
T_QUINTA = cs(TV["a9b"] + palabra("a9b", "Y")) / 30     # «¿Y LA QUINTA?» con el «¿Y» de a9b (doc 33 b)


# ---------- fuentes de imagen ----------
def fte(nombre, src, t0, w=W, h=H, crop=None, vf_pre="", fps_src=30):
    """lector continuo; con PREVIEW salta al cuadro exacto (25 fps → 30 fps repitiendo cuadros, sin interpolar)."""
    def f(c, k):
        if PREV:
            tk = t0 + (int(k * fps_src / 30 + 1e-6) / fps_src if fps_src != 30 else k / 30)
            L = Lector(src, tk, w, h, crop=crop, uno_a_uno=False, vf_pre=vf_pre)
            a = L.cuadro().copy(); L.cerrar(); return a
        if k == 0 or nombre not in estado:
            if nombre in estado: estado[nombre].cerrar()
            estado[nombre] = Lector(src, t0, w, h, crop=crop, uno_a_uno=False, vf_pre=vf_pre)
        return estado[nombre].cuadro().copy()
    return f


# fila 1: pantalla dividida 1080×960 + 1080×960 (MU arriba, AL abajo)
MU1_T0, AL1_T0 = 9.18, 13.0
MU1_Y, AL1_Y = int(os.environ.get("MU1_Y", 820)), int(os.environ.get("AL1_Y", 600))   # caras de Musetti ≈160–260 (fuera de la zona de la interfaz)
_arr = fte("r1a", MU, MU1_T0, W, 960, crop=f"1080:960:0:{MU1_Y}")
_aba = fte("r1b", AL, AL1_T0, W, 960, crop=f"1080:960:0:{AL1_Y}", vf_pre="scale=1080:1920")


def dividida(c, k):
    a = np.concatenate([_arr(c, k), _aba(c, k)], 0)
    a[958:962] = 0                                         # costura fina
    return a


D1_T0 = float(os.environ.get("D1_T0", 5.04))
# D1 1,5× a 1080×1920, bajado D1_BAJA px: así el texto de la fila 2 entra entre y 250 (interfaz) y la cabeza del jugador del
# fondo (≥ 260 + D1_BAJA, más 12 px), sin tocar a nadie. Se pierden D1_BAJA px de piso vacío abajo; arriba, la tribuna oscura
# del mismo cuadro en espejo, desenfocada y oscurecida.
D1_BAJA = int(os.environ.get("D1_BAJA", 200))


def d1_bajado(f0):
    def f(c, k):
        a = f0(c, k)
        out = np.empty_like(a)
        out[D1_BAJA:] = a[:H - D1_BAJA]
        tope = np.ascontiguousarray(a[:D1_BAJA][::-1])
        tope = np.asarray(Image.fromarray(tope).filter(ImageFilter.GaussianBlur(8))).astype(np.float32) * 0.6
        out[:D1_BAJA] = tope.astype(np.uint8)
        return out
    return f
MU4_X, MU4_Y = int(os.environ.get("MU4_X", 185)), int(os.environ.get("MU4_Y", 628))
AL5_T0 = 6.72
SEG = [
    dict(c0=0, c1=cs(T0["r2"]), fuente=dividida, cerrar=lambda: [estado.pop(n).cerrar() for n in ("r1a", "r1b") if n in estado]),
    seg(cs(T0["r2"]), cs(T0["r3"]), d1_bajado(fte("r2", D1, D1_T0, fps_src=25)), "r2"),
    seg(cs(T0["r3"]), cs(T0["r4"]), fte("r3", JO, 45.0), "r3"),
    seg(cs(T0["r4"]), cs(T0["r5"]), fte("r4", MU, 1.0, crop=f"720:1280:{MU4_X}:{MU4_Y}"), "r4"),
    seg(cs(T0["r5"]), cs(T0["r6"]), fte("r5", AL, AL5_T0), "r5"),
    seg(cs(T0["r6"]), cs(T0["corte"]), fte("c1", C1, C1_T0), "c1"),
    seg(cs(T0["corte"]), cs(T0["r9"]), fte("c2", C2, C2_T0), "c2"),
    seg(cs(T0["r9"]), cs(T0["r10"]), fte("c4", C4, C4_T0), "c4"),
    seg(cs(T0["r10"]), N, negro),
]


# ---------- textos ----------
T = []


# regla de la casa: letras en x ≤ 950 (a la derecha, desde ≈ y 1000, van los botones de Instagram). Centrado en 540 → ancho ≤ 820
# (v01 tenía 900 y seis textos llegaban a x 953–986, entre ellos «…GANÓ DOS VECES.» a la altura de los botones)
ANCHO_TXT = int(os.environ.get("ANCHO_TXT", 816))


def txt(a, b, capa, y=0, x=None, pop=1.0, entra=0, sale=True):
    d = dict(c0=cs(a) if isinstance(a, float) else a, c1=cs(b) if isinstance(b, float) else b, capa=capa, y=y, pop=pop,
             entra=entra, sale=sale)
    if x is not None: d["x"] = x
    T.append(d)


def mixta(lineas, celeste=(), size=92, fk="disp_xb", sombra=0.8, radio=14, ancho=ANCHO_TXT, todo_celeste=False):
    """como capa_texto (centrado, sombra suave) pero con las subcadenas de `celeste` en celeste; ajusta el tamaño al ancho."""
    while max(fuente(fk, size).getlength(l) for l in lineas) > ancho: size -= 2
    f = fuente(fk, size)
    asc, desc = f.getmetrics()
    lh = int(size * 1.08)
    img = Image.new("RGBA", (W, lh * len(lineas) + desc + 2 * radio + 10), (0, 0, 0, 0))
    trozos = []                                            # (x, y, texto, color)
    for k, l in enumerate(lineas):
        x = (W - f.getlength(l)) / 2; y = radio + k * lh
        marcas = sorted((l.find(s), s) for s in celeste if l.find(s) >= 0)
        i = 0
        for j, s in marcas:
            if j > i: trozos.append((x + f.getlength(l[:i]), y, l[i:j], (255, 255, 255)))
            trozos.append((x + f.getlength(l[:j]), y, s, CEL)); i = j + len(s)
        if i < len(l): trozos.append((x + f.getlength(l[:i]), y, l[i:], CEL if todo_celeste else (255, 255, 255)))
    sm = Image.new("L", img.size, 0); ds = ImageDraw.Draw(sm)
    for x, y, s, _ in trozos: ds.text((x, y + 3), s, font=f, fill=255)
    sm = sm.filter(ImageFilter.GaussianBlur(radio))
    sh = Image.new("RGBA", img.size, (0, 0, 0, 0)); sh.putalpha(sm.point(lambda v: int(v * sombra)))
    img = Image.alpha_composite(img, sh)
    d = ImageDraw.Draw(img)
    for x, y, s, col in trozos: d.text((x, y), s, font=f, fill=col + (255,))
    img.info["size"] = size
    return img


def grande(lineas, celeste=(), size=92, **kw):
    c = mixta(lineas, celeste, size=size, **kw)
    out = fondo_suave(c, alfa=0.30, pad=22); out.info["size"] = c.info["size"]
    return out


def chico(s, color=(255, 255, 255), size=42):
    while fuente("disp_b", size).getlength(s) > ANCHO_TXT: size -= 1
    return capa_texto([s], "disp_b", size, color=color, sombra=0.85, radio_sombra=10)


def caja_negra(y0, y1):
    img = Image.new("RGBA", (W, y1 - y0), (0, 0, 0, 255))
    return img


def bbox_alfa(capa, umbral=30):
    a = np.array(capa)[..., 3]; ys, xs = np.nonzero(a > umbral)
    return (int(xs.min()), int(ys.min()), int(xs.max()), int(ys.max())) if len(ys) else None


def y_para(capa, top=None, centro=None, bottom=None, umbral=128):
    """y de pegado para que las letras (alfa > umbral, sin la sombra) empiecen en `top`, terminen en `bottom` o queden centradas."""
    x0, y0, x1, y1 = bbox_alfa(capa, umbral)
    if top is not None: return top - y0
    if bottom is not None: return bottom - y1
    return int(round(centro - (y0 + y1) / 2))


# fila 1 · apuesta (pantalla dividida)
Y_COST = 960
g1a = grande(["LOS DOS YA", "GANARON SU PARTIDO."], size=88)
g1b = grande(["Y LOS DOS", "VUELVEN A ENTRAR."], ["VUELVEN A ENTRAR."], size=88)
txt(0.0, T_Y1, g1a, y=y_para(g1a, centro=Y_COST), sale=False)
txt(T_Y1, T0["r2"], g1b, y=y_para(g1b, centro=Y_COST), pop=1.06, sale=False)
c1s = chico("COPA DAVIS · FINAL · 1-1")
_, g1y0, _, _ = bbox_alfa(g1a, 128)
txt(0.0, T0["r2"], c1s, y=y_para(c1s, bottom=y_para(g1a, centro=Y_COST) + g1y0 - 22), sale=False)   # encima del titular
# rótulos debajo de cada cara (Musetti arriba ≈160–270; Alcaraz abajo ≈1180–1300), dentro de y 250–1350
e_mu, e_al = chico("MUSETTI", size=40), chico("ALCARAZ", size=40)
Y_ETQ_MU, Y_ETQ_AL = int(os.environ.get("Y_ETQ_MU", 290)), int(os.environ.get("Y_ETQ_AL", 1312))
txt(0.0, T0["r2"], e_mu, y=y_para(e_mu, top=Y_ETQ_MU), x=60, sale=False)      # centro x ≈ 600 (cara de Musetti ≈550–740)
txt(0.0, T0["r2"], e_al, y=y_para(e_al, top=Y_ETQ_AL), x=-210, sale=False)    # centro x ≈ 330 (cara de Alcaraz ≈220–420)

# fila 2 · gran pregunta (D1): texto arriba de los jugadores
Y_D1_TOP, Y_D1_BOT = 262, 260 + D1_BAJA - 12 - 10     # letras entre 262 y 388 (con la placa suave, ≤ 398)
sz2 = 80
while True:
    g2a = grande(["UNO DE CADA LADO", "DE LA RED."], size=sz2)
    g2b = grande(["¿QUIÉN GANA DOS VECES", "EN LA MISMA FINAL?"], ["DOS VECES"], size=sz2)
    if max(bbox_alfa(c, 128)[3] - bbox_alfa(c, 128)[1] for c in (g2a, g2b)) <= Y_D1_BOT - Y_D1_TOP: break
    sz2 -= 2
txt(T0["r2"], T_PREG, g2a, y=y_para(g2a, bottom=Y_D1_BOT), sale=False)
txt(T_PREG, T0["r3"], g2b, y=y_para(g2b, bottom=Y_D1_BOT), pop=1.06, sale=False)

# filas 3–5 · evidencia
Y_EV = int(os.environ.get("Y_EV", 360))
g3 = grande(["MUSETTI PERDIÓ", "EL PRIMER SET…"], ["PRIMER SET"])
g4 = grande(["…Y LO DIO VUELTA:", "6-2, 6-1."], ["LO DIO VUELTA"])
g5 = grande(["ALCARAZ, SIN PERDER", "UN SET: 6-2, 7-6."], ["SIN PERDER", "UN SET"])
txt(T0["r3"], T0["r4"], g3, y=y_para(g3, top=Y_EV), sale=False)
txt(T0["r4"], T0["r5"], g4, y=y_para(g4, top=Y_EV), sale=False)
txt(T0["r5"], T0["r6"], g5, y=y_para(g5, top=Y_EV), sale=False)

# filas 6–8 · zona A del clip 1: de la marca de agua + 12 (y 359) a 624 (tope del lanzamiento 636 − 12)
ZA0, ZA1 = 359, 624
s6 = chico("SACA VAVASSORI · ITALIA 6-2, 6-5")
g6 = grande(["UN PUNTO", "PARA LA COPA."], ["LA COPA"], size=int(os.environ.get("SZ6", 92)))
s7 = chico("ACE · 6-2, 7-5")
g7 = grande(["ITALIA, CAMPEONA."], ["CAMPEONA"], size=int(os.environ.get("SZ7", 92)))
SZ7 = g7.info["size"]
g8a = grande(["EL QUE PERDIÓ", "EL PRIMER SET…"], size=SZ7)          # mismo cuerpo que «ITALIA, CAMPEONA.»
GAP = 18


def bloque(chico_, grande_):
    """chico arriba y grande abajo, el conjunto entre ZA0 y ZA1 (letras, con la sombra adentro)."""
    yc = y_para(chico_, top=ZA0 + 4, umbral=30)
    _, cy0, _, cy1 = bbox_alfa(chico_, 128)
    yg = y_para(grande_, top=yc + cy1 + GAP, umbral=128)
    return yc, yg


yc6, yg6 = bloque(s6, g6)
yc7, yg7 = bloque(s7, g7)
txt(T0["r6"], T0["r7"], s6, y=yc6, sale=False)
txt(T0["r6"], T0["r7"], g6, y=yg6, sale=False)
txt(T0["r7"], T0["r8"], s7, y=yc7, sale=False)
txt(T0["r7"], T0["r8"], g7, y=yg7, pop=1.08, sale=False)
_, g7y0, _, _ = bbox_alfa(g7, 128)
txt(T0["r8"], T0["corte"], g8a, y=yg7 + g7y0 - bbox_alfa(g8a, 128)[1], sale=False)   # mismo arranque que «ITALIA, CAMPEONA.»

# fila 8 · zona B del clip 2: «…GANÓ DOS VECES.» en una línea, lo más grande que entre en 1372–1500
ZB0, ZB1 = 1372, 1500
sz = 130
while True:
    g8b = grande(["…GANÓ DOS VECES."], ["DOS VECES"], size=sz)
    b = bbox_alfa(g8b, 128)
    if (b[3] - b[1]) <= (ZB1 - ZB0) and g8b.info["size"] == sz: break
    sz = min(sz, g8b.info["size"]) - 2
# abajo de la zona: en c498–c510 el labio inferior llega a ≈1370 y el borde del fondo suave queda así ≥ 12 px más abajo (doc 33 e)
txt(T0["corte"], T0["r9"], g8b, y=y_para(g8b, bottom=ZB1 - 4), sale=False)

# fila 9 · banda 470–625 (negro de la firma, 100 %) y texto adentro, todo celeste
BA0, BA1 = 470, 625
txt(T0["r9"], T0["r10"], caja_negra(BA0, BA1), y=BA0, x=0, sale=False)
sz9 = SZ7
while True:
    g9a = mixta(["CUARTA SEGUIDA."], todo_celeste=True, size=sz9, sombra=0.0)
    g9b = mixta(["¿Y LA QUINTA?"], todo_celeste=True, size=sz9, sombra=0.0)
    hh = max(bbox_alfa(c, 128)[3] - bbox_alfa(c, 128)[1] for c in (g9a, g9b))
    if hh + 40 <= BA1 - BA0: break
    sz9 -= 2
txt(T0["r9"], T_QUINTA, g9a, y=y_para(g9a, centro=(BA0 + BA1) / 2), x=0, sale=False)
txt(T_QUINTA, T0["r10"], g9b, y=y_para(g9b, centro=(BA0 + BA1) / 2), x=0, sale=False)

# fila 10 · firma
txt(T0["r10"], N, placa_firma("GIVE HISTORY YOUR NAME."), y=0, x=0, sale=False, entra=2)

# crédito: arriba a la izquierda en todas las filas con video; en D1, abajo (arriba están los textos y los jugadores)
CRED = rotulo_fuente("Video: Copa Davis")
Y_CRED_D1 = int(os.environ.get("Y_CRED_D1", 1640))   # debajo de los pies del jugador de abajo (≤ 1418 + D1_BAJA = 1618)
txt(0.0, T0["r2"], CRED, y=252, x=60, sale=False)
txt(T0["r2"], T0["r3"], CRED, y=Y_CRED_D1, x=60, sale=False)
txt(T0["r3"], T0["r10"], CRED, y=252, x=60, sale=False)


# ---------- sonido ----------
def env(a, puntos):
    t = np.arange(len(a)) / SR
    xs, gs = zip(*puntos)
    return a * np.interp(t, xs, gs)


C1_DUR = 7.0
a_c1 = audio_clip(C1O, C1_T0, C1_DUR, gan=1.0, fade=0.001)
a_c1 = env(a_c1, [(0, 0.0), (0.012, 1.0), (C1_DUR - 0.15, 1.0), (C1_DUR, 0.0)])
T_LOOP = T0["r6"] + C1_DUR - 0.15
a_lp = audio_clip(C1O, 3.30, 2.15, gan=1.0, fade=0.001)
a_lp = env(a_lp, [(0, 0.0), (0.15, 1.0), (T0["r9"] - T_LOOP, 1.0), (T0["r9"] - T_LOOP + 0.22, 0.0), (2.15, 0.0)])
EXTRA = [(T0["r6"], a_c1), (T_LOOP, a_lp)]


# v02 (Roma, doc 35, cambio 1): pulso y colchón de las filas 1–5 y 9 más llenos, para que la voz quede 12–15 dB arriba
# (v01: 18,5–20,5 dB). G_FONDO=1 reproduce la v01.
G_FONDO = 10 ** (float(os.environ.get("G_FONDO_DB", 9.5)) / 20)
G_A2 = float(os.environ.get("G_A2_DB", 3.0))


def sonido(x, dur):
    rng = np.random.default_rng(30)
    x += np.convolve(rng.normal(0, 1, len(x)), np.ones(80) / 80, "same") * 0.005
    # filas 1–5: pulso a 120 por minuto, colchón grave y un golpe en cada corte
    cama = np.zeros_like(x)
    for t_ in np.arange(0.0, T0["r6"] - 0.05, 0.5): golpe(cama, t_, 0.10, f0=54, caida=0.10)
    colchon(cama, 0.0, T0["r6"] - 0.1, [146.8, 185.0, 220.0, 293.7], 0.06, ataque=0.2, suelta=0.1)
    # a2 (fila 2) queda más alta que el resto con la misma cama: +G_A2 dB solo mientras dura, con rampas de 0,15 s
    ga2 = 10 ** (G_A2 / 20)
    v0, v1 = TV["a2"] - 0.10, TV["a2"] + LARGO["a2"] + 0.10
    tt = np.arange(len(x)) / SR
    g = G_FONDO * np.interp(tt, [v0 - 0.15, v0, v1, v1 + 0.15], [1, ga2, ga2, 1], left=1, right=1)
    x += cama * (g[:, None] if x.ndim == 2 else g)
    golpe(x, T_Y1, 0.18, f0=48, caida=0.25)
    golpe(x, T0["r2"], 0.26, f0=46, caida=0.30); tic(x, T0["r2"] + 0.02, 0.10)          # pique
    golpe(x, T_PREG, 0.20, f0=48, caida=0.25)
    for k in ("r3", "r4", "r5"): golpe(x, T0[k], 0.24, f0=46, caida=0.28)
    barrido(x, T0["r6"] - 0.40, 0.38, 0.04, 300, 2400)
    # filas 6–8: solo el audio real del clip 1 (se corta el pulso); golpe grave con el corte al clip 2
    golpe(x, T0["corte"], 0.34, f0=40, caida=float(os.environ.get("CAIDA_CORTE", 0.12)))   # corto: a8 entra 0,05 s después (con 0,55 tapaba la voz)
    # fila 9: pulso
    for t_ in np.arange(T0["r9"], T0["r10"] - 0.05, 0.5): golpe(x, t_, 0.10 * G_FONDO, f0=52, caida=0.10)
    colchon(x, T0["r9"], T0["r10"], [130.8, 164.8, 196.0], 0.06 * G_FONDO, ataque=0.2, suelta=0.1)
    golpe(x, T_QUINTA, 0.20, f0=46, caida=0.25)
    # fila 10: firma
    golpe(x, T0["r10"], 0.34, f0=46, caida=0.5); brillo(x, T0["r10"] + 0.05, 0.06)
    colchon(x, T0["r10"], dur - 0.05, [110.0, 164.8, 220.0, 277.2], 0.04, ataque=0.1, suelta=0.4)


VOCES = [(TV[k], leer_wav(os.path.join(VOZ2 if k == "a5s" else VOZ, f"{k}.wav"))) for k in TV]
LARGO = {k: len(a) / SR for k, (_, a) in zip(TV, VOCES)}
DUCK = float(os.environ.get("DUCK", 12)); ANTICIPO = float(os.environ.get("ANTICIPO", 0.04))
# la tribuna real tapa a7 (festejo del ace) y a8 (el giro): v01 medía voz/fondo 7,6 y 5,0 dB. Se baja solo el audio del
# clip 1 mientras dura cada frase, con rampas de 0,12 s, hasta dejar la voz ≥ 10 dB arriba del fondo.
ATEN = {"a7": float(os.environ.get("ATEN_A7", 4.0)), "a8": float(os.environ.get("ATEN_A8", 7.0))}
def _aten(t0, a):
    t = t0 + np.arange(len(a)) / SR
    g = np.ones(len(a))
    for k, db in ATEN.items():
        if db <= 0: continue
        v0 = TV[k] - 0.10; v1 = TV[k] + len(dict(zip(TV, (v for _, v in VOCES)))[k]) / SR + 0.10
        xs = [v0 - 0.12, v0, v1, v1 + 0.12]; gs = [1.0, 10 ** (-db / 20), 10 ** (-db / 20), 1.0]
        g = np.minimum(g, np.interp(t, xs, gs, left=1.0, right=1.0))
    return a * (g[:, None] if a.ndim == 2 else g)
EXTRA = [(t0, _aten(t0, a)) for t0, a in EXTRA]

info = dict(T0=T0, TV=TV, T_Y1=T_Y1, T_PREG=T_PREG, T_QUINTA=T_QUINTA, zonaA=[ZA0, ZA1], zonaB=[ZB0, ZB1], banda=[BA0, BA1],
            tam=dict(g2=sz2, g6=g6.info["size"], g7=SZ7, g8b=g8b.info["size"], g9=sz9))
print("duración", DUR, json.dumps(info))
if PREV:
    pedidos = [int(v) for v in os.environ.get("CUADROS", "").split(",") if v] or \
              [0, cs(T_Y1) + 2, cs(T0["r2"]) + 2, cs(T_PREG) + 2, cs(T0["r3"]) + 2, cs(T0["r4"]) + 2, cs(T0["r5"]) + 2,
               cs(T0["r6"]), cs(10.70), cs(T0["r7"]), cs(T0["r8"]), cs(T0["corte"]), cs(T0["r9"]) + 18, cs(T_QUINTA) + 2,
               cs(T0["r10"]) + 3, N - 1]
    escala = int(os.environ.get("ESCALA", 4))
    hoja = []
    for cc in pedidos:
        sg = [s for s in SEG if s["c0"] <= cc < s["c1"]][0]
        img = np.ascontiguousarray(sg["fuente"](cc, cc - sg["c0"]), np.uint8).copy()
        for t in T:
            if t["c0"] <= cc < t["c1"]:
                if t.get("x") is not None: pegar(img, t["capa"], t["x"], t["y"], 1.0)
                else: pegar_esc(img, t["capa"], t["y"], 1.0, 1.0)
        im = Image.fromarray(img)
        if os.environ.get("GUIAS"):
            d = ImageDraw.Draw(im)
            for yy in (ZA0, ZA1, ZB0, ZB1, BA0, BA1, 1500): d.line([(0, yy), (W, yy)], fill=(0, 255, 255), width=2)
        im = im.resize((W // escala, H // escala), Image.LANCZOS)
        ImageDraw.Draw(im).text((6, 6), f"{cc} · {cc / 30:.2f}", fill=(255, 255, 0))
        hoja.append(im)
    cols = int(os.environ.get("COLS", 8)); w_, h_ = W // escala, H // escala
    out = Image.new("RGB", (w_ * cols, h_ * ((len(hoja) + cols - 1) // cols)))
    for i, im in enumerate(hoja): out.paste(im, ((i % cols) * w_, (i // cols) * h_))
    out.save(os.environ["PREVIEW"], quality=88)
    sys.exit(0)
if os.environ.get("SOLO_AUDIO"):
    from reel import mezcla
    print(json.dumps(mezcla(sonido, VOCES, DUR, os.environ["SOLO_AUDIO"], 0.82, EXTRA, DUCK, 1.0, ANTICIPO, True)))
    sys.exit(0)
render(salida, N, SEG, T, sonido, VOCES, techo=0.82, extra_audio=EXTRA, duck_db=DUCK, anticipo=ANTICIPO, corregir=True)
json.dump(info, open(salida + ".info.json", "w"), indent=1)
