# J30-V1 «Iguales» · video de marca para @rocce.ar (29/11/2026). Guion v02 de Fede (piezas/JORNADA_2026-11-30/
# 06_fede_guiones_v02.md, J30-V1) con los cambios de Roma (05_roma_revision_guiones.md) y la voz oficial ya generada
# (TRABAJO/jornada5/voz_v1, modo natural, «juez de silla»).
# La pantalla es una cancha vista desde la tribuna: la negra arriba, la blanca abajo, mitades de 1080×960 y en el medio la faja
# de la red (24 px, «FOUNDERS PRIVÉE» en letra chica). La que golpea queda al 100 % y la otra al 35 % (congelada en su último
# cuadro). Tres peloteos con el marcador 40–40 → AD → 40–40 → AD; el cuarto se acelera con recortes del mismo cuadro de 7894
# (la roca sigue de un lado al otro de la faja) que se abren de a poco; el último golpe pega en la faja → GIRO: la faja se cae
# y las dos mitades se abren hasta formar 7894 entero («NO ERA UNO CONTRA UNO. / ERA UN DOBLES.») → «¿Y PUESTAS?» → prueba
# de ropa (7887, 7859) → CTA «¿QUIÉN LLEVA LA OTRA?».
# Cambios de Pedro sobre el guion (para Roma):
#  - fila 1 de 1,0 s (antes 1,2): arriba 7824 3,9–4,9 (la negra sostenida, entera) en lugar de 5333, que se queda en la
#    lámina 01 del carrusel (doc 08, punto 4). Abajo 4530 0,0–1,0 (la blanca sostenida, entera, en la misma rambla) en lugar de
#    5326, para que queden enfrentadas en la misma situación. V2 usa 4530 desde 1,0. «Iguales.» termina en 0,77;
#  - fila 4, golpe 1: 7793 2,0–2,35 (la cursiva de cerca, de espaldas) en lugar de 5333 (mismo motivo). V2 usa 7793 3,3–4,9;
#  - fila 4, golpe 3: 5353 0,433–0,767 con un paneo del recorte que sigue a la remera (sale de cuadro hacia arriba);
#  - fila 3, golpe 3: 3453 3,0–3,45 (el primer tramo sin dedos);
#  - el juez canta después del golpe ganador (el punto se canta cuando termina), y la voz pisa el comienzo del peloteo siguiente;
#  - fila 5 solo con 7894 (0,0–1,0, 10 golpes): 4631 no se puede recortar a 1,5× o menos sin que cada mitad muestre las dos
#    remeras (en la de la negra entra el ROCCÉ de la blanca) y además la cursiva de la negra queda cortada en el borde derecho:
#    delataba el giro antes de tiempo. Los recortes de 7894 se abren de 1,18× a 1,0× golpe a golpe (la blanca de 1,31× a 1,11×);
#  - giro: las mitades se juntan en 7894 a 1,0 (10,27–10,67), quedan quietas 0,4 s y la toma sigue 1,03–2,43. En «dobles»
#    corta a 4631 1,567 (las dos remeras, otro ángulo), que sigue en la fila 7 hasta 2,80 (P24 usa 3,75; el tramo 2,8–4,0 queda libre);
#  - desde «¿Y PUESTAS?» la música (sintetizada, 100 BPM) y los cortes van en la grilla de 0,6 s.
# v02 (Roma, doc 18; solo capa de texto): «¿QUIÉN GANA EL PUNTO?» queda hasta «VENTAJA NEGRA» (c0–c84) y «¿Y PUESTAS?»
#   cruza el corte y sigue 18 cuadros en 7887, que lleva el arriba_oscuro de 4631 en ese tramo y lo suelta en 8 cuadros.
# Uso: python3 scripts/jornada/iguales.py SALIDA.mp4        (SIN_MUSICA=1 → versión sin música; PREVIEW=hoja.jpg → hoja rápida)
import sys, os, json, math, subprocess
sys.path.insert(0, os.path.dirname(__file__))
from marca_comun import *
from marca_comun import TM
import cv2

OR = os.path.join(RAIZ, "ORIGINALES")
M26 = "/mnt/project-files/material_gianluca/2026-11-26"
VOZ = os.path.join(RAIZ, "TRABAJO/jornada5/voz_v1")
LOGO = os.path.join(RAIZ, "LOGO/rocce_logo.png")
HLG = {"5333", "5326", "4530", "4627", "5353", "4531", "3453", "5325", "4625", "4631"}
K4 = {"7824", "7887", "8004", "7894", "7793"}          # verticales 4K (2160×3840 ya girado)
SIN_MUSICA = bool(os.environ.get("SIN_MUSICA"))
salida = sys.argv[1]


def V(n):
    p = os.path.join(OR, f"IMG_{n}.mov")
    return p if os.path.exists(p) else os.path.join(M26, f"IMG_{n}.mov")


HH = 960                                              # alto de cada mitad
FJ = 24                                               # faja de la red
YF = H // 2 - FJ // 2                                 # 948
DIM = 0.35
BEAT = 0.6

# ---------- línea de tiempo (cuadros a 30 fps) ----------
R1 = 30
R2 = [18, 18, 18, 18]
R3 = [13, 14, 13, 14]
R4 = [11, 10, 10, 11, 11, 10]
R5 = [11, 10, 10, 9, 9, 8, 8, 8, 7, 7]
FILAS = [("r1", R1), ("r2", sum(R2)), ("r3", sum(R3)), ("r4", sum(R4)), ("r5", sum(R5)), ("giro", 69), ("r6b", 19),
         ("r7", 18), ("r8a", 36), ("r8b", 18), ("cta", 72)]
C0, c = {}, 0
for k, n in FILAS:
    C0[k] = c; c += n
N = c
DUR = N / FPS
T0 = {k: v / FPS for k, v in C0.items()}
assert C0["giro"] == 306 and C0["r7"] == 394
for k in ("r8a", "r8b", "cta"):
    b = (T0[k] - T0["r7"]) / BEAT
    assert abs(b - round(b)) < 1e-6, (k, b)

# voz (inicio en s). v5: «Era» a +1,434 y «dobles» a +1,795 (voz.json)
VJ = json.load(open(os.path.join(VOZ, "voz.json")))["frases"]
T_V5 = T0["giro"] + 0.50                              # 0,4 s de casi silencio después de la red
T_VOZ = {"v1": 0.10, "v2": None, "v3": None, "v4": None, "v5": T_V5}


# ---------- color ----------
def nb_prot(a):
    """blancos neutros (neutro_blancos) sin tocar la cursiva celeste ni el cielo azul (de peor_lugar.py)."""
    ai = a.astype(np.int16)
    cur = ((ai[..., 2] - ai[..., 0] > 22) & (ai[..., 2] > 130)).astype(np.float32)
    w = cv2.GaussianBlur(cv2.dilate(cur, np.ones((7, 7), np.uint8)), (0, 0), 2.5)[..., None]
    y = neutro_blancos(a).astype(np.float32)
    return np.clip(y * (1 - w) + a.astype(np.float32) * w + 0.5, 0, 255).astype(np.uint8)


def arriba_oscuro(a, y1=880, fuerza=0.58):
    """oscurece la mitad de arriba (espuma, cielo) para los textos; se apaga antes de las remeras."""
    yy = np.arange(a.shape[0], dtype=np.float32)[:, None, None]
    m = 1 - fuerza * np.clip((y1 - yy) / 520, 0, 1)
    return (a.astype(np.float32) * m).astype(np.uint8)


# ---------- recortes de cada golpe ----------
def caja(n, cx, y0, wf):
    """recorte 9:8 en píxeles de la toma girada: ancho wf·ancho, centro x relativo, borde de arriba y0 relativo."""
    sw, sh = (2160, 3840) if n in K4 else (1080, 1920)
    w = int(round(wf * sw)) // 2 * 2
    h = int(round(w * 8 / 9)) // 2 * 2
    x = int(round(min(max(cx * sw - w / 2, 0), sw - w)))
    y = int(round(min(max(y0 * sh, 0), sh - h)))
    assert 1080 / w <= 1.5 + 1e-6, (n, w)    # nunca más de 1,5× sobre los píxeles de la toma
    return (x, y, w, h)


def escala(n, cj):
    sw = 2160 if n in K4 else (3840 if n == "7859" else 1080)
    return 1080 / cj[2]


# golpes: (fila, lado, toma, desde, caja o "paneo", post)
N_, B_ = "N", "B"
GOLPES = [
    ("r2", B_, "4530", 2.30, caja("4530", .5, .335, 1.0)),
    ("r2", N_, "7824", 1.00, caja("7824", .5, .16, 1.0)),
    ("r2", B_, "4627", 6.00, caja("4627", .5, .45, 1.0)),
    ("r2", N_, "7887", 0.90, caja("7887", .775, .43, .45)),
    ("r3", N_, "5353", 0.00, caja("5353", .43, .20, .667)),
    ("r3", B_, "4531", 6.00, caja("4531", .5, .36, 1.0)),
    ("r3", N_, "3453", 3.00, caja("3453", .5, .38, 1.0)),
    ("r3", B_, "7859", 3.00, (810, 324, 2066, 1836)),
    ("r4", N_, "7793", 2.00, caja("7793", .5, .25, .9)),
    ("r4", B_, "5325", 13.00, caja("5325", .5, .375, 1.0)),
    ("r4", N_, "5353", 0.433, "paneo"),
    ("r4", B_, "4625", 1.00, caja("4625", .5, .33, 1.0)),
    ("r4", N_, "7824", 2.00, caja("7824", .5, .20, 1.0)),
    ("r4", B_, "8004", 2.60, caja("8004", .5, .42, 1.0)),
]
DURS = R2 + R3 + R4
c = C0["r2"]
for i, g in enumerate(GOLPES):
    GOLPES[i] = dict(fila=g[0], lado=g[1], toma=g[2], desde=g[3], caja=g[4], c0=c, c1=c + DURS[i])
    c += DURS[i]
assert c == C0["r5"]
for g in GOLPES:
    if g["caja"] != "paneo":
        assert 1080 / g["caja"][2] <= 1.5 + 1e-6, g


def lector_mitad(n, t0, cj):
    x, y, w, h = cj
    return Lector(V(n), t0, 1080, HH, crop=f"{w}:{h}:{x}:{y}", uno_a_uno=False, vf_pre=TM if n in HLG else "")


BLANCAS = {"4530", "4627", "4531", "7859", "5325", "4625", "8004"}


def post_mitad(n, a):
    return nb_prot(a) if n in BLANCAS else a


# paneo de 5353 (la remera sube y sale de cuadro): centro del recorte por tiempo, ancho 0,667 (1,5×)
PAN5353 = [(0.433, .40, .26), (0.60, .32, .20), (0.767, .20, .10)]


def caja_paneo(t):
    for (ta, xa, ya), (tb, xb, yb) in zip(PAN5353, PAN5353[1:]):
        if t <= tb:
            u = (t - ta) / (tb - ta); return caja("5353", xa + (xb - xa) * u, ya + (yb - ya) * u, .667)
    return caja("5353", PAN5353[-1][1], PAN5353[-1][2], .667)


def lerp(a, b, u):
    return tuple(x + (y - x) * u for x, y in zip(a, b))


# ---------- 7894 completo (recortes del mismo cuadro) ----------
def decodificar(n, t0, nfr, vf=""):
    sw, sh = (2160, 3840) if n in K4 else (1080, 1920)
    cmd = ["ffmpeg", "-v", "error", "-ss", f"{t0:.3f}", "-i", V(n)] + (["-vf", vf] if vf else []) + \
          ["-frames:v", str(nfr), "-f", "rawvideo", "-pix_fmt", "rgb24", "-"]
    raw = subprocess.run(cmd, capture_output=True, check=True).stdout
    k = len(raw) // (sw * sh * 3)
    return [np.frombuffer(raw[i * sw * sh * 3:(i + 1) * sw * sh * 3], np.uint8).reshape(sh, sw, 3) for i in range(k)]


F94 = None
CJ94_N = (800, 890, 1080, 960)                       # negra, último golpe: x 800–1880, y 890–1850 (1:1)
CJ94_B = (0, 1400, 972, 864)                         # blanca, último golpe: x 0–972, y 1400–2264 (1,11×)
CJ94_N0 = (831, 1100, 918, 816)                      # negra, primer golpe (1,18×): la cursiva y ROCCÉ enteros
CJ94_B0 = (104, 1420, 826, 734)                      # blanca, primer golpe (1,31×): el estampado entero (x 270–930)
F_CONG = 30                                          # 7894 a 1,0 s
for cj in (CJ94_N, CJ94_B, CJ94_N0, CJ94_B0):
    assert 1080 / cj[2] <= 1.5 and abs(cj[3] / cj[2] - 8 / 9) < 0.01, cj


def f94(i):
    global F94
    if F94 is None:
        F94 = decodificar("7894", 0.0, 80)
        print("7894:", len(F94), "cuadros")
    return F94[min(i, len(F94) - 1)]


def recorte(a, cj, wh=(1080, HH)):
    x, y, w, h = [int(round(v)) for v in cj]
    return cv2.resize(np.ascontiguousarray(a[y:y + h, x:x + w]), wh, interpolation=cv2.INTER_AREA if w >= wh[0] else cv2.INTER_CUBIC)


# fila 5: 10 golpes de 7894; se ilumina una mitad por golpe (empieza la negra, el último es de la blanca y pega en la faja).
# Cuadro de la toma por golpe: arranques repartidos en 0–24 y el último termina justo en el cuadro 30 (1,0 s) → congelado.
# (La cámara se corre ≤ 12 px de 4K en 0–18 y ≈25 px en 18–30: el salto en cada corte queda tapado por el cambio de recorte.)
G5 = []
c = C0["r5"]
for i, d in enumerate(R5):
    u = i / (len(R5) - 1)
    G5.append(dict(toma="7894", s=int(round(i * 24 / 9)), c0=c, c1=c + d, lado=N_ if i % 2 == 0 else B_,
                   cn=tuple(round(v, 1) for v in lerp(CJ94_N0, CJ94_N, u)), cb=tuple(round(v, 1) for v in lerp(CJ94_B0, CJ94_B, u))))
    c += d
assert G5[-1]["s"] + R5[-1] - 1 == F_CONG and c == C0["giro"] and G5[-1]["lado"] == B_


# ---------- faja de la red ----------
def faja_img():
    img = Image.new("RGBA", (W + 200, FJ + 12), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.rectangle([0, 6, W + 200, 6 + FJ], fill=(246, 246, 244, 255))
    d.line([(0, 6), (W + 200, 6)], fill=(205, 205, 200, 255), width=2)
    d.line([(0, 5 + FJ), (W + 200, 5 + FJ)], fill=(190, 190, 186, 255), width=2)
    f = fuente("inter_sb", 13)
    s = "FOUNDERS PRIVÉE"
    tw = sum(f.getlength(ch) for ch in s) + 3 * (len(s) - 1)
    paso = tw + 120
    x = 100 + (W - (3 * paso - 120)) / 2
    for _ in range(3):
        xx = x
        for ch in s:
            d.text((xx, 6 + (FJ - 15) / 2), ch, font=f, fill=NOCHE + (255,)); xx += f.getlength(ch) + 3
        x += paso
    sh = Image.new("RGBA", img.size, (0, 0, 0, 0))
    ImageDraw.Draw(sh).rectangle([0, 9, W + 200, 9 + FJ], fill=(0, 0, 0, 110))
    return Image.alpha_composite(sh.filter(ImageFilter.GaussianBlur(4)), img)


FAJA = faja_img()


def poner_faja(a, dy=0.0, ang=0.0):
    im = FAJA if ang == 0 else FAJA.rotate(ang, resample=Image.BICUBIC, expand=True)
    x = (W - im.size[0]) // 2
    y = YF - 6 + dy - (im.size[1] - FAJA.size[1]) / 2
    return pegar(a, im, x, y, 1.0)


# ---------- cancha (filas 1 a 5) ----------
ULT = {}
LEC = {}


def leer(clave, n, t0, cj):
    if clave not in LEC:
        LEC[clave] = lector_mitad(n, t0, cj)
    return LEC[clave].cuadro()


def soltar(prefijo):
    for k in [k for k in LEC if k.startswith(prefijo)]:
        LEC.pop(k).cerrar()


def componer(top, bot, lit_top, lit_bot):
    a = np.empty((H, W, 3), np.uint8)
    a[:HH] = top if lit_top >= 1 else (top.astype(np.float32) * lit_top).astype(np.uint8)
    a[HH:] = bot if lit_bot >= 1 else (bot.astype(np.float32) * lit_bot).astype(np.uint8)
    return a


def cancha(c, k):
    if c < C0["r2"]:                                    # fila 1: las dos enfrentadas, las dos al 100 %
        top = leer("r1N", "7824", 3.9, caja("7824", .5, .20, 1.0))
        bot = post_mitad("4530", leer("r1B", "4530", 0.0, caja("4530", .5, .33, 1.0)))
        ULT[N_], ULT[B_] = top, bot
        if c == C0["r2"] - 1: soltar("r1")
        return poner_faja(componer(top, bot, 1, 1))
    if c < C0["r5"]:
        g = [g for g in GOLPES if g["c0"] <= c < g["c1"]][0]
        kk = c - g["c0"]
        clave = f"g{g['c0']}"
        if g["caja"] == "paneo":
            if clave not in LEC:
                LEC[clave] = Lector(V("5353"), g["desde"], 1080, 1920, uno_a_uno=False, vf_pre=TM)
            full = LEC[clave].cuadro()
            a = recorte(full, caja_paneo(g["desde"] + kk / FPS))
        else:
            a = leer(clave, g["toma"], g["desde"], g["caja"])
        a = post_mitad(g["toma"], a)
        ULT[g["lado"]] = a
        if c == g["c1"] - 1: soltar(clave)
        lt = 1 if g["lado"] == N_ else DIM
        lb = 1 if g["lado"] == B_ else DIM
        return poner_faja(componer(ULT[N_], ULT[B_], lt, lb))
    g = [g for g in G5 if g["c0"] <= c < g["c1"]][0]
    kk = c - g["c0"]
    full = f94(g["s"] + kk)
    top, bot = nb_prot(recorte(full, g["cn"])), nb_prot(recorte(full, g["cb"]))
    ULT[N_], ULT[B_] = top, bot
    lt = 1 if g["lado"] == N_ else DIM
    lb = 1 if g["lado"] == B_ else DIM
    return poner_faja(componer(top, bot, lt, lb))


# ---------- giro ----------
TOP_FIN = (0, 0, 2160, 1920)
BOT_FIN = (0, 1920, 2160, 1920)
K_ARMA0, K_ARMA1 = 2, 14                              # las mitades se abren en 10,467–10,867
K_MUEVE = 26                                          # quieto 12 cuadros; después 7894 sigue desde el cuadro 31
ARMADO = {}


def giro(c, k):
    if k < K_MUEVE:
        full = f94(F_CONG)
        if k < K_ARMA1:
            u = suave((k - K_ARMA0) / (K_ARMA1 - K_ARMA0)) if k >= K_ARMA0 else 0.0
            top = nb_prot(recorte(full, lerp(CJ94_N, TOP_FIN, u)))
            bot = nb_prot(recorte(full, lerp(CJ94_B, BOT_FIN, u)))
            a = componer(top, bot, DIM + (1 - DIM) * u, 1)
        else:
            if "a" not in ARMADO:
                ARMADO["a"] = nb_prot(cv2.resize(full, (W, H), interpolation=cv2.INTER_AREA))
            a = ARMADO["a"].copy()
    else:
        a = nb_prot(cv2.resize(f94(F_CONG + 1 + (k - K_MUEVE)), (W, H), interpolation=cv2.INTER_AREA))
    if k >= K_ARMA1:
        u = suave((k - K_ARMA1) / 8)
        a = arriba_oscuro(a, fuerza=0.58 * u)
    # la faja: la pelota pega (tiembla 3 cuadros) y se cae
    if k < 3:
        a = poner_faja(a, dy=(4, -3, 2)[k])
    elif k < 13:
        t = (k - 2) / 10
        a = poner_faja(a, dy=2300 * t * t, ang=-7 * t)
    return a


# ---------- tomas a pantalla completa ----------
def lector_full(nombre, n, t0, post=(), congelar_desde=None):
    def f(c, k):
        if k == 0 or nombre not in estado:
            if nombre in estado: estado[nombre].cerrar()
            estado[nombre] = Lector(V(n), t0, W, H, uno_a_uno=False, vf_pre=TM if n in HLG else "")
        L = estado[nombre]
        a = L.ult if (congelar_desde is not None and k >= congelar_desde and L.ult is not None) else L.cuadro()
        a = a.copy()
        for p in post: a = p(a)
        return a
    return f


class Ventana7859:
    """ventana 1080×1080 (fuente x 780–2940 de 3840) sobre el mar de la izquierda de la misma toma, ampliado, desenfocado y
    oscurecido (de peor_lugar.py)."""

    def __init__(self, t0):
        self.L = Lector(V("7859"), t0, 1920, 1080, uno_a_uno=False)

    def cuadro(self):
        f = self.L.cuadro()
        win = f[:, 390:1470]
        izq = Image.fromarray(np.ascontiguousarray(f[:, 0:350]))
        fondo = np.asarray(fill_cover(izq, W // 8, H // 8).filter(ImageFilter.GaussianBlur(3)).resize((W, H), Image.BILINEAR))
        a = (fondo.astype(np.float32) * 0.55).astype(np.uint8).copy()
        y0 = (H - 1080) // 2
        a[y0:y0 + 1080] = win
        for i in range(24):
            t = (i + 1) / 25.0
            for j in (y0 + i, y0 + 1079 - i):
                a[j] = (a[j].astype(np.float32) * t + fondo[j].astype(np.float32) * 0.55 * (1 - t)).astype(np.uint8)
        return a

    def cerrar(self):
        self.L.cerrar()


def fila8b(c, k):
    if k == 0 or "r8b" not in estado:
        if "r8b" in estado: estado["r8b"].cerrar()
        estado["r8b"] = Ventana7859(6.4)
    return nb_prot(estado["r8b"].cuadro())


def osc_ramp(c0):
    return lambda a: a


_f8a = lector_full("r8a", "7887", 1.5)
K8A_TXT = 18                                          # v02 (Roma, doc 18): «¿Y PUESTAS?» cruza el corte y sigue 18 cuadros en 7887


def fila8a(c, k):
    """7887 con el mismo arriba_oscuro que 4631 mientras está «¿Y PUESTAS?» (arriba de Gianluca hay espuma);
    después se apaga en 8 cuadros, para que la luz no salte en medio del plano."""
    a = _f8a(c, k)
    u = 1.0 if k < K8A_TXT else 1.0 - suave(min(1.0, (k - K8A_TXT + 1) / 8))
    return arriba_oscuro(a, fuerza=0.58 * u) if u > 0 else a


SEG = [
    dict(c0=0, c1=C0["giro"], fuente=cancha),
    dict(c0=C0["giro"], c1=C0["r6b"], fuente=giro),
    seg(C0["r6b"], C0["r8a"], lector_full("r6b", "4631", 1.567, post=(nb_prot, arriba_oscuro)), "r6b"),
    seg(C0["r8a"], C0["r8b"], fila8a, "r8a"),
    seg(C0["r8b"], C0["cta"], fila8b, "r8b"),
    seg(C0["cta"], N, lector_full("cta", "4631", 4.0, post=(nb_prot, arriba_oscuro), congelar_desde=66), "cta"),
]

# ---------- textos ----------
T = []


def txt(a, b, capa, y=0, x=None, pop=1.0, entra=0, sale=True):
    d = dict(c0=a, c1=b, capa=capa, y=y, pop=pop, entra=entra, sale=sale)
    if x is not None: d["x"] = x
    T.append(d)


# v03 (Roma doc 39): letras en x ≤ 950 (a la derecha están los botones de IG): ancho máximo 816 centrado (x 132–948).
# Los cuatro textos que pasaban (c321–c538) están en y 330–575, arriba de los botones: alcanza con el reposo.
# V1_VERSION=v02 reproduce la v02.
V1_VERSION = os.environ.get("V1_VERSION", "v03")
ANCHO_TXT = None if V1_VERSION == "v02" else 816


def mixta(partes, fk, size, sombra=0.8, radio=14):
    """una línea centrada con tramos de distinto color [(texto, color)], con sombra suave."""
    full = "".join(p for p, _ in partes)
    while ANCHO_TXT and fuente(fk, size).getlength(full) > ANCHO_TXT:
        size -= 2
    base = capa_texto([full], fk, size, color=(255, 255, 255), sombra=sombra, radio_sombra=radio)
    f = fuente(fk, size)
    d = ImageDraw.Draw(base)
    x = (W - f.getlength(full)) / 2
    for p, col in partes:
        if col != (255, 255, 255):
            d.text((x, radio), p, font=f, fill=col + (255,))
        x += f.getlength(p)
    return base


def pastilla(partes, size=50):
    """cartel del juez sobre la faja: azul noche al 92 %, texto blanco, la palabra de color en celeste."""
    f = fuente("disp_xb", size)
    full = "".join(p for p, _ in partes)
    tw = f.getlength(full)
    bw, bh = int(tw + 88), int(size * 1.9)
    img = Image.new("RGBA", (W, bh + 30), (0, 0, 0, 0))
    x0 = (W - bw) // 2
    sh = Image.new("RGBA", img.size, (0, 0, 0, 0))
    ImageDraw.Draw(sh).rounded_rectangle([x0, 19, x0 + bw, 19 + bh], radius=bh // 2, fill=(0, 0, 0, 130))
    img = Image.alpha_composite(img, sh.filter(ImageFilter.GaussianBlur(9)))
    d = ImageDraw.Draw(img)
    d.rounded_rectangle([x0, 15, x0 + bw, 15 + bh], radius=bh // 2, fill=NOCHE + (236,), outline=(255, 255, 255, 60), width=2)
    asc, desc = f.getmetrics()
    y = 15 + (bh - (asc + desc)) / 2 + 2
    x = (W - tw) / 2
    for p, col in partes:
        d.text((x, y), p, font=f, fill=col + (255,)); x += f.getlength(p)
    return img


BLANCO = (255, 255, 255)
Y_PAST = H // 2 - (int(50 * 1.9) + 30) // 2


def marcador(neg, bla, alfa=1.0, E=1.3):
    """marcador de transmisión arriba a la izquierda: NEGRA / BLANCA y el puntaje; AD en celeste.
    v01 final: ×1,3 (letra de 32 a 42 px), para que se lea al ancho de un teléfono."""
    q = lambda v: int(round(v * E))
    f = fuente("disp_xb", q(32))
    img = Image.new("RGBA", (q(420), q(130)), (0, 0, 0, 0))
    sh = Image.new("RGBA", img.size, (0, 0, 0, 0))
    bw, bh = q(282), q(92)
    ImageDraw.Draw(sh).rounded_rectangle([8, 12, 8 + bw, 12 + bh], radius=q(12), fill=(0, 0, 0, 120))
    img = Image.alpha_composite(img, sh.filter(ImageFilter.GaussianBlur(8)))
    d = ImageDraw.Draw(img)
    d.rounded_rectangle([8, 8, 8 + bw, 8 + bh], radius=q(12), fill=NOCHE + (232,))
    d.line([(q(20), 8 + bh // 2), (bw - 4, 8 + bh // 2)], fill=(255, 255, 255, 50), width=2)
    for i, (nombre, pts, cuad) in enumerate((("NEGRA", neg, (12, 12, 12)), ("BLANCA", bla, (245, 245, 245)))):
        y = 8 + i * (bh // 2)
        d.rounded_rectangle([q(22), y + q(14), q(40), y + q(32)], radius=3, fill=cuad + (255,), outline=(255, 255, 255, 140), width=2)
        d.text((q(52), y + q(4)), nombre, font=f, fill=(255, 255, 255, 255))
        col = CEL if pts == "AD" else BLANCO
        d.text((8 + bw - q(18) - f.getlength(pts), y + q(4)), pts, font=f, fill=col + (255,))
    if alfa < 1:
        a = np.asarray(img).copy(); a[..., 3] = (a[..., 3] * alfa).astype(np.uint8); img = Image.fromarray(a)
    return img


X_M, Y_M = 40, 232
g_r2_gan = GOLPES[3]["c0"]; g_r3_gan = GOLPES[7]["c0"]; g_r4_gan = GOLPES[13]["c0"]
# v02 (mezcla): el árbitro canta 0,10 s después del golpe ganador (antes 0,03: el golpe tapaba el arranque de la voz)
RET_VOZ = float(os.environ.get("RET_VOZ", 0.10))
G_GAN = float(os.environ.get("G_GAN", 0.16)); G_ARMA = float(os.environ.get("G_ARMA", 0.6)); C_ARMA = float(os.environ.get("C_ARMA", 0.35))
T_VOZ["v2"] = g_r2_gan / FPS + RET_VOZ
T_VOZ["v3"] = g_r3_gan / FPS + RET_VOZ
T_VOZ["v4"] = g_r4_gan / FPS + RET_VOZ
M_IG = marcador("40", "40"); M_AN = marcador("AD", "40"); M_AB = marcador("40", "AD")
txt(0, g_r2_gan, M_IG, y=Y_M, x=X_M, entra=0, sale=False)
txt(g_r2_gan, g_r3_gan, M_AN, y=Y_M, x=X_M, entra=0, sale=False)
txt(g_r3_gan, g_r4_gan, M_IG, y=Y_M, x=X_M, entra=0, sale=False)
txt(g_r4_gan, C0["r5"], M_AB, y=Y_M, x=X_M, entra=0, sale=False)
for g in G5:                                          # fila 5: el marcador titila, la ventaja va y viene con cada golpe
    for cc in range(g["c0"], g["c1"]):
        kk = cc - g["c0"]
        al = 1.0 if kk >= 2 else 0.45
        txt(cc, cc + 1, marcador("AD" if g["lado"] == N_ else "40", "AD" if g["lado"] == B_ else "40", al),
            y=Y_M, x=X_M, entra=0, sale=False)
for cc in range(C0["giro"], C0["giro"] + 6):          # se apaga cuando la pelota pega en la faja
    txt(cc, cc + 1, marcador("40", "40", 1 - (cc - C0["giro"] + 1) / 6), y=Y_M, x=X_M, entra=0, sale=False)

# apuesta: la pregunta sobre la red desde el cuadro 0
txt(0, g_r2_gan, pastilla([("¿QUIÉN GANA ", BLANCO), ("EL PUNTO?", CEL)], 50), y=Y_PAST, entra=0)   # v02: hasta «VENTAJA NEGRA»
# lo que canta el juez, después de cada golpe ganador
txt(g_r2_gan, GOLPES[6]["c0"], pastilla([("VENTAJA ", BLANCO), ("NEGRA", CEL)]), y=Y_PAST, pop=1.12, entra=2)
txt(g_r3_gan, GOLPES[11]["c0"], pastilla([("IGUALES", BLANCO)]), y=Y_PAST, pop=1.12, entra=2)
txt(g_r4_gan, G5[2]["c0"], pastilla([("VENTAJA ", BLANCO), ("BLANCA", CEL)]), y=Y_PAST, pop=1.12, entra=2)

# giro: con la voz
G = C0["giro"]
c_v5 = int(round(T_V5 * FPS))
c_era = int(round((T_V5 + 1.434) * FPS))
c_fin = C0["r7"]
L1 = mixta([("NO ERA UNO CONTRA UNO.", BLANCO)], "disp_xb", 70)
L2 = mixta([("ERA UN ", BLANCO), ("DOBLES.", CEL)], "disp_xb", 124)
txt(c_v5, c_fin, L1, y=330, pop=1.06, entra=3)
txt(c_era, c_fin, L2, y=440, pop=1.12, entra=3)
# reenganche
txt(C0["r7"], C0["r8a"] + K8A_TXT, mixta([("¿Y PUESTAS?", BLANCO)], "disp_xb", 132), y=380, pop=1.14, entra=2)   # v02: cruza el corte

# CTA: ficha del logo + una pregunta y una acción
lg = Image.open(LOGO).convert("RGB")
LS = 150
lg = lg.resize((LS, LS), Image.LANCZOS)
ficha = Image.new("RGBA", (W, LS + 30), (0, 0, 0, 0))
m_ = Image.new("L", (LS, LS), 0); ImageDraw.Draw(m_).rounded_rectangle([0, 0, LS - 1, LS - 1], radius=int(LS * 0.12), fill=255)
sh = Image.new("RGBA", ficha.size, (0, 0, 0, 0))
ImageDraw.Draw(sh).rounded_rectangle([(W - LS) // 2, 12, (W + LS) // 2, 12 + LS], radius=int(LS * 0.12), fill=(0, 0, 0, 120))
ficha = Image.alpha_composite(ficha, sh.filter(ImageFilter.GaussianBlur(10)))
ficha.paste(lg, ((W - LS) // 2, 4), m_)
CT = C0["cta"]
txt(CT, N, ficha, y=210, x=0, entra=4, sale=False)
txt(CT + 4, N, mixta([("¿QUIÉN LLEVA ", BLANCO), ("LA OTRA?", CEL)], "disp_xb", 84), y=390, pop=1.1, entra=3, sale=False)
txt(CT + 14, N, capa_texto(["Etiquetá a tu pareja de dobles."], "disp_b", 54, sombra=0.8, radio_sombra=14), y=500, pop=1.05,
    entra=4, sale=False)
txt(CT + 22, N, capa_texto(["Remera Founders Privée · blanca y negra"], "inter_m", 40, color=(225, 232, 242), sombra=0.8,
                           radio_sombra=10), y=585, entra=5, sale=False)
for t in T:                                            # nada de texto en la zona de la interfaz de IG de abajo
    assert t["y"] + t["capa"].size[1] <= 1600, t


# ---------- audio ----------
def filtrar(n, f1, f2):
    F = np.fft.rfft(n); fr = np.fft.rfftfreq(len(n), 1 / SR)
    F[(fr < f1) | (fr > f2)] = 0
    return np.fft.irfft(F, len(n))


def toc(x, t, g=0.3, f1=1050.0):
    """golpe de pelota de tenis: dos parciales amortiguados + clic de ruido."""
    n = int(0.12 * SR); i = int(t * SR); tt = np.arange(n) / SR
    rng = np.random.default_rng(int(t * 1000))
    s = 0.55 * np.sin(2 * np.pi * f1 * tt) * np.exp(-tt / 0.018) + 0.45 * np.sin(2 * np.pi * 420 * tt) * np.exp(-tt / 0.035)
    cl = filtrar(rng.normal(0, 1, n), 1500, 8000) * np.exp(-tt / 0.003)
    s = s + 0.35 * cl / (np.abs(cl).max() + 1e-9)
    m = min(n, len(x) - i)
    x[i:i + m] += s[:m] * g


def pique(x, t, g=0.3):
    n = int(0.25 * SR); i = int(t * SR); tt = np.arange(n) / SR
    f = 180 * (1 + 0.8 * np.exp(-tt / 0.01))
    s = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-tt / 0.05)
    m = min(n, len(x) - i)
    x[i:i + m] += s[:m] * g
    toc(x, t, g * 0.4, f1=780)


def red(x, t, g=0.4):
    """la pelota pega en la faja: golpe sordo + roce de la red."""
    golpe(x, t, g, f0=78, caida=0.10)
    i0, i1 = int(t * SR), int((t + 0.35) * SR)
    rng = np.random.default_rng(31)
    n = filtrar(rng.normal(0, 1, i1 - i0), 250, 1800)
    tt = np.arange(i1 - i0) / SR
    x[i0:i1] += n / (np.abs(n).max() + 1e-9) * np.exp(-tt / 0.07) * np.minimum(1, tt / 0.004) * g * 0.6


def sonido(x, dur):
    pique(x, 0.02, 0.30); pique(x, 0.80, 0.22)
    # pulso de la cancha: grave cada 0,6 s de la fila 2 a la 4, y un dron que sube hasta la red
    for b in np.arange(T0["r2"], T0["r5"] - 1e-6, BEAT):
        golpe(x, b, 0.10, f0=48, caida=0.16)
    y = np.zeros_like(x); dron(y, T0["r2"], T0["giro"], f=110, g=1.0)
    i0, i1 = int(T0["r2"] * SR), int(T0["giro"] * SR)
    x[i0:i1] += y[i0:i1] * np.geomspace(0.05, 0.17, i1 - i0)
    # un toc por golpe; el ganador suena más fuerte y con un grave
    for g in GOLPES:
        toc(x, g["c0"] / FPS, 0.34)
    for gg in (g_r2_gan, g_r3_gan, g_r4_gan):
        toc(x, gg / FPS, 0.45, f1=980); golpe(x, gg / FPS, G_GAN, f0=52, caida=0.18)
    for g in G5:                                       # fila 5: el pulso sube con cada golpe
        toc(x, g["c0"] / FPS, 0.36); golpe(x, g["c0"] / FPS, 0.16, f0=50, caida=0.12)
    barrido(x, T0["r5"], T0["giro"] - T0["r5"], 0.09, 400, 6000)
    # la pelota pega en la faja → 0,4 s de casi silencio → golpe grave con la voz
    gi = T0["giro"]
    x[int(gi * SR):int((gi + 0.43) * SR)] *= 0.03
    red(x, gi, 0.55)
    golpe(x, gi + K_ARMA1 / FPS - 0.01, G_ARMA, f0=40, caida=C_ARMA); brillo(x, gi + K_ARMA1 / FPS, 0.05, 1.4)
    dron(x, gi + 0.5, T0["r6b"] + 0.3, f=46, g=0.035)
    golpe(x, T0["r6b"], 0.30, f0=46, caida=0.3)       # «dobles»: corte a 4631
    if not SIN_MUSICA:
        r7 = T0["r7"]
        golpe(x, r7, 0.5, f0=44, caida=0.5); brillo(x, r7 + 0.02, 0.07, 1.4)
        acordes = [[220.0, 277.2, 329.6], [185.0, 220.0, 277.2], [146.8, 220.0, 293.7], [164.8, 246.9, 329.6]]
        t_, i = r7, 0
        while t_ < DUR - 1e-6:
            colchon(x, t_, min(DUR, t_ + 2 * BEAT), acordes[i % 4], 0.05, ataque=0.03, suelta=0.25); i += 1; t_ += 2 * BEAT
        for b in np.arange(r7, DUR - 1e-6, BEAT):
            golpe(x, b, 0.30, f0=50, caida=0.22); tic(x, b + BEAT / 2, 0.06, 6000)
        barrido(x, T0["cta"] - 0.18, 0.18, 0.05, 2500, 500)
        golpe(x, T0["cta"], 0.34, f0=46, caida=0.5)
    else:
        golpe(x, T0["r7"], 0.35, f0=44, caida=0.4); golpe(x, T0["cta"], 0.28, f0=46, caida=0.4)
    i0 = int((DUR - 0.45) * SR); x[i0:] *= np.linspace(1, 0, len(x) - i0)


REAL = [
    (gi_ := T0["giro"] + K_ARMA1 / FPS, audio_clip(V("7894"), 1.0, T0["r6b"] - gi_, gan=0.55, fade=0.25)),   # el mar aparece
    (T0["r6b"], audio_clip(V("4631"), 1.567, T0["r8a"] - T0["r6b"], gan=0.55, fade=0.1)),
    (T0["r8a"], audio_clip(V("7887"), 1.5, T0["r8b"] - T0["r8a"], gan=0.35 if not SIN_MUSICA else 0.6, fade=0.08)),
    (T0["r8b"], audio_clip(V("7859"), 6.4, T0["cta"] - T0["r8b"], gan=0.35 if not SIN_MUSICA else 0.6, fade=0.08)),
    (T0["cta"], audio_clip(V("4631"), 4.0, DUR - T0["cta"], gan=0.55 if not SIN_MUSICA else 0.8, fade=0.2)),
]
VOCES = [(T_VOZ[k], leer_wav(os.path.join(VOZ, f"{k}.wav"))) for k in ("v1", "v2", "v3", "v4", "v5")]

print("duración", round(DUR, 3), {k: round(v, 3) for k, v in T0.items()}, {k: round(v, 3) for k, v in T_VOZ.items()})
if os.environ.get("PREVIEW"):                      # hoja rápida: cuadros sueltos (las tomas se leen desde el inicio del golpe)
    pedidos = [int(v) for v in os.environ.get("CUADROS", "").split(",") if v] or \
              [0, 20] + [g["c0"] for g in GOLPES] + [g["c0"] for g in G5[::3]] + [306, 312, 320, 334, 364, 384, 404, 424, 459, 474, 534]
    hoja = []
    for cc in pedidos:
        sg = [s for s in SEG if s["c0"] <= cc < s["c1"]][0]
        estado.clear(); LEC.clear()
        k0 = cc - sg["c0"]
        if sg["fuente"] is cancha:
            g = [g for g in GOLPES if g["c0"] <= cc < g["c1"]]
            if g:                                          # el lado apagado: el último golpe de ese lado
                prev = [p for p in GOLPES if p["c1"] <= g[0]["c0"] and p["lado"] != g[0]["lado"]]
                src = prev[-1] if prev else None
                if src is None:
                    cancha(0, 0); soltar("r1")
                else:
                    cancha(src["c0"], 0); soltar("g")
                img = cancha(cc, 0)
            else:
                img = cancha(cc, 0)
        else:
            img = sg["fuente"](cc, k0)
        img = np.ascontiguousarray(img, np.uint8).copy()
        for t in T:
            if t["c0"] <= cc < t["c1"]:
                if t.get("x") is not None: pegar(img, t["capa"], t["x"], t["y"], 1.0)
                else: pegar_esc(img, t["capa"], t["y"], 1.0, 1.0)
        soltar("")
        im = Image.fromarray(img).resize((360, 640), Image.LANCZOS)
        ImageDraw.Draw(im).text((6, 6), str(cc), fill=(255, 255, 0))
        hoja.append(im)
    cols = 10
    out = Image.new("RGB", (360 * cols, 640 * ((len(hoja) + cols - 1) // cols)))
    for i, im in enumerate(hoja): out.paste(im, ((i % cols) * 360, (i // cols) * 640))
    out.save(os.environ["PREVIEW"], quality=85)
    sys.exit(0)
# v01: voz/fondo medido 19,2 / 5,9 / 3,8 / 3,0 / 4,3 dB con 12 dB de ducking → se baja más el fondo bajo la voz
DUCK = float(os.environ.get("DUCK", 15)); GAN_VOZ = float(os.environ.get("GAN_VOZ", 1.0)); ANTICIPO = float(os.environ.get("ANTICIPO", 0.04))
if os.environ.get("SOLO_AUDIO"):                   # ajustar la mezcla sin componer el video
    from reel import mezcla
    print(json.dumps(mezcla(sonido, VOCES, DUR, os.environ["SOLO_AUDIO"], 0.82, REAL, DUCK, GAN_VOZ, ANTICIPO, True)))
    sys.exit(0)
render(salida, N, SEG, T, sonido, VOCES, techo=0.82, extra_audio=REAL, duck_db=DUCK, gan_voz=GAN_VOZ, anticipo=ANTICIPO, corregir=True)
json.dump(dict(T0=T0, C0=C0, T_VOZ=T_VOZ, golpes=[{k: v for k, v in g.items()} for g in GOLPES], fila5=G5,
               cajas=dict(CJ94_N=CJ94_N, CJ94_B=CJ94_B, CJ94_N0=CJ94_N0, CJ94_B0=CJ94_B0)),
          open(salida + ".v1.json", "w"), indent=1, default=str)
