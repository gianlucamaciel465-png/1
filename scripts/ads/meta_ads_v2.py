# Meta Ads v02 (08/12/2026). Gianluca, 22:35 UTC: «Solo un video estuvo bueno… Acordate de todos los que yo te mandé como
# inspo. Usá esos.» Dos piezas nuevas armadas con las mecánicas de sus referencias, con tomas propias:
#   N3 «¿Las moja o no?»  R07 (contador de cuadros al impacto que se desacelera y se pone rojo, nunca llega a 0) + casi impacto
#      (R5/R7, el de mejor resultado de la casa) sobre la ola real de IMG_4631. Se congela en 001 con «so f★cking close.» y el
#      giro es que esa frase está en el pecho de la remera (IMG_3453). Producto a pulso y cierre en las mismas rocas (IMG_7896).
#   N4 «05 → 01»  R05 (cuenta regresiva, un número y una palabra por plano: la frase se completa en el 01) + R10 (corte cada
#      28 cuadros y un plano final largo). GIVE / HISTORY / YOUR / NAME. sobre detalles reales; el 01 es la espalda puesta.
# Cierre de precio: scripts/ads/cierre_precio.py (mismo diseño que el CTA de FOMO_04, sin «Black Friday»).
# Uso: PIEZA=N3|N4 python3 scripts/ads/meta_ads_v2.py SALIDA_9x16.mp4  (después scripts/ads/empaquetar.sh para 9:16 y 4:5)
import sys, os
sys.path.insert(0, os.path.dirname(__file__))
from comun_ads import *
import cierre_precio as cp

PIEZA = os.environ.get("PIEZA", "N3")
salida = sys.argv[1]
T = []
YB = 360
ROJO = (242, 66, 66)
EXTRA_AUDIO = []


def txt(a, b, capa, y=0, x=None, pop=1.0, entra=3, sale=True):
    d = dict(c0=a if isinstance(a, int) else cs(a), c1=b if isinstance(b, int) else cs(b), capa=capa, y=y, pop=pop,
             entra=entra, sale=sale)
    if x is not None: d["x"] = x
    T.append(d)


def con(f, dib):
    def g(c, k):
        a = np.ascontiguousarray(f(c, k)).copy()
        dib(a, c, k)
        return a
    return g


def cargar(n, t0, nfr):
    L = Lector(V(n), t0, W, H, uno_a_uno=False, vf_pre=pre_de(n))
    fr = [L.cuadro().copy() for _ in range(nfr)]
    L.cerrar()
    return fr


def zoom_c(a, z, cy=0.5):
    if z == 1.0: return a
    h, w = a.shape[:2]; cw, ch = int(w / z), int(h / z)
    x0 = (w - cw) // 2; y0 = int((h - ch) * cy)
    return cv2.resize(np.ascontiguousarray(a[y0:y0 + ch, x0:x0 + cw]), (W, H), interpolation=cv2.INTER_AREA)


def osc_arriba(a, y1, g):
    yy = np.arange(H, dtype=np.float32)[:, None, None]
    m = 1 - g * np.clip(1 - yy / y1, 0, 1) ** 1.2
    return (a.astype(np.float32) * m).astype(np.uint8)


def frase_close(size=112, color=(255, 255, 255)):
    """«so f★cking close.» en serif, con la estrella celeste (como en el pecho de la remera)."""
    fs = ImageFont.truetype(os.path.join(RAIZ, "scripts/fuentes/InstrumentSerif-Regular.ttf"), size)
    fe = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", int(size * 0.62))
    partes = [("so f", fs, color), ("★", fe, CEL), ("cking close.", fs, color)]
    ws = [p[1].getlength(p[0]) for p in partes]
    tw = sum(ws) + 4
    im = Image.new("RGBA", (W, int(size * 1.5)), (0, 0, 0, 0))
    asc = fs.getmetrics()[0]
    x = (W - tw) / 2
    capas = []
    for (t, f, col), w in zip(partes, ws):
        y = 10 if f is fs else 10 + asc - fe.getmetrics()[0] - int(size * 0.10)
        capas.append((x, y, t, f, col)); x += w + (2 if f is fe else 0)
    sm = Image.new("L", im.size, 0); ds = ImageDraw.Draw(sm)
    for x, y, t, f, col in capas: ds.text((x, y + 3), t, font=f, fill=255)
    sm = sm.filter(ImageFilter.GaussianBlur(12)).point(lambda v: int(v * 0.7))
    sh = Image.new("RGBA", im.size, (0, 0, 0, 0)); sh.putalpha(sm); im = Image.alpha_composite(im, sh)
    d = ImageDraw.Draw(im)
    for x, y, t, f, col in capas: d.text((x, y), t, font=f, fill=col + (255,))
    return im


def cierre_fin(n_fin, y0=300):
    """el plano final de las dos remeras en las rocas (IMG_7896) con el bloque de precio por etapas."""
    base = toma("fin", "7896", 2.0, zoom=1.22, cx=0.455, cy=0.34, durs={"fin": n_fin})
    base = oscurecer_arriba(base, 1150, 0.66)
    base = destello(base)
    return con(base, lambda a, c, k: cp.bloque(a, k, y0))


if PIEZA == "N3":
    # ---- 0–3,9 s: la ola real (4631 desde 0,75 s), cámara lenta 0,5× en el tramo final, congelado en 001 ----
    OLA = cargar("4631", 0.75, 99)
    C_LENTO, C_CONG, C_CORTE = 75, 123, 158      # congelado en 4,02 s de la toma (Roma: la espuma más cerca)

    def idx(c):
        if c < C_LENTO: return c
        if c < C_CONG: return min(98, C_LENTO + (c - C_LENTO) // 2)
        return 98

    KEY = [(0, 120), (25, 90), (50, 58), (75, 28), (92, 14), (104, 8), (112, 5), (118, 3), (C_CONG, 1)]

    def valor(c):
        if c >= C_CONG: return 1
        for (a, va), (b, vb) in zip(KEY, KEY[1:]):
            if a <= c < b: return int(round(va + (vb - va) * (c - a) / (b - a)))
        return 1

    L_CONT = texto_linea("CUADROS PARA EL IMPACTO", "inter_sb", 36, esp=4, sombra=0.9)[0]
    _num = {}

    def num(v):
        if v not in _num:
            _num[v] = capa_texto([f"{v:03d}"], "disp_xb", 210, color=ROJO if v <= 22 else (255, 255, 255), sombra=0.8,
                                 radio_sombra=14)
        return _num[v]
    CLOSE = frase_close(118)

    def ola(c, k):
        a = OLA[idx(c)]
        if c >= C_CONG:
            a = zoom_c(a, 1.0 + 0.05 * suave((c - C_CONG) / (C_CORTE - C_CONG)), cy=0.55)
        a = osc_arriba(a, 950, 0.32)                     # Roma: que se vea la espuma acercándose
        pegar(a, L_CONT, (W - L_CONT.size[0]) / 2, 520)
        v = valor(c)
        esc = 1.0
        if c == C_CONG or (c > 0 and valor(c - 1) != v and v <= 5): esc = 1.10
        cp.pegar_esc(a, num(v), 566, esc=esc)
        if c >= C_CONG + 7:
            pegar(a, CLOSE, 0, 830, suave((c - C_CONG - 7) / 5))
        return a

    PLAN = [
        (0, "ola", None),
        (C_CORTE, "p1", ("3375", 0.55, {})),        # el pecho de la blanca: «so f★cking close.» entero también en 4:5
        (C_CORTE + 30, "p2", ("8004", 2.80, {})),   # ROCCÉ bordado en tela de jean, de cerca
        (C_CORTE + 54, "p3", ("4530", 1.0, {})),    # espalda de la blanca, rambla
        (C_CORTE + 78, "p4", ("7793", 3.20, {})),   # la negra puesta en el balcón (gráfica entera 3,15–4,4)
        (C_CORTE + 102, "p5", ("7824", 4.10, {})),  # espalda de la negra, de cerca
        (C_CORTE + 126, "fin", None),
    ]
    N = C_CORTE + 126 + 90
    txt(0, C_CORTE, barra("¿Las moja o no?", "🌊"), y=YB, x=0, sale=False)
    txt(C_CORTE, C_CORTE + 30, barra("Está en el pecho.", "👀"), y=YB, x=0, sale=True)
    t_cong = C_CONG / FPS; t_corte = C_CORTE / FPS; t_fin = (C_CORTE + 126) / FPS
    EXTRA_AUDIO.append((0.0, audio_clip(V("4631"), 0.75, t_cong + 0.03, gan=1.0, fade=0.03)))

    def sonido(x, dur):
        prev = None
        for c in range(C_CONG + 1):
            v = valor(c)
            if v != prev:
                tic(x, c / FPS, 0.045 + 0.03 * (1 - v / 120), 1700 + 900 * (1 - v / 120)); prev = v
        golpe(x, t_cong, 0.30, f0=40, caida=0.5)                           # el congelado
        golpe(x, t_cong + 0.45, 0.22, f0=46, caida=0.25)                    # latido
        golpe(x, t_cong + 0.72, 0.18, f0=46, caida=0.25)
        brillo(x, t_cong + 0.25, 0.05, 1.0)                                 # entra «so f★cking close.»
        m = np.zeros(len(x) - int(t_corte * SR))
        cortes = [(p[0] - C_CORTE) / FPS for p in PLAN[2:]]
        musica(m, dur - t_corte, 128, cortes=cortes[:-1], golpes=[], final=t_fin - t_corte)
        x[int(t_corte * SR):] += m[: len(x) - int(t_corte * SR)]
        barrido(x, t_corte - 0.25, 0.3, 0.10, 300, 6000)
        golpe(x, t_corte, 0.36, f0=44, caida=0.6); brillo(x, t_corte + 0.02, 0.06)   # la frase en el pecho
        caja_reg(None)(x, t_fin + 22 / FPS)

elif PIEZA == "N4":
    P = 28                                          # R10: un corte cada 28 cuadros
    PLAN = [
        (0, "n5", ("7887", 0.0, {})),               # 05 Gianluca en las piedras con la negra, fotografiando la blanca
        (P, "n4", ("3375", 1.0, {})),               # 04 el pecho de la blanca: ROCCÉ / so f★cking close. entero (Roma d3:
                                                    #    en IMG_3453 la É viene cortada por la toma y asoma un dedo)
        (2 * P, "n3", ("8004", 2.80, {})),          # 03 ROCCÉ bordado en tela de jean, de cerca
        (3 * P, "n2", ("5361", 1.05, {})),          # 02 la placa junto a la remera
        (4 * P, "n1", ("7857", 4.80, {"empuje": 1.02})),  # 01 la espalda puesta frente al mar: plano largo de 64 cuadros (R10-c)
        (4 * P + 64, "fin", None),
    ]
    N = 4 * P + 64 + 78                             # Roma: el precio ≤ 2,6 s para que no pese más que la revelación
    def rotulo(num, pal):
        """«04 GIVE»: número celeste + palabra blanca en una línea (R05: un número y una palabra por plano)."""
        f = fuente("disp_xb", 130)
        tn = f.getlength(num); gap = 34; tp = f.getlength(pal) if pal else 0
        im = Image.new("RGBA", (W, 190), (0, 0, 0, 0))
        x0 = (W - (tn + (gap + tp if pal else 0))) / 2
        sm = Image.new("L", im.size, 0); ds = ImageDraw.Draw(sm)
        ds.text((x0, 18), num, font=f, fill=255)
        if pal: ds.text((x0 + tn + gap, 18), pal, font=f, fill=255)
        sm = sm.filter(ImageFilter.GaussianBlur(14)).point(lambda v: int(v * 0.8))
        sh = Image.new("RGBA", im.size, (0, 0, 0, 0)); sh.putalpha(sm); im = Image.alpha_composite(im, sh)
        d = ImageDraw.Draw(im)
        d.text((x0, 15), num, font=f, fill=CEL + (255,))
        if pal: d.text((x0 + tn + gap, 15), pal, font=f, fill=(255, 255, 255, 255))
        return im
    ROT = {"n5": rotulo("05", None), "n4": rotulo("04", "GIVE"), "n3": rotulo("03", "HISTORY"), "n2": rotulo("02", "YOUR"),
           "n1": rotulo("01", "NAME.")}
    for a_, k, _ in PLAN[:-1]:
        b_ = [p[0] for p in PLAN][[p[1] for p in PLAN].index(k) + 1]
        txt(a_, b_, ROT[k], y=300, pop=1.2, entra=1, sale=False)
    txt(0, P, barra("¿Qué hay en el 01?", "👀"), y=480, x=0, sale=False)
    t_01 = 4 * P / FPS; t_fin = (4 * P + 64) / FPS

    def sonido(x, dur):
        cortes = [p[0] / FPS for p in PLAN[1:]]
        musica(x, dur, 128.57, cortes=cortes[:3], golpes=[t_01], final=t_fin, silencio=(t_01 - 0.47, t_01))
        for t in cortes[:3]: tic(x, t, 0.10, 2200)
        caja_reg(None)(x, t_fin + 22 / FPS)
else:
    raise SystemExit("PIEZA desconocida")

orden = [p[1] for p in PLAN]
C0 = {p[1]: p[0] for p in PLAN}
DURS = {k: (C0[orden[i + 1]] if i + 1 < len(orden) else N) - C0[k] for i, k in enumerate(orden)}
FUENTES = {}
for i, (c0, k, spec) in enumerate(PLAN):
    if k == "ola":
        FUENTES[k] = ola; continue
    if k == "fin":
        FUENTES[k] = cierre_fin(DURS[k]); continue
    n, t0, ex = spec
    base = toma(k, n, t0, zoom=ex.get("zoom", 1.0), cx=ex.get("cx", 0.5), cy=ex.get("cy", 0.5),
                empuje=ex.get("empuje", 1.0), lila=ex.get("lila", False), durs=DURS)
    nxt = orden[i + 1]
    d_in = (-1 if i % 2 else 1) if PIEZA == "N3" else 0
    d_out = 0 if nxt == "fin" or PIEZA == "N4" else (1 if i % 2 else -1)
    FUENTES[k] = latigo(base, DURS[k], d_in, d_out, 2 if DURS[k] >= 30 else 1)
    if PIEZA == "N4":   # Roma d2: «02» y «01» celestes se leían poco sobre la remera blanca y el cielo
        FUENTES[k] = con(FUENTES[k], lambda a, c, k_, f=None: a.__setitem__(slice(0, 700), osc_arriba(a, 700, 0.42)[:700]))

SEG = [seg(C0[k], C0[orden[i + 1]] if i + 1 < len(orden) else N, FUENTES[k], k) for i, k in enumerate(orden)]
print(PIEZA, "cuadros", N, C0)
render(salida, N, SEG, T, sonido, [], techo=0.8, extra_audio=EXTRA_AUDIO, corregir=True)
