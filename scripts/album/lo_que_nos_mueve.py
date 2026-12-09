# Álbum Roccé · Track 02 «Lo que nos mueve» (09/12/2026). Referencia de Gianluca: Reel DeVptHRqUwH (adelanto de álbum
# de Lil Dre, «NO IMAGE»): blanco y negro duro, título en el segundo 1,3, caleidoscopios, negativos, destellos blancos,
# un estallido y cierre con la prenda blanca sola sobre negro. Acá se usan los mismos tiempos de corte y la misma música
# (permiso del 09/12), con tomas propias: el mar, las rocas y las dos remeras (lo que inspira la marca y el drop).
# Reglas: ninguna toma espejada muestra letras de la prenda (los caleidoscopios usan solo mar, espuma y rocas) y el
# doble del segundo 6,9 junta dos tomas distintas (blanca y negra) en lugar de reflejar una.
# Uso: python3 scripts/album/lo_que_nos_mueve.py SALIDA.mp4
import sys, os, json
sys.path.insert(0, os.path.dirname(__file__))
from comun_album import *
sys.path.insert(0, os.path.join(RAIZ, "scripts/ads"))
from comun_ads import V, pre_de, HLG
from comun import Lector, bn

REF = os.path.join(RAIZ, "TRABAJO/ads3/refs/RDeVptHRqUwH.mp4")
TRACK = 2
N_CIERRE = 78
DUR = {"7859": 8.33, "7857": 6.96, "4631": 6.93, "7793": 5.29, "7824": 9.93, "7947": 3.90, "8008": 2.16, "3453": 4.68,
       "7996": 5.53, "7896": 6.16, "3375": 2.30, "7887": 3.69, "7884": 5.23}

# (desde, hasta, plano). Tiempos = cortes de la referencia (detección de escenas, 09/12).
SEG = [
    (0.00, 0.17, dict(n="7887", t0=0.15, zoom=1.6, cy=0.20, fx="osc")),           # rompiente, casi de noche
    (0.17, 0.25, dict(fx="negro")),
    (0.25, 0.29, dict(n="7887", t0=0.42, zoom=1.6, cy=0.20, fx="neg")),
    (0.29, 0.33, dict(fx="negro")),
    (0.33, 0.50, dict(n="7857", t0=1.20, fx="bn")),                               # espalda blanca, gira la cabeza
    (0.50, 0.83, dict(n="7884", t0=3.40, fx="bn")),                               # la blanca en las piedras, de cerca
    (0.83, 0.88, dict(fx="blanco")),
    (0.88, 0.92, dict(n="7884", t0=3.73, fx="neg")),
    (0.92, 1.33, dict(n="7793", t0=2.10, fx="osc")),                              # la negra en el balcón
    (1.33, 2.29, dict(fx="titulo")),                                              # ROCCÉ / Founders Privée
    (2.29, 2.33, dict(n="7896", t0=0.40, fx="kal", q="ai")),                      # caleidoscopio de espuma (solo mar)
    (2.33, 2.42, dict(n="7896", t0=0.45, fx="kalneg", q="ai")),
    (2.42, 2.50, dict(n="7896", t0=0.55, fx="kal", q="ai")),
    (2.50, 2.58, dict(fx="negro")),
    (2.58, 2.62, dict(n="7896", t0=0.70, fx="kalneg", q="ai")),
    (2.62, 2.67, dict(n="7896", t0=0.75, fx="kal", q="ai")),
    (2.67, 3.38, dict(n="7857", t0=3.00, fx="bn", empuje=1.06)),                  # frente al mar
    (3.38, 4.21, dict(n="7824", t0=5.10, fx="osc")),                              # la negra sostenida, Founders Privée
    (4.21, 4.92, dict(n="7947", t0=2.90, fx="kal", q="ad", gira=True)),           # rocas y espuma (sin persona ni letras)
    (4.92, 5.42, dict(n="8008", t0=0.65, fx="osc")),                              # la blanca en la arena, sombra
    (5.42, 5.79, dict(n="3453", t0=2.50, fx="bn")),                               # macro del pecho negro
    (5.79, 5.92, dict(n="3453", t0=2.87, fx="neg")),
    (5.92, 6.08, dict(fx="negro")),
    (6.08, 6.46, dict(n="7996", t0=3.55, fx="bn")),                               # la blanca cae en la arena
    (6.46, 6.83, dict(n="7896", t0=2.60, fx="osc")),                              # las dos en las rocas
    (6.83, 6.92, dict(fx="blanco")),
    (6.92, 7.42, dict(fx="doble")),                                               # blanca | negra, espalda con espalda
    (7.42, 7.52, dict(n="7859", t0=6.40, fx="negglow")),                          # destello en negativo (3 cuadros: Roma, 10/12)
    (7.52, 8.67, dict(n="7859", t0=6.50, fx="bnglow", celeste=True)),             # la espalda blanca tal cual, cursiva visible
    (8.67, 9.08, dict(fx="destello")),
    (9.08, 9.96, dict(n="3375", t0=1.00, fx="bn", empuje=1.08, celeste=True)),    # pecho blanco: so f★cking close.
    (9.96, 11.08, dict(n="4631", t0=2.98, fx="osc")),                             # la ola crece y estalla (el vidrio de la ref.)
    (11.08, 12.04, dict(n="4631", t0=4.10, fx="osc", zoom=1.15, cy=0.50, empuje=1.06, flash=2)),  # la bruma: las dos siguen ahí
    (12.04, 12.46, dict(n="7887", t0=2.00, fx="osc")),                            # la negra puesta, la blanca al lado
    (12.46, 13.26, dict(fx="sola", n="8008", t0=1.33)),                           # la blanca sola sobre negro
]


def dims(n):
    if n == "7859": return 3840, 2160
    return (1080, 1920) if n in HLG else (2160, 3840)


def leer(n, t0, nf, zoom=1.0, cx=0.5, cy=0.5, empuje=1.0):
    assert t0 + (nf - 1) / FPS <= DUR[n] - 0.02, f"{n}: el tramo pasa el final de la toma (congelado)"
    sw, sh = dims(n)
    if n == "7859":                                    # horizontal 4K: ventana vertical estable, centro x ≈ 1780
        cw, ch = 1215, 2160
        crop = f"{cw}:{ch}:{1780 - cw // 2}:0"
    elif zoom != 1.0:
        cw, ch = int(sw / zoom) // 2 * 2, int(sh / zoom) // 2 * 2
        x = int(max(0, min(sw - cw, cx * sw - cw / 2))); y = int(max(0, min(sh - ch, cy * sh - ch / 2)))
        crop = f"{cw}:{ch}:{x}:{y}"
    else:
        crop = None
    L = Lector(V(n), t0, W, H, crop=crop, uno_a_uno=False, vf_pre=pre_de(n))
    fr = []
    for k in range(nf):
        a = L.cuadro().copy()
        if empuje != 1.0:
            z = 1 + (empuje - 1) * suave(k / max(1, nf - 1))
            cw2, ch2 = int(W / z), int(H / z)
            a = cv2.resize(a[(H - ch2) // 2:(H - ch2) // 2 + ch2, (W - cw2) // 2:(W - cw2) // 2 + cw2], (W, H),
                           interpolation=cv2.INTER_AREA)
        fr.append(a)
    L.cerrar()
    return fr


_yy, _xx = np.mgrid[0:H, 0:W].astype(np.float32)
VIÑETA = np.clip(1.0 - 0.55 * (((_xx - W / 2) / (W * 0.62)) ** 2 + ((_yy - H / 2) / (H * 0.62)) ** 2), 0, 1)[..., None]


def gris(a, contraste, gamma, viñeta=1.0):
    g = bn(a, contraste=contraste, gamma=gamma).astype(np.float32)
    g = g * (1 - viñeta + viñeta * VIÑETA)
    return np.clip(g, 0, 255).astype(np.uint8)


def realzar_celeste(a, fuerza=0.5):
    """Antes del blanco y negro: oscurece el celeste de la marca (estrella, cursiva), que en gris se pierde sobre la blanca."""
    x = a.astype(np.float32)
    d = x[..., 2] - x[..., 0]
    # relativo a la tela de alrededor: en 3375 la blanca da B−R ≈ −59 (luz cálida) y la estrella ≈ +18
    chico = cv2.resize(d, None, fx=0.25, fy=0.25, interpolation=cv2.INTER_AREA)
    base = cv2.resize(cv2.medianBlur(np.clip(chico + 128, 0, 255).astype(np.uint8), 31).astype(np.float32) - 128,
                      (d.shape[1], d.shape[0]), interpolation=cv2.INTER_LINEAR)
    m = np.clip((d - base - 25) / 30, 0, 1) * (x.mean(2) > 120)
    m = cv2.GaussianBlur(m, (0, 0), 1.5)
    return (x * (1 - fuerza * m[..., None])).astype(np.uint8)


def resplandor(a, umbral=0.72, fuerza=0.40, sigma=22):
    x = a.astype(np.float32) / 255.0
    hi = np.clip((x - umbral) / (1 - umbral), 0, 1)
    hi = cv2.GaussianBlur(hi, (0, 0), sigma)
    return np.clip((x + hi * fuerza) * 255, 0, 255).astype(np.uint8)


def caleido(a, q="ai", ang=0.0, zoom=1.0):
    """Espejo en cuatro: toma un cuadrante (ai/ad/bi/bd = arriba/abajo, izquierda/derecha), lo refleja y llena el cuadro."""
    if ang or zoom != 1.0:
        M = cv2.getRotationMatrix2D((W / 2, H / 2), ang, zoom)
        a = cv2.warpAffine(a, M, (W, H), borderMode=cv2.BORDER_REFLECT)
    h2, w2 = H // 2, W // 2
    ys = slice(0, h2) if q[0] == "a" else slice(H - h2, H)
    xs = slice(0, w2) if q[1] == "i" else slice(W - w2, W)
    c = a[ys, xs]
    if q[1] == "d": c = c[:, ::-1]
    if q[0] == "b": c = c[::-1]
    arriba = np.hstack([c, c[:, ::-1]])
    return np.vstack([arriba, arriba[::-1]])


def negativo(g):
    return (255 - g).astype(np.uint8)


def capa_titulo():
    roc = texto("ROCCÉ", fuente("garamond", 170, 500), (255, 255, 255), tracking=52)
    fp = texto("Founders Privée", fuente("garamond_i", 92, 400), (235, 240, 244))
    return roc, fp


def con_halo(lienzo_, capa, cx, cy, alfa=1.0, halo=0.55):
    h = np.zeros_like(lienzo_)
    pegar(h, capa, cx, cy, alfa)
    blur = cv2.GaussianBlur(h.astype(np.float32), (0, 0), 18) * halo
    out = np.maximum(lienzo_.astype(np.float32), h.astype(np.float32)) + blur
    return np.clip(out, 0, 255).astype(np.uint8)


def doble(k, nf, cache):
    """Díptico sobre negro: la blanca (7857) y la negra (7793), cada toma entera a media escala, lado a lado."""
    if "b" not in cache:
        cache["b"] = leer("7857", 3.60, nf)
        cache["n"] = leer("7793", 3.30, nf)
    out = np.zeros((H, W, 3), np.uint8)
    for lado, a in ((0, cache["b"][k]), (1, cache["n"][k])):
        cw = int(W * 0.72); x0c = (W - cw) // 2
        a = a[:, x0c:x0c + cw]
        r = cv2.resize(a, (W // 2 - 12, int(H * (W // 2 - 12) / cw)), interpolation=cv2.INTER_AREA)
        rh, rw = r.shape[:2]
        y0 = (H - rh) // 2; x0 = lado * (W // 2) + (6 if lado == 0 else 6)
        out[y0:y0 + rh, x0:x0 + rw] = r
    return gris(out, 1.35, 1.2, 0.0)


def sola(a):
    """La blanca sola sobre negro: se aplasta la arena oscura a negro y queda la prenda encendida."""
    g = bn(a, contraste=1.0, gamma=1.0).astype(np.float32) / 255.0
    g = np.clip((g - 0.42) / 0.52, 0, 1) ** 1.15
    g = g * (0.35 + 0.65 * VIÑETA)
    return resplandor((g * 255).astype(np.uint8), 0.80, 0.30, 26)


def render(salida):
    enc = Codificador(salida, crf=16)
    roc, fp = capa_titulo()
    ult = None
    cache = {}
    sin_etiqueta = 0
    for (t0s, t1s, p) in SEG:
        f0, f1 = round(t0s * FPS), round(t1s * FPS)
        nf = f1 - f0
        fx = p["fx"]
        fr = None
        if "n" in p and fx not in ("doble",):
            fr = leer(p["n"], p["t0"], nf, p.get("zoom", 1.0), p.get("cx", 0.5), p.get("cy", 0.5), p.get("empuje", 1.0))
        if fr is not None and p.get("celeste"):
            fr = [realzar_celeste(x) for x in fr]
        for k in range(nf):
            i = f0 + k
            etiqueta = True
            if fx == "negro":
                a = np.zeros((H, W, 3), np.uint8); etiqueta = False
            elif fx == "blanco":
                a = np.full((H, W, 3), 250, np.uint8); etiqueta = False
            elif fx == "destello":                               # blanco que se apaga hacia el plano siguiente
                u = k / max(1, nf - 1)
                v = int(252 - 40 * u ** 2)
                a = np.full((H, W, 3), v, np.uint8); etiqueta = False
            elif fx == "titulo":
                a = np.zeros((H, W, 3), np.uint8)
                al = 0.55 if k < 2 else 1.0
                a = con_halo(a, roc, 540, 900, al)
                u = suave((k - 6) / 10)
                if u > 0: a = con_halo(a, fp, 540, 1040 + 10 * (1 - u), u, 0.35)
            elif fx == "osc" and k < p.get("flash", 0):
                a = resplandor(negativo(gris(fr[k], 1.3, 1.0, 0.0)), 0.75, 0.35)
            elif fx == "osc":
                a = gris(fr[k], 1.42, 1.38)
            elif fx == "bn":
                a = gris(fr[k], 1.28, 1.12, 0.8)
            elif fx == "neg":
                a = resplandor(negativo(gris(fr[k], 1.3, 1.0, 0.0)), 0.75, 0.35)
            elif fx == "negglow":
                g = negativo(gris(fr[k], 1.35, 0.95, 0.0))
                g = (g.astype(np.float32) * (0.25 + 0.75 * VIÑETA)).astype(np.uint8)
                a = resplandor(g, 0.62, 0.55, 18)
            elif fx == "bnglow":
                a = resplandor(gris(fr[k], 1.30, 1.05, 0.8), 0.80, 0.30, 20)
            elif fx in ("kal", "kalneg"):
                ang = (k / max(1, nf - 1)) * 18 if p.get("gira") else 0.0
                c = caleido(fr[k], p["q"], ang, 1.25 if p.get("gira") else 1.0)
                g = gris(c, 1.45, 1.2, 0.6)
                a = resplandor(negativo(g), 0.7, 0.3) if fx == "kalneg" else g
            elif fx == "doble":
                a = doble(k, nf, cache)
            elif fx == "sola":
                a = sola(fr[k])
            a = resplandor(a, 0.86, 0.18, 30) if fx not in ("negro", "blanco", "destello", "titulo") else a
            a = grano(a, 7.0, i)
            if etiqueta: a = etiqueta_album(a, TRACK, alfa=0.85)
            else: sin_etiqueta += 1
            enc.poner(a); ult = a
    n0 = round(SEG[-1][1] * FPS)
    for k in range(N_CIERRE):
        enc.poner(grano(cierre(k, TRACK, desde=ult), 2.0, n0 + k))
    N = n0 + N_CIERRE
    dur = N / FPS
    est = np.zeros((int(dur * SR) + SR, 2))
    mus = audio_ref(REF, 0.0, SEG[-1][1])
    nf_ = int(0.30 * SR); mus[-nf_:] *= np.linspace(1, 0, nf_)[:, None]
    est[:len(mus)] += mus * 0.9
    x = np.zeros(len(est))
    t_c = n0 / FPS
    golpe(x, t_c, g=0.50, f0=48, caida=0.9)
    brillo(x, t_c + 0.4, g=0.09, dur=1.6)
    colchon(x, t_c - 0.25, dur, [98.0, 146.83, 196.0, 246.94, 293.66], g=0.24, ataque=0.4, suelta=0.9)
    est[:, 0] += x; est[:, 1] += x
    est = est[:int(dur * SR)]
    wav = salida + ".wav"
    m = masterizar(est, wav)
    enc.cerrar(wav); os.remove(wav)
    json.dump(dict(segmentos=[(a, b, p) for a, b, p in SEG], sonoridad=m, cuadros=N), open(salida + ".json", "w"), indent=1)
    print("listo", salida, N, m)


if __name__ == "__main__":
    render(sys.argv[1])
