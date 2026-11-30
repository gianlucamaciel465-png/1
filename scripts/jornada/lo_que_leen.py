# J30-V2 «Lo que leen» · video de marca para @rocce.ar (29/11/2026). Guion v02 de Fede (piezas/JORNADA_2026-11-30/
# 06_fede_guiones_v02.md, J30-V2) con los cambios de Roma (05_roma_revision_guiones.md, V2) y la voz oficial ya generada
# (TRABAJO/jornada5/voz_v2, modo natural).
# Apuesta: «ESTA REMERA TIENE DOS FRASES. / PUESTA, ¿CUÁL LEÉS VOS?» → «¿LA DE ADELANTE?» → en contra: para leerla bajás la
# cabeza y la ves dada vuelta; la de atrás, nunca → GIRO (en la misma baranda, frente → espalda): «NINGUNA ES PARA VOS.» →
# reenganche: la de adelante la lee el que te cruza, la de atrás el que te ve irte, lo que dejás atrás lleva un nombre → CTA.
# Cambios de Pedro sobre el guion (para Roma):
#  - la línea de tiempo sale de la voz (cada corte cae 0,10 s después de que termina su frase y cada frase entra 0,08 s
#    después del corte): la pieza dura ≈20,5 s y no 18,6, porque la frase 1 dura 3,23 s (en el guion, 2,2);
#  - fila 1: 3375 desde 0,10 (en 0,0 el estampado está cortado por el borde derecho). La toma dura 2,30 s: la cola de la frase 1
#    («¿cuál leés vos?») cae sobre la foto A, que muestra la respuesta que espera el que mira;
#  - foto A: ventana 9:16 x 1200–2287 (el punto de «close.» termina en x ≈2090), empuje 1,00 → 1,10 hacia el estampado;
#  - fila 4: la foto A girada 180° sin espejar, ventana x 1490–2576 (entra el mar del borde derecho, que queda a la izquierda);
#  - fila 5 (v02, Roma doc 22): 7857 3,97–6,50, donde terminó la fila 3 (en v01 era 4625, la misma remera en la roca que el
#    cierre). Los dos textos van abajo con placa, como la fila 3, y la toma va muda (las olas suben al final);
#  - foto B: la foto es horizontal, así que «más abierta» (x 700–2140) no entra en 9:16 sin cortar. Va en una ventana más ancha
#    sobre la misma foto ampliada y desenfocada (franja sin persona de la izquierda: cielo, mar y rocas), como en las tomas
#    horizontales de la casa;
#  - fila 8: 7793 2,5–4,4: desde ≈4,5 la «e» final de «Privée» toca el borde derecho (V1 usa 7793 2,0–2,35);
#  - la foto ya salió en «Casi» v02 (29/11, recorte x 1316–2403). Lo decide Roma.
# Color: 3375, 4531, 4530 y 4627 son HLG → SDR (TM); blancos neutros con la cursiva celeste protegida. La foto es
# Display P3 → sRGB (ImageCms) con el blanco neutralizado (como en casi.py).
# Uso: python3 scripts/jornada/lo_que_leen.py SALIDA.mp4      (PREVIEW=hoja.jpg [CUADROS=…] → hoja rápida;
#      SOLO_AUDIO=x.wav → solo la mezcla, para medir)
import sys, os, json, math, io
sys.path.insert(0, os.path.dirname(__file__))
from marca_comun import *
from marca_comun import TM
import cv2

OR = os.path.join(RAIZ, "ORIGINALES")
M26 = "/mnt/project-files/material_gianluca/2026-11-26"
VOZ = os.path.join(RAIZ, "TRABAJO/jornada5/voz_v2")
LOGO = os.path.join(RAIZ, "LOGO/rocce_logo.png")
FOTO = os.path.join(RAIZ, "PRODUCTO/blanca_puesta_frente_detalle_mar.jpg")
HLG = {"3375", "4625", "4531", "4530", "4627"}
salida = sys.argv[1]
BLANCO = (255, 255, 255)


def V(n):
    p = os.path.join(OR, f"IMG_{n}.mov")
    return p if os.path.exists(p) else os.path.join(M26, f"IMG_{n}.mov")


# ---------- línea de tiempo desde la voz ----------
VJ = json.load(open(os.path.join(VOZ, "voz.json")))["frases"]
DV = {k: v["duracion"] for k, v in VJ.items()}
ENTRA, COLA = 0.08, 0.10


def palabra(k, w):
    for tr in VJ[k]["tramos"]:
        for t, p in tr["palabras"]:
            if p == w: return max(0.0, t)
    raise KeyError((k, w))


def cf(t): return int(math.ceil(t * FPS - 1e-6))


C0, TV = {}, {}
C0["r1"] = 0; TV["w1"] = 0.05
C0["r2"] = 64                                          # 3375 0,10–2,233
TV["w2"] = TV["w1"] + DV["w1"] + 0.08
C0["r3"] = cf(TV["w2"] + DV["w2"] + COLA)
TV["w3"] = C0["r3"] / FPS + ENTRA
C0["r4"] = int(round((TV["w3"] + palabra("w3", "y") - 0.03) * FPS))   # corte justo antes de «y la ves dada vuelta»
C0["r5"] = cf(TV["w3"] + DV["w3"] + COLA)
TV["w4"] = C0["r5"] / FPS + ENTRA
C0["giro"] = cf(TV["w4"] + DV["w4"] + COLA)
TV["w5"] = C0["giro"] / FPS + 0.30                     # 0,3 s sin texto y casi en silencio
C_CORTE = C0["giro"] + 18                              # 4531 3,5–4,1 → 4530 1,0–2,2
C0["r7"] = C0["giro"] + 54
TV["w6a"] = C0["r7"] / FPS + ENTRA
C0["r8"] = cf(TV["w6a"] + DV["w6a"] + COLA)
TV["w6b"] = C0["r8"] / FPS + ENTRA
C0["r9"] = cf(TV["w6b"] + DV["w6b"] + COLA)
TV["w7"] = C0["r9"] / FPS + 0.10
C0["cta"] = cf(TV["w7"] + DV["w7"] + 0.12)
TV["w8"] = C0["cta"] / FPS + 0.15
N = C0["cta"] + 90
DUR = N / FPS
T0 = {k: v / FPS for k, v in C0.items()}
assert TV["w5"] + DV["w5"] <= T0["r7"] - 0.05
assert TV["w8"] + DV["w8"] <= DUR - 0.3
R8_T0 = 2.5
assert R8_T0 + (C0["r9"] - C0["r8"]) / FPS <= 4.45, "7793: la cursiva toca el borde desde ≈4,5"
R5_T0 = 3.97                                          # v02: sigue 7857 donde terminó la fila 3 (2,6 + 1,367)
assert R5_T0 + (C0["giro"] - C0["r5"]) / FPS <= 6.95, "7857 dura 6,965 s"


# ---------- color ----------
def nb_prot(a):
    """blancos neutros sin tocar la cursiva celeste ni el cielo azul (de iguales.py)."""
    ai = a.astype(np.int16)
    cur = ((ai[..., 2] - ai[..., 0] > 22) & (ai[..., 2] > 130)).astype(np.float32)
    w = cv2.GaussianBlur(cv2.dilate(cur, np.ones((7, 7), np.uint8)), (0, 0), 2.5)[..., None]
    y = neutro_blancos(a).astype(np.float32)
    return np.clip(y * (1 - w) + a.astype(np.float32) * w + 0.5, 0, 255).astype(np.uint8)


def oscuro(y0, y1, fuerza):
    """oscurece una franja horizontal con degradé (para textos sobre fondo claro)."""
    def f(a):
        yy = np.arange(a.shape[0], dtype=np.float32)[:, None, None]
        m = np.ones_like(yy)
        if y0 is None:                                 # de arriba hasta y1
            m = 1 - fuerza * np.clip((y1 - yy) / 520, 0, 1)
        else:                                          # de y0 hacia abajo
            m = 1 - fuerza * np.clip((yy - y0) / 420, 0, 1)
        return (a.astype(np.float32) * m).astype(np.uint8)
    return f


ARRIBA = oscuro(None, 880, 0.55)
ARRIBA9 = oscuro(None, 1000, 0.72)                     # v02: CTA (la línea chica de abajo medía 2,1:1); la remera empieza en y ≈1025


_WB = {}


def wb_3375(a):
    """3375 (interior, luz cálida): la tela pasa de (234, 205, 181) en 0,1 s a (232, 196, 168) en 1,8 s (croma 0,22 → 0,28),
    fuera del rango de neutro_blancos. Ganancias por cuadro desde la mediana de la tela (claro, croma < 0,42, R > B) hacia un
    blanco apenas cálido de la misma luminancia (204 : 199 : 194), suavizadas en el tiempo (sin parpadeo), con peso por
    blancura (la piel y la tinta casi no cambian) y la estrella celeste protegida."""
    x = a.astype(np.float32)
    mx = x.max(2, keepdims=True); mn = x.min(2, keepdims=True); lum = x.mean(2, keepdims=True)
    ch = (mx - mn) / np.maximum(mx, 1)
    p = x[::4, ::4].reshape(-1, 3); pl = lum[::4, ::4].reshape(-1); pc = ch[::4, ::4].reshape(-1)
    sel = (pl > 150) & (pc < 0.42) & (p[:, 0] > p[:, 2])
    if sel.sum() > 2000:
        med = np.median(p[sel], 0)
        g = (med.mean() * np.array([204 / 199.0, 1.0, 194 / 199.0]) / med).astype(np.float32)
        _WB["g"] = g if "g" not in _WB else (0.7 * _WB["g"] + 0.3 * g)
    g = _WB.get("g", np.array([204.0 / 225.0, 199.0 / 196.0, 194.0 / 175.0], np.float32))
    w = np.clip((lum / 255 - 0.45) / 0.15, 0, 1) * np.clip((0.42 - ch) / 0.10, 0, 1)
    ai = a.astype(np.int16)
    cur = ((ai[..., 2] - ai[..., 0] > 10) & (ai[..., 2] > 120)).astype(np.float32)
    w = w * (1 - cv2.GaussianBlur(cv2.dilate(cur, np.ones((7, 7), np.uint8)), (0, 0), 2.5)[..., None])
    return np.clip(x * (1 + (g - 1) * w) + 0.5, 0, 255).astype(np.uint8)


def foto_srgb_neutra():
    from PIL import ImageCms
    im = Image.open(FOTO)
    prof = ImageCms.ImageCmsProfile(io.BytesIO(im.info["icc_profile"]))
    a = np.asarray(ImageCms.profileToProfile(im, prof, ImageCms.createProfile("sRGB"), renderingIntent=0, outputMode="RGB"))
    x = a.astype(np.float32)
    r = x[:, 700:2400].reshape(-1, 3); l = r.mean(1); mx = r.max(1); mn = r.min(1); ch = (mx - mn) / np.maximum(mx, 1)
    med = r[(l > 165) & (ch < 0.15)].mean(0); g = med.mean() / med
    lum = x.mean(2, keepdims=True) / 255
    chh = (x.max(2, keepdims=True) - x.min(2, keepdims=True)) / np.maximum(x.max(2, keepdims=True), 1)
    w = np.clip((lum - 0.30) / 0.25, 0, 1) * np.clip((0.22 - chh) / 0.08, 0, 1)
    return np.clip(x * (1 + (g - 1) * w) + 0.5, 0, 255).astype(np.uint8)


FA = foto_srgb_neutra()                                # 2576×1932 sRGB
FH, FW = FA.shape[:2]
ESTAMPADO = (1835.0, 1045.0)                           # centro de «ROCCÉ / so f★cking close.» en la foto


def suave_(u): return u * u * (3 - 2 * u)


def ventana(img, cx, cy, ancho, out=(W, H)):
    """recorte de ancho `ancho` (proporción de out) centrado en (cx, cy), con interpolación subpíxel."""
    s = out[0] / ancho
    M = np.float32([[s, 0, out[0] / 2 - s * cx], [0, s, out[1] / 2 - s * cy]])
    return cv2.warpAffine(img, M, out, flags=cv2.INTER_AREA if s < 1 else cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT)


def foto_a(c, k):
    """foto A: ventana x 1200–2287, empuje 1,00 → 1,10 hacia el estampado."""
    n = C0["r3"] - C0["r2"]; u = suave_(min(1.0, k / max(1, n - 1)))
    z = 1.0 + 0.10 * u
    w0 = 1087.0; cx0, cy0 = 1200 + w0 / 2, FH / 2
    cx = cx0 + (ESTAMPADO[0] - cx0) * (1 - 1 / z); cy = cy0 + (ESTAMPADO[1] - cy0) * (1 - 1 / z)
    return ventana(FA, cx, cy, w0 / z)


FA_GIRADA = np.ascontiguousarray(FA[:, 1490:2576][::-1, ::-1])   # 180°, sin espejar


def foto_girada(c, k):
    n = C0["r5"] - C0["r4"]; u = suave_(min(1.0, k / max(1, n - 1)))
    z = 1.0 + 0.04 * u
    w0 = FA_GIRADA.shape[1]
    return ventana(FA_GIRADA, w0 / 2, FH / 2, w0 / z)


# foto B: ventana más ancha (x 700–2140) sobre la misma foto ampliada y desenfocada
B_X0, B_X1, B_Y0 = 700, 2140, 360
_fb = Image.fromarray(np.ascontiguousarray(FA[:, 0:330]))
FONDO_B = (np.asarray(fill_cover(_fb, W // 8, H // 8).filter(ImageFilter.GaussianBlur(3)).resize((W, H), Image.BILINEAR))
           .astype(np.float32) * 0.55)
_sb = W / (B_X1 - B_X0)
VEN_B = cv2.resize(FA[:, B_X0:B_X1], (W, int(round(FH * _sb))), interpolation=cv2.INTER_AREA)


def foto_b_base():
    a = FONDO_B.copy()
    h = VEN_B.shape[0]; y0 = B_Y0
    a[y0:y0 + h] = VEN_B[:min(h, H - y0)]
    for i in range(28):                                # bordes fundidos con el fondo
        t = (i + 1) / 29.0
        for j in (y0 + i, y0 + h - 1 - i):
            if 0 <= j < H: a[j] = VEN_B[j - y0] * t + FONDO_B[j] * (1 - t)
    return a


FB = foto_b_base()


def foto_b(c, k):
    n = C0["r8"] - C0["r7"]; u = suave_(min(1.0, k / max(1, n - 1)))
    z = 1.0 + 0.04 * u
    a = ventana(FB, W / 2, B_Y0 + VEN_B.shape[0] / 2 * 0.9, W / z)
    return ARRIBA(np.clip(a, 0, 255).astype(np.uint8))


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


ABAJO = oscuro(1180, None, 0.45)
SEG = [
    seg(C0["r1"], C0["r2"], lector_full("r1", "3375", 0.10, post=(wb_3375,)), "r1"),
    dict(c0=C0["r2"], c1=C0["r3"], fuente=foto_a),
    seg(C0["r3"], C0["r4"], lector_full("r3", "7857", 2.6, post=(ABAJO,)), "r3"),
    dict(c0=C0["r4"], c1=C0["r5"], fuente=foto_girada),
    seg(C0["r5"], C0["giro"], lector_full("r5", "7857", R5_T0, post=(ABAJO,)), "r5"),
    seg(C0["giro"], C_CORTE, lector_full("g1", "4531", 3.5, post=(nb_prot, ARRIBA)), "g1"),
    seg(C_CORTE, C0["r7"], lector_full("g2", "4530", 1.0, post=(nb_prot, ARRIBA)), "g2"),
    dict(c0=C0["r7"], c1=C0["r8"], fuente=foto_b),
    seg(C0["r8"], C0["r9"], lector_full("r8", "7793", R8_T0, post=(ABAJO,)), "r8"),
    seg(C0["r9"], N, lector_full("r9", "4627", 0.0, post=(nb_prot, ARRIBA9), congelar_desde=N - C0["r9"] - 6), "r9"),
]

# ---------- textos ----------
T = []


def txt(a, b, capa, y=0, x=None, pop=1.0, entra=0, sale=True):
    y = y - getattr(capa, "dy", 0)                     # las capas con barra traen margen arriba: el texto queda donde estaba
    d = dict(c0=a, c1=b, capa=capa, y=y, pop=pop, entra=entra, sale=sale)
    if x is not None: d["x"] = x
    T.append(d)


# v03 (Roma doc 39): letras en x ≤ 950 (a la derecha están los botones de IG). Arriba, ancho 816 centrado en reposo; abajo
# (textos en y > 1000), el ancho entra en 950 incluso en el pico del pop: ancho ≤ 820/pop. V2_VERSION=v02 reproduce la v02.
V2_VERSION = os.environ.get("V2_VERSION", "v03")
ANCHO_TXT = W - 110 if V2_VERSION == "v02" else 816


def ab(pop):
    """ancho máximo de un texto de abajo con ese pop."""
    return W - 110 if V2_VERSION == "v02" else int(2 * (950 - W / 2) / pop)


def bloque(lineas, size, fk="disp_xb", placa=0.0, ancho=None):
    """líneas centradas [[(texto, color), …], …] con sombra suave; placa > 0 → placa oscura difusa detrás."""
    full = ["".join(p for p, _ in ln) for ln in lineas]
    f = fuente(fk, size)
    ancho = ancho or ANCHO_TXT
    while max(f.getlength(l) for l in full) > ancho:
        size -= 2; f = fuente(fk, size)
    rs = 14
    base = capa_texto(full, fk, size, color=BLANCO, sombra=0.8, radio_sombra=rs)
    d = ImageDraw.Draw(base); lh = int(size * 1.08)
    for i, ln in enumerate(lineas):
        x = (W - f.getlength(full[i])) / 2
        for p, col in ln:
            if col != BLANCO: d.text((x, rs + i * lh), p, font=f, fill=col + (255,))
            x += f.getlength(p)
    if not placa: return base
    # v02: barra translúcida que llega a 40 px o más de cada letra (el contraste se mide en un anillo de 22–40 px,
    # fuera de la sombra): margen de M px arriba y abajo para que la barra no se corte en el borde de la capa
    M = 44
    ext = Image.new("RGBA", (base.size[0], base.size[1] + 2 * M), (0, 0, 0, 0)); ext.paste(base, (0, M))
    out = fondo_suave(ext, alfa=placa, pad=40)
    out.dy = M
    return out


def ct(t): return int(round(t * FPS))


BARRA = 0.45                                           # v02: barra detrás de todos los textos de las filas
BARRA_CLARA = 0.60                                     # sobre la remera blanca o el cielo (filas 1, 2 y 4): con 0,45 medían 2,4–2,9:1
Y_T = 250                                              # textos de arriba
Y_B = 1300                                             # textos de abajo
c_puesta = ct(TV["w1"] + palabra("w1", "Puesta") - 0.03)
txt(0, c_puesta, bloque([[("ESTA REMERA", BLANCO)], [("TIENE DOS FRASES.", BLANCO)]], 96, placa=BARRA_CLARA), y=Y_T, pop=1.08)
txt(c_puesta, ct(TV["w2"]), bloque([[("PUESTA,", BLANCO)], [("¿CUÁL LEÉS ", BLANCO), ("VOS?", CEL)]], 104, placa=BARRA_CLARA),
    y=Y_T, pop=1.10, entra=2)
txt(ct(TV["w2"]), C0["r3"], bloque([[("¿LA DE ", BLANCO), ("ADELANTE?", CEL)]], 104, placa=BARRA_CLARA), y=Y_T, pop=1.10, entra=2)
txt(C0["r3"], C0["r4"], bloque([[("PARA LEERLA,", BLANCO)], [("BAJÁS LA CABEZA…", BLANCO)]], 92, placa=BARRA, ancho=ab(1.06)), y=Y_B, pop=1.06, entra=2)
txt(C0["r4"], C0["r5"], bloque([[("…Y LA VES", BLANCO)], [("DADA VUELTA.", CEL)]], 100, placa=BARRA_CLARA, ancho=ab(1.08)), y=Y_B, pop=1.08,
    entra=2)
c_esa = ct(TV["w4"] + palabra("w4", "Esa") - 0.03)
txt(C0["r5"], c_esa, bloque([[("¿Y LA DE ATRÁS?", BLANCO)]], 100, placa=BARRA, ancho=ab(1.08)), y=Y_B, pop=1.08, entra=2)
txt(c_esa, C0["giro"], bloque([[("ESA, ", BLANCO), ("NUNCA.", CEL)]], 120, placa=BARRA, ancho=ab(1.12)), y=Y_B, pop=1.12, entra=2)
txt(ct(TV["w5"]), C0["r7"], bloque([[("NINGUNA ES", BLANCO)], [("PARA VOS.", CEL)]], 124, placa=BARRA), y=Y_T + 20, pop=1.14, entra=3)
txt(C0["r7"], C0["r8"], bloque([[("LA DE ADELANTE", BLANCO)], [("LA LEE EL QUE ", BLANCO), ("TE CRUZA.", CEL)]], 84, placa=BARRA),
    y=160, pop=1.06, entra=2)
txt(C0["r8"], C0["r9"], bloque([[("LA DE ATRÁS,", BLANCO)], [("EL QUE TE VE ", BLANCO), ("IRTE.", CEL)]], 92, placa=BARRA, ancho=ab(1.06)), y=Y_B,
    pop=1.06, entra=2)
txt(C0["r9"], C0["cta"], bloque([[("LO QUE DEJÁS ATRÁS", BLANCO)], [("LLEVA ", BLANCO), ("UN NOMBRE.", CEL)]], 92, placa=BARRA), y=Y_T + 30,
    pop=1.08, entra=2)
# CTA: ficha del logo + lema + acción + prenda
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
txt(CT, N, ficha, y=200, x=0, entra=4, sale=False)
txt(CT + 4, N, bloque([[("GIVE HISTORY YOUR NAME.", BLANCO)]], 84, fk="serif"), y=372, pop=1.06, entra=3, sale=False)
c_mand = ct(TV["w8"])
txt(c_mand, N, bloque([[("Mandáselo a quien siempre", BLANCO)], [("llega después que vos.", BLANCO)]], 58, fk="disp_b"),
    y=480, pop=1.05, entra=3, sale=False)
txt(c_mand + 10, N, capa_texto(["Remera Founders Privée"], "inter_m", 40, color=(225, 232, 242), sombra=0.8, radio_sombra=10),
    y=630, entra=5, sale=False)
for t in T:                                            # nada de texto en la zona de la interfaz de IG de abajo
    _al = np.asarray(t["capa"])[..., 3]; _f = np.nonzero((_al > 8).any(1))[0]
    assert t["y"] + _f.max() <= 1600, (t, t["y"] + _f.max())   # borde real (letra, sombra o barra)

# ---------- audio ----------
def sonido(x, dur):
    # apuesta y evidencia: pulso suave cada 0,5 s y un tic en cada corte
    for b in np.arange(0.0, T0["giro"] - 1e-6, 0.5):
        golpe(x, b, 0.09, f0=50, caida=0.16)
    for k in ("r2", "r3", "r4", "r5"):
        tic(x, T0[k], 0.12, 2200); golpe(x, T0[k], 0.16, f0=52, caida=0.2)
    brillo(x, T0["r2"] + 0.02, 0.04, 1.2)
    # cama de la apuesta (sin ella la voz quedaba 21–24 dB sobre un fondo casi vacío)
    y = np.zeros_like(x); dron(y, 0.0, T0["r3"] + 0.2, f=110, g=1.0)
    i0, i1 = 0, int((T0["r3"] + 0.2) * SR)
    x[i0:i1] += y[i0:i1] * np.linspace(0.10, 0.11, i1 - i0)
    colchon(x, 0.0, T0["r3"], [220.0, 277.2, 329.6], 0.07, ataque=0.05, suelta=0.3)
    # en contra: dron que sube hasta el giro
    y = np.zeros_like(x); dron(y, T0["r3"], T0["giro"], f=110, g=1.0)
    i0, i1 = int(T0["r3"] * SR), int(T0["giro"] * SR)
    x[i0:i1] += y[i0:i1] * np.geomspace(0.05, 0.15, i1 - i0)
    barrido(x, T0["r5"] + 0.6, T0["giro"] - T0["r5"] - 0.6, 0.06, 400, 5000)
    # giro: casi silencio 0,3 s, golpe grave en el corte frente → espalda
    gi = T0["giro"]
    x[int(gi * SR):int((gi + 0.30) * SR)] *= 0.04
    golpe(x, gi, 0.30, f0=40, caida=0.35)
    tc = C_CORTE / FPS
    golpe(x, tc, 0.275, f0=42, caida=0.5); brillo(x, tc + 0.02, 0.03, 1.4)   # v02: −6 dB, caen dentro de «Ninguna es para vos.»
    dron(x, gi + 0.1, T0["r7"], f=46, g=0.03)
    # reenganche y CTA: música sintetizada de 100 BPM
    r7 = T0["r7"]; BEAT = 0.6
    golpe(x, r7, 0.35, f0=44, caida=0.4)
    acordes = [[220.0, 277.2, 329.6], [185.0, 220.0, 277.2], [146.8, 220.0, 293.7], [164.8, 246.9, 329.6]]
    t_, i = r7, 0
    while t_ < dur - 1e-6:
        colchon(x, t_, min(dur, t_ + 2 * BEAT), acordes[i % 4], 0.045, ataque=0.03, suelta=0.25); i += 1; t_ += 2 * BEAT
    for b in np.arange(r7, dur - 1e-6, BEAT):
        golpe(x, b, 0.22, f0=50, caida=0.2); tic(x, b + BEAT / 2, 0.05, 6000)
    for k in ("r8", "r9"):
        tic(x, T0[k], 0.08, 2400)
    golpe(x, T0["cta"], 0.34, f0=46, caida=0.5); brillo(x, T0["cta"] + 0.02, 0.05, 1.4)
    i0 = int((dur - 0.45) * SR); x[i0:] *= np.linspace(1, 0, len(x) - i0)


REAL = [                                               # mar real de las tomas propias, bajo (3375, 4531 y 4530 van mudas)
    (T0["r3"], audio_clip(V("7857"), 2.6, T0["r4"] - T0["r3"], gan=0.45, fade=0.08)),
    (T0["r9"], audio_clip(V("4627"), 0.0, DUR - T0["r9"], gan=0.40, fade=0.2)),
]
VOCES = [(TV[k], leer_wav(os.path.join(VOZ, f"{k}.wav"))) for k in ("w1", "w2", "w3", "w4", "w5", "w6a", "w6b", "w7", "w8")]
DUCK = float(os.environ.get("DUCK", 12)); ANTICIPO = float(os.environ.get("ANTICIPO", 0.04))

print("duración", round(DUR, 3), {k: round(v, 3) for k, v in T0.items()}, {k: round(v, 3) for k, v in TV.items()})
if os.environ.get("PREVIEW"):
    pedidos = [int(v) for v in os.environ.get("CUADROS", "").split(",") if v] or \
              sorted({0, 30, C0["r2"], c_puesta + 5, C0["r3"] + 2, C0["r4"] + 2, C0["r5"] + 2, c_esa + 4, C0["giro"] + 2,
                      C_CORTE + 2, ct(TV["w5"]) + 6, C0["r7"] + 4, C0["r8"] + 4, C0["r9"] + 4, CT + 10, N - 1})
    hoja = []
    for cc in pedidos:
        sg = [s for s in SEG if s["c0"] <= cc < s["c1"]][0]
        estado.clear()
        img = np.ascontiguousarray(sg["fuente"](cc, cc - sg["c0"]), np.uint8).copy()
        for t in T:
            if t["c0"] <= cc < t["c1"]:
                if t.get("x") is not None: pegar(img, t["capa"], t["x"], t["y"], 1.0)
                else: pegar_esc(img, t["capa"], t["y"], 1.0, 1.0)
        for nm in list(estado): estado[nm].cerrar()
        im = Image.fromarray(img).resize((360, 640), Image.LANCZOS)
        ImageDraw.Draw(im).text((6, 6), str(cc), fill=(255, 255, 0))
        hoja.append(im)
    cols = 8
    out = Image.new("RGB", (360 * cols, 640 * ((len(hoja) + cols - 1) // cols)))
    for i, im in enumerate(hoja): out.paste(im, ((i % cols) * 360, (i // cols) * 640))
    out.save(os.environ["PREVIEW"], quality=85)
    sys.exit(0)
if os.environ.get("SOLO_AUDIO"):
    from reel import mezcla
    print(json.dumps(mezcla(sonido, VOCES, DUR, os.environ["SOLO_AUDIO"], 0.82, REAL, DUCK, 1.0, ANTICIPO, True)))
    sys.exit(0)
render(salida, N, SEG, T, sonido, VOCES, techo=0.82, extra_audio=REAL, duck_db=DUCK, anticipo=ANTICIPO, corregir=True)
json.dump(dict(T0=T0, C0=C0, TV=TV, C_CORTE=C_CORTE), open(salida + ".v2.json", "w"), indent=1)
