# Video de marca A v04 para @rocce.ar «¿Cómo está hecho este nombre?» (28/11/2026). v04 = v03 con otra forma de hacer los
# cuadros intermedios de la fila 6 (docs 30–31): cada uno sale del cuadro real más cercano, corrido por el flujo óptico con
# interpolación cúbica, sin mezclar dos texturas (la mezcla de la v03 dejaba la trama del ROCCÉ negro al 54 % de nitidez).
# Lo demás es la v03. Guion v02 de Fede
# (piezas/JORNADA_2026-11-28/19_fede_marca_a_v02.md) con las condiciones de Roma (docs 17, 22 y 26).
# v03 = v02 + los cambios del doc 26 (lo demás, idéntico cuadro a cuadro antes de codificar):
#  1. la pregunta de la fila 1 está al 100 % desde el cuadro 0 (sin entrada);
#  2. blancos medidos de nuevo sobre la remera, por zonas (qc_marca_a_v03.py; el json de la v02 medía cielo, mar y arena). En 7857
#     (filas 3 y 7) la sombra de la espalda tira a azul (B−R 6–8, luz del cielo): se neutraliza solo dentro de la silueta de la
#     persona (mate de MODNet, Apache-2.0) y solo en los claros poco saturados y azulados; el jean y la cursiva (dilatados 4 px),
#     la piel, el cielo y el mar quedan igual. 4530 queda en ±4 y no se toca;
#  3. la pista (fila 6) arranca en 5333 2,00 s, cuando ya casi no queda la blanca, y la tapa con un recorte que se abre (×1,39 → ×1)
#     siguiendo el borde de la blanca; como la toma dura 3,07 s, 2,00–3,03 va a 1/1,42 con cuadros intermedios por flujo óptico
#     (DIS), para mantener 1,50 s sin tocar otras filas.
# REPRO_V02=1 reproduce la v02 exacta (sirve para comparar los cuadros con HASHES=…).
# Juego de frío o caliente sobre la técnica del ROCCÉ de la espalda; la revelación va a las 11,40 de 15,30 s.
# Cambios de Pedro sobre el guion, medidos (doc 24):
#  - los macros salen de IMG_8004 (4K), no de 5325 12,9–15,9 (queda para el C02, doc 22). Recorte con seguimiento de las letras
#    (componentes del denim azul noche a media resolución, vecino más cercano) y un giro fijo por fila, elegido para que la línea
#    entre las letras y la cursiva quede horizontal: la tarjeta (consola) arranca en SH y tapa toda la cursiva sin cortar el nombre;
#  - la tarjeta es una consola fija de ancho completo (y SH–1920, 100 % opaca) en las filas 1–8; el termómetro va acostado
#    dentro de la consola (legible a 360 px) y la consola baja y se va en el giro (11,40–11,60), cuando aparece el diseño entero;
#  - la pista va sobre IMG_5333 1,57–3,07 (la negra sola al sol): en 5361 el ROCCÉ de la negra sale de cuadro a los 0,6 s;
#  - blancos neutros (R, G y B a ±4): neutro_blancos en 5325 (lila), 8004, 7857 y 7896 (fríos); 4530 con NEUTRO; negra de 5333
#    con neutro_oscuros.
# Sonido: diseño sintetizado antes del giro; música de 100 BPM desde el giro y mar real de 7896 en el cierre. 7857 sin su audio.
# Uso: python3 scripts/jornada/marca_a_v02.py SALIDA.mp4   (MEDIR=1 guarda las transformaciones de 8004 en SALIDA.8004.json)
import sys, os, json, math, subprocess
sys.path.insert(0, os.path.dirname(__file__))
from historia import *
import cv2

GL = os.path.join(RAIZ, "TRABAJO/fomo/gl")
OR = os.path.join(RAIZ, "ORIGINALES")
S5325 = os.path.join(GL, "sdr_5325_full.mp4")       # IMG_5325 ya en SDR, 1080×1920
S5333 = os.path.join(GL, "sdr_5333.mp4")
V8004 = os.path.join(OR, "IMG_8004.mov")             # 4K vertical (2160×3840 tras la rotación)
V7857 = os.path.join(OR, "IMG_7857.mov")
V7896 = os.path.join(OR, "IMG_7896.mov")
V4530 = os.path.join(OR, "IMG_4530.mov")             # HLG
LOGO = os.path.join(RAIZ, "LOGO/rocce_logo.png")
CACHE = os.path.join(RAIZ, "TRABAJO/jornada3/ma2")
salida = sys.argv[1]
MEDIR = os.environ.get("MEDIR") == "1"
V02 = os.environ.get("REPRO_V02") == "1"
MODNET = os.path.join(RAIZ, "TRABAJO/modelos/modnet/model.onnx")   # Xenova/modnet (Apache-2.0), mate de persona

TM = ("zscale=t=linear:npl=203,format=gbrpf32le,zscale=p=bt709,tonemap=tonemap=mobius:desat=0,"
      "zscale=t=bt709:m=bt709:r=tv,format=yuv420p")
NEUTRO = "colorchannelmixer=rr=1.05:gg=1.03:bb=0.92"   # CAMPANA: la blanca de 4530 queda fría tras el tonemap

BEAT = 0.6
G = 11.40                                            # giro: arranca la grilla de 100 BPM
FILAS = [("r1", 1.20), ("r2", 1.00), ("r3", 1.50), ("r4", 1.20), ("r5", 1.50), ("r6", 1.50), ("r7", 1.50), ("r8", 2.00),
         ("giro", 2 * BEAT), ("cta", 2.70)]
T0 = {}
t = 0.0
for k, d in FILAS:
    T0[k] = round(t, 3); t += d
assert abs(T0["giro"] - G) < 1e-6 and abs(T0["cta"] - 12.60) < 1e-6
DUR = round(t, 3)
N = cs(DUR)
D = dict(FILAS)
FIN = {k: round(T0[k] + D[k], 3) for k in D}


# ---------- color ----------
def neutro_blancos(a, l0=0.45, l1=0.65, c0=0.10, c1=0.20):
    """lleva a gris los blancos de poca saturación (la remera); el jean, la cursiva celeste y el cielo quedan igual."""
    x = a.astype(np.float32) / 255.0
    lum = (0.2126 * x[..., 0] + 0.7152 * x[..., 1] + 0.0722 * x[..., 2])[..., None]
    mx = x.max(2, keepdims=True); mn = x.min(2, keepdims=True)
    ch = (mx - mn) / np.maximum(mx, 1e-3)
    w = np.clip((lum - l0) / (l1 - l0), 0, 1); w = w * w * (3 - 2 * w)
    w = w * np.clip((c1 - ch) / (c1 - c0), 0, 1)
    return np.clip((x + (lum - x) * w) * 255 + 0.5, 0, 255).astype(np.uint8)


def neutro_oscuros(a, umbral=0.42, ancho_=0.22):
    x = a.astype(np.float32) / 255.0
    lum = (0.2126 * x[..., 0] + 0.7152 * x[..., 1] + 0.0722 * x[..., 2])[..., None]
    w = np.clip((umbral - lum) / ancho_, 0, 1)
    return np.clip((x + (lum - x) * w) * 255, 0, 255).astype(np.uint8)


_SES = None


def mate_persona(a):
    global _SES
    if _SES is None:
        import onnxruntime as ort
        _SES = ort.InferenceSession(MODNET, providers=["CPUExecutionProvider"])
    x = cv2.resize(a, (512, 896), interpolation=cv2.INTER_AREA).astype(np.float32) / 127.5 - 1.0
    m = _SES.run(None, {"input": np.ascontiguousarray(x.transpose(2, 0, 1)[None])})[0][0, 0]
    return np.clip(cv2.resize(m, (a.shape[1], a.shape[0]), interpolation=cv2.INTER_LINEAR), 0, 1)


def neutro_remera(a):
    """neutraliza la remera blanca azulada (luz del cielo en la sombra) solo dentro de la persona; protege jean, cursiva y piel."""
    x = a.astype(np.float32) / 255.0
    r, g, b = x[..., 0], x[..., 1], x[..., 2]
    lum = 0.2126 * r + 0.7152 * g + 0.0722 * b
    mx, mn = x.max(2), x.min(2); ch = (mx - mn) / np.maximum(mx, 1e-3)
    wl = np.clip((lum - 0.28) / 0.12, 0, 1); wl = wl * wl * (3 - 2 * wl)
    wc = np.clip((0.32 - ch) / 0.08, 0, 1)
    wh = np.clip((b - r + 0.02) / 0.04, 0, 1)                      # solo azulados: la piel (R > B) no se toca
    ai = a.astype(np.int16)
    cur = ((ai[..., 2] - ai[..., 0] > 35) & (ai[..., 2] > 140) & (ai[..., 1] > ai[..., 0] + 12)).astype(np.uint8)
    jean = ((ai.max(2) < 95) & (ai[..., 2] - ai[..., 0] >= 8)).astype(np.uint8)
    prot = cv2.dilate(cur | jean, np.ones((9, 9), np.uint8)) > 0
    w = mate_persona(a) * wl * wc * wh
    w[prot] = 0
    w = cv2.GaussianBlur(w, (0, 0), 1.5)[..., None]
    y = x + (lum[..., None] - x) * w
    return np.clip(y * 255 + 0.5, 0, 255).astype(np.uint8)


def clip_src(nombre, src, t0, crop=None, vf="", post=None):
    def f(c, k):
        if k == 0 or nombre not in estado:
            if nombre in estado: estado[nombre].cerrar()
            cr = f"{crop[0]}:{crop[1]}:{crop[2]}:{crop[3]}" if crop else None
            estado[nombre] = Lector(src, t0, W, H, crop=cr, uno_a_uno=False, vf_pre=vf)
        a = estado[nombre].cuadro().copy()
        for p in (post or []): a = p(a)
        return a
    return f


# ---------- IMG_8004: seguimiento de las letras ----------
def comps_8004():
    """componentes del denim azul noche (una por letra) en cada cuadro de 1,20 a 4,80 s, a media resolución (1080×1920)."""
    ruta = os.path.join(CACHE, "comps8004.json")
    if os.path.exists(ruta): return json.load(open(ruta))
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-ss", "1.2", "-t", "3.6", "-i", V8004, "-vf", "scale=1080:1920",
                          "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
    out = []
    while True:
        b = p.stdout.read(1080 * 1920 * 3)
        if len(b) < 1080 * 1920 * 3: break
        a = np.frombuffer(b, np.uint8).reshape(1920, 1080, 3).astype(np.int16)
        r, bb = a[..., 0], a[..., 2]
        m = ((a.max(2) < 95) & (bb - r >= 8)).astype(np.uint8); m[:850] = 0; m[1500:] = 0
        m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, np.ones((9, 9), np.uint8))
        n, lab, st, cen = cv2.connectedComponentsWithStats(m, 8)
        out.append(sorted([[float(cen[i][0]), float(cen[i][1])] for i in range(1, n)
                           if st[i][4] > 1200 and st[i][3] > 50 and st[i][2] > 40]))
    os.makedirs(CACHE, exist_ok=True); json.dump(out, open(ruta, "w"))
    return out


COMPS = None
KREF = 63                                            # 3,30 s: se ven las cinco letras (R, O, C, C, É = índices 0–4)


def seguir(k0, k1, idx):
    global COMPS
    if COMPS is None: COMPS = comps_8004()
    pos = {KREF: COMPS[KREF][idx]}
    for rng in (range(KREF + 1, k1 + 1), range(KREF - 1, k0 - 1, -1)):
        prev = pos[KREF]
        for k in rng:
            prev = min(COMPS[k], key=lambda q: math.hypot(q[0] - prev[0], q[1] - prev[1])); pos[k] = prev
    return pos


def matriz(anc, out, s, th):
    c, sn = math.cos(math.radians(th)), math.sin(math.radians(th))
    R = np.array([[c, -sn], [sn, c]]) * s
    tr = np.array(out) - R @ np.array(anc)
    return np.hstack([R, tr[:, None]])


def dentro(m):
    """corre la ventana lo justo para que no salga del cuadro de la fuente (media resolución)."""
    for _ in range(3):
        mi = cv2.invertAffineTransform(m)
        cor = np.array([[0, 0, 1], [W - 1, 0, 1], [0, H - 1, 1], [W - 1, H - 1, 1]], float) @ mi.T
        dx = max(0, -cor[:, 0].min()) - max(0, cor[:, 0].max() - 1079)
        dy = max(0, -cor[:, 1].min()) - max(0, cor[:, 1].max() - 1919)
        if abs(dx) < 1e-6 and abs(dy) < 1e-6: break
        m = m.copy(); m[:, 2] -= m[:, :2] @ np.array([dx, dy])
    return m


# fila: k0 (cuadro de 8004 desde 1,20 s), letra ancla, escala (px de salida por px de media resolución), giro, posición del ancla
R8004 = {
    "r1": dict(k0=21, idx=3, s=(2.2, 2.2), th=2, ox=600, oy=811, segx=0.6),    # 1,90–3,07 · «CCÉ» entra despacio
    "r2": dict(k0=57, idx=1, s=(2.4, 2.4), th=6, ox=360, oy=806),               # 3,10–4,07 · «ROC», pespunte
    "r4": dict(k0=36, idx=4, s=(2.6, 2.6), th=-3, ox=620, oy=805),              # 2,40–3,57 · «CÉ», más cerrado
    "r8": dict(k0=72, idx=3, s=(2.2, 2.8), th=0, ox=540, oy=806, lento=1.4, dir=-1),  # 3,60→2,18 al revés a 1/1,4 · se acerca
}
# 8004 está fuera de foco hasta ≈1,8 s (varianza del laplaciano sobre las letras: 8 en 1,30 s, 170 en 1,80 s, 460 en 2,00 s):
# todas las filas usan 1,90–4,07. La fila 8 va al revés (la tela está quieta: no hay nada que delate el sentido) para no repetir
# el movimiento de la fila 1.
MATS = {}


def fila_8004(nombre):
    p = R8004[nombre]; n = cs(D[nombre]); lento = p.get("lento", 1.0); dr = p.get("dir", 1); segx = p.get("segx", 1.0)
    kf = p["k0"] + dr * (n - 1) / lento
    lo, hi = int(math.floor(min(p["k0"], kf))), int(math.ceil(max(p["k0"], kf))) + 1
    pos = seguir(lo, hi, p["idx"])
    mats, ax0 = [], None
    for i in range(n):
        f = p["k0"] + dr * i / lento; a = int(math.floor(f)); fr = f - a
        anc = np.array(pos[a]) * (1 - fr) + np.array(pos[min(a + 1, hi)]) * fr
        if ax0 is None: ax0 = anc[0]
        s = p["s"][0] + (p["s"][1] - p["s"][0]) * i / max(1, n - 1)
        ox = p["ox"] + (1 - segx) * s * (anc[0] - ax0)     # segx < 1: las letras se corren un poco con la cámara
        m = dentro(matriz(anc, (ox, p["oy"]), s, p["th"]))
        m4 = m.copy(); m4[:, :2] /= 2.0                # de media resolución a 4K
        mats.append((a, fr, m4))
    MATS[nombre] = [dict(k=a, fr=round(fr, 3), m=m4.round(4).tolist()) for a, fr, m4 in mats]

    def f(c, k):
        if k == 0 or nombre not in estado:
            if nombre in estado: estado[nombre].cerrar()
            estado[nombre] = Lector(V8004, 1.2 + lo / 30, 2160, 3840, uno_a_uno=True)
            estado[nombre].buf, estado[nombre].sig = {}, lo
        lec = estado[nombre]
        a, fr, m4 = mats[k]
        while lec.sig <= min(hi, a + 1):
            lec.buf[lec.sig] = lec.cuadro().copy(); lec.sig += 1
        if dr == 1:
            for q in [q for q in lec.buf if q < a]: del lec.buf[q]
        else:
            for q in [q for q in lec.buf if q > a + 1]: del lec.buf[q]
        img = cv2.warpAffine(lec.buf[a], m4, (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT)
        if fr > 1e-6:
            img2 = cv2.warpAffine(lec.buf[a + 1], m4, (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT)
            img = (img.astype(np.float32) * (1 - fr) + img2.astype(np.float32) * fr + 0.5).astype(np.uint8)
        return neutro_blancos(img)
    return f


# ---------- fila 6 (pista): IMG_5333 sin la blanca ----------
K5333_0, K5333_1 = 60, 91                            # 2,00–3,03 s de sdr_5333 (la toma dura 92 cuadros)
REC5333 = []


def xl_5333(ts):
    """borde izquierdo del recorte (px de la fuente): cubre el borde de la blanca medido (2,00: 250; 2,10: 170; 2,20: 130;
    2,30: 80; 2,40: 30; 2,50: 0) con 45–75 px de margen, y se apaga con suavidad."""
    u = ts - 2.0
    if u <= 0.40: return 300.0 - 560.0 * u
    d = 76.0 / 280.0; v = min(u - 0.40, d)
    return max(0.0, 76.0 - 560.0 * (v - v * v / (2 * d)))


def interp_flujo(a0, a1, t, dis):
    g0 = cv2.cvtColor(a0, cv2.COLOR_RGB2GRAY); g1 = cv2.cvtColor(a1, cv2.COLOR_RGB2GRAY)
    f01 = dis.calc(g0, g1, None); f10 = dis.calc(g1, g0, None)
    gx, gy = np.meshgrid(np.arange(a0.shape[1], dtype=np.float32), np.arange(a0.shape[0], dtype=np.float32))
    w0 = cv2.remap(a0, gx - t * f01[..., 0], gy - t * f01[..., 1], cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    w1 = cv2.remap(a1, gx - (1 - t) * f10[..., 0], gy - (1 - t) * f10[..., 1], cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    return (w0.astype(np.float32) * (1 - t) + w1.astype(np.float32) * t + 0.5).astype(np.uint8)


def interp_cercano(a0, a1, t, dis):
    """cuadro intermedio desde el cuadro real más cercano, corrido por el flujo (cúbica); sin mezcla de texturas."""
    g0 = cv2.cvtColor(a0, cv2.COLOR_RGB2GRAY); g1 = cv2.cvtColor(a1, cv2.COLOR_RGB2GRAY)
    gx, gy = np.meshgrid(np.arange(a0.shape[1], dtype=np.float32), np.arange(a0.shape[0], dtype=np.float32))
    if t <= 0.5:
        f = dis.calc(g0, g1, None)
        return cv2.remap(a0, gx - t * f[..., 0], gy - t * f[..., 1], cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
    f = dis.calc(g1, g0, None)
    return cv2.remap(a1, gx - (1 - t) * f[..., 0], gy - (1 - t) * f[..., 1], cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)


def fila_5333():
    n = cs(D["r6"])
    st = {}

    def f(c, k):
        if "fr" not in st:
            p = subprocess.run(["ffmpeg", "-v", "error", "-i", S5333, "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True)
            st["fr"] = np.frombuffer(p.stdout, np.uint8).reshape(-1, H, W, 3)
            st["dis"] = cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM)
        fr = st["fr"]
        p_ = K5333_0 + k * (K5333_1 - K5333_0) / (n - 1)
        i = int(math.floor(p_ + 1e-9)); t = p_ - i
        a = fr[i] if t < 1e-6 else interp_cercano(fr[i], fr[i + 1], t, st["dis"])
        xl = xl_5333(p_ / 30); s = W / (W - xl)
        m = np.array([[s, 0, -xl * s], [0, s, 1010 - 990 * s]], np.float32)   # borde derecho fijo; y 990 de la fuente → 1010
        REC5333.append(dict(k=k, cuadro_fuente=round(p_, 3), t_fuente=round(p_ / 30, 3), x_izq=round(xl, 1), escala=round(s, 4)))
        if abs(s - 1) > 1e-6 or abs(xl) > 1e-6:
            a = cv2.warpAffine(a, m, (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT)
        return neutro_blancos(neutro_oscuros(a))
    return f


# ---------- consola del juego (tarjeta 100 % opaca, filas 1–8) ----------
SH = 1040                                            # borde superior: debajo de las letras de 8004 y encima de la cursiva
Y_HDR, Y_BAR, Y_Q, Y_PILL = 1054, 1102, 1150, 1258
FRIO_T, CAL_T, MUY_T = tuple(CEL), (255, 150, 110), (255, 104, 72)
GRIS = np.array((150, 160, 176), float)
FRIOC, CALOR = np.array(CEL, float), np.array((255, 110, 70), float)


def pastilla(s, fondo, tinta, size=54):
    f = fuente("disp_xb", size)
    tw = sum(f.getlength(ch) + 4 for ch in s) - 4
    bw, bh = int(tw + 56), int(size * 1.6)
    img = Image.new("RGBA", (W, bh + 8), (0, 0, 0, 0))
    x0 = (W - bw) // 2
    d = ImageDraw.Draw(img)
    d.rounded_rectangle([x0, 4, x0 + bw, 4 + bh], radius=bh // 2, fill=fondo + (255,))
    x = x0 + 28
    for ch in s:
        d.text((x, 4 + (bh - size * 1.22) / 2), ch, font=f, fill=tinta + (255,)); x += f.getlength(ch) + 4
    return img


def lamina():
    img = Image.new("RGBA", (W, H - SH + 60), (0, 0, 0, 0))
    ImageDraw.Draw(img).rounded_rectangle([0, 0, W - 1, H - SH + 120], radius=44, fill=NOCHE + (255,))
    return img


LAMINA = lamina()
HDR = capa_texto(["¿CÓMO ESTÁ HECHO ESTE NOMBRE?"], "disp_b", 34, color=CEL, sombra=0)   # 34 px: no toca la bola del termómetro
PREG = {"r1": titular(["¿CÓMO ESTÁ HECHO", "ESTE NOMBRE?"], size=68, ancho=860)}
JUEGO = [("r2", "¿ESTAMPADO?", "FRÍO"), ("r3", "¿TELA?", "CALIENTE"), ("r4", "¿VINILO?", "FRÍO"),
         ("r5", "¿COSIDO?", "CALIENTE"), ("r6", "PISTA: MIRÁ LA REMERA NEGRA.", None), ("r7", "¿JEAN?", "MUY CALIENTE"),
         ("r8", "¿PARCHE?", None)]
PILL = {}
for k, preg, resp in JUEGO:
    PREG[k] = titular([preg], size=(60 if k == "r6" else 82), ancho=900)
    if resp:
        fo, ti = {"FRÍO": (FRIO_T, NOCHE), "CALIENTE": (CAL_T, NOCHE), "MUY CALIENTE": (MUY_T, (255, 255, 255))}[resp]
        PILL[k] = (pastilla(resp, fo, ti), T0[k] + 0.40)
RESP_T = {k: T0[k] + 0.40 for k, _, r in JUEGO if r}
# termómetro: nivel y color en el tiempo (gris sin jugar; celeste frío → naranja caliente)
NIV = [(0.0, 0.15), (RESP_T["r2"], 0.08), (RESP_T["r3"], 0.55), (RESP_T["r4"], 0.25), (RESP_T["r5"], 0.70),
       (RESP_T["r7"], 0.88)]
RAMPA0, RAMPA1, TIEMBLA = T0["r8"], 11.15, 10.40


def nivel(tt):
    if tt >= G: return 1.0
    if tt >= RAMPA0: return 0.88 + (0.97 - 0.88) * min(1.0, (tt - RAMPA0) / (RAMPA1 - RAMPA0))
    v = NIV[0][1]
    for (ta, va), (tb, vb) in zip(NIV, NIV[1:]):
        if tt >= tb + 0.2: v = vb
        elif tt >= tb: return va + (vb - va) * suave((tt - tb) / 0.2)
    return v


def termometro(tt):
    v = nivel(tt)
    if tt < RESP_T["r2"]: col = GRIS
    else: col = FRIOC + (CALOR - FRIOC) * float(np.clip((v - 0.1) / 0.85, 0, 1))
    if tt >= G: col = CALOR * (1.0 if int((tt - G) / (BEAT / 2)) % 2 == 0 else 0.86)
    col = tuple(int(x) for x in col)
    img = Image.new("RGBA", (W, 90), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    x0, x1, yc, th_, rb = 196, 900, 44, 34, 30
    d.rounded_rectangle([x0, yc - th_ // 2, x1, yc + th_ // 2], radius=th_ // 2, fill=(32, 46, 74, 255),
                        outline=(255, 255, 255, 255), width=4)
    xf = x0 + (x1 - x0 - 10) * v
    d.rounded_rectangle([x0, yc - th_ // 2 + 7, max(x0 + 20, xf), yc + th_ // 2 - 7], radius=(th_ - 14) // 2, fill=col + (255,))
    d.ellipse([x0 - rb - 10, yc - rb, x0 + rb - 10, yc + rb], fill=col + (255,), outline=(255, 255, 255, 255), width=4)
    return img


def fila_de(tt):
    for k, _ in FILAS:
        if T0[k] <= tt < FIN[k]: return k
    return "cta"


def consola(img, c):
    tt = c / FPS
    if tt >= G + 0.20: return img
    dy = 0 if tt < G else int(suave((tt - G) / 0.20) * (H - SH + 40))
    fila = fila_de(tt) if tt < G else "r8"
    pegar(img, LAMINA, 0, SH + dy)
    if fila != "r1": pegar(img, HDR, 0, Y_HDR + dy - 10)
    sx = sy = 0
    if TIEMBLA <= tt < G:                            # tiembla antes del giro
        rng = np.random.default_rng(c); sx, sy = rng.integers(-3, 4, 2)
    pegar(img, termometro(tt), sx, Y_BAR - 44 + 18 + sy + dy)
    q = PREG[fila]; k = c - cs(T0[fila]) if tt < G else 99
    if fila == "r1" and not V02: k = 99                 # v03: la pregunta, quieta y entera desde el cuadro 0
    yq = (Y_Q + 2 if fila == "r1" else (Y_Q + 16 if fila == "r6" else Y_Q)) + dy
    pegar_esc(img, q, yq, pop(k, 4, 1.10) if k < 4 else 1.0, suave(k / 3) if k < 3 else 1.0)
    if fila in PILL and tt < G:
        capa, ta = PILL[fila]
        kp = c - cs(ta); fin = cs(FIN[fila]) - 2         # sale 2 cuadros antes del corte
        if kp >= 0 and c < fin:
            al = min(1.0, suave(kp / 2)) * (1 - suave((c - (fin - 2)) / 2) if c >= fin - 2 else 1.0)
            pegar_esc(img, capa, Y_PILL, pop(kp, 4, 1.22) if kp < 4 else 1.0, al)
    return img


def con_consola(f):
    return lambda c, k: consola(f(c, k), c)


def grad_cta(a):                                     # ≥ 50 % de oscuro entre y 560 y 720 (pedido de Roma), se apaga en 880
    yy = np.arange(H, dtype=np.float32)[:, None, None]
    m = 1 - 0.60 * np.clip((880 - yy) / 160, 0, 1)
    return (a.astype(np.float32) * m).astype(np.uint8)


SEG = [
    seg(T0["r1"], T0["r2"], con_consola(fila_8004("r1")), "r1"),
    seg(T0["r2"], T0["r3"], con_consola(fila_8004("r2")), "r2"),
    seg(T0["r3"], T0["r4"], con_consola(clip_src("r3", V7857, 0.90, post=([] if V02 else [neutro_remera]) + [neutro_blancos])), "r3"),
    seg(T0["r4"], T0["r5"], con_consola(fila_8004("r4")), "r4"),
    seg(T0["r5"], T0["r6"], con_consola(clip_src("r5", V4530, 0.80, vf=TM + "," + NEUTRO)), "r5"),
    seg(T0["r6"], T0["r7"], con_consola(clip_src("r6", S5333, 1.57, post=[neutro_oscuros, neutro_blancos]) if V02 else fila_5333()), "r6"),
    seg(T0["r7"], T0["r8"], con_consola(clip_src("r7", V7857, 3.00, post=([] if V02 else [neutro_remera]) + [neutro_blancos])), "r7"),
    seg(T0["r8"], T0["giro"], con_consola(fila_8004("r8")), "r8"),
    seg(T0["giro"], T0["cta"], con_consola(clip_src("giro", S5325, 4.60, post=[neutro_blancos,
                                                                                lambda a: oscurecer(a, 760, 0.62)])), "giro"),
    seg(T0["cta"], N, clip_src("cta", V7896, 3.40, crop=(1862, 3310, 52, 269), post=[neutro_blancos, grad_cta]), "cta"),
]

T = []


def txt(a, b, capa, y=0, x=None, pop=1.0, entra=0, sale=True):
    d = dict(c0=cs(a) if isinstance(a, float) else a, c1=cs(b) if isinstance(b, float) else b, capa=capa, y=y, pop=pop,
             entra=entra, sale=sale)
    if x is not None: d["x"] = x
    T.append(d)


def caja_ok(lineas, size=60, **kw):
    f = fuente("disp_xb", size)
    while max(f.getlength(s) for s in lineas) > 820: size -= 2; f = fuente("disp_xb", size)
    return caja(lineas, size, **kw)


# giro: textos en y 250–660, con ROCCÉ (≈700–1000 en 5325 4,60–5,80) libre con 40 px de aire
txt(G, T0["cta"], titular(["¡TE QUEMASTE!"], size=112), y=270, pop=1.25)
txt(G + 0.15, T0["cta"], caja_ok(["ROCCÉ: PARCHE DE JEAN", "CON PESPUNTE."], 58), y=440, pop=1.1)

# cierre: ficha del logo + producto + llamada (textos de la v01; link en blanco de 46 px sobre el degradé)
lg = Image.open(LOGO).convert("RGB")
LS = 168
lg = lg.resize((LS, LS), Image.LANCZOS)
ficha = Image.new("RGBA", (W, LS + 30), (0, 0, 0, 0))
m_ = Image.new("L", (LS, LS), 0); ImageDraw.Draw(m_).rounded_rectangle([0, 0, LS - 1, LS - 1], radius=int(LS * 0.12), fill=255)
sh = Image.new("RGBA", ficha.size, (0, 0, 0, 0))
ImageDraw.Draw(sh).rounded_rectangle([(W - LS) // 2, 12, (W + LS) // 2, 12 + LS], radius=int(LS * 0.12), fill=(0, 0, 0, 120))
ficha = Image.alpha_composite(ficha, sh.filter(ImageFilter.GaussianBlur(10)))
ficha.paste(lg, ((W - LS) // 2, 4), m_)
txt(T0["cta"], N, ficha, y=270, x=0, entra=4, sale=False)
txt(T0["cta"] + 0.15, N, titular(["FOUNDERS PRIVÉE"], size=78), y=470, entra=4, sale=False)
sub = capa_texto(["Blanca · ROCCÉ en parche de jean"], "serif_i", 50, color=(240, 245, 252), sombra=0.85, radio_sombra=10)
txt(T0["cta"] + 0.30, N, sub, y=568, entra=4, sale=False)
lk = capa_texto(["LINK EN LA BIO · rocce.shop"], "disp_b", 46, color=(255, 255, 255), sombra=0.8, radio_sombra=8, track=2)
txt(T0["cta"] + 0.45, N, lk, y=652, x=0, entra=4, sale=False)


# ---------- audio ----------
def sonido(x, dur):
    rng = np.random.default_rng(28)
    x += np.convolve(rng.normal(0, 1, len(x)), np.ones(80) / 80, "same") * 0.006
    dron(x, 0.0, G, f=49, g=0.03)
    tic(x, 0.02, 0.14, 1500)
    for k, _, resp in JUEGO:
        tic(x, T0[k], 0.16, 1900)
        if k == "r6":                                # pista: dos clics secos, sin subida
            tic(x, T0[k] + 0.30, 0.10, 3200); tic(x, T0[k] + 0.42, 0.10, 3200)
        elif resp == "FRÍO":
            golpe(x, RESP_T[k], 0.18, f0=58, caida=0.15); tic(x, RESP_T[k], 0.06, 900)
        elif resp:
            muy = resp == "MUY CALIENTE"
            barrido(x, RESP_T[k] - (0.36 if muy else 0.22), 0.38 if muy else 0.24, 0.10 if muy else 0.07, 400, 3200)
            golpe(x, RESP_T[k], 0.24, f0=52, caida=0.25); brillo(x, RESP_T[k] + 0.01, 0.08 if muy else 0.04, 0.8)
    t_, paso = T0["r8"] + 0.50, 0.25                 # tics que se aceleran (9,90–11,15)
    while t_ < 11.15:
        tic(x, t_, 0.05, 2400); t_ += paso; paso = max(0.06, paso * 0.86)
    i0, i1 = int(11.20 * SR), int((G - 0.005) * SR); x[i0:i1] *= 0.08                     # casi silencio
    golpe(x, G, 0.55, f0=42, caida=0.6); brillo(x, G + 0.02, 0.09, 1.6)
    acordes = [[220.0, 261.6, 329.6], [174.6, 220.0, 261.6], [130.8, 196.0, 261.6], [196.0, 246.9, 293.7]]
    t_ = G; i = 0
    while t_ < DUR - 1e-6:
        colchon(x, t_, min(DUR, t_ + 2 * BEAT), acordes[i % 4], 0.05, ataque=0.03, suelta=0.25); i += 1; t_ += 2 * BEAT
    for b in np.arange(G, DUR - 1e-6, BEAT):
        golpe(x, b, 0.32, f0=50, caida=0.22); tic(x, b + BEAT / 2, 0.06, 6000)
    barrido(x, T0["cta"] - 0.18, 0.18, 0.05, 2500, 500)
    golpe(x, T0["cta"], 0.35, f0=46, caida=0.5); brillo(x, T0["cta"] + 0.05, 0.06, 1.2)
    i0 = int((DUR - 0.45) * SR); x[i0:] *= np.linspace(1, 0, len(x) - i0)               # fundido final ≤ 0,5 s


MAR = [(T0["cta"], audio_clip(V7896, 3.40, DUR - T0["cta"], gan=1.6, fade=0.2))]

print("duración", DUR, T0)
if MEDIR:
    json.dump(dict(SH=SH, filas=R8004, mats=MATS), open(salida + ".8004.json", "w"))
render(salida, N, SEG, T, sonido, [], techo=0.86, extra_audio=MAR)
if REC5333: json.dump(REC5333, open(salida + ".recorte_5333.json", "w"), indent=0)
