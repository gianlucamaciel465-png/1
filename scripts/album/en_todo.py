# Álbum Roccé · Track 03 «En todo» (09/12/2026). Referencia de Gianluca: Reel DbF9sz1p-K7 (logo fijo al centro, el mundo
# cambia alrededor, cortes cada 2 cuadros que se frenan como una ruleta). Acá el «ROCCÉ» queda clavado en el mismo lugar y
# tamaño mientras pasan nuestras tomas reales (blanca, negra, frente, espalda, mar, rocas, arena, la web); la ruleta se frena,
# casi para en la remera y hace un último clic: cae en la placa. Cierre común del álbum con la placa.
# Uso: python3 scripts/album/en_todo.py SALIDA.mp4
import sys, os, json
sys.path.insert(0, os.path.dirname(__file__))
from comun_album import *
from alinear import alinear

SRC = os.path.join(RAIZ, "TRABAJO/ads3/src")
REF = os.path.join(RAIZ, "TRABAJO/ads3/refs/RDbF9sz1p-K7.mp4")
LW, CY = 760, 880                 # ancho de ROCCÉ en pantalla y altura de su centro
TRACK = 3
# cortes del Reel de referencia (detección de escenas, 09/12), en cuadros a 30 fps
CORTES = list(range(2, 51, 2)) + list(range(53, 78, 3)) + [81, 85, 89, 93, 97, 102, 107, 113, 119, 126, 133, 141,
                                                            150, 160, 172, 186, 203]
LLEGA = 223                       # 7,43 s: cae en la placa
FIN_LLEGADA = 251                 # 8,37 s: termina la música de la referencia
N_CIERRE = 78
N = FIN_LLEGADA + N_CIERRE
COLA = ["k2", "t2", "c", "t5", "aa", "b"]   # tomas lentas: cubren la pantalla sin relleno y casi sin ampliar
RAPIDAS = ["a2", "s3", "u", "af", "c2", "t3", "j", "k", "x", "t", "l", "ae", "z", "aa", "a3", "t5", "c", "k2", "b", "t2"]


def con_relleno(a, m, lw, extra=1.0):
    """Cuadro alineado; si no cubre la pantalla, el hueco se llena con la misma foto reflejada en el borde y desenfocada
    (sin borde duro: la arena sigue como arena, el cielo como cielo)."""
    from alinear import matriz
    out, cob = alinear(a, m, lw, cy=CY, extra=extra)
    if cob.min() > 0: return out
    M = matriz(m, lw, cy=CY, extra=extra)
    ref = cv2.warpAffine(a, M, (W, H), flags=cv2.INTER_AREA, borderMode=cv2.BORDER_REFLECT101)
    fondo = cv2.GaussianBlur(cv2.resize(ref, (W // 4, H // 4), interpolation=cv2.INTER_AREA), (0, 0), 9)
    fondo = cv2.resize(fondo, (W, H), interpolation=cv2.INTER_CUBIC).astype(np.float32) * 0.88
    k = cv2.GaussianBlur((cob > 0).astype(np.float32), (0, 0), 14)
    k = np.clip((k - 0.5) * 2.2 + 0.5, 0, 1)[..., None] * (cob > 0)[..., None]
    return (ref * k + fondo * (1 - k)).astype(np.uint8)


def web_header():
    """Cabecera de rocce.shop capturada a alta resolución (logo + ROCCÉ), para que la web entre en la ruleta."""
    p = os.path.join(SRC, "af_hd.png")
    return np.array(Image.open(p).convert("RGB")) if os.path.exists(p) else None


def plan():
    bordes = [0] + CORTES + [LLEGA]
    tomas, iq = [], 0
    n_cola = len(COLA)
    for i in range(len(bordes) - 1):
        if i >= len(bordes) - 1 - n_cola:
            tomas.append(COLA[i - (len(bordes) - 1 - n_cola)])
        else:
            tomas.append(RAPIDAS[iq % len(RAPIDAS)]); iq += 1
    return bordes, tomas


if __name__ == "__main__":
    salida = sys.argv[1]
    med = json.load(open(os.path.join(RAIZ, "TRABAJO/ads3/rocce.json")))
    if os.path.exists(os.path.join(RAIZ, "TRABAJO/ads3/rocce_hd.json")):
        med.update(json.load(open(os.path.join(RAIZ, "TRABAJO/ads3/rocce_hd.json"))))
    bordes, tomas = plan()
    cache = {}

    def foto(k):
        if k not in cache:
            nombre = "af_hd" if k == "af" and os.path.exists(os.path.join(SRC, "af_hd.png")) else k
            a = np.array(Image.open(os.path.join(SRC, f"{nombre}.png")).convert("RGB"))
            if k in NEUTRO_SRC: a = neutralizar(a)
            cache[k] = con_relleno(a, med[nombre], LW)
        return cache[k]

    enc = Codificador(salida, crf=16)
    registro = []
    for i in range(len(bordes) - 1):
        for f in range(bordes[i], bordes[i + 1]):
            a = velo_superior(grano(foto(tomas[i]), 3.0, f))
            enc.poner(etiqueta_album(a, TRACK))
        registro.append((bordes[i], tomas[i]))
    # llegada: la placa en la mano, con un acercamiento lento sobre el mismo punto fijo y un destello en el clic
    a_ai = np.array(Image.open(os.path.join(SRC, "ai.png")).convert("RGB"))
    ult = None
    for f in range(LLEGA, FIN_LLEGADA):
        u = (f - LLEGA) / (FIN_LLEGADA - LLEGA)
        a = con_relleno(a_ai, med["ai"], LW, extra=1.0 + 0.045 * suave(u))
        if f - LLEGA < 3:
            a = np.clip(a.astype(np.float32) + (255 - a) * (0.55, 0.3, 0.1)[f - LLEGA], 0, 255).astype(np.uint8)
        a = grano(a, 3.0, f); ult = a
        enc.poner(etiqueta_album(velo_superior(a), TRACK))
    for k in range(N_CIERRE):
        enc.poner(grano(cierre(k, TRACK, desde=ult), 2.0, FIN_LLEGADA + k))
    registro.append((LLEGA, "ai"))

    # sonido: música de la referencia + clic de ruleta en cada corte + golpe al caer en la placa + colchón en el cierre
    dur = N / FPS
    est = np.zeros((int(dur * SR) + SR, 2))
    mus = audio_ref(REF)[: int(7.80 * SR)]
    fade = np.ones(len(mus)); nf = int(0.35 * SR); fade[-nf:] = np.linspace(1, 0, nf)
    est[: len(mus)] += mus * fade[:, None] * 0.9
    x = np.zeros(len(est))
    for i, b in enumerate(CORTES):
        t = b / FPS
        lento = b >= 81
        tic(x, t, g=0.20 if lento else 0.11, f=2600 if lento else 3000)
    barrido(x, LLEGA / FPS - 0.45, dur=0.45, g=0.16)
    golpe(x, LLEGA / FPS, g=0.55, f0=48, caida=0.9)
    brillo(x, LLEGA / FPS + 0.02, g=0.10, dur=1.8)
    t_c = FIN_LLEGADA / FPS
    colchon(x, t_c - 0.25, dur, [110.0, 164.81, 220.0, 277.18, 329.63], g=0.24, ataque=0.5, suelta=0.9)
    brillo(x, t_c + 12 / FPS + 0.3, g=0.09, dur=1.4)
    est[:, 0] += x; est[:, 1] += x
    est = est[: int(dur * SR)]
    wav = salida + ".wav"
    m = masterizar(est, wav)
    enc.cerrar(wav); os.remove(wav)
    json.dump(dict(registro=registro, sonoridad=m, LW=LW, CY=CY), open(salida + ".json", "w"), indent=1)
    print("listo", salida, N, "cuadros", m)
